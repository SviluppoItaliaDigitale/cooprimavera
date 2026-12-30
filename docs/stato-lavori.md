# Stato dei lavori (aggiornato al 20 dicembre 2026)

Nota di consegna: serve a riprendere il lavoro da una sessione nuova.

## Ricorrenze 2027 (30/12/2026)
- Sei uscite nuove nel calendario (16/2, 28/4, 20/5, 3/7, 20/9, 21/11); «Afidi» spostato al 21/5 e
  «Cambio sede» al 21/9. Le date fuori da lunedì e giovedì escono con la routine delle 9:05, che avvia
  il deploy nei giorni con un post; se salta, la pagina compare al primo deploy successivo.
- Da ricontrollare: il 3/7 a giugno 2027 (tema e data sulla pagina dell'International Cooperative Alliance).

## Fatto
- **Sito** (tutto su `main`, online): registro dei lavori `/lavori/`, pagina
  `/chi-siamo/vent-anni/`, Chi siamo riscritto, servizi nuovi (piccole
  manutenzioni, servizi per comuni ed enti, servizi ausiliari).
- **Social ripartiti da zero**: 320 post Facebook e 18 Instagram cancellati
  dopo averli archiviati sul ramo `archivio-social` (testi, foto, video, 69
  foto degli album). Gli album Facebook li ha tolti Alessandro a mano.
- **Strumento «🛠️ Gestione social»** (`scripts/gestione_social.py`,
  `docs/social-meta.md`): elenco, statistiche, pubblica (anche programmata su
  Facebook con `quando`), esporta, elimina-tutti, programma-calendario,
  pubblica-oggi.
- **Calendario ottobre 2026–febbraio 2027**: `social/calendario.json` (24 post,
  testi Facebook e Instagram approvati), grafiche in `static/social/`,
  generatore `social/grafiche/genera.js`. Anteprima con i testi da copiare:
  https://claude.ai/artifact/8DGf18RvQA9KQwPL3wpecJ (privata, di Alessandro).

## Programmato
- **Lunedì 5/10/2026 ore 9:00, Facebook**: post «Vent'anni oggi» riprogrammato
  il 3/10 con la grafica col logo grande (il vecchio, ID 1803148191226650, è
  stato cancellato).
- **Reel**: 12/10 (topi), 29/10 (allestimenti) e 9/11 (fotovoltaico) su
  Instagram escono come video (`social/video/`); su Facebook il 12 è uscita la
  foto programmata, il 9/11 esce il video, e il 29 il video, perché il post
  programmato il 3/10 non c'è più (vedi «Da decidere / da fare», punto 5).
- **Facebook, 8–29 ottobre**: i 7 post del calendario programmati con
  `programma-calendario` (3/10); quelli del 22, 26 e 29/10 il 21/10 non
  risultano più programmati (punto 5). Gli altri, fino al 31 dicembre compreso, li
  pubblica la pubblicazione automatica il giorno stesso: non serve rilanciare
  `programma-calendario`.
- **Dal 5/10/2026, Instagram, Facebook e sito**: pubblicazione automatica il
  lunedì e il giovedì alle 9 (workflow su `main`). Dal 13/10 la fa partire e la
  verifica ogni giorno alle 9:05 la routine di Claude «Cooprimavera:
  pubblicazione del giorno e verifica», perché gli avvii di GitHub arrivavano
  con ore di ritardo.

## Consigli da professionisti (dal 16/10/2026)
- Un consiglio al giorno alle 9:00 su Facebook, Instagram e sito, numerati: n. 1 il
  16/10 (pubblicato), n. 2-55 dal 17/10 al 30/12 (saltano 25 e 26/12 e i giorni con
  altri post). Ogni consiglio ha foto gratuita Pexels (`assets/img/consigli/`),
  fonti citate nel post e articolo per il sito con fonti linkate.
- Verifiche delle fonti fatte il 16/10 per materiali, metodi, stanze, DPI,
  disinfestazioni, verde, giardinaggio, progettazione, manutenzioni e servizi;
  per il 2027 restano argomenti di stagione: prato in primavera, irrigazione,
  giardino che beve poco, diserbo, tinteggiature esterne, pannelli, idraulica
  (rose, rampicanti, blatte, ringhiere e salvavita fatti a gennaio e febbraio).
- **Grafiche in 3D con ombre dal 1° gennaio 2027** (richiesta di Alessandro del 01/12/2026): il generatore
  `social/grafiche/genera.js` usa lo stile 3D per i post con data dal 2027-01-01 (`DATA_STILE_3D`); i post di
  dicembre restano com'erano. Prove senza toccare `static/social`: `--anteprima CARTELLA`.
- **Gennaio 2027 (preparati il 14/11/2026, da approvare)**: n. 56-63, due a
  settimana, lunedì e giovedì alle 9 (4, 7, 11, 14, 18, 21, 25 e 28 gennaio):
  termosifoni (ENEA), zanzara tigre d'inverno (ISS), processionaria del pino
  (Regione Emilia-Romagna, DM 6/12/2021), tende ed etichetta (GINETEX, ISO 3758),
  piante d'appartamento (RHS), blatte (UFAM), prato d'inverno (RHS), potatura
  dell'olivo dopo le gelate (Regione Lazio, Disciplinare di produzione integrata
  2025). Rose e olivo restano anche tra i temi di febbraio: l'olivo di gennaio
  dice solo di aspettare la fine delle gelate. Sul ramo `ccr-5cc69fca-exdeos`,
  senza PR finché Alessandro non dà l'«approvo».
