"""Phönixdrache bauen: Körper, Federn, Bemalung, Gewichte -> Zwischenstand. Aufruf: python3 phoenix_bau.py pc|mobil [Bildgröße]"""
import sys, time, pickle, hashlib, os
import numpy as np
from scipy.sparse import coo_matrix
from kern import *
from teile import verbinden
import phoenix_form as PF, phoenix_teile as PT, phoenix_farbe as FA
from lava_bau import karte, ZW
LT = PT.LT


def bauen(art='pc', n=2048):
    t0 = time.time(); pc = art == 'pc'; f = PF.koerper(); sag = lambda *a: print(*a, f'{time.time() - t0:.0f}s', flush=True); hp = f'{ZW}/rohp_{hashlib.sha1(f.P.tobytes() + f.lin.tobytes()).hexdigest()[:10]}.npz'
    if os.path.exists(hp): z = np.load(hp); V, T, vh, th = z['V'], z['T'], z['vh'], z['th']
    else: V, T = netz(f, *PF.gitter(1.0)); vh, th = einfacher(V, T, 50000, f); np.savez(hp, V=V, T=T, vh=vh, th=th)
    sag('Rohnetz', len(T)); SCH = FA.LF.verteilen(f, vh, th); v, t = einfacher(V, T, 30000 if pc else 5200, f); N = f.normal(v, .008); N[v[:, 0] == 0, 0] = 0; N = unit(N); X = FA.LF.verteilen(f, vh, th, mal=1.55 if pc else 3.0); m = X['C'][:, 0] >= 0; pu = X['C'][m], X['U'][m], X['d'][m], X['zahl'][:len(m)][m]; li, mi = PT.bauen(f, pu, 1.0 if pc else .17); sag('Teile', sum(len(x.T) for x in li) * 2 + sum(len(x.T) for x in mi), 'Körper', len(t) * 2)
    D, _ = f.gruppen(v); g = D.argmin(1); s_ = np.where((g == 1) | (g == 2), 2.2, 0.) + np.where(((g == 3) | (g == 4)) & (v[:, 1] < 1.1), .8, 0); A = coo_matrix((np.ones(len(t) * 6), (np.r_[t[:, 0], t[:, 1], t[:, 2], t[:, 1], t[:, 2], t[:, 0]], np.r_[t[:, 1], t[:, 2], t[:, 0], t[:, 0], t[:, 1], t[:, 2]])), (len(v), len(v))).tocsr(); A.data[:] = 1; gr = np.asarray(A.sum(1)).ravel()
    for _ in range(12): s_ = A @ s_ / gr
    bz = np.where((g <= 2)[:, None], PF.K, [.95, .5, 0]); bz = bz if False else PF.K; vk = bz + (v - bz) * (1 + .75 * s_)[:, None]; vm, tt, uv = karte(vk, t, N, n=n); V1, N1 = v[vm], N[vm]; B = Backen(V1, N1, uv, tt, n); sag('Bildpunkte', len(B.P))
    V2, T2, _ = spiegeln(v, t); hart = [x for x in li + mi if x.art not in ('strahl',)]; al = hart + [x.spiegel() for x in li]; Vv, Tv, o = [V2], [T2], len(V2)
    for x in al: Vv.append(x.V); Tv.append(x.T + o); o += len(x.V)
    Vv, Tv = np.concatenate(Vv), np.concatenate(Tv); hb = f'{ZW}/bildp_{art}_{hashlib.sha1(V1.tobytes() + uv.tobytes() + str(n).encode() + open(FA.__file__, "rb").read()).hexdigest()[:10]}.pkl'
    if os.path.exists(hb): bilder = pickle.load(open(hb, 'rb')); sag('Bilder wie zuvor')
    else:
        ao = np.concatenate([verdeckung(B.P[i:i + 400000], B.N[i:i + 400000], V2, T2, 32, 1.2, ab=.02) for i in range(0, len(B.P), 400000)]); sag('Verschattung'); c, e, zz = [], [], []
        for i in range(0, len(B.P), 500000): a = FA.male_koerper(f, B.P[i:i + 500000], SCH, ao[i:i + 500000]); c.append(a[0]); e.append(a[1]); zz.append(a[2])
        c, e, zz = map(np.concatenate, (c, e, zz)); nk = B.normalkarte(zz); bilder = dict(koerper=(B.bild(c), B.bild(e), B.bild(nk))); sag('Körper bemalt'); bilder['federn'] = FA.male_tafel(2048 if pc else 1024)
        for k in bilder: b = bilder[k][2]; b[..., 1] = 1 - b[..., 1]
        pickle.dump(bilder, open(hb, 'wb'))
    sag('Tafeln'); W1 = LT.gewichte(f, V1); V3, T3, N3, U3, W3, _ = spiegeln(V1, tt, (N1, 'v'), (uv, 's'), (W1, 's')); r = len(V1); sw = np.arange(LT.NB)
    for nme, i in LT.I.items():
        if nme.endswith('L') and nme[:-1] + 'R' in LT.I: sw[i] = LT.I[nme[:-1] + 'R']; sw[LT.I[nme[:-1] + 'R']] = i
    W3[r:] = W3[r:][:, sw]; netze = {}; rg = np.random.default_rng(3); tl = li + mi + [x.spiegel() for x in li]; ton = np.concatenate([np.tile(1 + rg.normal(0, 1, 3) * [.05, .07, .05] - abs(rg.normal(0, .06)), (len(x.V), 1)) if x.art in FA.FEDER else np.ones((len(x.V), 3)) for x in tl])
    Vf, Tf, Nf, _, If = verbinden(tl); Wf = np.concatenate([np.stack(LT.vier(LT.dicht(x))[0:2], 0).transpose(1, 0, 2) for x in tl]); a = verdeckung(Vf + Nf * .012, Nf, Vv, Tv, 32, .9, ab=.03); sag('Federn verschattet'); C = np.clip(ton * (.40 + .60 * a ** .8)[:, None], 0, 1)
    j, w = LT.vier(W3); netze['koerper'] = dict(V=V3, T=T3, N=N3, uv=U3, J=j, W=w, C=None); netze['federn'] = dict(V=Vf, T=Tf, N=Nf, uv=np.concatenate([FA.tafel_uv(x) for x in tl]), J=Wf[:, 0].astype(int), W=Wf[:, 1], C=C); sag('Netze', {k: len(x['T']) for k, x in netze.items()}); pickle.dump(dict(netze=netze, bilder=bilder), open(f'{ZW}/phoenix_{art}.pkl', 'wb')); sag('fertig')


if __name__ == '__main__': bauen(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else (2048 if sys.argv[1] == 'pc' else 1024))
