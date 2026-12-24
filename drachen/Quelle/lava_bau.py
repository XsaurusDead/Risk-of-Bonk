"""Azgoroth bauen: Körper, Teile, Bemalung, Gewichte -> Zwischenstand (npz) je Fassung. Aufruf: python3 lava_bau.py pc|mobil [Bildgröße]"""
import sys, os, time, pickle, hashlib
import numpy as np
import xatlas
from kern import *
import lava_form as LF, lava_teile as LT, lava_farbe as FA
from teile import verbinden
ZW = os.environ.get('ZWISCHEN', '/tmp/claude-0/s/770833075347/scratchpad/dr/zw'); os.makedirs(ZW, exist_ok=True)


def karte(V, T, N, dichte=None, n=2048):
    """UV-Karte mit xatlas; dichte: Vergrößerung je Ecke (Kopf feiner)."""
    a = xatlas.Atlas(); a.add_mesh((V * 1.0).astype(np.float32), T.astype(np.uint32), N.astype(np.float32)); co = xatlas.ChartOptions(); co.max_iterations = 2; co.normal_deviation_weight = 1.4; co.max_cost = 3.0; po = xatlas.PackOptions(); po.padding = 3; po.resolution = n; po.bilinear = True; po.blockAlign = False; po.create_image = False; a.generate(co, po); vm, idx, uv = a[0]; return vm.astype(int), idx.astype(int), uv


