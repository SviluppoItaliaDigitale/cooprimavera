#!/usr/bin/env python3
"""Anno da scrivere nelle grafiche (microtesto, filigrana, timbro, firma): quello della data di PUBBLICAZIONE, ora italiana.
Richiesta di Alessandro del 30/12/2026: «Accertati che l'anno 2026 cambi in 2027», «Fai uno script automatico che cambia».
File identico in tutti i repository (copia di riferimento: assistente-personale/scripts/anno_grafica.py).

  python3 anno_grafica.py                      → anno corrente a Roma
  python3 anno_grafica.py 2027-01-03           → 2027   (anche «2026-12-31T23:30:00Z» → 2027: a Roma è già l'anno nuovo)
  python3 anno_grafica.py --prova              → casi limite
Da Python: from anno_grafica import anno; anno('2027-01-03')
Una data scritta male è un errore, mai l'anno corrente per ripiego. Non cambia nessun file: chi genera la grafica chiede l'anno."""
import datetime as dt, re, sys
from zoneinfo import ZoneInfo
ROMA = ZoneInfo('Europe/Rome')

def anno(data=None, adesso=None):
    if data is None or data == '':
        a = adesso or dt.datetime.now(dt.timezone.utc)
        return (a if a.tzinfo is None else a.astimezone(ROMA)).year
    if isinstance(data, dt.datetime): return (data if data.tzinfo is None else data.astimezone(ROMA)).year
    if isinstance(data, dt.date): return data.year
    s = str(data).strip().strip('"\'')
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{4})(.*)', s)   # data italiana: il resto segue le stesse regole della forma ISO
    if m: s = f'{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}{m[4]}'
    m = re.fullmatch(r'(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?)\s*(Z|[+-]\d{2}:?\d{2})?)?', s)
    if not m: raise ValueError(f'data non valida: «{data}»')
    if not m[2]: return dt.date.fromisoformat(m[1]).year
    return anno(dt.datetime.fromisoformat(f"{m[1]}T{m[2]}{(m[3] or '').replace('Z', '+00:00')}"))   # senza fuso = ora italiana

def prova():
    u = dt.timezone.utc
    casi = [
        (anno(adesso=dt.datetime(2026, 12, 31, 22, 59, 59, tzinfo=u)), 2026, '31/12/2026 23:59:59 a Roma'),
        (anno(adesso=dt.datetime(2026, 12, 31, 23, 0, tzinfo=u)), 2027, '01/01/2027 00:00 a Roma'),
        (anno('2026-12-31T23:59:59+01:00'), 2026, 'uscita alle 23:59 del 31/12'), (anno('2027-01-01T00:00:00+01:00'), 2027, 'uscita a mezzanotte'),
        (anno('2026-12-31T23:30:00Z'), 2027, 'ora UTC, a Roma è già 2027'), (anno('2027-01-03 19:30', dt.datetime(2026, 12, 30, tzinfo=u)), 2027, 'uscita futura preparata oggi'),
        (anno('2026-12-30', dt.datetime(2027, 2, 1, tzinfo=u)), 2026, 'pubblicazione passata rifatta dopo'), (anno('03/01/2027'), 2027, 'data italiana'), (anno(dt.date(2027, 1, 1)), 2027, 'data'),
        (anno(adesso=dt.datetime(2027, 12, 31, 22, 59, tzinfo=u)), 2027, '31/12/2027 23:59'), (anno(adesso=dt.datetime(2027, 12, 31, 23, 0, tzinfo=u)), 2028, '01/01/2028 00:00'),
        (anno('2028-01-01'), 2028, 'uscita 2028'),
        (anno('31/12/2026 23:30+00:00'), 2027, 'data italiana con ora UTC'), (anno('31/12/2026 23:30'), 2026, 'data italiana con ora di Roma'),
        (anno('2026-12-31 23:30:00 +0000'), 2027, 'fuso staccato'), (anno('2026-12-31T23:59:59.999+01:00'), 2026, 'un millesimo prima')]
    for brutta in ('domani', '2027-13-01', '31/02/2027', '01/01/2027 garbage', '2027-01-01 garbage', '2027-01-01T25:00', '31/12/2026 23:30+99:00', '2027'):
        try: anno(brutta); casi.append((0, 1, f'«{brutta}» doveva essere un errore'))
        except ValueError: casi.append((1, 1, f'«{brutta}» rifiutata'))
    male = [c for c in casi if c[0] != c[1]]
    for a, b, t in casi: print('OK ' if a == b else 'NO ', t, a if a > 1 else '')
    return 1 if male else 0

if __name__ == '__main__':
    if '--prova' in sys.argv: sys.exit(prova())
    print(anno(sys.argv[1] if len(sys.argv) > 1 else None))
