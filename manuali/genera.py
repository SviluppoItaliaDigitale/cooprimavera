#!/usr/bin/env python3
"""Manuali per i dipendenti di Cooprimavera: dai testi in manuali/*.md ai PDF A4 da stampare in manuali/pdf/.

Uso: python3 manuali/genera.py [nome ...]   (senza nomi li fa tutti; es. python3 manuali/genera.py pulizie)
Markdown -> HTML (libreria python «markdown») con logo, colori e carattere Barlow del sito, poi PDF con Chromium
(Playwright). Una riga «<!-- pagina -->» manda a pagina nuova ciò che segue (le schede di controllo). Le righe «- [ ] » diventano caselle da spuntare a penna. Ogni pagina ha a piè di pagina il nome della
cooperativa, il manuale e il numero di pagina. I PDF sono documenti interni: non vanno pubblicati sul sito.
Ogni capitolo «##» comincia su una pagina nuova e ha una fascia colorata lungo il bordo destro; dopo la copertina
ci sono l'indice generale (capitoli e sezioni, con i colori delle fasce) e l'indice «Trova subito» (sezioni e
oggetti in ordine alfabetico). I numeri di pagina degli indici si ricavano con un primo giro di stampa: ogni titolo
porta un segno invisibile che si ritrova nel testo del PDF. Il PDF ha anche i segnalibri cliccabili.
"""
import base64
import html
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

RADICE = Path(__file__).resolve().parent.parent
CARTELLA = RADICE / "manuali"
USCITA = CARTELLA / "pdf"
LOGO = RADICE / "assets/img/logo.png"
FONT = RADICE / "social/grafiche/font"
# Immagini dei manuali: riservate come i testi (anche materiale altrui ad uso interno), fuori da git.
IMMAGINI = CARTELLA / "immagini"


def dati(percorso, tipo):
    return f"data:{tipo};base64," + base64.b64encode(percorso.read_bytes()).decode()


