#!/usr/bin/env python3
"""Controlla la cornice di microtesto e il testo alternativo dei post non ancora pubblicati.

Nasce il 21/10/2026, quando Alessandro ha chiesto di firmare ogni grafica con la cornice di microtesto («altrimenti
ci rubano la grafica»). Per ogni post di social/calendario.json dal 22/10/2026 in poi controlla:
  - il segno che social/grafiche/cornice.js scrive nel file (commento JPEG prima dei dati dell'immagine) nella
    grafica (static/social/<file>), nella miniatura (static/social/mini/<file>) e, se il post ha un video, nella
    copertina del video (static/social/video/<nome>.jpg);
  - l'anno scritto nella cornice (dal 30/12/2026), uguale a quello della data del post: sta nel segno del file, oppure,
    per le grafiche più vecchie, in social/grafiche/anno-letto-dai-pixel.json;
  - il campo "alt" (testo alternativo dell'immagine): presente, non più di 1000 caratteri (limite di Instagram),
    che non comincia con «Immagine» (il lettore di schermo lo dice già) e che non nomina strumenti.

Uso, dalla radice del repository:
  python3 scripts/controlla-cornice.py               segno e testo alternativo
  python3 scripts/controlla-cornice.py --solo-segno  solo il segno (lo lancia social/grafiche/genera.js alla fine,
                                                     perché il testo alternativo si scrive dopo aver guardato la grafica)
  python3 scripts/controlla-cornice.py --prova       prova il controllo su file costruiti apposta
Esce con 1 se qualcosa manca o non va. Solo libreria standard.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

RADICE = Path(__file__).resolve().parent.parent
DAL = "2026-10-22"          # primo post con la cornice: quelli prima sono già usciti e restano come sono
LIMITE_ALT = 1000           # Instagram: «Alternative text, up to 1000 character, for an image»
# «AI» solo maiuscolo: in minuscolo «ai» è la preposizione articolata («ai bordi del prato»).
STRUMENTI = re.compile(r"\b(?:(?i:claude|chatgpt|codex|gemini|openai|anthropic|intelligenza artificiale)|AI)\b")


def segno() -> bytes:
    """Il segno si legge dal motore, così controllo e generatore non possono divergere."""
    testo = (RADICE / "social/grafiche/cornice.js").read_text(encoding="utf-8")
    m = re.search(r"const MARCATORE = '([^']+)'", testo)
    if not m:
        sys.exit("controlla-cornice: MARCATORE non trovato in social/grafiche/cornice.js")
    return m.group(1).encode()


def ha_segno(dati: bytes, s: bytes) -> bool:
    """Vero se un commento JPEG (FF FE) prima dei dati dell'immagine (FF DA) contiene il segno."""
    if dati[:2] != b"\xff\xd8":
        return False
    i = 2
    while i + 4 <= len(dati) and dati[i] == 0xFF:
        tipo = dati[i + 1]
        if tipo == 0xFF:            # byte di riempimento fra i segmenti
            i += 1
            continue
        if tipo == 0xDA:            # da qui in poi solo dati dell'immagine
            return False
        lung = int.from_bytes(dati[i + 2:i + 4], "big")
        if lung < 2:
            return False
        if tipo == 0xFE and s in dati[i + 4:i + 2 + lung]:
            return True
        i += 2 + lung
    return False


def anno_segno(dati: bytes, s: bytes) -> int | None:
    """L'anno accanto al segno («… - anno 2027»), o None nelle grafiche fatte prima che ci fosse."""
    m = re.search(re.escape(s) + rb" - anno (\d{4})", dati[:4096])
    return int(m.group(1)) if m else None


def problemi_anno(letto: int | None, prima: int | None, atteso: int) -> str | None:
    if letto is None and prima is None:
        return "non dice l'anno della cornice"
    a = letto if letto is not None else prima
    return None if a == atteso else f"ha l'anno {a} nella cornice, il post esce nel {atteso}"