- **Febbraio 2027 (preparati il 14/11/2026, da approvare)**: n. 64-71, lunedì e
  giovedì alle 9 (1, 4, 8, 11, 15, 18, 22 e 25 febbraio): potatura delle rose (RHS),
  salvavita e tasto T (ABB con la guida CEI 23-98, Vimar, DM 37/2008), glicine (RHS),
  zerbino d'ingresso nei giorni di pioggia (Health and Safety Authority irlandese),
  ringhiere e cancelli da riverniciare (scheda tecnica Boero, DM 37/2008 per
  l'automazione), condensa sui vetri (Ministero della Salute, UFSP svizzero), forsizia
  e arbusti a fioritura precoce (RHS), frigorifero dell'ufficio (Ministero della
  Salute). Il salvavita chiude con «Impianti elettrici? Impresa abilitata.» perché la
  cooperativa non lavora sugli impianti. Grondaie, muffa nel bagno e scale bagnate
  non ci sono: erano già i n. 16, 18, 20, 33 e 55; l'olivo resta al n. 63. Il 14/11
  Alessandro ha approvato gli otto testi e chiesto due foto nuove: per il n. 65 un vero
  differenziale con il tasto T (Pixabay 1167327), per il n. 71 un frigorifero aperto con
  i ripiani (Pexels 38853682). Sul ramo `ccr-5cc69fca-exdeos`, senza PR.
- **Marzo e aprile 2027 (preparati il 20/12/2026)**: n. 72-86 più due post di servizio
  e un augurio, lunedì e giovedì alle 9. Consigli: primo taglio del prato, ortensie,
  erbacce tra le piastrelle, rinvaso e altri giardinaggi di primavera (RHS), facciate
  (scheda tecnica Boero), zanzara tigre e zecche (ISS EpiCentro), filtri del
  condizionatore (manuale Daikin), fotovoltaico (manuale LONGi), filtri della cappa
  (istruzioni Faber ed Elica). Servizio: pulizie prima di Pasqua (25/3) e aree verdi
  per l'estate (22/4); 29/3 auguri di Pasquetta. Foto Pexels con licenza verificata.
- **Maggio, giugno e luglio 2027 (preparati il 20/12/2026)**: n. 87-108, quattro post
  di servizio e un augurio, lunedì e giovedì alle 9 (il 2 giugno, mercoledì, auguri
  per la Festa della Repubblica). Consigli: rose, piralide del bosso, afidi, oleandro,
  alberi giovani, potatura verde, compost, vasi in vacanza, prato secco, agrumi e
  lavanda (RHS); tende da sole (guida Dickson Orchestra), idropulitrice (manuale
  Kärcher K 4), siepi sulla strada (Codice della strada, art. 29), scala portatile
  (d.lgs. 81/2008, art. 113), sfalci da non bruciare (d.lgs. 152/2006), vespe e
  formiche (UFAM), insetticidi in casa (UFSP), caldo all'aperto (Regione Lazio), casa
  fresca (ENEA), acqua al rientro e legionella (UFSP/USAV). Servizio: feste d'estate
  (13/5), scuole chiuse (14/6), giardino in ferie (1/7), uffici ad agosto (26/7). Foto
  Pexels con licenza verificata; nessuna foto adatta nell'archivio (`archivio-social`).
  La Giornata dell'ambiente (5/6/2027) cade di sabato: nessun post.
