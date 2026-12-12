#!/usr/bin/env python3
"""Cerca in un testo italiano i segni della scrittura «da generatore».

Regole fisse, senza AI: trova le forme riconoscibili dei 26 schemi descritti in
istruzioni/segni-scrittura-ai.md (adattati da humanizer di Siqi Chen, MIT, e da
Wikipedia «Signs of AI writing»). È un aiuto per chi rilegge: il giudizio resta suo.

Uso: python3 scripts/segni-scrittura-ai.py FILE [FILE ...] [--json | --markdown]
     python3 scripts/segni-scrittura-ai.py -        (legge lo standard input)
Esce sempre con 0 se legge i file; con 2 se un file non si legge.
"""
import json
import re
import sys

# (numero dello schema, nome, espressione, debole da solo)
REGOLE = [
    (1, "Non X, ma Y", r"\bnon (è|e') solo\b[^.]{0,80}?,\s*(è|ma)\b|\bnon (solo|soltanto|semplicemente)\b[^.]{0,80}?\b(ma anche|bensì|ma)\b|\bnon significa\b[^.]{0,80}\.\s*significa\b", False),
    (2, "Chiusa a effetto o frammenti drammatici", r"(^|\n)\s*(questa|ecco) (è )?(la vera|il vero) [^.\n]{1,40}\.|\b(nessun[oa]? \w+\.\s*){2,}", False),
    (3, "Massima che suona profonda", r"\b(in fondo|alla fine dei conti|in definitiva),? (ciò che|quello che) (conta|importa)( davvero)?\b|\b(è|sono) il linguaggio (del|della|dei)\b", False),
    (4, "Rincorsa prima del punto", r"\b(entriamo nel vivo|diciamolo chiaramente|diciamocelo|ecco il punto|la parte difficile è|andiamo per ordine|tuffiamoci)\b|\bsinceramente\?", False),
    (5, "Obiezione che nessuno ha fatto", r"\b(qualcuno potrebbe (pensare|obiettare|dire)|si potrebbe essere tentati|verrebbe da pensare)\b", False),
    (6, "Terna di aggettivi", r"\b\w+(o|a|e|i|ale|ile|ente)\s*,\s*\w+(o|a|e|i|ale|ile|ente)\s+e\s+\w+(o|a|e|i|ale|ile|ente)\b", True),
    (8, "Trattino lungo come connettore", r"—", True),
    (9, "Cautele accatastate", r"\b(potrebbe|potrebbero)\s+(forse|eventualmente|probabilmente|potenzialmente)\b|\b(forse|eventualmente)\s+(potenzialmente|probabilmente)\b", True),
    (11, "Passivo senza soggetto", r"\b(è stato|è stata|sono stati|sono state) (deciso|decisa|stabilito|stabilita|ritenuto|ritenuta)\b", True),
    (12, "Lessico da AI", r"\b(cruciale|cruciali|fondamentale|fondamentali|panorama|testimonianza|vibrante|vibranti|ruolo chiave|immergersi|immergiamoci|sinergia|sinergie|olistic\w+|tappa fondamentale|ricco patrimonio|arazzo|sfaccettat\w+|navigare (le|la|il|tra))\b", False),
    (13, "Importanza gonfiata", r"\b(momento storico|svolta (significativa|epocale)|segna un (passo|momento) (importante|decisivo|fondamentale)|nonostante le sfide|il futuro (è|appare|si preannuncia) (luminoso|radioso|promettente)|guardando al futuro|a testimonianza di)\b", False),
    (14, "Legame vago", r"\b(in relazione a|in connessione con|legat[oa] alla figura di|associat[oa] alla figura di)\b", False),
    (15, "Gerundio da pseudoanalisi", r",\s*(sottolineando|evidenziando|contribuendo|riflettendo|rafforzando|testimoniando|consolidando|dimostrando)\b", False),
    (16, "Linguaggio da depliant", r"\b(immers[oa] nel(la)? (splendid|suggestiv|incantevol)\w+|cornice (suggestiva|incantevole|mozzafiato)|mozzafiato|gioiello nascosto|da non perdere)\b", False),
    (17, "Autorità in prestito", r"\b(gli esperti (ritengono|sostengono|concordano)|secondo (molti|diversi|numerosi) (esperti|studi|osservatori)|ampiamente riconosciut\w+|come riportato da (numerose|diverse) testate)\b", False),
    (18, "Perifrasi al posto di «è» o «ha»", r"\b(rappresenta|rappresentano|costituisce|costituiscono|si configura come|si configurano come|funge da|fungono da|si pone come|vanta|vantano)\b", False),
    (19, "Grassetto come etichetta", r"(^|\n)\s*[-*]?\s*\*\*[^*\n]{1,30}:\*\*", True),
    (20, "Titolo decorativo", r"(^|\n)#{1,6}\s*[^\n]*([\U0001F300-\U0001FAFF☀-➿→➡]|\b[A-ZÀ-Ú]\w+ (E|Di|Per|Del|Della) [A-ZÀ-Ú]\w+\b)", False),
    (21, "Virgolette inglesi", r"[“”]", True),
    (22, "Frase da assistente", r"\b(ottima domanda|ecco (una|un) (panoramica|riepilogo|elenco)|spero (che )?(questo|queste informazioni|ti|vi) (sia|siano)? ?(utile|utili|aiuti)|non esit(ate|are) a|fammi sapere se|sarò felice di|certamente!|certo!)\b", False),
    (23, "Limite di conoscenza o congettura", r"\b(le informazioni disponibili (sono|siano) limitate|alla data del mio (aggiornamento|addestramento)|in base alle informazioni in mio possesso|non ho accesso a)\b", False),
    (25, "Parlare del documento", r"\b(in questo (articolo|testo|documento|post) (vedremo|esploreremo|analizzeremo|parleremo)|la tabella (seguente|qui sotto) (mette a confronto|confronta|mostra)|in conclusione|in sintesi|riassumendo|nel complesso)\b", False),
]


