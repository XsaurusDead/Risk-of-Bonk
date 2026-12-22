"""Leichter Vorabtest: baut die Geometrie jeder Szene in der kleinsten Fassung (ohne Schatten, Sichtbarkeit und Vereinfachung) und meldet Fehler."""
import importlib, os, sys, time, traceback
from bauen import MOD
import kern
kern.setze('q'); roh = kern.Ton._roh
def grob(s, fein, ziel, rauh, rand): return roh(s, fein * 2.2, None, rauh, rand)
kern.Ton._roh = grob
os.environ['BAU'] = os.environ.get('BAU', '/tmp/zb') + '/vorabtest'
for n in (sys.argv[1].split(',') if len(sys.argv) > 1 else MOD):
    t = time.time()
    try: m = importlib.import_module(MOD[n]); s = (getattr(m, 'baue_' + n.lower(), None) or m.baue)(); assert len(s.T) <= 34, len(s.T); print(n, 'ok', len(s.T), 'Teile', sum(len(x['F']) for x in s.St), f'{time.time() - t:.0f}s', flush=True)
    except Exception: print(n, 'FEHLER', ''.join(traceback.format_exc().splitlines(True)[-3:]), flush=True)
