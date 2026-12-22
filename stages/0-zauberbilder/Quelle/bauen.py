"""Bauprogramm der Zauberbilder.  python3 bauen.py [Name,Name] [--kit] [--voll] [--alle]
Ergebnis je Bild: Modelle/ZB_<Name>.glb (voll), Bau/<Name>.pkl (Fassungen pc, q, fern); --kit fügt alle zu zauberbilder.glb und zauberbilder_mobil.glb zusammen."""
import sys, os, pickle, importlib, time, json
from kern import *
HIER = os.path.dirname(os.path.abspath(__file__)); BAU = os.environ.get('BAU', '/tmp/zb'); MOD = {'Schloss': 'szene_schloss', 'Muehle': 'szene_wiese', 'See': 'szene_wiese', 'Magier': 'szene_portrait', 'Zauberin': 'szene_portrait', 'Alchemist': 'szene_portrait', 'Mine': 'szene_mine', 'Vulkan': 'szene_lava', 'Drachenhort': 'szene_lava', 'Sternkarte': 'szene_sterne'}
ZIEL = dict(pc=52000, q=9000, pf=12000, qf=3600)


def szene(name, stufe):
    m = importlib.import_module(MOD[name]); setze(stufe); s = (getattr(m, 'baue_' + name.lower(), None) or m.baue)(); assert len(s.T) <= 34, len(s.T); return s.fertig()
def passe(s, ziel, stufe, w=0.0):
    """Kleinkram weglassen, bis die Fassung ins Maß passt."""
    zz = ziel
    for _ in range(6):
        f = s.fassung(zz, w, stufe)
        if len(f['F']) <= ziel * 1.07: break
        w = w * 1.4 + .002; zz = max(zz * .88, ziel * .5)
    return f


def ein(name):
    t = time.time(); F = {}; s = szene(name, 'pc'); F['pc'] = passe(s, ZIEL['pc'], 'pc'); s = szene(name, 'q'); F['q'] = passe(s, ZIEL['q'], 'q', .004); F['pf'] = F['q']; F['qf'] = passe(s, 4200 if name in ('Muehle', 'See', 'Magier') else ZIEL['qf'], 'fern', .012)   # PC zeigt von weitem die Quest-Fassung; T = s.T
    s.St = None; zahl = {k: len(f['F']) for k, f in F.items()}; pickle.dump((s, F, zahl), open(f'{BAU}/{name}.pkl', 'wb')); print(name, zahl, 'Teile', len(s.T), f'{time.time() - t:.0f}s', flush=True)
def voll(name):
    t = time.time(); s = szene(name, 'voll'); v = s.fassung(None)
    if len(v['F']) > 190000: v = s.fassung(190000)
    os.makedirs(HIER + '/../Modelle', exist_ok=True); v = einzeln(s, f'{HIER}/../Modelle/ZB_{name}.glb', v); json.dump(dict(voll=len(v['F']), min=v['P'].min(0).tolist(), max=v['P'].max(0).tolist(), titel=s.titel), open(f'{BAU}/{name}.voll.json', 'w')); print(name, 'voll', len(v['F']), f'{time.time() - t:.0f}s', flush=True)


def sicher(name):
    try: (voll if '--voll' in sys.argv else ein)(name); return True
    except Exception:
        import traceback; print(name, 'FEHLER', ''.join(traceback.format_exc().splitlines(True)[-7:]), flush=True); return False


def schnell(name, ziel):
    """Vorschau: eine Fassung (ZB_SCHNELL=pc|q) als eigenes Kit nach ziel."""
    t = time.time(); st = os.environ['ZB_SCHNELL']; s = szene(name, st if st in ('pc', 'q') else 'pc'); f = passe(s, ZIEL.get(st, ZIEL['pc']), st if st in ('pc', 'q') else 'pc'); os.makedirs(ziel, exist_ok=True); g = Glb(); g.j['materials'] = [dict(name='ZB')]; spielnetz(g, s, f, s.fassung(700, .04, 'fern')); g.schreib(f'{ziel}/{name}.glb'); s.St = None; pickle.dump((s, f), open(f'{ziel}/{name}.pkl', 'wb')); print(name, len(f['F']), 'Teile', len(s.T), f'{time.time() - t:.0f}s', flush=True)


def kit(ziel):
    da = [n for n in MOD if os.path.exists(f'{BAU}/{n}.pkl')]
    for datei, a, b in (('zauberbilder', 'pc', 'pf'), ('zauberbilder_mobil', 'q', 'qf')):
        g = Glb(); g.j['materials'] = [dict(name='ZB')]
        for n in da: s, F, _ = pickle.load(open(f'{BAU}/{n}.pkl', 'rb')); spielnetz(g, s, F[a], F[b])
        g.schreib(f'{ziel}/{datei}.glb'); print(datei, len(da), 'Bilder', os.path.getsize(f'{ziel}/{datei}.glb') // 1024, 'KB')


if __name__ == '__main__':
    L = [a for a in sys.argv[1:] if not a.startswith('--')]; L = L[0].split(',') if L else ([] if '--kit' in sys.argv and '--alle' not in sys.argv else list(MOD))
    if SCHNELL:
        import traceback
        for n in L:
            try: schnell(n, BAU + '/probe')
            except Exception: print(n, 'FEHLER', ''.join(traceback.format_exc().splitlines(True)[-7:]), flush=True)
        sys.exit()
    if len(L) > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(int(os.environ.get('PROZ', 3))) as ex: ok = list(ex.map(sicher, L))
    else: ok = [sicher(n) for n in L]
    if not all(ok): print('ABBRUCH: nicht alle Bilder gebaut, Kit bleibt unverändert'); sys.exit(1)
    if '--kit' in sys.argv: kit(os.environ['RW'] + '/v2/assets')
