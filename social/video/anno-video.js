// Scelte sui video del calendario, senza browser né file: le usa genera.js e le prova scripts/controlla-cornice.py --prova.
// post: le voci di social/calendario.json; nome: il video senza estensione; adesso: «AAAA-MM-GG HH:MM» ora italiana.
const usano = (post, nome) => post.filter(p => (p.video || '').split('/').pop() === `${nome}.mp4`);

// Data da cui prendere l'anno della cornice: DATA_USCITA, o la prima del calendario; undefined = oggi a Roma.
// Con lo stesso video in anni diversi non si indovina: ci si ferma.
function dataDelVideo(post, nome, dataUscita) {
  const date = usano(post, nome).map(p => p.data).sort(), anni = [...new Set(date.map(d => d.slice(0, 4)))];
  if (!dataUscita && anni.length > 1)
    throw new Error(`${nome}: il calendario usa questo video in anni diversi (${anni.join(', ')}). Indica DATA_USCITA=AAAA-MM-GG e dai un nome nuovo al video dell'anno nuovo (social/video/<nome-nuovo>.json e campo «video» del post).`);
  return dataUscita || date[0];
}

// Vero se i file del video (già presenti) appartengono a un post già uscito: si rifanno solo con --rifai.
const giaUscito = (post, nome, adesso) => usano(post, nome).some(p => `${p.data} ${p.ora || '09:00'}` <= adesso);
const daNonSovrascrivere = (post, nome, adesso, esiste, rifai) => esiste && !rifai && giaUscito(post, nome, adesso);

module.exports = { dataDelVideo, daNonSovrascrivere };
