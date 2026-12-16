---
name: consiglio
description: Convoca il «consiglio» per le decisioni difficili di Alessandro e delle sue realtà (Protezione Civile di Genzano, Misericordia di Ariccia, Cooprimavera, ARI, AGESCI, vita personale): professionisti dell'ufficio, grandi pensatori del passato (dai loro metodi pubblicati) e voci del pubblico rispondono ognuno per conto suo, si contestano a vicenda e un presidente scrive il verdetto con i dissensi, i rischi e il grado di certezza. Usala quando Alessandro chiede «convoca il consiglio», «che cosa ne pensa il consiglio», «valutiamo bene questa scelta», o per una decisione che costa, che non si rifà facilmente o che divide (un bando, una spesa, un cambio importante a un sito, una scelta per un ente, una questione delicata con persone). Non serve per le scelte ordinarie già coperte dalle regole.
---

# Il consiglio

Cosa fa: per una decisione difficile mette intorno al tavolo i professionisti giusti dell'ufficio, alcuni grandi pensatori del passato e le persone che la decisione tocca. Ognuno risponde da solo, poi tutti leggono le risposte degli altri e si contestano, e un presidente scrive il verdetto. La decisione resta ad Alessandro.
Origine: scritta il 16/12/2026 su richiesta di Alessandro («crea la skill consiglio […] deve essere veramente fatto bene […] prendendo comunque i loro pensieri»). L'idea del metodo (riformulazione, risposte alla cieca, contestazione, presidente fuori dal dibattito) viene da `0xNyk/council-of-high-intelligence` (licenza MIT, esaminata con `verifica-skill-esterne` il 16/12/2026): da lì non si è copiato né testo né codice, e il consiglio è costruito sugli agenti e sugli strumenti di Alessandro.

## Le tre file del tavolo

1. **Tecnici**: gli agenti dell'ufficio (`.claude/agents/`), che portano fatti, norme e numeri con le fonti. Sono loro, e solo loro, a dire che cosa è vero.
2. **Saggi**: 41 pensatori e personaggi del passato che ragionano con il metodo che hanno lasciato scritto (catalogo in `references/saggi.md`). Non portano fatti nuovi: guardano la decisione da un'angolatura. Solo persone non più in vita e solo idee pubblicate: nessuna frase inventata messa in bocca a qualcuno.
3. **Voci**: le persone che la decisione tocca, impersonate con onestà (cittadino anziano, volontario appena arrivato, genitore, socio della cooperativa, chi riceve il servizio, critico in buona fede). Dicono che cosa capiscono e che cosa temono.

Sempre presente: l'**avvocato del diavolo**, che cerca il modo in cui la scelta raccomandata può andare male. Fuori dal dibattito: il **presidente**, che scrive il verdetto (la sessione principale, o il `coordinatore` per i consigli grandi).

Le composizioni consigliate per tipo di decisione sono in `references/tavoli.md`.

**In tutti i repository.** La copia di riferimento è in `assistente-personale/.claude/skills/consiglio/`; l'allineamento quotidiano la copia negli altri repository. I tecnici dei tavoli sono gli agenti di `assistente-personale`: se nel repository in cui lavori un agente non c'è, usa l'equivalente del repository (per esempio nella Protezione Civile `pc-medico-emergenza` al posto di `medico-emergenza`, `pc-fact-checker` al posto di `verificatore-fonti`), oppure un agente di tipo generale con la scheda del professionista letta da `assistente-personale/.claude/agents/<nome>.md` quando la sessione la vede. Nel verbale si scrive quale strada si è presa.

## Tre misure

| Misura | Quando | Chi | Giri |
|---|---|---|---|
| **Rapido** | scelta importante ma reversibile, serve in fretta | 2 tecnici, 2 saggi, avvocato del diavolo (5) | risposta alla cieca e verdetto |
| **Ordinario** (predefinito) | la maggior parte dei casi | 3-4 tecnici, 3-4 saggi, 1-2 voci, avvocato del diavolo (8-11) | riformulazione e risposta, contestazione, verdetto |
| **Pieno** | spesa alta, scelta difficile da rifare, questione che divide, decisione per un ente intero | 5-7 tecnici, 6-8 saggi, 2-3 voci, avvocato del diavolo (14-19), più il consulto delle AI gratuite | come l'ordinario, più un secondo giro di contestazione se restano posizioni lontane |

Ogni consigliere è un agente in più e consuma crediti (`autonomia.md`, § «Chi si convoca»): nella prova del 16/12/2026 circa 300 mila token di contesto ciascuno, quindi un rapido ne costa circa 1,5 milioni e un pieno oltre 5 milioni; il pieno solo quando la decisione lo vale o Alessandro lo chiede. Nel verbale si scrive la misura scelta e perché.

## Come si svolge

