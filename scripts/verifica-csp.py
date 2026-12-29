"""Verifica gli script della build Hugo senza modificare le autorizzazioni."""
import base64
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit


class Script(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.inline = False
        self.codice = []
        self.errori = []

    def handle_starttag(self, tag, attrs):
        for nome, valore in attrs:
            if nome.startswith("on") and valore:
                self.errori.append(f"{self.path} contiene {nome}")
        if tag != "script":
            return
        valori = dict(attrs)
        src = valori.get("src")
        if src:
            url = urlsplit(src)
            if (url.scheme or url.netloc) and (url.scheme, url.netloc) != ("https", "www.cooprimavera.com"):
                self.errori.append(f"{self.path} carica {src}")
        elif valori.get("type") != "application/ld+json":
            self.inline = True

    def handle_data(self, data):
        if self.inline:
            self.codice.append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.inline = False


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "public")
    header = (root / ".htaccess").read_text(encoding="utf-8")
    regola = re.search(r'Header always set Content-Security-Policy(?:-Report-Only)? "[^"]*?script-src ([^;"]+)', header)
    if not regola:
        sys.exit("Direttiva script-src assente nella build")
    valori = set(regola[1].split())
    attesi = {v for v in valori if v.startswith("'sha256-")}
    if not attesi or valori != attesi | {"'self'"}:
        sys.exit("Verificare le origini consentite in script-src")
    trovati = {}
    errori = []
    pagine = sorted(root.rglob("*.html"))
    for pagina in pagine:
        parser = Script(pagina)
        parser.feed(pagina.read_text(encoding="utf-8"))
        parser.close()
        errori.extend(parser.errori)
        for codice in parser.codice:
            digest = hashlib.sha256(codice.encode("utf-8")).digest()
            chiave = "'sha256-" + base64.b64encode(digest).decode("ascii") + "'"
            trovati.setdefault(chiave, pagina)
    for chiave in sorted(trovati.keys() - attesi):
        errori.append(f"Script da verificare in {trovati[chiave]}  {chiave}")
    for chiave in sorted(attesi - trovati.keys()):
        errori.append(f"Autorizzazione inutilizzata  {chiave}")
    if errori:
        sys.exit("\n".join(errori))
    print(f"CSP verificata su {len(pagine)} pagine e {len(trovati)} script distinti")


if __name__ == "__main__":
    main()
