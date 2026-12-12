#!/usr/bin/env python3
"""Manuali per i dipendenti di Cooprimavera: dai testi in manuali/*.md ai PDF A4 da stampare in manuali/pdf/.

Uso: python3 manuali/genera.py [nome ...]   (senza nomi li fa tutti; es. python3 manuali/genera.py pulizie)
Markdown -> HTML (libreria python «markdown») con logo, colori e carattere Barlow del sito, poi PDF con Chromium
(Playwright). Una riga «<!-- pagina -->» manda a pagina nuova ciò che segue (le schede di controllo). Le righe «- [ ] » diventano caselle da spuntare a penna. Ogni pagina ha a piè di pagina il nome della
cooperativa, il manuale e il numero di pagina. I PDF sono documenti interni: non vanno pubblicati sul sito.
"""
import base64
import html
import re
import sys
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

RADICE = Path(__file__).resolve().parent.parent
CARTELLA = RADICE / "manuali"
USCITA = CARTELLA / "pdf"
LOGO = RADICE / "assets/img/logo.png"
FONT = RADICE / "social/grafiche/font"


def dati(percorso, tipo):
    return f"data:{tipo};base64," + base64.b64encode(percorso.read_bytes()).decode()


def font_face():
    voci = [("Barlow", 400, "Barlow-400"), ("Barlow", 600, "Barlow-600"),
            ("Barlow Condensed", 600, "BarlowCondensed-600"), ("Barlow Condensed", 800, "BarlowCondensed-800")]
    return "".join(
        f"@font-face{{font-family:'{f}';font-weight:{w};src:url('{dati(FONT / (n + '.woff2'), 'font/woff2')}') format('woff2')}}"
        for f, w, n in voci)


CSS = """
@page { size: A4; margin: 18mm 17mm 20mm 17mm; }
:root { --verde:#9fc63d; --verde-scuro:#627c26; --verde-testo:#5a7222; --fondo:#f4f8e8; --inchiostro:#232a1c;
        --grigio:#5c6357; --bordo:#d9e0c9; --rosso:#b3261e; }
* { box-sizing: border-box; }
html { font-family: Barlow, Arial, sans-serif; font-size: 10.6pt; line-height: 1.45; color: var(--inchiostro); }
body { margin: 0; }
.copertina { height: 255mm; display: flex; flex-direction: column; page-break-after: always; }
.copertina img { width: 78mm; }
.copertina .fascia { margin-top: 62mm; border-left: 6mm solid var(--verde); padding: 4mm 0 4mm 7mm; }
.copertina .tipo { font: 600 14pt 'Barlow Condensed', sans-serif; color: var(--verde-testo); text-transform: uppercase;
                   letter-spacing: .04em; }
.copertina h1 { font: 800 40pt/1 'Barlow Condensed', sans-serif; margin: 2mm 0 4mm; border: 0; padding: 0; }
.copertina .sotto { font-size: 12.5pt; color: var(--grigio); }
.copertina .nome { margin-top: auto; border-top: 1px solid var(--bordo); padding-top: 4mm; font-size: 9.5pt;
                   color: var(--grigio); }
.copertina .nome b { color: var(--inchiostro); }
.avvertenza { margin-top: 10mm; background: var(--fondo); padding: 4mm 5mm; font-size: 10pt; }
h1 { font: 800 24pt/1.05 'Barlow Condensed', sans-serif; }
h2 { font: 800 17pt/1.1 'Barlow Condensed', sans-serif; color: var(--inchiostro); margin: 9mm 0 3mm;
     padding-top: 2mm; border-top: 2.2pt solid var(--verde); break-after: avoid; }
h3 { font: 600 13pt/1.15 'Barlow Condensed', sans-serif; color: var(--verde-testo); margin: 6mm 0 2mm; break-after: avoid; }
h4 { font-size: 10.6pt; margin: 4mm 0 1mm; break-after: avoid; }
p { margin: 0 0 2.6mm; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 3mm; padding-left: 6mm; }
li { margin-bottom: 1.2mm; }
li > ul, li > ol { margin-top: 1.2mm; }
strong { font-weight: 600; }
a { color: var(--verde-testo); text-decoration: none; word-break: break-word; }
ul.caselle { list-style: none; padding-left: 0; }
ul.caselle li { position: relative; padding-left: 7mm; break-inside: avoid; }
ul.caselle li::before { content: ""; position: absolute; left: 0; top: .5mm; width: 3.6mm; height: 3.6mm;
                        border: 1.2pt solid var(--inchiostro); border-radius: .6mm; }
table { border-collapse: collapse; width: 100%; margin: 2mm 0 4mm; font-size: 9.6pt; break-inside: auto; }
th, td { border: .6pt solid var(--bordo); padding: 1.6mm 2.2mm; text-align: left; vertical-align: top; }
th { background: var(--fondo); font-weight: 600; }
tr { break-inside: avoid; }
blockquote { margin: 3mm 0; padding: 2.5mm 4mm; border-left: 2.2pt solid var(--rosso); background: #fbf1f0;
             break-inside: avoid; }
blockquote p:last-child { margin-bottom: 0; }
hr { border: 0; border-top: .6pt solid var(--bordo); margin: 5mm 0; }
.pagina { break-before: page; height: 0; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; }
"""