### 0. Inquadrare (presidente)
- La domanda in una frase, a cui si risponde con una scelta («Partecipiamo al bando X con il progetto Y?»), le alternative vere, chi decide, entro quando, i vincoli (soldi, regole dell'ente, norme), che cosa si sa già e da quale fonte.
- **Dati personali o riservati** (nomi, salute, conti, questioni interne di un ente): restano dentro Claude. Niente consulto delle AI esterne, e nei testi per i consiglieri solo ciò che serve, senza nomi quando non servono.
- Se la domanda è ambigua, si chiede ad Alessandro prima di convocare (`autonomia.md`).

### 1. Riformulazione e risposta alla cieca (in parallelo)
Tutti i consiglieri in **una sola mossa**, ognuno senza vedere gli altri:
- tecnici: `Agent` con `subagent_type` = nome dell'agente;
- saggi, voci, avvocato del diavolo: `Agent` di tipo generale, con la scheda presa da `references/saggi.md` o `references/tavoli.md` e la regola di non inventare fatti né citazioni.

Ogni consigliere riceve la stessa scheda della domanda e risponde in non più di 250 parole, in questo ordine:
1. **La domanda come l'ho capita** (una frase): se è diversa da quella posta, il presidente lo segnala ad Alessandro prima di andare avanti;
2. **Posizione**: sì, no, sì a condizione che… (o quale alternativa);
3. **Le mie ragioni** (al massimo tre, con la fonte per ogni fatto: i tecnici la cercano, saggi e voci scrivono «da verificare» per ogni dato che non hanno);
4. **Il rischio più grave che vedo**;
5. **Che cosa mi farebbe cambiare idea**;
6. **Certezza**: alta, media o bassa, con il motivo.

### 2. Contestazione (misura ordinaria e piena)
Il presidente scrive un riassunto **senza nomi** delle posizioni, numerate (Consigliere 1, 2, 3…: mai con le lettere delle alternative, che si confondono), e lo manda a ogni consigliere con `SendMessage`, così ognuno conserva la propria prima risposta. Al primo consigliere si ricorda qual è la sua posizione nel riassunto («la tua è la 2»). Ognuno, in non più di 150 parole:
- scrive l'argomento contrario più forte, formulato al meglio;
- dice se conferma o cambia posizione, e perché;
- segnala gli errori di fatto che vede negli altri.

Nel pieno, se dopo questo giro restano due blocchi lontani, si fa un secondo giro solo fra i due blocchi.

### 3. Seconda opinione esterna (solo pieno, solo senza dati personali)
`python3 scripts/consulto-ai.py tutti "…"` con la domanda e il riassunto senza nomi: le AI gratuite rispondono, leggono le altre risposte e chiudono con una sintesi. È un parere in più, da pesare come gli altri.

### 4. Verifica dei fatti (presidente)
Ogni fatto, numero, norma o data su cui poggia il verdetto si controlla sulla fonte primaria (`qualita.md`); nei consigli pieni, o quando i fatti sono molti, si convoca `verificatore-fonti`. Un fatto che non regge cade, insieme alle ragioni che ci si appoggiavano.

### 5. Verdetto (presidente)
Il presidente non vota: pesa gli argomenti, non conta le teste. Il verbale (modello in `references/verbale.md`) contiene:
- **raccomandazione** in una frase, con le condizioni;
- **perché**: gli argomenti che hanno retto alla contestazione;
- **dissensi**: chi resta contrario e con quale argomento, senza addolcirli;
- **pre-mortem**: «fra un anno è andata male: che cosa è successo?», con le contromisure;
- **che cosa verificare o fare prima di decidere**, con chi e quando;
- **certezza complessiva** e che cosa la cambierebbe;
- **chi era al tavolo** (misura, consiglieri, chi non è stato convocato e perché).

Il verbale va ad Alessandro in chat. Si salva in `documenti/consigli/AAAA-MM-GG-argomento.md` solo se lo chiede o se la decisione va ricordata; una decisione durevole va anche nel Cervello (skill `cervello`).

## Regole che valgono sempre

- **Decide Alessandro.** Il consiglio non manda email, non pubblica, non spende, non firma: dopo il verdetto si fa ciò che Alessandro sceglie.
- **Niente fatti inventati.** I fatti li portano i tecnici con le fonti; saggi e voci ragionano, e quando citano un dato scrivono «da verificare».
- **I saggi parlano con il loro metodo, non con frasi inventate.** Nei testi pubblicati non si attribuiscono a loro citazioni; si possono citare solo opere e frasi verificate sulla fonte.
- **Il dissenso non si nasconde.** Un verdetto senza nessun dubbio dopo una contestazione vera è sospetto: il presidente lo ricontrolla.
- **Contro il pensiero di gruppo:** risposte alla cieca, riassunto senza nomi, avvocato del diavolo sempre presente, presidente fuori dal dibattito.
- **Un consiglio non sostituisce il professionista abilitato** (medico, avvocato, commercialista, tecnico): quando serve, il verdetto lo dice.
- Agenti e strumenti come da `autonomia.md`: chi si convoca e chi no si scrive nel verbale.

## File
- `references/saggi.md`: i saggi, ognuno con il metodo, le domande che pone, dove serve e il limite da tenere presente.
- `references/tavoli.md`: composizioni consigliate per tipo di decisione, le voci e l'avvocato del diavolo.
- `references/verbale.md`: scheda della domanda per i consiglieri e modello del verbale.
