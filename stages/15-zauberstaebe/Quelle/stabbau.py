"""Baukasten der Zauberstäbe: Skelett, vier Bewegungen (Idle, Zeichnen, Ladung, Wirken) und Ausgabe in drei Fassungen.
  python3 stabbau.py [Name,Name] [--nur=voll,pc,q]     BAU = Ordner für die Spielfassungen (vor dem Packen)
Gebaut wird achtmal so groß entlang +y; der Wurzelknochen „Stab“ dreht die Spitze nach -z und verkleinert auf echte Größe."""
import os, sys, json, time, zlib, glob, importlib
import multiprocessing as mp
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER, os.path.join(HIER, '..', '..', 'werkstatt')]
import stage, bau, asset, ding
HIER = stage.HIER; TEX = getattr(stage, 'TEX', stage.PFX)   # Paket 16 baut mit denselben Bildern in seinen eigenen Ordner
from bau import M, S, MATS, lin, TAU
from gltf import GLB, qfix
from wesen import quats, qm
from deckel import deckel
OFFEN = {('A_kelch', .07), ('A_kelch', .06), ('A_kelch', .05)}   # Kelch bleibt offen
KLEID = {'Robe', 'Guertel', 'Hand_L', 'Hand_R', 'Oberarm'}   # Kleidung: Halsausschnitt und Ärmel bleiben offen
PFX = stage.PFX; MASS = stage.MASS; REG = {}; BAU = os.environ.get('BAU', os.path.join(HIER, '..', 'Bau'))
ZEIT = {'Idle': 8.0, 'Zeichnen': 2.0, 'Ladung': 2.0, 'Wirken': 0.9}


def stab(name, de, farbe, art='Stab', note=''):
    def d(fn): REG[name] = dict(fn=fn, de=de, farbe=farbe, art=art, note=note); return fn
    return d


def qa(axis, grad): a = np.asarray(axis, float); a = a / np.linalg.norm(a); g = np.radians(np.atleast_1d(grad)) / 2; return np.concatenate([a[None] * np.sin(g)[:, None], np.cos(g)[:, None]], 1)


