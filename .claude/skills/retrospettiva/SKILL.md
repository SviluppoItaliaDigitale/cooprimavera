---
name: retrospettiva
description: "Retrospettiva a fine lavoro: che cosa cambiare nell'ambiente di lavoro degli agenti (regole, controlli automatici, istruzioni degli agenti, strumenti, accessi) perché il prossimo giro vada meglio. Usala quando Alessandro la chiede, dopo un errore scoperto da lui per primo (guasti.md, punto 7), dopo un lavoro lungo con intoppi e nella revisione mensile delle routine. Propone, in ordine di gravità; le modifiche si fanno solo con un lavoro a parte."
---

# Retrospettiva

Adattata e tradotta dalla skill `retro` di Matt Pocock (github.com/mattpocock/skills, licenza MIT, testo della licenza in `LICENZA-ORIGINALE.txt`). Serve ad applicare il punto 5 di `qualita.md` («ogni errore trovato diventa un controllo») e il punto 7 di `guasti.md`.

## Passi
1. Leggi le fonti della sessione o del lavoro indicato (resoconto, commit, PR, registri dei workflow, issue). Se non è indicato, la sessione in corso.
2. Cerca miglioramenti in queste categorie:
   - **Orientamento:** quanto è stato difficile trovare i file giusti? Ci sono dipendenze nascoste fra file? Un rimando in `CLAUDE.md` o nella regola giusta avrebbe aiutato? *Quando* trovare un'informazione ha richiesto molto.
   - **Controlli automatici:** un errore fatto si poteva fermare con un controllo (script in `scripts/controlli/`, voce in `FORME_SBAGLIATE`, registro dei dati, test, job sulle PR)? Leggi prima i controlli che il repository ha già: un controllo che esiste ma non è collegato o è rotto è il risultato, non uno nuovo da inventare. Un repository senza controlli sulle PR è già un risultato. *Quando* l'errore era meccanico.
   - **Regole e revisori:** un agente revisore (`.claude/agents/`) doveva vederlo? La sua lista di controllo va integrata? Una violazione meccanica (parola vietata, formato, dato fisso) diventa un controllo deterministico, non una frase in più; nelle regole restano solo i giudizi. *Quando* un revisore non ha visto l'errore.
   - **CLAUDE.md e regole troppo lunghe:** istruzioni che possono diventare un controllo o spostarsi in una regola caricata solo sui file giusti (`paths:`). *Quando* i file di governo sono molto lunghi.
   - **Consumo:** chiamate costose evitabili (agenti convocati senza bisogno, letture ripetute, Firecrawl dove bastava una strada gratuita). *Quando* il lavoro è costato molto.
   - **Istruzioni che non cambiano nulla:** frasi delle regole che nessuno segue o che ripetono altro. *Quando* le regole sono ingombranti.
   - **Accesso alle informazioni:** un dato decisivo che mancava (registro di un workflow, una fonte, un accesso in sola lettura). *Quando* è mancata un'informazione.
3. Presenta le proposte in ordine di gravità, ognuna con: che cosa è successo (con la prova), che cosa cambiare, dove (file preciso), costo. Non si tolgono agenti né regole di Alessandro: si propone e decide lui (`completare-i-compiti.md`).

## Promemoria sui file
- `CLAUDE.md` e `AGENTS.md` entrano in ogni sessione: vanno usati con parsimonia, soprattutto per i rimandi.
- Le regole di dettaglio stanno in `.claude/rules/`, con `paths:` quando valgono solo per alcuni file.
- Le liste di controllo dei revisori stanno nei loro file in `.claude/agents/`: chi rivede ha meno contesto da gestire di chi lavora, quindi le regole di forma le fa rispettare il revisore.
- I controlli meccanici vanno negli script del repository e nei workflow sulle PR.
