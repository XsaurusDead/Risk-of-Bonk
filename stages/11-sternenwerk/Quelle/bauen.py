"""Bauprogramm des Sternenwerks.  python3 bauen.py [Name,Name] [--kit] [--voll]
Ergebnis je Stück: Modelle/SW_<Name>.glb (volle Fassung), $BAU/<Name>.pkl (Fassungen pc, q, fern); --kit fügt alle zu sternenwerk.glb und sternenwerk_mobil.glb zusammen."""
import pickle, importlib, time, json, traceback
from schmiede import *
BAU = os.environ.get('BAU', '/tmp/sw'); os.makedirs(BAU, exist_ok=True)
# Name: (Modul, PC, Quest, fern) – Dreiecke je Fassung, fern 0: keine
LISTE = {'Rahmen': ('tafel', 64000, 9000, 1500), 'Knopf': ('knopf', 0, 0, 0), 'Siegel': ('knopf', 0, 0, 0), 'Edelstein': ('knopf', 0, 0, 0), 'Roehre': ('knopf', 0, 0, 0), 'Schiene': ('schiene', 28000, 3400, 0), 'Schwingen': ('ansage', 22000, 3400, 0), 'Bossbalken': ('balken', 14000, 2400, 0), 'Minibalken': ('balken', 7000, 1300, 0), 'Kleinbalken': ('balken', 700, 150, 0), 'Zeiger': ('balken', 0, 0, 0), 'Kartenring': ('karte', 88000, 9000, 0), 'Kartenschild': ('karte', 7000, 900, 0), 'Kartentruhe': ('karte', 1500, 260, 0), 'Kartenfreund': ('karte', 1100, 240, 0), 'Kartenich': ('karte', 2200, 420, 0), 'Kartenstern': ('karte', 1800, 380, 0), 'Kartenboss': ('karte', 5200, 800, 0), 'Buch': ('buch', 92000, 9500, 0), 'Buchwerk': ('buch', 34000, 4200, 0), 'Medaillon': ('buch', 4600, 560, 0)}


def stueck(name, stufe):
    m = importlib.import_module(LISTE[name][0]); setze('q' if stufe == 'fern' else stufe); kern.R = np.random.default_rng(7); s = getattr(m, 'baue_' + name.lower())(); assert len(s.T) <= 40, len(s.T); return s.fertig()
def passe(s, ziel, stufe, w=0.0):
    if not ziel: return s.fassung(None, 0, stufe)
    zz = ziel
    for _ in range(6):
        f = s.fassung(zz, w, stufe)
        if len(f['F']) <= ziel * 1.05: break
        zz = max(zz * .88, ziel * .5)
    return f
def ordne(f):
    """Lichtschein ans Ende: eigener Zeichenaufruf mit additiver Mischung. Gibt die Zahl seiner Dreiecke."""
    a = f['T'][f['F'][:, 0], 1] == SCHEIN; f['F'] = np.concatenate([f['F'][~a], f['F'][a]]); return int(a.sum())
def ein(name):
    t = time.time(); _, pc, q, fern = LISTE[name]; F = {}; sz = {}
    for st, z in (('pc', pc), ('q', q)): s = stueck(name, st); F[st] = passe(s, z, st, 0 if st == 'pc' else .002); sz[st] = s
    if fern: F['fern'] = passe(sz['q'], fern, 'fern', .02); F['fern_pc'] = passe(sz['q'], fern * 2, 'fern', .012)
    zahl = {k: len(f['F']) for k, f in F.items()}
    for s in sz.values(): s.St = None
    pickle.dump((sz, F, zahl), open(f'{BAU}/{name}.pkl', 'wb')); print(name, zahl, 'Teile', len(s.T), f'{time.time() - t:.0f}s', flush=True)
def netz(g, sz, f, fern=None):
    ns = ordne(f); L_ = [f] + ([fern] if fern else []); nf = 0
    if fern: nf = ordne(fern); fern['F'] = fern['F'][:len(fern['F']) - nf]
    X = {k: np.concatenate([x[k] for x in L_]) for k in 'PNCGT'}; F_ = np.concatenate([x['F'] + o for x, o in zip(L_, np.r_[0, np.cumsum([len(x['P']) for x in L_])[:-1]].astype(int))]); mx = float(np.abs(X['P']).max() * 1.0001); P = np.zeros((len(X['P']), 4), np.int16); P[:, :3] = np.round(X['P'] / mx * 32767); N = np.zeros((len(P), 4), np.int8); N[:, :3] = np.round(np.clip(X['N'], -1, 1) * 127)
    C = np.round(np.sqrt(np.clip(np.c_[X['C'], X['G'] ** 2], 0, 1)) * 255).astype(np.uint8); T = np.clip(np.round(X['T']), 0, 255).astype(np.uint8); I = F_.ravel().astype(np.uint16 if len(P) < 65535 else np.uint32)
    a = dict(POSITION=g.acc(P, 'VEC3', 34962, True, True, 3), NORMAL=g.acc(N, 'VEC3', 34962, True, False, 3), _ZBF=g.acc(C, 'VEC4', 34962, True), _ZBT=g.acc(T, 'VEC4', 34962))
    g.j['meshes'].append(dict(name=sz.name, primitives=[dict(attributes=a, indices=g.acc(I, 'SCALAR', 34963), material=0)])); g.j['nodes'].append(dict(name='SW_' + sz.name, mesh=len(g.j['meshes']) - 1, extras=dict(mass=mx, nah=(len(f['F']) - ns) * 3, schein=ns * 3, fern=(len(fern['F']) * 3 if fern else 0), teile=sz.T, **sz.extra))); g.j['scenes'][0]['nodes'].append(len(g.j['nodes']) - 1)
def kit(ziel):
    da = [n for n in LISTE if os.path.exists(f'{BAU}/{n}.pkl')]; os.makedirs(ziel, exist_ok=True)
    for datei, st, fe in (('sternenwerk', 'pc', 'fern_pc'), ('sternenwerk_mobil', 'q', 'fern')):
        g = Glb(); g.j['asset']['generator'] = 'Sternenwerk'; g.j['materials'] = [dict(name='SW')]; g.j['extensionsUsed'] = g.j['extensionsRequired'] = ['KHR_mesh_quantization']; n_ = 0
        for n in da: sz, F, _ = pickle.load(open(f'{BAU}/{n}.pkl', 'rb')); netz(g, sz[st], F[st], F.get(fe)); n_ += len(F[st]['F'])
        g.schreib(f'{ziel}/{datei}.glb'); print(datei, len(da), 'Stücke', n_, 'Dreiecke', os.path.getsize(f'{ziel}/{datei}.glb') // 1024, 'KB')
def sicher(name):
    try: ein(name); return True
    except Exception: print(name, 'FEHLER', ''.join(traceback.format_exc().splitlines(True)[-9:]), flush=True); return False


if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if not a.startswith('--')]; A = A[0].split(',') if A else ([] if '--kit' in sys.argv else list(LISTE)); ok = [sicher(n) for n in A]
    if not all(ok): sys.exit(1)
    if '--kit' in sys.argv: kit(os.environ['RW'] + '/v2/assets')