- **Agosto, settembre e ottobre 2027 (preparati il 20/12/2026)**: n. 109-130, tre post di
  servizio, «Lavora con noi» e l'anniversario, lunedì e giovedì alle 9 (il 5 ottobre, martedì,
  «Ventun anni oggi»: la cooperativa è nata il 5/10/2006 a Lanuvio). Consigli: fragole dagli
  stoloni, talee semilegnose, iris, spinaci, acqua piovana, bulbi di primavera, alghe e muschio sui
  vialetti, aglio, piante d'appartamento che rientrano, gerani d'inverno, pacciamatura, arbusti da
  spostare, terriccio di foglie, peonie, fave (RHS); pulci e tarme (UFAM), acari (UFSP); pidocchi
  e monossido di carbonio (ISS EpiCentro); cimice asiatica (Servizio fitosanitario della Regione
  Campania); date e orari del riscaldamento (DPR 74/2013, artt. 3-5, testo della Gazzetta
  Ufficiale). Caldaie, stufe e canne fumarie solo come «impresa abilitata». Servizio: forniture
  igieniche alla riapertura (2/9), trasferimenti fra sedi (20/9, foto del nostro furgone),
  case in vendita (14/10). «Lavora con noi» (9/9) senza promettere assunzioni, con le parole
  della pagina. Ferragosto cade di domenica: nessun post. Foto Pexels con autore e licenza letti
  sulla pagina di ogni foto; dall'archivio il furgone (2022) e il Palazzo dello Sport di Genzano
  (2026).