class Stab:
    def __init__(s, name, de, farbe, art='Stab', note=''): s.name, s.de, s.farbe, s.art, s.note = name, de, farbe, art, note; s.K = ['Stab']; s.E = {'Stab': None}; s.P = {'Stab': np.zeros(3)}; s.netze = []; s.B = {}
    # ---------------------------------------------------------------- Knochen und Netze
    def kn(s, name, p, eltern='Stab', **b):
        """Knochen anlegen; b = Bewegung (siehe bew)."""
        s.K.append(name); s.E[name] = eltern; s.P[name] = np.asarray(p, float)
        if b: s.bew(name, **b)
        return name
    def kette(s, vor, pfad, eltern='Stab', **b):
        """Knochenkette entlang der Punkte; b(i) je Glied über fn=… oder gleich für alle."""
        n = []; fn = b.pop('fn', None)
        for i, p in enumerate(pfad): k = s.kn(f'{vor}{i}', p, n[-1] if n else eltern, **(fn(i) if fn else b)); n.append(k)
        return n
    def __iadd__(s, m): s.netze.append([m, 'Stab']); return s
    def teil(s, m, kn): s.netze.append([m, kn]); return s
    def entlang(s, m, namen, weich=1.0, zuerst=None):
        """Netz weich an eine Kette hängen: Gewicht nach der Lage längs der Knochen."""
        A = np.array([s.P[k] for k in namen]); A = np.vstack([A, A[-1] + (A[-1] - A[-2] if len(A) > 1 else [0, .1, 0])])
        def g(P):
            d = np.full(len(P), 1e9); t = np.zeros(len(P))
            for i in range(len(A) - 1):
                v = A[i + 1] - A[i]; u = np.clip((P - A[i]) @ v / max(1e-9, v @ v), 0, 1); e = np.linalg.norm(P - A[i] - u[:, None] * v, axis=1); b = e < d - 1e-9; d[b] = e[b]; t[b] = i + u[b]
            t = t - .5 * weich; i0 = np.clip(np.floor(t), 0, len(namen) - 1).astype(int); i1 = np.clip(i0 + 1, 0, len(namen) - 1); f = np.clip((t - i0 - .5) / max(1e-3, weich) + .5, 0, 1) if weich < 1 else np.clip(t - i0, 0, 1)
            W = np.zeros((len(P), len(namen))); np.add.at(W, (np.arange(len(P)), i0), 1 - f); np.add.at(W, (np.arange(len(P)), i1), f); return W
        s.netze.append([m, (list(namen), g)]); return s
    # ---------------------------------------------------------------- Bewegung
    def bew(s, kn, auf=None, ruhe=None, dreh=None, stoss=None, von=0.0, extra=None):
        """auf: Lage bei voller Ladung {r: [(Achse, Grad)], t: Weg, s: Größe}; ruhe: Wiegen {r: [(Achse, Grad, Takte, Phase)], t: [(Weg, Takte, Phase)], s: [(Anteil, Takte, Phase)]};
        dreh: (Achse, U/s in Ruhe, beim Zeichnen, geladen, beim Wirken); stoss: zusätzlicher Ausschlag beim Wirken wie auf; von: Verzögerung 0..1; zu: Lage in Ruhe über auf['s0']; extra: {Clip: fn(p) -> {r, t, s}}"""
        s.B[kn] = dict(auf=auf or {}, ruhe=ruhe or {}, dreh=dreh, stoss=stoss or {}, von=von, extra=extra or {}); return kn
    def clips(s, voll=True):
        """voll: Drehungen stehen in den Bewegungen (Einzeldatei); im Spiel dreht der Code stufenlos weiter."""
        out = {}
        for nm, T in ZEIT.items():
            if nm not in getattr(s, 'nur', ZEIT): continue
            n = int(round(T * (12 if nm == 'Idle' else 20))) + 1; t = np.linspace(0, T, n); p = t / T; C = {}
            for kn, b in s.B.items():
                v = b['von'] * .30
                if nm == 'Idle': o = .035 + .035 * np.sin(TAU * p * 2 + v * 9); st = 0 * p; wa, wt = 1.0, 1
                elif nm == 'Zeichnen': o = .40 + .09 * np.sin(TAU * (p * 2 - v)); st = 0 * p; wa, wt = .85, 1
                elif nm == 'Ladung': o = 1.0 + .05 * np.sin(TAU * (p * 3 - v)); st = 0 * p; wa, wt = .55, 1
                else: q = np.clip((p - v * .35) / (1 - v * .35), 0, 1); o = np.interp(q, [0, .07, .16, .34, .50, .66, .82, 1], [1.0, 1.32, 1.22, .50, .02, -.09, .06, .035]); st = np.interp(q, [0, .06, .14, .28, .42, .60, .78, 1], [0, .85, 1.0, .30, -.22, .10, -.03, 0]); wa, wt = .5, 1
                R = np.tile([0, 0, 0, 1.0], (n, 1)); X = np.zeros((n, 3)); Z = np.ones((n, 3)); au, so = b['auf'], b['stoss']
                for ax, g in au.get('r', []): R = qm(R, qa(ax, g * o))
                for ax, g in so.get('r', []): R = qm(R, qa(ax, g * st))
                if 't' in au: X = X + np.asarray(au['t'], float)[None] * o[:, None]
                if 't' in so: X = X + np.asarray(so['t'], float)[None] * st[:, None]
                s0 = np.asarray(au.get('s0', 1.0), float) * np.ones(3); s1 = np.asarray(au.get('s', s0), float) * np.ones(3); Z = Z * np.maximum(.004, s0 + (s1 - s0) * np.clip(o, 0 if np.min(au.get('s0', 1)) < .1 else -1, 1.35)[:, None] - (s1 - s0) * (.035 if np.min(au.get('s0', 1)) < .1 and nm != 'Ladung' else 0))
                if 's' in so: Z = Z * (1 + (np.asarray(so['s'], float) * np.ones(3) - 1)[None] * st[:, None])
                takt = {'Idle': 1, 'Zeichnen': .75, 'Ladung': 1.0, 'Wirken': .5}[nm]; ru = b['ruhe']; cy = lambda c: max(1, int(round(c * takt))) if nm != 'Wirken' else c * .4
                for ax, g, c, ph in ru.get('r', []): R = qm(R, qa(ax, g * wa * np.sin(TAU * (p * cy(c) + ph))))
                for w, c, ph in ru.get('t', []): X = X + np.asarray(w, float)[None] * wa * np.sin(TAU * (p * cy(c) + ph))[:, None]
                for g, c, ph in ru.get('s', []): Z = Z * (1 + np.asarray(g, float) * np.ones(3) * wa * np.sin(TAU * (p * cy(c) + ph))[:, None])
                if b['dreh'] and voll: ax, *u = b['dreh']; k = dict(Idle=0, Zeichnen=1, Ladung=2, Wirken=3)[nm]; U = u[min(k, len(u) - 1)] * T; U = round(U) if nm != 'Wirken' else U; U = U or (np.sign(u[0]) if u[0] and nm == 'Idle' else 0); R = qm(R, qa(ax, 360 * U * p))
                if nm in b['extra']:
                    e = b['extra'][nm](p)
                    for ax, g in e.get('r', []): R = qm(R, qa(ax, g))
                    if 't' in e: X = X + e['t']
                    if 's' in e: q = np.asarray(e['s'], float); Z = Z * (q[:, None] if q.ndim == 1 else q)
                C[kn] = (R, X, Z)
            out[nm] = (t, C)
        return out
    # ---------------------------------------------------------------- Aufbereiten: heilen, Schatten backen, Unsichtbares weglassen
    def fertig(s, strahlen=36, ao=.34):
        s.deckel = [(w, *q) for m, w in s.netze for q in [deckel(m, offen=lambda c, n, r, w=w: any(str(w if isinstance(w, str) else w[0][0]).startswith(a) for a in ('Glocke', 'Schelle', 'Ast', 'Dach', 'Fluegel')) or (s.name, round(float(r), 2)) in OFFEN)] if s.name not in KLEID]; s.netze += [[d, w] for w, d, li in s.deckel if len(li)]   # offene Rohrenden schließen
        licht = MATS.index('licht'); leu = MATS.index('leucht'); L = [q for q in s.netze if len(q[0].F)]; d = ding.Ding(s.name, s.de, s.art, None, '', boden=False, ao=ao); fest = [i for i, q in enumerate(L) if q[1] == 'Stab' and not (q[0].K == licht).any()]; rest = [i for i, q in enumerate(L) if i not in fest]
        d.fest = sum((L[i][0] for i in fest), M()); T = [i for i in rest if not (L[i][0].K == licht).all()]
        for i in T: d.teil(L[i][0], (0, 0, 0), None)
        d.heilen(); vor = [m.C.copy() for m in d.netze()]; d.backen(strahlen)
        for k, (m, c) in enumerate(zip(d.netze(), vor)):
            if not len(m.F): continue
            if k: m.C = m.C * .72 + c[:len(m.C)] * .28 * 1.0
            i = np.zeros(len(m.P), bool); i[m.F[m.K == leu].ravel()] = True; m.C[i] = c[i] * .72 + m.C[i] * .28
        if S.art != 'voll' and len(d.fest.F): t = d.teile; d.teile = []; d.ausmisten(20); d.teile = t
        s.netze = [[d.fest, 'Stab']] + [[d.teile[k]['m'], L[i][1]] for k, i in enumerate(T)] + [L[i] for i in rest if i not in T]; return s
    def tris(s): return int(sum(len(q[0].F) for q in s.netze))
    def box(s): P = np.concatenate([q[0].P for q in s.netze if len(q[0].F)]) * MASS; P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); return P.min(0), P.max(0)
    # ---------------------------------------------------------------- Ausgabe
    def schreiben(s, pfad, bild=None):
        voll = S.art == 'voll'; g = ding.SchlankGLB('Zauberstäbe / Runenwaechter') if voll else GLB('Zauberstäbe / Runenwaechter'); ix = {k: i for i, k in enumerate(s.K)}; tx = {}; leu = MATS.index('leucht')   # im Spiel liegen Fläche und Leuchtendes in einem Netz: Deckung 1 … 0.5 = matt … Metall, 0.25 = leuchtet
        def tex(n):
            if n not in tx: tx[n] = g.textur(uri=f'{TEX}_{n}.jpg', name=f'{TEX}_{n}')
            return tx[n]
        prims = []; mats = {}
        for k in range(len(MATS)):
            T = []
            for m, w in s.netze:
                F = m.F[m.K == k]
                if not len(F): continue
                i, inv = np.unique(F, return_inverse=True); W = np.zeros((len(i), max(4, len(s.K))))
                if isinstance(w, str): W[:, ix[w]] = 1
                else: W[:, [ix[q] for q in w[0]]] = w[1](m.P[i])
                T.append((m.P[i], m.N[i], m.U[i], np.c_[np.clip(m.C[i], 0, 1), np.full(len(i), .25) if k == leu else 1 - .5 * np.clip(m.G[i], 0, 1)], W, inv.ravel()))
            if not T: continue
            o = np.cumsum([0] + [len(t[0]) for t in T]); P, N, U, C, W = [np.concatenate([t[j] for t in T]) for j in range(5)]; I = np.concatenate([t[5] + o[j] for j, t in enumerate(T)]); J = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, J, 1); w /= w.sum(1, keepdims=True); J[w <= 0] = 0; w8 = np.round(w * 255); w8[:, 0] += 255 - w8.sum(1)
            f = asset.STOFFE['atlas' if MATS[k] == 'leucht' and not voll else MATS[k]]; t = f.get('tex'); lt = MATS[k] == 'licht'
            if f['name'] not in mats: mats[f['name']] = g.material(f['name'], emissive=f.get('emissive', (0, 0, 0)), rough=f['rough'], double=lt, blend=lt, base_tex=tex('Farbe') if t and voll else None, normal_tex=tex('Relief') if t and voll else None)
            prims.append((dict(pos=P, nrm=N, uv=U if t or lt else None, col=C if not lt else np.c_[C[:, :3], np.full(len(C), .55)], col16=True, idx=I, mat=mats[f['name']]), J, w8))
        # gleiche Stoffe zusammenlegen
        zus = {}
        for q, J, w in prims: zus.setdefault(q['mat'], []).append((q, J, w))
        fert = []
        for mt, L in zus.items():
            o = np.cumsum([0] + [len(q['pos']) for q, _, _ in L]); a = dict(mat=mt, col16=True, idx=np.concatenate([q['idx'] + o[j] for j, (q, _, _) in enumerate(L)])); has = all(q['uv'] is not None for q, _, _ in L)
            for n in ('pos', 'nrm', 'col'): a[n] = np.concatenate([q[n] for q, _, _ in L])
            a['uv'] = np.concatenate([q['uv'] if q['uv'] is not None else np.zeros((len(q['pos']), 2)) for q, _, _ in L]) if any(q['uv'] is not None for q, _, _ in L) else None; fert.append((a, np.concatenate([J for _, J, _ in L]), np.concatenate([w for _, _, w in L])))
        me = g.mesh(PFX + '_' + s.name, [a for a, _, _ in fert])
        for pr, (a, J, w) in zip(g.j['meshes'][me]['primitives'], fert): pr['attributes']['JOINTS_0'] = g.acc(J.astype(np.uint8), 5121, False, 34962) if not voll else GLB.acc(g, J.astype(np.uint8), 5121, False, 34962); pr['attributes']['WEIGHTS_0'] = GLB.acc(g, w.astype(np.uint8), 5121, True, 34962)
        dr = {k: [*(round(float(x), 4) for x in np.asarray(b['dreh'][0], float) / np.linalg.norm(b['dreh'][0])), *(float(x) for x in b['dreh'][1:])] for k, b in s.B.items() if b['dreh']}
        kn = [g.node(k, t=s.P[k] - (s.P[s.E[k]] if s.E[k] else 0), r=(-np.sqrt(.5), 0, 0, np.sqrt(.5)) if i == 0 else None, s=(MASS,) * 3 if i == 0 else None, extras={'dreh': dr[k]} if k in dr else None) for i, k in enumerate(s.K)]
        for k in s.K:
            if s.E[k]: g.add_child(kn[ix[s.E[k]]], kn[ix[k]])
        g.j['scenes'][0]['nodes'].append(kn[0]); ibm = []
        for k in s.K: X = np.eye(4); X[:3, 3] = -s.P[k]; ibm.append(X.T.reshape(-1))
        g.node(PFX + '_' + s.name, me, skin=g.skin(kn, ibm, skeleton=kn[0]), root=True)
        for nm, (t, C) in s.clips(voll).items():
            ch = []
            for k, (R, X, Z) in C.items():
                r0 = s.P[k] - s.P[s.E[k]]
                for V, art, ruh in ((qfix(list(R)), 'rotation', (0, 0, 0, 1)), (r0 + X, 'translation', r0), (Z, 'scale', (1, 1, 1))):
                    V = np.asarray(V, float)
                    if np.abs(V - V[0]).max() > 1e-4: ch.append((kn[ix[k]], art, t, V))
                    elif np.abs(np.abs(V[0]) - np.abs(np.asarray(ruh, float))).max() > 1e-4: ch.append((kn[ix[k]], art, t[[0, -1]], V[[0, -1]]))
            if not ch: ch = [(kn[0], 'scale', t[[0, -1]], [(MASS,) * 3] * 2)]
            g.animation(nm, ch)
        return g.save(pfad)


