# Effetti «premium» attivabili

Modulo nato il 01/12/2026 da una richiesta di Alessandro: gli otto effetti dei siti «premium»
(video TikTok di zetavision.it) **spenti di default e accesi su richiesta, pagina per pagina**.
È pensato per essere copiato uguale negli altri siti quando Alessandro lo chiede.

File: `assets/js/effetti.js`, `assets/css/effetti.css`, `layouts/_partials/effetti.html`
(più i ganci in `baseof.html`, `head.html`, `footer.html` e, per l'eroe, `home.html`).
JavaScript puro, nessuna libreria nuova; CSS e JS si caricano solo nelle pagine che accendono almeno un effetto.

## Come si accendono

Dal 01/12/2026 su Cooprimavera sono accesi tutti, in tutte le pagine (`effetti_sito = ["tutti"]`), per un sito omogeneo.
Con `3d`, `particelle` o `mouse` le pagine interne hanno la **testata verde** come l'eroe della home
(`layouts/_partials/testata.html`, con `testata-attiva.html` e `testata-sopra.html` per cartellini e occhielli):
briciole, titolo e sottotitolo su fondo verde, particelle, luce del mouse e logo 3D accanto al titolo.
Se gli effetti si spengono, le pagine tornano esattamente come prima.

- Per tutto il sito, in `hugo.toml`: `effetti_sito = ["transizioni", "suoni", "scia"]` sotto `[params]`.
- Per una pagina, nel front matter: `effetti: ["3d", "parallasse"]`, oppure `effetti: ["tutti"]`.
- `effetti: ["nessuno"]` spegne in quella pagina anche gli effetti del sito.

## Gli effetti

| Nome | Che cosa fa | Dove agisce |
|---|---|---|
| `3d` | Il logo originale in 3D: il fiore (l'immagine vera del logo) prende spessore e ruota seguendo il mouse o il dito, l'ape gli vola davanti e ondeggia; con lo scroll l'ape vola via e il fiore gira e si allontana. Fiore e ape sono ritagliati dallo stesso file del logo (`assets/img/logo3d-fiore.png`, `assets/img/logo3d-ape.png`): ricomposti danno l'originale | elemento `[data-ef-3d]` (in home, nell'eroe al posto del logo che galleggia; sul telefono sotto i testi, intero) |
| `loader` | Schermata d'ingresso chiara con il logo (l'ape nera va sempre su fondo chiaro) e la percentuale; solo alla prima pagina della visita, si salta con un tocco, mai più di 2,5 s | pagina che lo accende |
| `parallasse` | Livelli che scorrono a velocità diverse | elementi `[data-ef-parallasse="0.1"]` (numero = intensità, negativo = verso opposto) |
| `suoni` | Suoni leggeri sintetizzati (nessun file): tic al passaggio sui pulsanti, «pop» di bolla al clic, soffio a ogni nuova sezione e al cambio di pagina. **Spenti finché il visitatore non li accende** con il pulsante in basso a sinistra; la scelta resta per le visite successive. Solo con il mouse | tutto il sito |
| `transizioni` | Dissolvenza morbida fra una pagina e l'altra (View Transitions; i browser che non le hanno cambiano pagina come sempre) | tutto il sito |
| `particelle` | Le particelle dell'eroe si scostano dal mouse anche sotto i testi e il clic (o il tocco) ne aggiunge altre; i punti del fiore 3D scansano il cursore o il dito. Accese anche su telefono e tablet | eroe della home |
| `mouse` | Il fiore 3D si orienta verso il mouse e una luce morbida segue il cursore nell'eroe | eroe della home |
| `scia` | Scia di vapore dietro il cursore o il dito (lo «smoke trail» del video, reso come il vapore delle sanificazioni) | tutto il sito |
| `schede` | Schede dei servizi, valori, notizie e foto più vive: lampo di luce quando entrano nello schermo, foto che scorrono con lo scroll dentro la cornice, riflesso che segue il mouse con inclinazione più marcata; pulsanti e voci degli elenchi attirati dal mouse | tutta la pagina che lo accende |

L'ottavo punto del video, «la creatività», è il modo in cui gli effetti sono adattati a Cooprimavera:
il logo in 3D con l'ape che vola, il vapore, il «pop» delle bolle di sapone, la frase del loader.

## Limiti che restano sempre

- Con «riduci movimento» attivo nel sistema: niente loader, fiore, scia, luce e parallasse; il logo torna fermo al suo posto.
- Su telefono e tablet: niente pulsante dei suoni (coprirebbe i contenuti); il fiore sta sotto i testi, mai dietro le parole, con meno punti.
- Canvas decorativi con `aria-hidden` e `pointer-events: none`; animazioni ferme quando sono fuori schermo o la scheda è nascosta.
- `localStorage` e `sessionStorage` sempre dentro `try/catch`.