def problemi_alt(alt) -> list[str]:
    if not isinstance(alt, str) or not alt.strip():
        return ["manca il testo alternativo (campo \"alt\")"]
    p = []
    if len(alt) > LIMITE_ALT:
        p.append(f"testo alternativo di {len(alt)} caratteri, oltre il limite di {LIMITE_ALT}")
    if re.match(r"\s*immagine\b", alt, re.I):
        p.append("il testo alternativo comincia con «Immagine»: il lettore di schermo lo dice già")
    if STRUMENTI.search(alt):
        p.append(f"il testo alternativo nomina uno strumento («{STRUMENTI.search(alt).group(0)}»)")
    return p


def video_in_due_anni(post: list[dict]) -> list[str]:
    """Lo stesso file video in post di anni diversi: nella cornice c'è un anno solo, serve un file distinto."""
    anni: dict[str, set[str]] = {}
    for p in post:
        if p.get("video"):
            anni.setdefault(Path(urlparse(p["video"]).path).name, set()).add(p["data"][:4])
    return [f"il video {n} è in post di anni diversi ({', '.join(sorted(a))}): per l'anno nuovo serve un file con un altro nome"
            for n, a in sorted(anni.items()) if len(a) > 1]


def controlla(solo_segno: bool) -> int:
    s = segno()
    post = json.loads((RADICE / "social/calendario.json").read_text(encoding="utf-8"))["post"]
    vecchie = json.loads((RADICE / "social/grafiche/anno-letto-dai-pixel.json").read_text(encoding="utf-8"))["verificate"]
    errori, file_visti, post_visti = video_in_due_anni(post), 0, 0
    for p in post:
        if p["data"] < DAL:
            continue
        post_visti += 1
        rifai = f"node social/grafiche/genera.js {p['data']}"
        da_vedere = [(RADICE / "static/social" / p["file"], rifai), (RADICE / "static/social/mini" / p["file"], rifai)]
        if p.get("video"):
            percorso = urlparse(p["video"]).path        # «https://www.cooprimavera.com/social/video/x.mp4» o «/social/…»
            copertina = RADICE / "static" / (percorso.lstrip("/")[:-4] + ".jpg")
            nome = Path(percorso).stem
            da_vedere.append((copertina, f"node social/video/genera.js {nome}, oppure solo la copertina con "
                                         f"node social/grafiche/genera.js --cornice {copertina.relative_to(RADICE)}"))
        for f, come in da_vedere:
            file_visti += 1
            if not f.exists():
                errori.append(f"{p['data']}: manca {f.relative_to(RADICE)}")
            elif not ha_segno(f.read_bytes(), s):
                errori.append(f"{p['data']}: {f.relative_to(RADICE)} non ha la cornice (rifalla con {come})")
        for f, come in da_vedere[:2]:
            if f.exists():
                x = problemi_anno(anno_segno(f.read_bytes(), s), vecchie.get(p["file"]), int(p["data"][:4]))
                if x:
                    errori.append(f"{p['data']}: {f.relative_to(RADICE)} {x} (rifalla con {come})")
        if not solo_segno:
            errori += [f"{p['data']}: {x}" for x in problemi_alt(p.get("alt"))]
    cosa = "segno della cornice" if solo_segno else "segno della cornice e testo alternativo"
    if errori:
        print(f"Controllo cornice: {len(errori)} problemi ({cosa}, post dal {DAL}):")
        for e in errori:
            print("  -", e)
        return 1
    print(f"Controllo cornice: tutto a posto ({cosa}; {post_visti} post dal {DAL}, {file_visti} file).")
    return 0