def pulisci(testo):
    """Toglie shortcode di Hugo, HTML, codice, citazioni e indirizzi dei link, lasciando le righe al loro posto."""
    def vuoto(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    testo = re.sub(r"```.*?```", vuoto, testo, flags=re.S)
    testo = re.sub(r"\{\{[<%].*?[>%]\}\}", vuoto, testo, flags=re.S)
    testo = re.sub(r"<[^>\n]+>", vuoto, testo)
    # Citazioni (Scrittura, Papi, fonti): sono parole d'altri e non si correggono.
    testo = re.sub(r"«[^»]*»", vuoto, testo)
    testo = re.sub(r"(?m)^\s*>.*$", vuoto, testo)
    testo = re.sub(r"\]\([^)\n]*\)", lambda m: "]" + " " * (len(m.group(0)) - 1), testo)
    return testo


def ripetizioni_iniziali(testo):
    """Schema 7: tre o più frasi di fila che iniziano con le stesse due parole."""
    # Solo la prosa: elenchi, titoli, tabelle e front matter hanno inizi uguali per costruzione.
    prosa = "\n".join(r for r in testo.split("\n")
                       if r.strip() and not re.match(r"\s*([-*+#|>]|\d+[.)]|---|[A-Za-z_]+:)", r))
    frasi = [f.strip() for f in re.split(r"(?<=[.!?])\s+", prosa) if f.strip()]
    trovati, serie = [], 1
    for i in range(1, len(frasi)):
        a = " ".join(frasi[i - 1].lower().split()[:2])
        b = " ".join(frasi[i].lower().split()[:2])
        serie = serie + 1 if a and a == b else 1
        if serie == 3:
            trovati.append(frasi[i][:60])
    return trovati


def titolo_ripetuto(testo):
    """Schema 24: la prima frase dopo un titolo ripete la parola del titolo."""
    trovati = []
    for m in re.finditer(r"(?m)^#{1,6}\s*(.+)\n+(?!#)([^\n]+)", testo):
        parole = [p for p in re.findall(r"\w{5,}", m.group(1).lower())]
        prima = m.group(2).lower()[:80]
        if parole and any(prima.startswith(("le " + p, "la " + p, "il " + p, "i " + p, "gli " + p, "lo " + p, "l'" + p, p)) for p in parole):
            trovati.append(m.group(1)[:60])
    return trovati


def analizza(testo):
    testo = pulisci(testo)
    segni = []
    for num, nome, espr, debole in REGOLE:
        # Lo schema 20 guarda le maiuscole dei titoli: lì conta il caso delle lettere.
        flag = 0 if num == 20 else re.IGNORECASE
        for m in re.finditer(espr, testo, flag):
            riga = testo.count("\n", 0, m.start()) + 1
            # Una frase che va a capo nel file resta su una riga (tabelle Markdown e uscita a righe).
            segni.append({"schema": num, "nome": nome, "riga": riga,
                          "testo": " ".join(m.group(0).split())[:80], "debole": debole})
    for t in ripetizioni_iniziali(testo):
        segni.append({"schema": 7, "nome": "Frasi che iniziano uguali", "riga": None, "testo": t, "debole": False})
    for t in titolo_ripetuto(testo):
        segni.append({"schema": 24, "nome": "Titolo ripetuto nella prima frase", "riga": None, "testo": t, "debole": True})
    forti = [s for s in segni if not s["debole"]]
    # I segni deboli contano solo se ci sono anche segni forti (regola di humanizer).
    if not forti:
        for s in segni:
            s["ignorato"] = True
    return sorted(segni, key=lambda s: (s["riga"] or 0, s["schema"]))


def main(argv):
    come_json = "--json" in argv
    come_md = "--markdown" in argv
    file = [a for a in argv if a not in ("--json", "--markdown")] or ["-"]
    risultati, errore = {}, False
    for nome in file:
        try:
            testo = sys.stdin.read() if nome == "-" else open(nome, encoding="utf-8").read()
        except OSError as e:
            print(f"{nome}: non leggibile ({e})", file=sys.stderr)
            errore = True
            continue
        risultati[nome] = analizza(testo)
    if come_json:
        print(json.dumps(risultati, ensure_ascii=False, indent=2))
    elif come_md:
        righe = []
        for nome, segni in risultati.items():
            validi = [s for s in segni if not s.get("ignorato")]
            if not validi:
                continue
            righe.append(f"**`{nome}`**: {len(validi)} segni da guardare\n")
            righe.append("| Riga | Schema | Testo |\n|---|---|---|")
            for s in validi:
                nota = " (debole)" if s["debole"] else ""
                testo_cella = s["testo"].replace("|", "\\|")
                righe.append(f"| {s['riga'] or ''} | {s['schema']}. {s['nome']}{nota} | {testo_cella} |")
            righe.append("")
        print("\n".join(righe) if righe else "Nessun segno da guardare.")
    else:
        for nome, segni in risultati.items():
            validi = [s for s in segni if not s.get("ignorato")]
            print(f"{nome}: {len(validi)} segni da guardare" + (" (solo segni deboli, ignorati)" if segni and not validi else ""))
            for s in validi:
                dove = f"riga {s['riga']}" if s["riga"] else "testo"
                nota = " [debole]" if s["debole"] else ""
                print(f"  {dove}: schema {s['schema']} «{s['nome']}»{nota}: {s['testo']}")
    return 2 if errore else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
