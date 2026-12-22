"""Kit aus einem Vorrat fertiger Bausteine: python3 vorrat.py <Ordner> [Namen] [--kit] [--voll]. Gebaut wird nur, was neu ist (Schlüssel: Quelltext der Bauvorschrift)."""
import sys, os, glob, hashlib, inspect, pickle, time, json
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'werkstatt')); ST = os.path.abspath(sys.argv[1]); BAU = os.environ.get('BAU') or '/tmp/bau_erzherz'; C = BAU + '/vorrat'; os.makedirs(C, exist_ok=True); g0 = glob.glob
glob.glob = lambda p, **k: [f for f in g0(p, **k) if os.path.basename(f) != 'm_angriffe.py']
sys.path.insert(0, W); sys.argv = [W + '/bauen.py'] + sys.argv[1:]
import importlib.util; sp = importlib.util.spec_from_file_location('bauen', W + '/bauen.py'); bn = importlib.util.module_from_spec(sp); sys.modules['bauen'] = bn; sp.loader.exec_module(bn)
import multiprocessing as mp, teile, stage
BASIS = open(ST + '/Quelle/stage.py').read()
def schl(n, s):
    e = teile.REG[n]; f = e['fn']; z = inspect.getsource(f) + repr([repr(c.cell_contents)[:300] for c in (f.__closure__ or ()) if not callable(c.cell_contents)]) + repr([inspect.getsource(c.cell_contents) for c in (f.__closure__ or ()) if inspect.isfunction(c.cell_contents)]) + repr(f.__defaults__)[:500]
    return hashlib.md5((BASIS + z + repr(sorted(e['k'].items())) + n + s).encode()).hexdigest()[:12]
SCHL = {}   # einmal zu Beginn: die Quellen dürfen sich während des Laufs ändern
def pfad(n, s): return f'{C}/{n}_{s}_{SCHL.setdefault((n, s), None) or SCHL.__setitem__((n, s), schl(n, s)) or SCHL[(n, s)]}.pkl'
if __name__ == '__main__':
    arg = [a for a in sys.argv[2:] if not a.startswith('--')]; namen = [n for n in teile.REG if any(n == x or x.endswith('*') and n.startswith(x[:-1]) for x in arg[0].split(','))] if arg else list(teile.REG); t0 = time.time()
    arten = [s for s in ('voll', 'pc', 'pcm', 'pcf', 'q', 'qm', 'qf') if s != 'voll' or '--voll' in sys.argv]; os.makedirs(ST + '/Modelle', exist_ok=True); [open(f'{z}/{bn.PFX}_{n}.jpg', 'wb').write(open(f'{ST}/Texturen/{bn.PFX}_{n}.jpg', 'rb').read()) for n in ('Farbe', 'Relief') for z in (ST + '/Modelle', BAU + '/stufen')]; jobs = [(n, s) for n in namen for s in bn.stufen(n) if s in arten]; [pfad(*j) for j in jobs]; neu = [j for j in jobs if not os.path.exists(pfad(*j))]; print(len(jobs), 'Fassungen,', len(neu), 'neu', flush=True)
    os.makedirs(BAU + '/kit', exist_ok=True); os.makedirs(BAU + '/stufen', exist_ok=True)
    with mp.get_context('fork').Pool(int(os.environ.get('PROZ', 4)), maxtasksperchild=20) as p:
        for n, s, a, dt in p.imap_unordered(bn.eins, neu):
            if a is None: print('FEHLER', n, s, dt, flush=True); continue
            z = pfad(n, s); einz = teile.REG[n]['kit'] != 'kit'; m = dict(tri=int(a.tris()), einz=einz)
            if s == 'voll':
                pv = f'{ST}/Modelle/{bn.PFX}_{n}.glb' if einz else f'{BAU}/stufen/{bn.PFX}_{n}.glb'; a.einzeln(pv); lo, hi = a.ganz().box(); m.update(min=[round(float(x), 3) for x in lo], max=[round(float(x), 3) for x in hi], arten=a.arten(), clips=['Idle'] * a.bewegt + [c[0] for c in a.clips], kb=round(os.path.getsize(pv) / 1024))
            else: a.einzeln(f'{BAU}/stufen/{bn.PFX}_{n}_{s}.glb')
            pickle.dump((m, None if s == 'voll' else a), open(z + '.x', 'wb'), 4); os.replace(z + '.x', z); print(n, s, int(a.tris()), round(dt, 1), flush=True)
    if '--kit' in sys.argv:
        A = {}; fehlt = []; tab = {}
        for n, s in jobs:
            z = pfad(n, s)
            if os.path.exists(z): q = pickle.load(open(z, 'rb')); d = tab.setdefault(n, dict(tri={})); d['tri'][s] = q[0]['tri']; s != 'voll' or d.update({k: v for k, v in q[0].items() if k not in ('tri', 'einz')}); s == 'voll' or A.__setitem__((n, s), q[1])
            else: fehlt.append(n + '_' + s)
        if '--voll' in sys.argv: json.dump(tab, open(BAU + '/bau.json', 'w'))
        print('fehlt:', ' '.join(fehlt) or '–')
        for art, d, px, ql, rl in (('pc', f'{stage.NAME}.glb', 2048, 86, True), ('q', f'{stage.NAME}_mobil.glb', 1024, 84, False)): print(d, *bn.kit(A, art, f'{BAU}/kit/{d}', px, ql, rl))
    print('fertig', round(time.time() - t0, 1), 's')