def prova() -> int:
    """Il controllo deve riconoscere il segno solo dove il generatore lo scrive, e rifiutare i casi sbagliati."""
    s = segno()
    app0 = b"\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    com = lambda t: b"\xff\xfe" + (len(t) + 2).to_bytes(2, "big") + t  # noqa: E731
    sos = b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00" + b"\x12\x34\x56" + b"\xff\xd9"
    casi = [
        ("segno dopo l'intestazione JFIF", b"\xff\xd8" + app0 + com(s) + sos, True),
        ("segno senza intestazione JFIF", b"\xff\xd8" + com(s) + sos, True),
        ("segno con byte di riempimento", b"\xff\xd8" + app0 + b"\xff" + com(s) + sos, True),
        ("nessun commento", b"\xff\xd8" + app0 + sos, False),
        ("commento con un altro testo", b"\xff\xd8" + app0 + com(b"Misericordia di Ariccia") + sos, False),
        ("segno solo nei dati dell'immagine", b"\xff\xd8" + app0 + sos[:-2] + s + b"\xff\xd9", False),
        ("PNG con il segno", b"\x89PNG\r\n\x1a\n" + s, False),
        ("file troncato", b"\xff\xd8" + app0[:6], False),
    ]
    falliti = [n for n, dati, atteso in casi if ha_segno(dati, s) is not atteso]
    alt = [
        ("testo buono", "Foto di un prato rasato. Titolo: «Foglie: non lasciarle sul prato». In basso il logo di Cooprimavera.", 0),
        ("assente", None, 1),
        ("vuoto", "   ", 1),
        ("troppo lungo", "a" * 1001, 1),
        ("comincia con Immagine", "Immagine di un prato", 1),
        ("nomina uno strumento", "Grafica preparata con ChatGPT", 1),
        ("sigla AI", "Grafica fatta con l'AI", 1),
        ("parola che contiene «ai»", "Mani che raccolgono foglie ai bordi del prato", 0),
    ]
    falliti += [f"alt: {n}" for n, t, attesi in alt if len(problemi_alt(t)) != attesi]
    x = b"\xff\xd8" + app0 + com(s + b" - anno 2027") + sos
    falliti += [n for n, ok in [("anno nel segno", ha_segno(x, s) and anno_segno(x, s) == 2027), ("segno senza anno", anno_segno(casi[0][1], s) is None),
                                ("anno giusto", problemi_anno(2027, None, 2027) is None), ("anno sbagliato", bool(problemi_anno(2026, 2027, 2027))),
                                ("anno letto prima", problemi_anno(None, 2026, 2026) is None), ("anno ignoto", bool(problemi_anno(None, None, 2027)))] if not ok]
    v = lambda data: {"data": data, "video": "https://www.cooprimavera.com/social/video/x.mp4"}  # noqa: E731
    falliti += [n for n, post, attesi in [("video, stesso anno", [v("2027-01-04"), v("2027-06-07")], 0),
                                          ("video, anni diversi", [v("2026-10-05"), v("2027-10-05")], 1),
                                          ("video, nessun post", [], 0), ("post senza video", [{"data": "2027-01-04"}], 0)]
                if len(video_in_due_anni(post)) != attesi]
    # la stessa scelta fatta da social/video/genera.js (social/video/anno-video.js)
    js = """const {dataDelVideo: d, daNonSovrascrivere: n} = require('./social/video/anno-video');
const v = data => ({data, video: '/social/video/x.mp4'}), due = [v('2026-10-05'), v('2027-10-05')], a = require('assert');
a.strictEqual(d([v('2027-06-07'), v('2027-01-04')], 'x'), '2027-01-04'); a.strictEqual(d([], 'x'), undefined);
a.throws(() => d(due, 'x'), /DATA_USCITA/); a.strictEqual(d(due, 'x', '2027-10-05'), '2027-10-05');
a.ok(n(due, 'x', '2026-12-01 09:00', true, false)); a.ok(!n(due, 'x', '2026-12-01 09:00', true, true));
a.ok(!n(due, 'x', '2026-12-01 09:00', false, false)); a.ok(!n([v('2027-01-04')], 'x', '2026-12-01 09:00', true, false));"""
    r = subprocess.run(["node", "-e", js], cwd=RADICE, capture_output=True, text=True)
    if r.returncode:
        falliti.append("anno-video.js: " + r.stderr.strip()[-400:])
    if falliti:
        print("Prova del controllo cornice: casi sbagliati:", "; ".join(falliti))
        return 1
    print(f"Prova del controllo cornice: {len(casi)} casi del segno e {len(alt)} del testo alternativo, tutti giusti; video in due anni compreso.")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(prova() if "--prova" in a else controlla("--solo-segno" in a))