- **Novembre e dicembre 2027 (preparati il 20/12/2026)**: n. 131-144, tre post di servizio,
  «Lavora con noi nel 2028» e due auguri, lunedì e giovedì alle 9. Consigli: rose a radice nuda,
  attrezzi da giardino puliti, meli e peri da potare, ellebori, stella di Natale, albero di Natale
  vero, vite, neve sui rami, amaryllis (RHS); mangiatoie per gli uccelli (LIPU); umidificatori
  (UFSP, scheda «Umidificatori dell'aria», fonte estera); filtro della lavastoviglie (pagine di
  assistenza Bosch); avanzi delle feste (decalogo IZSVe del 24/12/2024); carta e cartone delle feste
  (Comieco). Servizio: portierato (8/11), pulizie prima delle feste (2/12), sanificazione durante la
  chiusura delle feste (27/12, foto del nostro intervento del 2020). «Lavora con noi» (9/12) con le
  parole della pagina, senza promettere assunzioni. Natale cade di sabato e il 31/12 di venerdì: gli
  auguri escono venerdì 24/12 (stessa data degli auguri del 2026, niente post nel fine settimana, come
  per Ferragosto e la Giornata dell'ambiente) e venerdì 31/12 («Grazie, e buon 2028», foto del
  Palazzo dello Sport di Genzano dall'archivio, `anno_stampa` vuoto). Foto Pexels con autore e
  licenza letti sulla pagina di ogni foto; il presepe è ritagliato perché il Bambino resti sopra la
  fascia. Con questo blocco il calendario 2027 è completo.
- Sostituisce la rubrica «Il consiglio del martedì» (PR #40, chiusa).

## Cornice di microtesto e testo alternativo (dal 21/10/2026)
- Richiesta di Alessandro del 21/10/2026: firmare ogni grafica con la cornice di
  microtesto ai bordi, come per la Misericordia di Ariccia, e mandare il testo
  alternativo delle immagini a Facebook e Instagram. Come funziona:
  `docs/social-meta.md` § «Cornice di microtesto e testo alternativo».
- Rifatte con la cornice le grafiche e le miniature dei 69 post non ancora usciti
  (22/10–31/12/2026); rifatti i due video futuri, 29/10 (allestimenti) e 9/11
  (fotovoltaico), con la cornice anche nella copertina del Reel: stessa durata,
  stessa voce e musica. Le grafiche e il video dei post già usciti restano come sono.
- Scritto il campo `alt` di ogni post dal 22/10, guardando ogni grafica.
- Unita il 21/10/2026 (#56) dopo l'«approvo» di Alessandro: online sul sito, sui
  social dal post del 22/10. Su ogni pull request i controlli li esegue il
  workflow «🖼️ Controllo cornice e testo alternativo» (`controllo-cornice.yml`).

## Da decidere / da fare
1. **Pubblicazione automatica**: decisa da Alessandro il 3/10 («trova te il
   sistema migliore, tutto automaticamente»): social e sito escono da soli il
   lunedì e il giovedì alle 9 (vedi `docs/social-meta.md`). Uscite verificate:
   5/10, 8/10 (Instagram in ritardo, alle 16:05), 12/10 (primo Reel).
2. Sostituire con foto vere le grafiche con foto di repertorio
   (`grafica.fonte_foto = "repertorio"` nel calendario): il 3/10 ne sono state
   cambiate tre con foto gratuite più adatte (2, 12 e 26 novembre).
3. Altri video dei servizi: ogni due settimane, con foto vere o disegni.
4. Instagram: verificare dall'app che i due vecchi video IGTV non ci siano più.
5. Facebook: i post del 22/10, 26/10 e 29/10, programmati il 3/10 con la
   grafica di allora, senza cornice né testo alternativo (Facebook copia
   l'immagine quando si programma), non ci sono più: il 21/10/2026 alle 19:23
   Meta Business Suite non mostra nessun post programmato (Contenuti → Post →
   Programmato: «Nessun post programmato»; nello Strumento di pianificazione
   nessun post dal 22/10). Li pubblica la pubblicazione automatica del giorno,
   con le grafiche nuove, e il 29 su Facebook esce il video. Non serve
   rilanciare `programma-calendario`, che programmerebbe come foto anche i post
   con il video.
6. Grafica del 31/12: la foto è il concerto del 2020 a Palazzo Farnese
   (`2020-palazzo-farnese-palco.jpg`) e fra le foto vostre non ce n'è una di un
   lavoro del 2026. Deciso il 21/10/2026: la stampa resta senza scritta
   (`anno_stampa` vuoto nel calendario), il numero grande resta «2026».

## Come si riprende
- Pubblicare o programmare: scrivere `.github/social/comando.json` su un ramo
  diverso da `main` e fare push (vedi `docs/social-meta.md`); l'esito arriva
  in `.github/social/esito.md` sullo stesso ramo.
- Rigenerare le grafiche dopo una modifica al calendario:
  `node social/grafiche/genera.js` (o con le date, es. `2026-12-24`).

## Servizi ausiliari senza pasti né camere (12/12/2026)
- Alessandro, 12/12/2026: «Per le cucine e mense non facciamo quel servizio di
  distribuzione pasti, nessun riordino camere hotel». Tolti distribuzione e
  smistamento dei pasti e riassetto delle camere e rifacimento dei letti da
  servizi ausiliari, pulizie professionali, enti pubblici e scuole e dal post del
  07/12 (testo e grafica sul sito). Resta il rigoverno di cucine e stoviglie (HACCP).
- Stesso giorno: «I mezzi non li puliamo!». Tolta la pulizia e sanificazione dei
  mezzi di trasporto (pullman, scuolabus, furgoni, flotte); resta solo
  l'accompagnamento dei bambini sugli scuolabus, che non è una pulizia.
- Foto nuova `assets/img/servizi-ausiliari-aula.jpg`: aula vuota, Pexels 37829288
  di jessica olivella (licenza Pexels, uso libero), ritagliata 3:2; sostituisce la
  foto della donna che rifà il letto.
- Stesso giorno, checklist punto per punto (`docs/servizi-checklist.md`): niente
  ausiliari scolastici, rigoverno delle mense né scuolabus, quindi tolta la pagina
  servizi ausiliari (l'indirizzo rimanda a pulizie professionali) e il post del 07/12
  dal sito; neve e sale solo nei piccoli tratti davanti alle aziende (post del 30/11 e
  del 09/12 aggiornati sul sito); niente direzione tecnica negli allestimenti.
- Precisazione del presidente: neve e sale anche davanti alle abitazioni. Sezione
  «Neve e sale davanti a case e aziende» in pulizie professionali, richiamata da
  aziende, amministratori di condominio, Rocca Priora e dai post del 30/11 e 09/12.

## Servizio «Trasferimenti, consegne e rifornimenti per le aziende» (12/12/2026)
- Indicazione del presidente: spostiamo documentazione e ogni altro bene (dalla cancelleria ai mobili) fra filiali della stessa azienda; furgoni nostri o del cliente.
- Pagina `content/servizi/trasferimenti-sedi.md`, voce nella pagina per aziende e uffici.
- Foto `assets/img/trasferimenti-sedi.jpg`: Pexels 6169669, «Close-up Photo of Stacked Carton Boxes» di Tima Miroshnichenko (licenza Pexels, uso libero), ritagliata 3:2 a 1600×1067.
- Aggiunte del presidente: consegna di cancelleria e scatole di carta A4, rifornimento dei consumabili, pacchetti completi da unico fornitore (facility management).
- Foto `assets/img/carta-a4.jpg`: Pexels 4792289, «Stack of white paper placed on windowsill» di Anete Lusina (licenza Pexels, uso libero), ritagliata 3:2 a 1200×800.
- Da confermare: iscrizione all'Albo degli autotrasportatori per i trasporti con furgoni propri (il manuale interno lo segnala).