def per_stampa(percorso, tipo):
    """Immagine raster per il PDF: larga al massimo 1300 px (circa 200 dpi sulla colonna) e in JPEG di qualità alta,
    così i manuali restano sotto i 7 MB caricabili sul Drive. Il file originale non cambia."""
    if tipo == "image/svg+xml":
        return dati(percorso, tipo)
    import io
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(percorso))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        fondo = Image.new("RGB", im.size, "white")
        fondo.paste(im, mask=im.split()[-1])
        im = fondo
    else:
        im = im.convert("RGB")
    if im.width > 1300:
        im = im.resize((1300, round(im.height * 1300 / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88, subsampling=0, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def font_face():
    voci = [("Barlow", 400, "Barlow-400"), ("Barlow", 600, "Barlow-600"),
            ("Barlow Condensed", 600, "BarlowCondensed-600"), ("Barlow Condensed", 800, "BarlowCondensed-800")]
    return "".join(
        f"@font-face{{font-family:'{f}';font-weight:{w};src:url('{dati(FONT / (n + '.woff2'), 'font/woff2')}') format('woff2')}}"
        for f, w, n in voci)


CSS = """
@page { size: A4; margin: 18mm 0 20mm 17mm; }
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
/* Riquadri colorati: il tipo si riconosce dalla prima parola in grassetto («> **In pillole.** …»). */
blockquote.box { position: relative; border: 0; border-left: 3mm solid var(--b); background: var(--bf);
                 border-radius: 0 1.5mm 1.5mm 0; padding: 3mm 4mm 3mm 4.5mm; }
blockquote.box > p:first-child > strong:first-child { display: inline-block; background: var(--b); color: #fff;
                 padding: .2mm 2.2mm; border-radius: 1mm; margin-right: 1.5mm; font-size: 9.6pt; letter-spacing: .02em; }
blockquote.box ul, blockquote.box ol { margin-bottom: 0; }
.box-pillole { --b: var(--c, #627c26); --bf: #f4f8e8; border: .8pt solid var(--b) !important; border-left-width: 3mm !important; }
.box-pillole ul { columns: 2; column-gap: 7mm; }
.box-pillole li { break-inside: avoid; }
.box-attenzione { --b: #b3261e; --bf: #fbeceb; }
.box-trucco { --b: #a86400; --bf: #fdf4e3; }
.box-cliente { --b: #1d5fa8; --bf: #eaf2fb; }
.box-ricorda { --b: #2e7d32; --bf: #edf6ee; }
.box-dose { --b: #0f766e; --bf: #e7f5f3; }
.box-tempi { --b: #6b4fa0; --bf: #f2eef9; }
/* Tabelle: intestazione nel colore del capitolo e righe alterne, per leggerle a colpo d'occhio. */
.capitolo th { background: var(--c); color: #fff; border-color: var(--c); }
.capitolo tbody tr:nth-child(even) td { background: #f6f7f2; }
td.panno { font-weight: 600; text-align: center; }
figure { margin: 3mm 0 4mm; break-inside: avoid; text-align: center; }
figure img { max-width: 100%; max-height: 95mm; object-fit: contain; border: .6pt solid var(--bordo); border-radius: 1mm;
             background: #fff; }
figcaption { font-size: 9pt; color: var(--grigio); margin-top: 1.2mm; text-align: left; }
figcaption .fonte { display: block; font-size: 8pt; font-style: italic; }
/* «### Riepilogo del capitolo»: titolo su fascia nel colore del capitolo, con la tabella subito sotto. */
h3.riepilogo { background: var(--c); color: #fff; padding: 1.2mm 3mm; margin-bottom: 0; border-radius: 1mm 1mm 0 0;
               break-before: auto; }
h3.riepilogo .seg { color: var(--c); }
h3.riepilogo + table { margin-top: 0; break-inside: avoid; }
.capitolo tbody tr td.panno-rosso { background: #c62828; color: #fff; }
.capitolo tbody tr td.panno-giallo { background: #f9d71c; color: #232a1c; }
.capitolo tbody tr td.panno-blu { background: #1d5fa8; color: #fff; }
.capitolo tbody tr td.panno-verde { background: #2e7d32; color: #fff; }
.capitolo tbody tr td.panno-bianco { background: #fff; color: #232a1c; outline: .8pt solid #9aa290; outline-offset: -1.6mm; }
hr { border: 0; border-top: .6pt solid var(--bordo); margin: 5mm 0; }
.pagina { break-before: page; height: 0; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; }
/* Capitoli: pagina nuova e fascia colorata lungo il bordo destro (la pagina non ha margine a destra). */
.capitolo { break-before: page; border-right: 7mm solid var(--c); padding-right: 11mm; }
.capitolo > h2:first-child { margin-top: 0; border-top-color: var(--c); }
.capitolo h2 .num { display: inline-block; min-width: 9mm; padding: 0 2mm; margin-right: 2.5mm; background: var(--c);
                    color: #fff; text-align: center; border-radius: 1mm; }
.copertina, .indice { margin-right: 17mm; }
.seg { position: absolute; font-size: 2px; color: #fff; }
.indice { break-before: page; }
.indice h2 { margin-top: 0; }
.indice ol { list-style: none; padding: 0; margin: 0 0 4mm; }
.indice li { margin: 0; }
.indice .cap { display: flex; align-items: baseline; font: 600 12pt/1.3 'Barlow Condensed', sans-serif; margin-top: 2.6mm; }
.indice .cap .chip { flex: none; width: 9mm; margin-right: 2.5mm; background: var(--c); color: #fff; text-align: center;
                     border-radius: 1mm; font-size: 10.5pt; }
.indice .sez { display: flex; align-items: baseline; padding-left: 11.5mm; font-size: 9.6pt; line-height: 1.35; }
.indice .t { flex: 0 1 auto; }
.indice .pun { flex: 1 1 auto; border-bottom: .8pt dotted #a7ae9c; margin: 0 1.5mm; min-width: 6mm; transform: translateY(-1mm); }
.indice .pg { flex: none; font-variant-numeric: tabular-nums; min-width: 7mm; text-align: right; }
.indice a { color: inherit; }
.indice .dove { color: var(--grigio); }
.indice .colonne { columns: 2; column-gap: 8mm; }
.indice .colonne .sez { padding-left: 0; break-inside: avoid; }
.indice .lettera { font: 800 12pt 'Barlow Condensed', sans-serif; color: var(--verde-testo); margin: 2.5mm 0 .6mm;
                   break-after: avoid; }
.indice .nota { font-size: 9.6pt; color: var(--grigio); margin-bottom: 4mm; }
"""

# Colori delle fasce dei capitoli, scelti ben distinti fra loro (il verde scuro del marchio per primo).
COLORI = ["#627c26", "#1d5fa8", "#c2410c", "#0f766e", "#a3233a", "#8a6d00", "#3f4a5a", "#2e7d32",
          "#b45309", "#0369a1", "#9d174d", "#4d7c0f", "#5b4636", "#0e7490"]

# Sezioni che si ripetono in ogni capitolo di lavoro: nell'indice generale non si elencano, in «Trova subito» nemmeno.
RIPETUTE = {"che cosa stai facendo e a che cosa serve", "che cosa ti serve", "come si fa, passo per passo",
            "come si fa ogni cosa", "errori da non fare", "controllo finale", "riepilogo del capitolo",
            "quando e quanto tempo"}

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


VOCE = re.compile(r"(?:[-*+]|\d+\.)\s")


def stacca_elenchi(testo):
    """Fuori dai riquadri, un elenco attaccato a un paragrafo (prima o dopo) va staccato con una riga vuota:
    senza, Markdown lo legge come testo di seguito o incolla il paragrafo all'ultima voce."""
    out = []
    for riga in testo.split("\n"):
        prima = out[-1] if out else ""
        if prima.strip() and not prima.startswith((">", "|", "<", " ", "\t")) and not riga.startswith((">", "|")):
            era_voce, e_voce = bool(VOCE.match(prima)), bool(VOCE.match(riga))
            testo_semplice = riga.strip() and not riga.startswith((" ", "\t", "<", "#"))
            if (e_voce and not era_voce and not prima.startswith("#")) or (era_voce and testo_semplice and not e_voce):
                out.append("")
        out.append(riga)
    return "\n".join(out)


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
    # Due riquadri «>» separati da una riga vuota restano due riquadri distinti (Markdown li unirebbe).
    resto = re.sub(r"(?m)^(>[^\n]*\n)[ \t]*\n(?=>)", r"\1\n<!-- -->\n\n", resto)
    # In un riquadro «>», un elenco che segue subito l'etichetta va staccato con una riga «>» vuota, se manca.
    resto = re.sub(r"(?m)^(>(?!\s*(?:[-*+]|\d+\.)\s)[^\n]*\S[^\n]*\n)(>\s*(?:[-*+]|\d+\.)\s)", r"\1>\n\2", resto)
    resto = stacca_elenchi(resto)
    corpo = markdown.markdown(resto, extensions=["tables", "sane_lists"], output_format="html")
    # Caselle da spuntare: «- [ ] testo» diventa una casella vuota disegnata.
    corpo = re.sub(r"<li>\s*(?:<p>)?\[ \]\s*", "<li class=\"casella\">", corpo)
    corpo = re.sub(r"<ul>(\s*<li class=\"casella\">)", r'<ul class="caselle">\1', corpo)
    corpo = figure(corpo)
    corpo = riquadri(corpo)
    # Caselle del codice colore dei panni: la casella che contiene solo il nome del colore prende quel colore.
    corpo = re.sub(r"<td>(?:<strong>)?(Rosso|Giallo|Blu|Verde|Bianco)(?:</strong>)?</td>",
                   lambda m: f'<td class="panno panno-{m.group(1).lower()}">{m.group(1)}</td>', corpo)
    corpo, voci = capitoli(corpo)
    return titolo, sottotitolo, corpo, voci


TIPI_IMMAGINE = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml",
                 ".webp": "image/webp"}


def figure(corpo):
    """«![didascalia](file)» su una riga, seguita facoltativamente da «*Fonte: …*»: figura con l'immagine incorporata.
    I file stanno in manuali/immagini/; un file che manca ferma la generazione."""
    def sostituisci(m):
        src, alt, fonte = html.unescape(m.group(2)), html.unescape(m.group(1)), m.group(3) or m.group(4)
        percorso = (IMMAGINI / src).resolve()
        if IMMAGINI.resolve() not in percorso.parents or not percorso.is_file():
            sys.exit(f"Immagine mancante o fuori da manuali/immagini/: {src}")
        tipo = TIPI_IMMAGINE.get(percorso.suffix.lower())
        if not tipo:
            sys.exit(f"Formato d'immagine non previsto: {src}")
        didascalia = f"<figcaption>{html.escape(alt)}"
        if fonte:
            didascalia += f'<span class="fonte">{fonte}</span>'
        didascalia += "</figcaption>"
        return f'<figure><img src="{per_stampa(percorso, tipo)}" alt="{html.escape(alt)}">{didascalia}</figure>'
    return re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" ?/?>(?:\s*(?:<br ?/?>)?\s*<em>(.*?)</em>)?</p>'
                  r'(?:\s*<p><em>(Fonte:.*?)</em></p>)?',
                  sostituisci, corpo, flags=re.S)


# Prima parola in grassetto di un riquadro «>» → colore del riquadro.
TIPI_RIQUADRO = [("in pillole", "pillole"), ("in breve", "pillole"), ("attenzione", "attenzione"),
                 ("pericolo", "attenzione"), ("mai", "attenzione"), ("il trucco", "trucco"),
                 ("come spiegarlo al cliente", "cliente"), ("al cliente", "cliente"), ("ricorda", "ricorda"),
                 ("consiglio", "ricorda"), ("buona pratica", "ricorda"), ("dose", "dose"), ("le dosi", "dose"),
                 ("miscela", "dose"), ("tempi", "tempi"), ("quando", "tempi"), ("misure", "tempi")]


def riquadri(corpo):
    def tipo(m):
        etichetta = pulito(m.group(1)).lower()
        for inizio, classe in TIPI_RIQUADRO:
            if etichetta.startswith(inizio):
                return f'<blockquote class="box box-{classe}">{m.group(0)[len("<blockquote>"):]}'
        return m.group(0)
    return re.sub(r"<blockquote>\s*<p><strong>(.*?)</strong>", tipo, corpo, flags=re.S)


def pulito(frammento):
    return html.unescape(re.sub(r"<[^>]+>", "", frammento)).strip()


def capitoli(corpo):
    """Racchiude ogni «##» in una sezione colorata e dà a h2, h3 e h4 un id e un segno invisibile per l'indice."""
    voci = []  # (livello, id, testo, numero del capitolo)
    pezzi = re.split(r"(?=<h2>)", corpo)
    fuori = [pezzi[0]] if not pezzi[0].startswith("<h2>") else []
    n = 0
    for pezzo in pezzi:
        if not pezzo.startswith("<h2>"):
            continue
        n += 1
        colore = COLORI[(n - 1) % len(COLORI)]

        def segna(m):
            liv, dentro = m.group(1), m.group(2)
            ident = f"s{len(voci) + 1}"
            voci.append((int(liv), ident, pulito(dentro), n))
            num = f'<span class="num">{n}</span>' if liv == "2" else ""
            classe = ' class="riepilogo"' if liv == "3" and pulito(dentro).lower().startswith("riepilogo") else ""
            return f'<h{liv} id="{ident}"{classe}>{num}{dentro}<span class="seg">QZ{ident}ZQ</span></h{liv}>'

        pezzo = re.sub(r"<h([234])>(.*?)</h\1>", segna, pezzo, flags=re.S)
        fuori.append(f'<section class="capitolo" style="--c:{colore}">{pezzo}</section>')
    return "".join(fuori), voci


def chiave(testo):
    base = unicodedata.normalize("NFKD", testo).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"^\d+[.)]?\s*", "", base)
    return re.sub(r"^(il|lo|la|i|gli|le|l|un|una|uno)\b\W*", "", base)