# Microtesto in alto (cornice, regola grafica.md): da lontano è una riga grigia, ingrandendo si legge.
TESTA = """<div style="width:100%;box-sizing:border-box;padding:0 17mm"><div style="font-family:Arial,sans-serif;font-size:4.5pt;
color:#9aa38f;letter-spacing:.06em;white-space:nowrap;overflow:hidden">""" + (
    "Cooprimavera Società Cooperativa · www.cooprimavera.com · manuale interno 2026 · " * 6) + "</div></div>"

PIE = """<div style="width:100%;box-sizing:border-box;font-family:Arial,sans-serif;font-size:7.5pt;color:#5c6357;padding:0 17mm;
display:flex;justify-content:space-between"><span>Cooprimavera Società Cooperativa · {titolo} · uso interno</span>
<span>pagina <span class="pageNumber"></span> di <span class="totalPages"></span></span></div>"""


def controlla(nome, testo):
    """Controlli bloccanti nati dalle revisioni: codice colore dei panni (rosso solo per WC e bidet, INAIL 2023)."""
    # Per ogni «bidet» vale il colore del suo pezzo di frase: l'ultimo scritto prima, o se manca il primo dopo.
    # Il pezzo finisce a virgole, «mentre», «e per»: «per il lavabo il giallo e per il bidet il rosso» dà al bidet
    # il rosso, non il giallo del lavabo (revisione del 12/12/2026); un pezzo senza colori usa la frase intera.
    # Un «rosso» detto in un'altra frase per il WC non deve coprire un bidet messo nel giallo
    # (errore ritrovato il 12/12/2026 nonostante il controllo precedente, che guardava la riga intera).
    def colore_del_bidet(pezzo, pos):
        colori = [(m.start(), m.group(1)) for m in re.finditer(r"\b(rosso|giallo|blu|bianco)\b", pezzo)]
        prima = [c for c in colori if c[0] < pos]
        dopo = [c for c in colori if c[0] > pos]
        return prima[-1][1] if prima else (dopo[0][1] if dopo else None)

    for n, riga in enumerate(testo.splitlines(), 1):
        for frase in re.split(r"[;.]|\bpoi\b", riga.lower()):
            inizio = 0
            for pezzo in re.split(r",|\bmentre\b|\be per\b", frase):
                inizio = frase.index(pezzo, inizio)
                for bd in re.finditer(r"\bbidet\b", pezzo):
                    # Pezzo senza colori (elenco spezzato da virgole): vale la frase intera.
                    colore = colore_del_bidet(pezzo, bd.start()) or colore_del_bidet(frase, inizio + bd.start())
                    if colore in ("giallo", "blu", "bianco"):
                        sys.exit(f"{nome}.md riga {n}: il bidet va con il panno rosso, non {colore}")
                inizio += len(pezzo)