def bauen(art='pc', n=2048):
    t0 = time.time(); pc = art == 'pc'; f = LF.koerper(); sag = lambda *a: print(*a, f'{time.time() - t0:.0f}s', flush=True); hp = f'{ZW}/roh_{hashlib.sha1(f.P.tobytes() + f.lin.tobytes()).hexdigest()[:10]}.npz'
    
    if os.path.exists(hp): z = np.load(hp); V, T, vh, th = z['V'], z['T'], z['vh'], z['th']
    else: V, T = netz(f, *LF.gitter(1.0)); vh, th = einfacher(V, T, 60000, f); np.savez(hp, V=V, T=T, vh=vh, th=th)
    sag('Rohnetz', len(T)); SCH = FA.verteilen(f, vh, th); sag('Schuppen', len(SCH['C']))
    v, t = (vh, th) if pc else einfacher(V, T, 11500, f); 
    if pc: v, t = einfacher(V, T, 52000, f)
    N = f.normal(v, .008); m = v[:, 0] == 0; N[m, 0] = 0; N = unit(N); q = 1.0 if pc else .52; li, mi, ha, kn = LT.bauen(f, q); sag('Teile', sum(len(x.T) for x in li + ha + kn) * 2 + sum(len(x.T) for x in mi), 'Körper', len(t) * 2)
    # Karte: der Kopf bekommt mehr Bildpunkte (Netz zum Auslegen dort vergrößern)
    D, _ = f.gruppen(v); g = D.argmin(1); s_ = np.where((g == 1) | (g == 2), 1.0, 0); from scipy.sparse import coo_matrix
    A = coo_matrix((np.ones(len(t) * 6), (np.r_[t[:, 0], t[:, 1], t[:, 2], t[:, 1], t[:, 2], t[:, 0]], np.r_[t[:, 1], t[:, 2], t[:, 0], t[:, 0], t[:, 1], t[:, 2]])), (len(v), len(v))).tocsr(); A.data[:] = 1; gr = np.asarray(A.sum(1)).ravel()
    for _ in range(12): s_ = A @ s_ / gr
    vk = LF.K + (v - LF.K) * (1 + .75 * s_)[:, None]; vm, tt, uv = karte(vk, t, N, n=n); V1, N1 = v[vm], N[vm]; sag('Karte', len(vm), a_[0] if (a_ := (uv.min(), uv.max())) else '')
    B = Backen(V1, N1, uv, tt, n); mitte = [V1[tt]]; sag('Bildpunkte', len(B.P), round(len(B.P) / n / n, 3))
    # Verschattung gegen alles (Körper beidseitig, Teile ohne Flughaut)
    al = li + [x.spiegel() for x in li] + mi + kn + [x.spiegel() for x in kn]; V2, T2, m2 = spiegeln(v, t); Vv, Tv = [V2], [T2]; o = len(V2)
    for x in al: Vv.append(x.V); Tv.append(x.T + o); o += len(x.V)
    Vv, Tv = np.concatenate(Vv), np.concatenate(Tv); hb = f'{ZW}/bild_{art}_{hashlib.sha1(V1.tobytes() + uv.tobytes() + str(n).encode() + open(FA.__file__, "rb").read()).hexdigest()[:10]}.pkl'
    if os.path.exists(hb): bilder = pickle.load(open(hb, 'rb')); sag('Bilder wie zuvor')
    else:
        ao = np.concatenate([verdeckung(B.P[i:i + 400000], B.N[i:i + 400000], Vv, Tv, 40, 1.6, ab=.02) for i in range(0, len(B.P), 400000)]); sag('Verschattung'); c, e, zz = [], [], []
        for i in range(0, len(B.P), 500000): a = FA.male_koerper(f, B.P[i:i + 500000], SCH, ao[i:i + 500000]); c.append(a[0]); e.append(a[1]); zz.append(a[2])
        c, e, zz = map(np.concatenate, (c, e, zz)); nk = B.normalkarte(zz); bilder = dict(koerper=(B.bild(c), B.bild(e), B.bild(nk))); sag('Körper bemalt'); nt = n if pc else 1024; bilder['teile'] = FA.male_tafel(nt); bilder['haut'] = FA.male_haut(n)
        for k in bilder: b = bilder[k][2]; b[..., 1] = 1 - b[..., 1]
        pickle.dump(bilder, open(hb, 'wb'))
    sag('Tafeln'); W1 = LT.gewichte(f, V1); V3, T3, N3, U3, W3, _ = spiegeln(V1, tt, (N1, 'v'), (uv, 's'), (W1, 's')); r = len(V1); sw = np.arange(LT.NB)
    for nme, i in LT.I.items():
        if nme.endswith('L') and nme[:-1] + 'R' in LT.I: sw[i] = LT.I[nme[:-1] + 'R']; sw[LT.I[nme[:-1] + 'R']] = i
    W3[r:] = W3[r:][:, sw]; netze = {}
    def dazu(name, tl, uvf):
        V, T, N, P, I_ = verbinden(tl); W = np.concatenate([LT.dicht(x) for x in tl]); ab = .012; a = verdeckung(V, N, Vv, Tv, 40, 1.2, ab=.015) if name == 'teile' else np.ones(len(V)); u = np.concatenate([uvf(x) for x in tl]); C = np.repeat((.42 + .58 * a)[:, None], 3, 1); return dict(V=V, T=T, N=N, uv=u, W=W, C=C, I=I_)
    netze['koerper'] = dict(V=V3, T=T3, N=N3, uv=U3, W=W3, C=None); teile_ = li + mi + kn; teile_ = teile_ + [x.spiegel() for x in li + kn]; netze['teile'] = dazu('teile', teile_, FA.tafel_uv); h2 = ha + [x.spiegel() for x in ha]; netze['haut'] = dazu('haut', h2, FA.haut_uv)
    unten = np.concatenate([np.full(len(x.V), x.nr) for x in h2]); netze['haut']['C'] = np.where(unten[:, None] == 1, [[1.0, .80, .66]], [[.70, .56, .58]]) * np.ones((len(unten), 3)); sag('Netze', {k: len(x['T']) for k, x in netze.items()})
    for k, x in netze.items(): x['J'], x['W'] = LT.vier(x['W'])
    pickle.dump(dict(netze=netze, bilder=bilder, schlote=LF.SCHLOTE, lid=LF.LIDACHSE), open(f'{ZW}/lava_{art}.pkl', 'wb')); sag('fertig')


if __name__ == '__main__': bauen(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else (2048 if sys.argv[1] == 'pc' else 1024))