def indice(voci, pagine):
    """Indice generale (capitoli e sezioni) e «Trova subito» (sezioni e oggetti in ordine alfabetico)."""
    def riga(cls, ident, testo, extra=""):
        pg = pagine.get(ident, "000")
        return (f'<li class="{cls}"><a href="#{ident}" class="t">{extra}{html.escape(testo)}</a>'
                f'<span class="pun"></span><span class="pg">{pg}</span></li>')

    titoli = {n: t for liv, _, t, n in voci if liv == 2}
    gen = ['<section class="indice"><h2>Indice</h2><p class="nota">Ogni capitolo ha il suo colore, lo stesso della '
           'fascia sul bordo destro delle sue pagine: sfoglia il manuale guardando il bordo per arrivare subito al '
           'capitolo che ti serve. Più avanti, «Trova subito» elenca in ordine alfabetico le cose da fare.</p><ol>']
    for liv, ident, testo, n in voci:
        colore = COLORI[(n - 1) % len(COLORI)]
        if liv == 2:
            gen.append(riga("cap", ident, testo, f'<span class="chip" style="--c:{colore}">{n}</span>'))
        elif liv == 3 and testo.lower() not in RIPETUTE:
            gen.append(riga("sez", ident, testo))
    gen.append("</ol></section>")

    alfa = [(chiave(t), t, ident, titoli[n]) for liv, ident, t, n in voci
            if liv in (3, 4) and t.lower() not in RIPETUTE and not t.startswith("Scheda ")]
    alfa.sort()
    trova = ['<section class="indice"><h2>Trova subito</h2><p class="nota">Le sezioni e le cose da fare in ordine '
             'alfabetico, con il capitolo in cui si trovano.</p><div class="colonne"><ol>']
    lettera = ""
    for k, t, ident, cap in alfa:
        if k[:1].upper() != lettera:
            lettera = k[:1].upper()
            trova.append(f'<li class="lettera">{html.escape(lettera)}</li>')
        trova.append(riga("sez", ident, t, "").replace("</a>", f' <span class="dove">· {html.escape(cap)}</span></a>', 1))
    trova.append("</ol></div></section>")
    return "".join(gen) + "".join(trova)