def eins(job):
    n, art = job; t = time.time()
    try:
        e = REG[n]; S.art = art; S.q = {'voll': 1.0, 'pc': .86, 'q': .36 * getattr(stage, 'QF', 1) * getattr(stage, 'QN', {}).get(n, 1)}[art]; S.spar = False; S.rng = np.random.default_rng(zlib.crc32(n.encode())); a = Stab(n, e['de'], e['farbe'], e['art'], e['note']); e['fn'](a); a.fertig({'voll': 40, 'pc': 28}.get(art, 20))
        pf = f"{HIER}/../Modelle/{PFX}_{n}.glb" if art == 'voll' else f"{BAU}/kit/{n}{'_mobil' if art == 'q' else ''}.glb"; kb = a.schreiben(pf) / 1024; lo, hi = a.box()
        return n, art, dict(tri=a.tris(), kb=round(kb), min=[round(float(x), 3) for x in lo], max=[round(float(x), 3) for x in hi], knochen=len(a.K), stoffe=len({MATS[k] for q in a.netze for k in np.unique(q[0].K)})), time.time() - t
    except Exception as x: import traceback; z = traceback.extract_tb(x.__traceback__); return n, art, None, ' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}' for q in z[::-1][:5]) + ' ' + repr(x)[:200]


def main():
    import stabbau   # damit die Modellmodule dieselbe Tabelle füllen
    for f in sorted(glob.glob(HIER + '/s_*.py')): importlib.import_module(os.path.basename(f)[:-3])
    REG.update({n: e for n, e in stabbau.REG.items() if os.path.dirname(os.path.abspath(sys.modules[e['fn'].__module__].__file__)) == HIER}); [REG.pop(n) for n in list(REG) if os.path.dirname(os.path.abspath(sys.modules[REG[n]['fn'].__module__].__file__)) != HIER]; arg = [a for a in sys.argv[1:] if not a.startswith('--')]; namen = [n for n in REG if not arg or n in arg[0].split(',')]; nur = next((a[6:].split(',') for a in sys.argv if a.startswith('--nur=')), ['voll', 'pc', 'q']); t0 = time.time()
    for d in (f'{HIER}/../Modelle', f'{BAU}/kit'): os.makedirs(d, exist_ok=True)
    for n in ('Farbe', 'Relief'):
        q = open(f'{HIER}/../Texturen/{TEX}_{n}.jpg', 'rb').read(); p = f'{HIER}/../Modelle/{TEX}_{n}.jpg'
        if not os.path.exists(p) or open(p, 'rb').read() != q: open(p, 'wb').write(q)
    pf = f'{BAU}/bau.json'; tab = json.load(open(pf)) if os.path.exists(pf) else {}
    with mp.get_context('fork').Pool(int(os.environ.get('PROZ', 3))) as p:
        for n, art, a, dt in p.imap_unordered(eins, sorted([(n, s) for n in namen for s in nur], key=lambda j: j[1] != 'voll')):
            if a is None: print('FEHLER', n, art, dt); continue
            e = REG[n]; t = tab.setdefault(n, {}); t.update(de=e['de'], art=e['art'], farbe=e['farbe'], note=e['note']); t[art] = a; print(n.ljust(14), art.ljust(5), str(a['tri']).rjust(7), str(a['kb']).rjust(6), 'KB', a['min'], a['max'], a['knochen'], 'Knochen', round(dt, 1), 's', flush=True)
    json.dump(tab, open(pf, 'w'), ensure_ascii=False); print('fertig', round(time.time() - t0, 1), 's')


if __name__ == '__main__': main()
