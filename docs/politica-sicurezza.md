# Controllare gli script prima di pubblicare

La configurazione del server in `static/.htaccess` consente gli script del sito e i cinque blocchi incorporati nelle pagine. Le impronte dipendono dai byte prodotti durante la compilazione. Il codice dei moduli, gli effetti e la versione del compilatore possono cambiarle. I dati strutturati JSON-LD non sono codice eseguibile.

## Dopo una modifica

1. Compilare in una cartella di uscita pulita con la stessa versione usata per la pubblicazione, eseguendo `hugo --minify`.
2. Eseguire `python3 scripts/verifica-csp.py public`. Il programma controlla gli script presenti negli HTML generati. Non modifica le autorizzazioni.
3. Per ogni differenza verificare il codice sorgente e la pagina indicata. Aggiornare in `static/.htaccess` solo le impronte del codice esaminato e togliere quelle inutilizzate. Ricompilare e ripetere il controllo.
4. Su un ambiente di prova servire la nuova direttiva con il nome `Content-Security-Policy-Report-Only`, mantenendo la protezione già attiva. Controllare nella console del browser le segnalazioni di violazione. Non occorre trasmettere rapporti a servizi esterni.
5. Con un profilo nuovo, provare la pagina iniziale, il menu da tastiera, il preventivo con servizio preselezionato, la candidatura, i lavori e i rimandi alla pagina di accessibilità, su telefono e computer. Per provare l’invio usare un destinatario di prova isolato dalla posta reale.
6. Ripetere le stesse verifiche in prova con la direttiva attiva. Dopo la pubblicazione verificare le intestazioni di risposta, le pagine e la console sul dominio pubblico.

## In caso di problemi

Ripristinare la versione precedente dell’intestazione e delle pagine insieme. Non autorizzare l’esecuzione di qualunque script incorporato per evitare un avviso. Gli stili incorporati restano consentiti per le animazioni. La pagina di accessibilità offre assistenza agli utenti e non dichiara un livello di conformità certificato.
