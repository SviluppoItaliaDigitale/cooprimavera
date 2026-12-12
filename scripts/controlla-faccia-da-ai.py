#!/usr/bin/env python3
"""Controlla le pagine pubblicate del sito con il rilevatore di impeccable (regole fisse, senza AI): segni di
«faccia da AI» (regola grafica.md) e problemi di leggibilità come contrasto basso e testo troppo piccolo.

Uso: python3 scripts/controlla-faccia-da-ai.py --sito https://www.esempio.it --pagine / /news/ [--ignora regola,...]
     [--rapporto rapporto.md]
Scrive un rapporto in Markdown; in GITHUB_OUTPUT mette avvisi=N (segnalazioni «warning» non ignorate).
Esce con 1 se una pagina non si è potuta controllare (guasti.md: un controllo che non legge la fonte non è verde).
Strumento esterno: pacchetto npm «impeccable» di Paul Bakaus (Apache-2.0), versione fissa, solo il comando
«detect»; scelto da Alessandro il 12/12/2026 (assistente-personale, memoria/skill-installate.md).
"""
import argparse, collections, json, os, subprocess, sys

VERSIONE = "4.13.11"

# Nomi in italiano delle regole più frequenti; per le altre resta il nome del rilevatore.
NOMI = {
    "low-contrast": "contrasto troppo basso",
    "tiny-text": "testo troppo piccolo",
    "undersized-ui-text": "testo dei comandi troppo piccolo",
    "line-length": "righe troppo lunghe da leggere",
    "gray-on-color": "testo grigio su fondo colorato",
    "side-tab": "barra colorata su un lato del riquadro",
    "border-accent-on-rounded": "bordo colorato spesso su riquadro arrotondato",
    "ai-color-palette": "colori tipici delle pagine fatte con l'AI (viola, ciano su scuro)",
    "cream-palette": "fondo crema o beige di maniera",
    "gradient-text": "testo in gradiente",
    "overused-font": "carattere usato ovunque",
    "dark-glow": "aloni colorati luminosi",
    "radial-halo": "alone radiale di sfondo",
    "nested-cards": "riquadri dentro riquadri",
    "icon-tile-stack": "icona in quadratino sopra ogni titolo",
    "hero-eyebrow-chip": "pillola sopra il titolo principale",
    "marquee": "testo che scorre da solo",
    "pulsing-dot": "pallino che pulsa",
    "monotonous-spacing": "spaziature tutte uguali",
    "flat-type-hierarchy": "titoli poco più grandi del testo",
    "straggler": "parola sola sull'ultima riga",
    "unbalanced-heading": "titolo spezzato male",
}


def controlla(url, versione):
    cmd = ["npx", "--yes", f"impeccable@{versione}", "detect", "--json", url]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return None, "tempo scaduto (300 s)"
    if r.returncode not in (0, 2):
        return None, (r.stderr or r.stdout).strip()[-400:] or f"uscita {r.returncode}"
    try:
        return json.loads(r.stdout or "[]"), ""
    except json.JSONDecodeError:
        return None, "risposta non leggibile: " + r.stdout[:200]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sito", required=True)
    ap.add_argument("--pagine", nargs="+", default=["/"])
    ap.add_argument("--ignora", default="", help="regole da non contare, separate da virgole (scelte di marchio)")
    ap.add_argument("--rapporto", default="rapporto-faccia-da-ai.md")
    ap.add_argument("--versione", default=VERSIONE)
    a = ap.parse_args()
    ignora = {x.strip() for x in a.ignora.split(",") if x.strip()}
    base = a.sito.rstrip("/")
    righe, avvisi, guasti = [], 0, []
    for p in a.pagine:
        url = base + p
        dati, errore = controlla(url, a.versione)
        if dati is None:
            guasti.append(f"- {url}: {errore}")
            continue
        dati = [d for d in dati if d.get("antipattern") not in ignora]
        w = [d for d in dati if d.get("severity") == "warning"]
        avvisi += len(w)
        conta = collections.Counter((d.get("antipattern"), d.get("severity")) for d in dati)
        righe.append(f"\n### {url}\n")
        if not dati:
            righe.append("Nessuna segnalazione.\n")
            continue
        righe.append("| Quante | Segnalazione | Peso | Esempio |\n|---|---|---|---|")
        for (regola, peso), n in sorted(conta.items(), key=lambda x: (x[0][1] != "warning", -x[1])):
            es = next(d for d in dati if d.get("antipattern") == regola and d.get("severity") == peso)
            esempio = (es.get("snippet") or es.get("selector") or "").replace("|", "\\|").replace("\n", " ")[:90]
            nome = NOMI.get(regola, regola)
            righe.append(f"| {n} | {nome} (`{regola}`) | {'da correggere' if peso == 'warning' else 'consiglio'} | {esempio} |")
    testa = [
        f"Controllo automatico delle pagine pubblicate di {base} con il rilevatore di impeccable {a.versione} "
        "(regole fisse, senza AI). Cerca i segni di «faccia da AI» della regola `grafica.md` e problemi di leggibilità.",
        "",
        f"**Segnalazioni da correggere: {avvisi}.** I «consigli» non contano. Una segnalazione che è una scelta del marchio "
        "(colori o caratteri ufficiali) si aggiunge a `--ignora` nel workflow, scrivendo il motivo.",
    ]
    if ignora:
        testa.append(f"\nRegole non contate per scelta del marchio: {', '.join(sorted(ignora))}.")
    if guasti:
        testa += ["", "**Pagine non controllate:**", *guasti]
    testo = "\n".join(testa + righe) + "\n"
    with open(a.rapporto, "w", encoding="utf-8") as f:
        f.write(testo)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"avvisi={avvisi}\nguasti={len(guasti)}\n")
    print(testo)
    sys.exit(1 if guasti else 0)


if __name__ == "__main__":
    main()
