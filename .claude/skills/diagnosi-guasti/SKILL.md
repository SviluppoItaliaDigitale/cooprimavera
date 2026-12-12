---
name: diagnosi-guasti
description: "Metodo per trovare la causa di un guasto difficile (script che fallisce, workflow rosso, pagina rotta, dato sbagliato, lentezza) prima di correggerlo. Usala quando qualcosa non funziona e la causa non è evidente, nelle issue di guasto («fonte-rotta», «Salute», «Link rotti») e nella routine di riparazione dei guasti: prima una prova che riproduce il difetto, poi le ipotesi, poi la correzione con il controllo che lo ferma in futuro."
---

# Diagnosi dei guasti

Adattata e tradotta dalla skill `diagnosing-bugs` di Matt Pocock (github.com/mattpocock/skills, licenza MIT, testo della licenza in `LICENZA-ORIGINALE.txt`). Si applica insieme alla regola `.claude/rules/guasti.md` e a `qualita.md`.

Un metodo per i guasti difficili. Si salta una fase solo con un motivo scritto nel resoconto.

## Segreti sempre coperti
Comandi, uscite e registri che mostri non contengono mai segreti: al loro posto scrivi `<COPERTO>`. Le prove leggono le credenziali dalle variabili d'ambiente, non le scrivono nei file. Dei registri citi solo le righe utili. Se senza quelle parti non si capisce il guasto, dillo e chiedi ad Alessandro.

## Fase 1: una prova che riproduce il guasto
È il cuore del metodo. Con una prova veloce che diventa rossa proprio su questo guasto la causa si trova; senza, guardare il codice non basta. Qui si spende la maggior parte dell'impegno.

Modi per costruirla, più o meno in quest'ordine:
1. un test o un controllo del repository che arriva al punto rotto;
2. `curl` sulla pagina o sull'API (sito pubblicato, fonte esterna), con codice di risposta e contenuto atteso;
3. lo script chiamato con un ingresso fisso, confrontando l'uscita con una buona;
4. un browser senza schermo (Playwright, skill `browser-locale`) che apre la pagina e controlla contenuto, console e richieste;
5. un dato reale salvato su file (risposta della fonte, registro del workflow) e ripassato nello script;
6. un pezzetto minimo del sistema che esegue solo il percorso guasto;
7. molti ingressi diversi, se il difetto è «a volte sbagliato»;
8. `git bisect run` fra un commit buono e uno guasto;
9. lo stesso ingresso in due versioni o due configurazioni, confrontando le uscite.

Poi stringila: più veloce, segnale più preciso (il sintomo esatto, non «non è andato in errore»), sempre lo stesso esito. Per i guasti intermittenti l'obiettivo è alzare la frequenza con cui si presentano finché si possono studiare.

**Fine della fase 1:** sai indicare **un comando** già eseguito almeno una volta (mostra comando e uscita, con i segreti coperti) che passa dal punto guasto, controlla il sintomo esatto, dà sempre lo stesso esito, dura secondi e si esegue senza una persona. Se ti accorgi di leggere il codice per farti un'idea prima di avere questo comando, fermati.

Se una prova non si riesce proprio a costruire, dillo, scrivi che cosa hai provato e chiedi ad Alessandro l'accesso o il materiale che manca. Senza prova non si passa alle ipotesi.

## Fase 2: riprodurre e ridurre
Esegui la prova e guardala diventare rossa. Controlla che sia il guasto segnalato e non uno vicino, che si ripeta e che il sintomo sia annotato. Poi togli un pezzo alla volta (ingressi, chiamate, configurazione, dati, passaggi) finché ogni elemento rimasto serve: se ne togli uno, la prova torna verde.

## Fase 3: ipotesi
Scrivi da 3 a 5 ipotesi in ordine di probabilità prima di provarne una. Ognuna dice che cosa prevede: «Se la causa è X, cambiando Y il guasto sparisce». Un'ipotesi senza previsione si scarta. Se Alessandro è in chat, mostragli l'elenco senza fermarti ad aspettare.

## Fase 4: misurare
Ogni prova corrisponde a una previsione e cambia una cosa sola. Meglio un controllo mirato che stampare tutto. Ogni riga di prova aggiunta al codice porta un segno unico, per esempio `[PROVA-a4f2]`, così alla fine la togli con una ricerca. Per la lentezza prima si misura, poi si corregge.

## Fase 5: correzione e controllo
Prima della correzione scrivi il controllo che ferma il guasto, dove il controllo può davvero vedere il difetto com'è nella realtà. Guardalo fallire, correggi, guardalo passare, poi ripeti la prova della fase 1 sullo scenario intero. Se un punto giusto per il controllo non esiste, è un risultato da scrivere nel resoconto. È il punto 5 di `qualita.md`: ogni errore trovato diventa un controllo. Correggi anche tutte le altre copie dello stesso errore.

## Fase 6: pulizia
Prima di dire «fatto»:
- la prova della fase 1 non riproduce più il guasto;
- il controllo passa, o il resoconto dice perché non c'è;
- nessun segno `[PROVA-...]` resta nel codice;
- i file di prova sono tolti (scratchpad, mai il repository);
- la causa trovata è scritta nel messaggio del commit e nella PR, senza nomi di strumenti (`firma-dei-lavori.md`), e la issue di guasto si chiude solo dopo il controllo verde (`guasti.md`).