def converti(testo):
    righe = testo.splitlines()
    if not righe or not righe[0].startswith("# "):
        sys.exit("Il manuale deve cominciare con «# Manuale …»")
    titolo = righe[0][2:].strip()
    resto = "\n".join(righe[1:]).lstrip()
    sottotitolo = ""
    m = re.match(r"\*(.+?)\*\s*\n", resto)
    if m:
        sottotitolo, resto = m.group(1), resto[m.end():]
    # «<!-- pagina -->» su una riga: la scheda che segue comincia su una pagina nuova.
    resto = resto.replace("<!-- pagina -->", '<div class="pagina"></div>')
    corpo = markdown.markdown(resto, extensions=["tables", "sane_lists"], output_format="html")
    # Caselle da spuntare: «- [ ] testo» diventa una casella vuota disegnata.
    corpo = re.sub(r"<li>\s*(?:<p>)?\[ \]\s*", "<li class=\"casella\">", corpo)
    corpo = re.sub(r"<ul>(\s*<li class=\"casella\">)", r'<ul class="caselle">\1', corpo)
    return titolo, sottotitolo, corpo


def pagina(titolo, sottotitolo, corpo):
    nome = titolo.removeprefix("Manuale ").strip()
    return f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><title>{html.escape(titolo)}</title>
<style>{font_face()}{CSS}</style></head><body>
<section class="copertina">
  <img src="{dati(LOGO, 'image/png')}" alt="Cooprimavera Società Cooperativa">
  <div class="fascia"><div class="tipo">Manuale per chi lavora con noi</div>
  <h1>{html.escape(nome)}</h1><div class="sotto">{html.escape(sottotitolo)}</div></div>
  <div class="avvertenza">Questo manuale aiuta nel lavoro di ogni giorno. Non sostituisce la formazione obbligatoria
  sulla sicurezza, il Documento di valutazione dei rischi, le schede di sicurezza dei prodotti e le istruzioni del
  responsabile: in caso di dubbio vale sempre quello che dice il responsabile.</div>
  <div class="nome"><b>Cooprimavera Società Cooperativa</b> · Genzano di Roma (sede legale) e Ariccia, via Giuseppe
  Lugli 2/4 (ufficio e magazzino) · tel. 06 63 46 70 · www.cooprimavera.com<br>Documento interno, riservato ai
  lavoratori della cooperativa</div>
</section>
{corpo}
</body></html>"""


# Prove del controllo, eseguite a ogni avvio: True = frase giusta, False = deve fermare il PDF.
PROVE_BIDET = {
    "Per il lavabo usa il panno giallo e per il bidet usa il panno rosso.": True,
    "Rosso per WC e bidet; giallo per arredi, lavabi e piastrelle.": True,
    "Panno rosso per WC, bidet e orinatoi.": True,
    "Usa il rosso per il WC; il giallo per lavabo e bidet.": False,
    "Il WC con il rosso, poi bidet e lavabo con il giallo.": False,
    "Panno giallo per lavabo, bidet e piastrelle.": False,
}


def prova_controlla():
    for frase, giusta in PROVE_BIDET.items():
        try:
            controlla("prova", frase)
            passa = True
        except SystemExit:
            passa = False
        if passa != giusta:
            sys.exit(f"Il controllo del bidet sbaglia sulla frase di prova: «{frase}»")


def main():
    prova_controlla()
    nomi = sys.argv[1:] or sorted(p.stem for p in CARTELLA.glob("*.md") if p.stem.lower() != "readme")
    USCITA.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception:  # Playwright di Python più nuovo del Chromium installato: si usa quello presente
            browser = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        for nome in nomi:
            sorgente = CARTELLA / f"{nome}.md"
            testo = sorgente.read_text(encoding="utf-8")
            controlla(nome, testo)
            titolo, sotto, corpo = converti(testo)
            doc = browser.new_page()
            doc.set_content(pagina(titolo, sotto, corpo), wait_until="load")
            doc.evaluate("document.fonts.ready")
            pdf = USCITA / f"{nome}.pdf"
            doc.pdf(path=str(pdf), format="A4", print_background=True, display_header_footer=True,
                    header_template=TESTA, footer_template=PIE.format(titolo=html.escape(titolo)),
                    margin={"top": "18mm", "bottom": "20mm", "left": "17mm", "right": "17mm"})
            doc.close()
            print(f"{pdf.relative_to(RADICE)}  ({pdf.stat().st_size // 1024} KB)")
        browser.close()


if __name__ == "__main__":
    main()