def numeri_di_pagina(pdf):
    """Pagina di ogni titolo, letta dai segni invisibili nel testo del PDF (pdftotext)."""
    testo = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    pagine = {}
    for i, pag in enumerate(testo.split("\f"), 1):
        for m in re.finditer(r"QZ(s\d+)ZQ", pag.replace(" ", "").replace("\n", "")):
            pagine.setdefault(m.group(1), str(i))
    return pagine


def pagina(titolo, sottotitolo, corpo, voci, pagine):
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
{indice(voci, pagine)}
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


def stampa(browser, documento, titolo, pdf):
    doc = browser.new_page()
    doc.set_content(documento, wait_until="load")
    doc.evaluate("document.fonts.ready")
    doc.pdf(path=str(pdf), format="A4", print_background=True, display_header_footer=True, outline=True, tagged=True,
            header_template=TESTA, footer_template=PIE.format(titolo=html.escape(titolo)),
            margin={"top": "18mm", "bottom": "20mm", "left": "17mm", "right": "0mm"})
    doc.close()


def compatta(pdf):
    """Con qpdf (se c'è) il PDF si compatta senza perdere nulla: segnalibri, tag e testo restano uguali."""
    if not shutil.which("qpdf"):
        print("  qpdf non installato: PDF non compattato (apt-get install qpdf)")
        return
    tmp = pdf.with_suffix(".tmp.pdf")
    subprocess.run(["qpdf", "--object-streams=generate", "--recompress-flate", "--compression-level=9",
                    str(pdf), str(tmp)], check=True)
    tmp.replace(pdf)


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
            titolo, sotto, corpo, voci = converti(testo)
            pdf = USCITA / f"{nome}.pdf"
            pagine = {}
            # Primo giro con i numeri dell'indice vuoti, poi si ristampa finché i numeri non cambiano più.
            for giro in range(4):
                stampa(browser, pagina(titolo, sotto, corpo, voci, pagine), titolo, pdf)
                trovate = numeri_di_pagina(pdf)
                mancanti = [v[1] for v in voci if v[1] not in trovate]
                if mancanti:
                    sys.exit(f"{nome}: titoli senza numero di pagina nell'indice: {mancanti[:5]}")
                if trovate == pagine:
                    break
                pagine = trovate
            else:
                sys.exit(f"{nome}: i numeri di pagina dell'indice non si stabilizzano")
            compatta(pdf)
            print(f"{pdf.relative_to(RADICE)}  ({pdf.stat().st_size // 1024} KB, {len(voci)} voci d'indice)")
        browser.close()


if __name__ == "__main__":
    main()
