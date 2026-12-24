"""Schloss, Teil 3: Säulen, Bogen, Banner, Rosette, Wappen, Statue, Brunnen, Bodenplatte, Thron, Leuchter, Hof, Ruine, Portalbogen."""
from m_burg_bau import *
from m_burg_bau import _netz, _rahmen, _bogenlinie, _kipp

boden = lambda y0=0.0: (lambda s, y, t: np.stack([s, y0 + t, -y], -1))
EISF = ['#3aa8d0', '#7fe0f4', '#c8f8ff', '#ffffff']


def flachring(r0, r1, y, h=0.02, c=GOLD, stoff='metall', n=72, g=1.0, mat=None):
    """Flacher Ring auf dem Boden (Oberkante y + h) mit runder Kante."""
    w = r1 - r0; P = [(r0, y), (r0 + w * 0.15, y + h), (r1 - w * 0.15, y + h), (r1, y)] if S.art in ('voll', 'pc') else [(r0, y + h * 0.9), (r1, y + h * 0.9)]
    m = dreh(P[::-1], n, stoff, c, g, hart=30, laengs=False, band=1, hohl=False); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])
    if f[:, 1].sum() < 0: m.F = m.F[:, ::-1]
    m.N = np.where((m.N[:, 1].sum() < 0), -m.N, m.N); return m.stoff(mat) if mat else m


def flockeb(r, y, h=0.02, c='#e4f4ff', stoff='eisstein', b=0.085, aeste=2, dreh_=0): return flocke(r, h, c, 0.0, stoff, b=b, aeste=aeste).r(-90, 0, 0).r(0, dreh_, 0).t(0, y, 0)


def innen(r, y0, y1, n, c=HELL_ST[2]):
    """Innenwand eines Beckens: Zylinder, der zur Achse schaut."""
    m = dreh([(r, y0), (r, y1)], n, 'eisstein', c, hart=60, laengs=False, band=1); q = m.P * [1, 0, 1]; f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])
    if (f * q[m.F[:, 0]]).sum() > 0: m.F = m.F[:, ::-1]
    if (m.N * q).sum() > 0: m.N = -m.N
    return m


def _fernpfeiler(r, H):
    """Säule für die Ferne: Sockel, Schaft, Halsring und Deckplatte als einfarbige Felder."""
    return felder([tuple(q * r for q in z[:4]) + (z[4],) for z in ((1.5, 0, 1.5, 0.6, DUNKEL_ST[0]), (1.5, 0.6, 1.0, 1.5, HELL_ST[1]), (1.0, 1.5, 0.97, H - 1.85, STEIN[1]), (0.97, H - 1.85, 1.02, H - 1.15, NAVY_ST[1]), (1.02, H - 1.15, 1.5, H - 0.6, HELL_ST[1]), (1.5, H - 0.6, 1.5, H, DUNKEL_ST[0]), (1.5, H, 0, H, SCHNEE[2]))], je(pcf=8, qf=6), 5, 0.06)


def _stutzen(m, r, y0=None, y1=None):
    """Fernsäule kürzen: was unter y0 oder über y1 liegt, auf die Schnittebene und auf Schaftstärke ziehen."""
    y = m.P[:, 1]; k = np.zeros(len(y), bool)
    if y0 is not None: k |= y < y0; m.P[y < y0, 1] = y0
    if y1 is not None: j = y > y1; k |= j; m.P[j, 1] = y1
    q = np.hypot(m.P[:, 0], m.P[:, 2]); f = np.where(k & (q > r), r / np.maximum(q, 1e-9), 1); m.P[:, 0] *= f; m.P[:, 2] *= f; m.C[k] = m.C[~k].max(0) if (~k).any() else m.C[k]; g = np.linalg.norm(np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]), axis=1) > 1e-7; m.F, m.K = m.F[g], m.K[g]; return m


def pfeiler(h, r, seed=1, rauten=4, kopf=True, bis=None, schnee=True, fuss=True):
    """Hofsäule: achteckige Plinthe, blauer Ring, gekehlter Schaft aus Trommeln, Kelchkapitell mit Goldreifen und Rauten."""
    v = S.art == 'voll'; q8 = 8 / max(S.q, 1e-6); ob = lambda P, c: dreh(np.array(P, float) * r, q8, 'eisstein', c, 0, hart=20, laengs=False, band=1).r(0, 22.5, 0); n = 40; H = h / r; bis = bis / r if bis else H - 2.0; m = M()
    if fern(): return _fernpfeiler(r, H)
    if fuss:
        m = m + ob([(1.52, 0), (1.57, 0.05), (1.57, 0.50), (1.50, 0.57), (1.40, 0.58)] if v else [(1.56, 0), (1.56, 0.54), (1.40, 0.58)], DUNKEL_ST[0]) + ob(spline([(1.42, 0.56), (1.42, 0.72), (1.24, 0.95), (1.10, 1.25), (1.06, 1.42)], 2, (1,)) if v else [(1.42, 0.56), (1.42, 0.72), (1.06, 1.42)], HELL_ST[0]) + ringprofil(np.array([(1.02, 1.38), (1.10, 1.46), (1.10, 1.86), (1.0, 1.96)]) * r, n, NAVY_ST[0]) + goldreif(1.36 * r, 0.64 * r, 0.10 * r, 0.05 * r, n) + goldreif(1.08 * r, 1.90 * r, 0.09 * r, 0.05 * r, n)
        if schnee: m = m + schneekranz(1.38 * r, 0.71 * r, 0.12 * r, 0.10 * r, seed, 60, 0.12 * r, lueckig=0.6)
    y0, y1 = 1.9, bis; z = 3 if v else 1; kehl = (lambda th, y: 1 - 0.075 * np.abs(np.sin(6 * th)) ** 0.6) if v else None; rr = lambda y: 1.0 - 0.07 * (y - y0) / max(H - 4, 1)
    for i in range(z): a, b = y0 + (y1 - y0) * i / z, y0 + (y1 - y0) * (i + 1) / z; m = m + dreh(np.array([(rr(a) - 0.05, a), (rr(a), a + 0.04), *[(rr(t), t) for t in np.linspace(a + 0.05, b - 0.05, 9)], (rr(b), b - 0.04), (rr(b) - 0.05, b)] if v else [(rr(a), a), (rr(b), b)]) * r, 144 if v else je(pc=16 / 0.62, q=8 / 0.3), 'eisstein', STEIN[(seed + i) % 5], hart=50, laengs=True, mod=kehl, skal=1.0)
    if S.art == 'pc': m = m + sum((quader(0.16 * r, (y1 - y0) * r, 0.10 * r, 'eisstein', 0, 1, HELL_ST[2], tl=9).t(0, (y0 + y1) / 2 * r, 0.97 * r).r(0, 45 * i, 0) for i in range(8)), M())
    if not kopf: return m
    k = H; m = m + ringprofil(np.array([(0.9, k - 2.06), (1.05, k - 2.0), (1.05, k - 1.2), (0.95, k - 1.1)]) * r, n, NAVY_ST[1]) + goldreif(1.03 * r, (k - 1.95) * r, 0.10 * r, 0.05 * r, n) + goldreif(1.03 * r, (k - 1.22) * r, 0.10 * r, 0.05 * r, n)
    m = m + ob(spline([(0.98, k - 1.12), (1.02, k - 1.0), (1.18, k - 0.75), (1.45, k - 0.58), (1.55, k - 0.55)], 2) if v else [(0.98, k - 1.12), (1.52, k - 0.56)], HELL_ST[1]) + ob([(1.50, k - 0.57), (1.57, k - 0.50), (1.57, k - 0.08), (1.50, k), (0, k)] if v else [(1.56, k - 0.56), (1.56, k), (0, k)], DUNKEL_ST[2])
    if v:   # Blätter am Kelch
        for i in range(8): m = m + platte(np.array([(-0.10, 0), (0.10, 0), (0.17, 0.26), (0.0, 0.52), (-0.17, 0.26)]) * r, 0.05 * r, 0.012, 'eisstein', HELL_ST[3], unten=False).r(38, 0, 0).t(0, (k - 1.08) * r, 1.02 * r).r(0, 45 * i, 0)
    for i in range(rauten if S.art != 'q' else min(1, rauten)): m = m + raute(0.21 * r, 0.36 * r, d=0.08 * r).t(0, (k - 1.6) * r, 1.05 * r).r(0, 90 * i, 0)
    if schnee: m = m + zapfenkranz(1.48 * r, (k - 0.54) * r, 20, (0.10 * r, 0.75 * r), 0.055 * r, seed)
    return m


@modell('Saeule', 'Hofsäule', 'Schloss', 'RF_Saeule', stufen=2, ao=0.4, note='Gekehlte Säule mit Kelchkapitell, Rauten, Zapfen und Schneekissen; Rauten und Eisadern im Schaft pulsieren')
def saeule(a):
    a += pfeiler(5.18, 0.55, 2) + rundhaube(0.80, 0.13, 3, 0.03, 0.09, 40, 6).t(0, 5.17, 0); a.fest.P[:, 1] = np.minimum(a.fest.P[:, 1], 5.31); r = je(voll=0.556, pc=0.545, q=0.520)
    if nah(): a += sum((ader_rund(r, w, y0, y1, 0.035, i + 3, je(voll=12, pc=8, q=6), je(voll=13, pc=11, q=6)) for i, (w, y0, y1) in enumerate(((22.5, 1.15, 2.7), (112.5, 1.9, 3.7), (202.5, 1.2, 3.0), (292.5, 2.1, 3.6))[:: je(voll=1, pc=1, q=2)])), M()); glimmen(a, 0.10, 2, 3.0)
    sparen(a)


def bruch(m, y, seed=1, tief=0.35, achse=1):
    """Bruchkante: alles über y wird zackig nach unten gezogen."""
    P = m.P.copy(); o = P.copy(); o[:, achse] = 0; z = rauschen(o * 1.0 + 7, 5.0, seed, 3); t = np.clip((P[:, achse] - y) / 0.05, 0, 1); P[:, achse] -= t * tief * (0.5 + 0.5 * z); m.P = P; m.N = normalen(m.P, m.F, m.N); return m


def truemmer(L, seed=1, farben=STEIN):
    """Bruchsteine mit Schneekappe: L = [(x, z, Halbmaß, Drehung)]."""
    out = M()
    for i, (x, z, h, w) in enumerate(L if nah() else L[:2]): q = brocken((h * 1.2, h * 0.75, h), seed + i, 9, 9, 6, 0.25, c=farben[i % len(farben)], stoff='eisstein', skal=0.8); out = out + q.r(0, w, 0).t(x, h * 0.55, z) + (rundhaube(h * 0.72, h * 0.30, seed + i, 0.02, 0.06, 16, 4).t(x, h * 1.12, z) if nah() else M())
    return out


@modell('SaeuleBruch', 'Gebrochene Säule', 'Schloss', 'RF_SaeuleBruch', stufen=2, ao=0.35, note='Stumpf mit Eisdruse, gestürzte Trommel mit Kapitell, Trümmer im Schnee; an der Bruchstelle glimmen Kristalle und Eisadern')
def saeulebruch(a):
    r = 0.50; v = S.art == 'voll'; st = pfeiler(5.0, r, 4, kopf=False, bis=2.02) if nah() else _stutzen(pfeiler(5.0, r), r * 0.98, y1=2.02); a += st
    dk = felder([(r * 1.06, -0.06, r * 0.80, 0.10, STEIN[2]), (r * 0.80, 0.10, 0, 0.20, STEIN[2])], je(pcf=8, qf=6), 4) if fern() else dreh([(r * 0.96, -0.20), (r * 0.98, -0.02), (r * 0.80, 0.10), (r * 0.45, 0.16), (0, 0.20)], je(voll=40, pc=14 / .62, q=8 / .3), 'eisstein', STEIN[2], hart=60, laengs=False)
    if v: dk = wackel(dk, 0.05, 7, 3)
    a += dk.t(0, 2.02, 0)
    a += druse([(0, 0, 0.12, 0.44, 4), (0.16, 0.06, 0.08, 0.32, 24), (-0.14, 0.12, 0.09, 0.36, 22), (-0.05, -0.18, 0.07, 0.28, 26), (0.12, -0.16, 0.06, 0.24, 30)][:je(voll=5, pc=4, q=2, pcf=1, qf=1)], seed=4, farbe=EISF).t(0, 2.12, 0) + (rundhaube(0.40, 0.10, 6, 0.02, 0.06, 26, 4).t(0.02, 2.14, 0.0) if nah() else M())
    # gestürzte Trommel mit Kapitell
    L = (pfeiler(3.05, r, 7, rauten=1, schnee=False, fuss=False) if nah() else _stutzen(pfeiler(3.05, r), r * 0.98, y0=0.95)).t(0, -1.0, 0).r(0, 0, -90).r(0, -8, 0).r(0, 0, -3).t(0.78, 0.62, 0.72); a += L + dk.r(0, 0, 90).r(0, -8, 0).r(0, 0, 0 if nah() else -3).t(0.80 if nah() else 0.745, 0.62, 0.72)
    if nah(): a += schneelauf([(0.85, 1.06, 0.73), (1.5, 1.06, 0.81), (2.05, 1.08, 0.88)], 0.27, 0.13, 5) + schneelauf([(2.32, 1.34, 0.70), (2.34, 1.36, 0.92), (2.34, 1.34, 1.14)], 0.12, 0.10, 6) + schneelauf([(0.7, 0.04, 1.22), (1.6, 0.05, 1.32), (2.5, 0.04, 1.40)], 0.16, 0.14, 7)
    a += truemmer([(-0.45, 1.05, 0.19, 20), (0.30, 1.22, 0.15, 50), (1.3, 0.05, 0.17, 80), (-0.62, -0.62, 0.12, 10), (2.45, 0.22, 0.13, 35), (0.85, -0.42, 0.10, 65)], 5); a.fest.P[:, 1] = np.maximum(a.fest.P[:, 1], -0.10)
    if nah():
        a += sum((kristall(0.050, 0.34, je(voll=6, pc=5, q=4), 'aqua', CYAN).r(ne * np.cos(np.radians(w)), 0, -ne * np.sin(np.radians(w))).t(np.sin(np.radians(w)) * 0.27, 2.26, np.cos(np.radians(w)) * 0.27) for w, ne in ((35, 24), (170, 30), (290, 26))[:je(voll=3, pc=3, q=2)]), M()) + sum((ader_rund(r * je(voll=1.012, pc=0.99, q=0.945), w, y0, 1.99, 0.045, i + 7, je(voll=9, pc=6, q=5), je(voll=13, pc=11, q=6)) for i, (w, y0) in enumerate(((22.5, 1.15), (112.5, 1.3), (202.5, 1.05), (292.5, 1.25))[:: je(voll=1, pc=1, q=2)])), M()); glimmen(a, 0.12, 3)
    sparen(a)


@modell('Bogen', 'Spitzbogen', 'Schloss', 'RF_Bogen', stufen=2, ao=0.45, note='Freistehender Bogen auf gekehlten Pfeilern, Keilsteine mit Goldband, Fialen; der Kristall im Scheitel pulst')
def bogen_(a):
    for s in (-1, 1):
        a += pfeiler(4.20, 0.435, 5 + s).t(s * 2.255, 0, 0)
        if nah(): a += (rundhaube(0.60, 0.09, 4 + s, 0.03, 0.06, 26, 4).t(0, 4.19, 0) + kegeldach(0.20, 0.62, je(voll=7, pc=4, q=3), je(voll=14, pc=8, q=7), 9 + s, zapfen_=False, knauf=S.art == 'voll', spitze=0.035, kante=S.art != 'q', rund_=0.5).t(s * 0.24, 4.95, 0) + dreh([(0.17, 0), (0.15, 0.06), (0.14, 0.58), (0.19, 0.68)], je(voll=16, pc=8 / .62, q=5 / .3), 'eisstein', HELL_ST[2], hart=30, laengs=False, band=1).t(s * 0.24, 4.26, 0)).t(s * 2.255, 0, 0)
    if fern(): a += gewaende(3.72, 1.62, 0.56, 1.16, 9, HELL_ST, 3, 1.0).t(0, 4.15, -0.58)
    else:
        a += gewaende(3.72, 1.62, 0.56, 1.16, je(voll=17, pc=13, q=9), (*STEIN[:3], *HELL_ST[:2], DUNKEL_ST[1]), 3, 1.0).t(0, 4.15, -0.58)
        for gr in (0, 180): L = _bogenlinie(4.26, 1.90, 1.0, je(voll=16, pc=7, q=4), False); a += _rahmen(L, 0.075, 0.05, GOLD).t(0, 4.15, 0.585).r(0, gr, 0)
        L = _bogenlinie(4.78, 2.24, 1.0, je(voll=12, pc=6, q=4), False); L = L[(L[:, 0] > -1.95) & (L[:, 0] < 1.95)]; a += schneelauf(np.c_[L[:, 0], L[:, 1] + 4.10, 0 * L[:, 0]], 0.50, 0.17, 8, seg=2, enden=0.5)
        for z in (-0.42, 0.42): a += sum((zapfenreihe((x0, 4.15 + y0, z), (x1, 4.15 + y1, z), 5, (0.08, 0.5), 0.032, int(x0 * 10) + 30) for x0, y0, x1, y1 in ((-1.35, 1.12, -0.5, 1.52), (0.5, 1.52, 1.35, 1.12))), M())
    P = a.fest.P; k = (np.abs(P[:, 0]) < 0.55) & (P[:, 1] > 5.6); P[k, 2] = np.clip(P[k, 2], -0.64, 0.64); zk = 0.65   # Schlussstein nicht tiefer als früher
    for s in (0, 180): a += raute(0.23, 0.32, 'eis', '#5aa8d8', 0.08).t(0, 6.24, zk).r(0, s, 0) if nah() else M()
    a.teil(kristall(0.12, 0.42, 6, 'aqua', CYAN).s_(1, 1, 0.5).t(0, 6.24, zk + 0.06), (0, 6.24, zk + 0.06), pulst(0.10, 4)); a.fest.P[:, 1] = np.minimum(a.fest.P[:, 1], 6.92); strecken(a, 1.018); sparen(a)


@modell('Banner', 'Frostbanner', 'Schloss', 'RF_Banner', stufen=2, ao=0.2, wand=True, boden=False, note='Samtbanner mit Goldborte, gestickter Schneeflocke, Fransen und Quasten; das Tuch weht')
def banner(a):
    a += rohr([(-0.98, 4.0, 0), (0.98, 4.0, 0)], 0.045, 12, 'metall', GOLD, 1.0)
    if nah():
        for s in (-1, 1): a += dreh(spline([(0.045, 0), (0.075, 0.02), (0.045, 0.045), (0.085, 0.09), (0.05, 0.13), (0, 0.17)], 3) if S.art == 'voll' else [(0.05, 0), (0.085, 0.07), (0, 0.15)], 12, 'metall', GOLD, 1.0, hart=60).r(0, 0, -90 * s).t(s * 0.90, 4.0, 0)
        a += schneelauf([(-0.92, 4.035, 0), (0.92, 4.035, 0)], 0.055, 0.045, 3)
    W, y0 = 0.76, 3.98; nx, ny = je(voll=30, pc=12, q=6, pcf=2, qf=2), je(voll=52, pc=13, q=6, pcf=3, qf=2); lang = lambda x: 2.90 + 0.52 * (1 - np.abs(x) / W)
    z = lambda x, y: je(voll=0.045, pc=0.03, q=0.0) * np.sin(x * 9.0 + 0.6) * np.clip((y0 - y) / 1.2, 0, 1) + 0.03 * np.sin(y * 2.4)
    xs = je(voll=None, pc=(-1, -0.87, -0.85, -0.66, -0.48, -0.44, 0, 0.44, 0.48, 0.66, 0.85, 0.87, 1), q=(-1, -0.86, -0.80, 0, 0.80, 0.86, 1), pcf=(-1, 0, 1)); vs = je(voll=None, pc=(0, 0.035, 0.045, 0.14, 0.24, 0.34, 0.44, 0.54, 0.64, 0.74, 0.84, 0.935, 0.945, 1), q=(0, 0.035, 0.05, 0.35, 0.65, 0.93, 1), pcf=None)   # Spalten und Reihen an den Borten eng gesetzt, damit die Kanten scharf bleiben
    sp = lambda u, v: (u if xs is None else (np.interp(u * (len(xs) - 1), np.arange(len(xs)), xs) + 1) / 2, v if vs is None else np.interp(v * (len(vs) - 1), np.arange(len(vs)), vs))
    def fn(u, v): u, v = sp(u, v); x = (2 * u - 1) * W; y = y0 - lang(x) * v; return np.stack([x * (1 + 0.05 * v), y, z(x, y) + 0.055], -1)
    def col(u, v): u, v = sp(u, v); x = np.abs(2 * u - 1); saum = (x > je(voll=0.88, pc=0.86, q=0.83)) | (v > je(voll=0.94, pc=0.94, q=0.95)) | (v < 0.04); g_ = lin(GOLD); return np.where(saum[..., None] & (nx > 4), g_, np.where((x < 0.46)[..., None], lin(ROT), lin(ROT2))) * (0.90 + 0.16 * np.sin(x * 9))[..., None]
    t = flaeche(fn, nx / S.q, ny / S.q, 'samt', None, dick=0.022 if S.art == 'voll' else 0, col=col, minu=nx, minv=ny, skal=min(1, STREIFEN['samt'][3] / (2 * W / nx)), uvfn=lambda u, v: uv('samt', v * 3.5, u * 2 * W, 0.1, min(1, STREIFEN['samt'][3] / (2 * W / nx))))
    if fern(): t = t + flocke(0.42, 0.02, GOLD, 0.6).t(0, 2.35, 0.10)
    else:
        f = flocke(0.47, 0.028, GOLD, 1.0).t(0, 2.35, 0.012); f.P[:, 2] += z(f.P[:, 0], f.P[:, 1]) + 0.065; t = t + f
        if S.art == 'voll':
            for y in (3.45, 1.32): q = sum((raute(0.045, 0.07, d=0.014).t(x, y - (0 if y > 2 else -0.0), 0) for x in (-0.36, 0, 0.36)), M()); q.P[:, 2] += z(q.P[:, 0], q.P[:, 1]) + 0.068; t = t + q
        for s in (-1, 1):
            if S.art != 'q': L = np.array([(s * W * 1.05 * k, y0 - lang(s * W * k), 0) for k in np.linspace(1, 0.0, je(voll=16, pc=5))]); L[:, 2] = z(L[:, 0], L[:, 1]) + 0.055; t = t + rohr(L, 0.020, 7, 'seil', GOLD)
        if S.art == 'voll':
            for x in np.linspace(-0.98, 0.98, 41): X = x * W; y = y0 - lang(X); t = t + rohr([(X * 1.05, y + 0.01, z(X, y) + 0.055), (X * 1.05, y - 0.085, z(X, y) + 0.055)], lambda q: 0.009 + 0.004 * q, 5, 'seil', KORDEL)
        t = t + (quaste(0.24, 0.045).t(0, y0 - lang(0) + 0.03, z(0, 0.4) + 0.055) if S.art != 'q' else M())
    a.tuch(t, 0.10, 3, (0, 0, 1), oben=3.98)
    if nah():
        for x in np.linspace(-0.68, 0.68, je(voll=8, pc=5, q=3)): a += dreh([(0.052, -0.045), (0.066, -0.035), (0.066, 0.035), (0.052, 0.045)], je(voll=16, pc=8 / .62, q=5 / .3), 'samt', ROT2, hart=40, laengs=False).r(0, 0, 90).t(x, 4.0, 0)
        for s in (-1, 1): a.fest = a.fest + (quaste(0.42, 0.04).t(s * 0.90, 3.72, 0.02) + rohr([(s * 0.90, 3.98, 0.03), (s * 0.90, 3.70, 0.02)], 0.012, 5, 'seil', KORDEL) if S.art != 'q' else M())
    sparen(a)


@modell('Rosette', 'Rosettenfenster', 'Schloss', 'RF_Rosette', stufen=2, ao=0.2, note='Freistehendes Eisfenster: blauer Steinring mit Goldreifen, innen dreht sich die leuchtende Schneeflocke')
def rosette(a):
    n = je(voll=16, pc=16, q=12, pcf=9, qf=7); R0, R1 = 1.20, 1.405; ste = lambda m: m.r(90, 0, 0).t(0, 1.40, 0)
    if S.art == 'voll': a += sum((stein(TAU * 1.31 / n - 0.012, 0.21, 0.20, NAVY_ST[i % 4], 0.03, tl=0.10, rau=0.004).biege(lambda P: np.stack([np.sin(P[:, 0] / 1.31) * (1.303 + P[:, 1]), np.cos(P[:, 0] / 1.31) * (1.303 + P[:, 1]), P[:, 2]], 1)).r(0, 0, 360 * i / n) for i in range(n)), M()).t(0, 1.40, 0)
    else: a += ste(dreh([(R0, -0.09), (R1, -0.09), (R1, 0.09), (R0, 0.09), (R0, -0.09)], je(pc=26, q=14, pcf=9, qf=7) / S.q, 'eisstein', NAVY_ST[0], hart=30, laengs=False, band=1))
    if nah():
        for s in (-1, 1): a += ste(goldring(1.205, 0, 0.035, 0.03, 60).s_(1, 1, 1).t(0, s * 0.10, 0)); a += ste(dreh([(1.33, 0), (1.35, 0.025), (1.37, 0)] if s > 0 else [(1.37, 0), (1.35, -0.025), (1.33, 0)], 60 if S.art != 'q' else 40, 'metall', GOLD, 1.0, hart=60, laengs=False).t(0, s * 0.10, 0))
        for i in range(12 if S.art != 'q' else 6):
            for s in (0, 180) if S.art == 'voll' else (0,): a += raute(0.045, 0.07, d=0.03).t(0, 1.29, 0.10).r(0, 0, i * 360 / (12 if S.art != 'q' else 6)).r(0, s, 0).t(0, 1.40, 0)
        w = np.linspace(-1.0, 1.0, je(voll=14, pc=6, q=4)); a += schneelauf([(np.sin(x) * 1.40, 1.38 + np.cos(x) * 1.40, 0) for x in w], 0.10, 0.05, 4, seg=2); a.fest.P[:, 1] = np.minimum(a.fest.P[:, 1], 2.84)
    m = M()
    for s in (0, 180): m = m + flocke(1.04, 0.045, '#e6fbff', 0.0, 'eis', 'eis', b=0.075).r(0, s, 0)
    if nah():
        m = m + rohr([(np.sin(t) * 1.10, np.cos(t) * 1.10, 0) for t in np.linspace(0, TAU, je(voll=64, pc=24, q=14) + 1)], 0.026, je(voll=9, pc=5 / .62, q=4 / .3), 'eis', '#c8f4ff', geschlossen=True).stoff('aqua') + rohr([(np.sin(t) * 0.55, np.cos(t) * 0.55, 0) for t in np.linspace(0, TAU, je(voll=6, pc=6, q=6) + 1)], 0.022, je(voll=8, pc=4 / .62, q=3 / .3), 'metall', GOLD, 1.0, geschlossen=True)
        for i in range(6): m = m + kristall(0.055, 0.22, 6 if S.art == 'voll' else 4, 'aqua', CYAN).t(0, 0.98, 0).r(0, 0, 60 * i + 30)
        m = m + kristall(0.12, 0.30, 6, 'aqua', CYAN).r(90, 0, 0)
    a.teil(m.t(0, 1.40, 0), (0, 1.40, 0), dreht(1, (0, 0, 1))); sparen(a)


@modell('Wappen', 'Wappenschild', 'Schloss', 'RF_Wappen', stufen=2, ao=0.18, wand=True, boden=False, note='Gewölbter Schild mit Goldrand, Nieten und Schneeflocke; der Kristall darüber pulst')
def wappen(a):
    W = 0.90; oben = lambda x: 2.06 + 0.10 * (np.abs(x) / W) ** 2 - 0.04 * np.cos(x * 6) * 0; unten = lambda x: 0.20 + 1.15 * (np.abs(x) / W) ** 1.9; zz = lambda x, y: 0.20 - 0.24 * (x / W) ** 2 - 0.05 * ((y - 1.3) / 1.0) ** 2; nx, ny = je(voll=36, pc=12, q=6, pcf=4, qf=2), je(voll=30, pc=6, q=3, pcf=2, qf=1)
    def fn(u, v): x = (2 * u - 1) * W; y = unten(x) + (oben(x) - unten(x)) * v; return np.stack([x, y, zz(x, y)], -1)
    s = flaeche(fn, nx / S.q, ny / S.q, 'metall', None, dick=0.05 if nah() else 0, beid=False, col=lambda u, v: np.where((np.abs(2 * u - 1) < 0.5)[..., None], lin('#35589c'), lin('#22407c')), minu=nx, minv=ny, skal=0.6, g=0.25); a += s
    t = np.linspace(-1, 1, je(voll=28, pc=10, q=6, pcf=4, qf=3)); ru = [(x * W, unten(x * W)) for x in t]; ro = [(x * W, oben(x * W)) for x in t[::-1]]
    for L in (ru, ro): a += rohr([(x, y, zz(x, y) + 0.01) for x, y in L], 0.045, je(voll=9, pc=5 / .62, q=4 / .3, pcf=3 / .14, qf=3 / .12) if nah() else 3, 'metall', GOLD, 1.0)
    for sx in (-1, 1): a += rohr([(sx * W, unten(W), zz(W, unten(W)) + 0.01), (sx * W, oben(W), zz(W, 2.1) + 0.01)], 0.045, je(voll=9, pc=5 / .62, q=4 / .3), 'metall', GOLD, 1.0) if nah() else M()
    f = flocke(0.56, 0.04, GOLD, 1.0); f.P = f.P + [0, 1.28, 0]; f.P[:, 2] += zz(f.P[:, 0], f.P[:, 1]) + 0.02; a += f
    if S.art in ('voll', 'pc'):
        for i, x in enumerate(np.linspace(-0.9, 0.9, je(voll=13, pc=5))):
            for g_ in (lambda q: unten(q) + 0.10, lambda q: oben(q) - 0.10): X = x * W * 0.93; y = g_(X); a += niete(0.028).t(X, y, zz(X, y) + 0.03) if S.art == 'voll' else raute(0.03, 0.04, d=0.02).t(X, y, zz(X, y) + 0.03)
    if S.art == 'voll':
        for sx in (-1, 1): a += schnecke(0.13, 1.5, 0.02, spiegel=sx > 0).t(sx * 0.46, 1.86, zz(0.46, 1.86) + 0.04) + kasten(0.10, 0.5, 0.18, EISEN, 'metall').t(sx * 0.45, 1.45, -0.05)
    if nah(): a += schneelauf([(x * W, oben(x * W) + 0.035, zz(x * W, 2.1)) for x in np.linspace(-0.98, 0.98, je(voll=9, pc=5, q=3))], 0.075, 0.07, 5, seg=2) + zapfenreihe((-0.62, 0.70, 0.08), (-0.10, 0.26, 0.17), 4, (0.05, 0.16), 0.016, 3) + (platte(raute2d(0.15, 0.21), 0.05, 0.01 if S.art == 'voll' else 0, 'metall', GOLD, 1.0, unten=False).t(0, 1.98, 0.20) if S.art != 'q' else M())
    a.teil(kristall(0.085, 0.27, 6, 'aqua', CYAN).t(0, 1.98, 0.28), (0, 1.98, 0.28), pulst(0.09, 4)); a.fest.P[:, 1] = np.clip(a.fest.P[:, 1], 0.10, 2.24); sparen(a)


@modell('Statue', 'Wächterstatue', 'Schloss', 'RF_Statue', stufen=2, ao=0.4, note='Eisritter aus Stein und Eis auf rundem Sockel: Faltenrock, Schuppenpanzer, Umhang, Flügelhelm, Schwert aus klarem Eis; Visier und Knauf glimmen')
def statue(a):
    v = S.art == 'voll'; n = 44; rp = ringprofil
    if fern():   # Ritter aus einfarbigen Feldern: Sockel, Umhang hinten, Rock vorn, Helm, Schultern, Schwert
        a += felder([(0.86, 0, 0.86, 0.20, HELL_ST[1]), (0.86, 0.20, 0.56, 0.52, NAVY_ST[1]), (0.56, 0.52, 0.70, 0.90, NAVY_ST[1]), (0.70, 0.90, 0.50, 0.94, SCHNEE[2]), (0.62, 0.90, 0.42, 2.92, lambda w: STEIN[3] if np.cos(w) > 0.4 else '#355f9c'), (0.42, 2.92, 0.16, 3.12, DUNKEL_ST[3]), (0.20, 3.06, 0.28, 3.55, NAVY_ST[2]), (0.28, 3.55, 0, 3.94, NAVY_ST[2])], je(pcf=8, qf=6), 4, 0.05, np.pi / je(pcf=8, qf=6)) + quader(1.36, 0.30, 0.40, 'eisstein', 0, 0, HELL_ST[0], tl=9).t(0, 2.80, 0) + quader(0.13, 1.7, 0.05, 'eis', 0, 1, '#bdf0ff', tl=9).t(0, 1.55, 0.60) + flach(0.27, 0.46, 0.275, HELL_ST[0], y=3.12)
        for s in (-1, 1): a += eiskristall(0.075, 0.62, 7, 3, farbe=EISF).r(-14, 0, -s * 18).t(s * 0.23, 3.48, -0.02)
    else:
        a += rp([(0.82, 0), (0.86, 0.03), (0.86, 0.17), (0.82, 0.21), (0.74, 0.22)] if v else [(0.86, 0), (0.86, 0.18), (0.74, 0.22)], n, HELL_ST[1]) + rp(spline([(0.76, 0.20), (0.76, 0.27), (0.62, 0.40), (0.56, 0.58), (0.58, 0.70), (0.66, 0.76)], 2, (1,)) if v else [(0.76, 0.2), (0.56, 0.55), (0.66, 0.76)], n, NAVY_ST[1]) + rp([(0.66, 0.74), (0.70, 0.78), (0.70, 0.88), (0.64, 0.92), (0, 0.93)] if v else [(0.66, 0.74), (0.70, 0.80), (0.68, 0.91), (0, 0.93)], n, HELL_ST[0]) + goldreif(0.75, 0.235, 0.04, 0.025, n) + goldreif(0.66, 0.735, 0.04, 0.025, n) + schneekranz(0.78, 0.20, 0.07, 0.05, 3, 50, 0.05, lueckig=0.5) + schneekranz(0.60, 0.915, 0.10, 0.06, 4, 50, 0.07, lueckig=0.3) + zapfenkranz(0.68, 0.77, 16, (0.05, 0.24), 0.022, 5)
        if v: a += sum((flocke(0.085, 0.012, GOLD, aeste=1).t(0, 0.49, 0.575).r(0, 45 * i + 22.5, 0) for i in range(8)), M())
        # Rock mit Falten, Gürtel, Harnisch
        a += dreh(spline([(0.53, 0.92), (0.50, 1.1), (0.40, 1.6), (0.315, 2.02), (0.30, 2.10)], 6) if v else [(0.53, 0.92), (0.40, 1.6), (0.30, 2.10)], je(voll=96, pc=16 / .62, q=9 / .3), 'eisstein', STEIN[3], hart=70, laengs=True, mod=(lambda th, y: 1 + 0.075 * np.sin(12 * th + 1.5 * np.sin(y * 3)) * np.clip((2.1 - y) / 0.9, 0, 1)) if v else None) + goldreif(0.50, 0.975, 0.06, 0.03, n) + goldreif(0.30, 2.10, 0.08, 0.04, n) + raute(0.07, 0.10, d=0.04).t(0, 2.10, 0.33)
        a += dreh(spline([(0.29, 2.12), (0.33, 2.28), (0.44, 2.62), (0.43, 2.86), (0.27, 3.04), (0.17, 3.10)], 4) if v else [(0.29, 2.12), (0.44, 2.65), (0.40, 2.90), (0.17, 3.10)], je(voll=48, pc=12 / .62, q=8 / .3), 'eisstein', DUNKEL_ST[3], hart=70, laengs=False, band=1).s_(1.12, 1, 0.82)
        if v:   # Schuppen
            for j in range(5):
                for i in range(18): w = 360 * (i + 0.5 * (j % 2)) / 18; y = 2.28 + j * 0.115; r = float(np.interp(y, [2.12, 2.28, 2.62, 2.86], [0.29, 0.33, 0.44, 0.43])); a += platte(np.array([(-0.062, 0.02), (-0.058, -0.06), (0, -0.115), (0.058, -0.06), (0.062, 0.02)]) * r / 0.40, 0.022, 0.006, 'eisstein', HELL_ST[(i + j) % 4], unten=False).r(-8, 0, 0).t(0, y + 0.02, r - 0.004).r(0, w, 0).s_(1.12, 1, 0.82)
        else: a += platte([(-0.26, 2.85), (-0.12, 2.25), (0.12, 2.25), (0.26, 2.85)], 0.05, 0, 'eisstein', HELL_ST[0], unten=False).t(0, 0, 0.35)
        # Umhang
        def um(p, q): w = (p - 0.5) * 2.7; r = 0.50 + 0.26 * q ** 0.8 + (0.045 * np.sin(p * 40) * q if v else 0); y = 2.96 - 1.92 * q; return np.stack([np.sin(w) * r * 1.02, y, -np.cos(w) * r * 0.86 + 0.10 * (1 - q)], -1)
        a += flaeche(um, je(voll=56, pc=8, q=5) / S.q, je(voll=16, pc=4, q=2) / S.q, 'samt', None, dick=0.03 if v else 0, col=lambda p, q: np.where((q > 0.93)[..., None] & v, lin(GOLD), lin('#4a7cc8') * (0.75 + 0.35 * (1 - q))[..., None]), minu=je(voll=56, pc=8, q=5), minv=je(voll=16, pc=4, q=2), skal=0.5) + schneelauf([(np.sin(w) * 0.50, 2.965, -np.cos(w) * 0.43 + 0.08) for w in np.linspace(-1.2, 1.2, je(voll=9, pc=5, q=3))], 0.09, 0.07, 6, seg=2)
        for s in (-1, 1):   # Schultern, Arme, Handschuhe
            for j in range(3 if v else 1): a += dreh([(0, 0.17), (0.10, 0.155), (0.19, 0.09), (0.235, -0.02), (0.225, -0.05), (0.20, -0.04)] if S.art != 'q' else [(0, 0.17), (0.17, 0.10), (0.235, -0.04)], je(voll=26, pc=10 / .62, q=6 / .3), 'eisstein', (HELL_ST[0], STEIN[1], HELL_ST[2])[j], hart=50, laengs=False).s_(1.0 - 0.05 * j, 0.9, 1.0 - 0.05 * j).r(0, 0, -s * (22 + 20 * j)).t(s * (0.50 + 0.055 * j), 2.86 - 0.115 * j, 0.02)
            A = [(s * 0.55, 2.72, 0.04), (s * 0.62, 2.48, 0.16), (s * 0.40, 2.30, 0.42), (s * 0.10, 2.32, 0.55)]; a += rohr(spline(A, je(voll=6, pc=2, q=1)), lambda t: 0.115 - 0.03 * t, je(voll=16, pc=7 / .62, q=5 / .3), 'eisstein', DUNKEL_ST[3]); a += dreh([(0.09, 0), (0.135, 0.02), (0.15, 0.16), (0.12, 0.18)] if S.art != 'q' else [(0.1, 0), (0.14, 0.17)], je(voll=20, pc=8 / .62, q=5 / .3), 'eisstein', HELL_ST[1], hart=40, laengs=False).r(0, 0, s * 72).r(0, s * 28, 0).t(s * 0.24, 2.27, 0.50)
            if v: a += goldring(0.145, 0, 0.03, 0.015, 24).r(0, 0, s * 72).r(0, s * 28, 0).t(s * 0.39, 2.31, 0.42) + sum((kugel(0.045, 12, 'eisstein', HELL_ST[2], sy=1).s_(1, 0.75, 1.25).t(s * 0.06, 2.22 + 0.06 * k, 0.62) for k in range(4)), M()) + raute(0.05, 0.08, d=0.03).t(s * 0.50, 2.90, 0.235)
            # Flügel am Helm
            if S.art != 'q': a += sum((eiskristall(0.055 - 0.008 * k, 0.62 - 0.13 * k, 7 + k, 5, farbe=EISF).r(-14 - 8 * k, 0, -s * (16 + 17 * k)).t(s * (0.23 + 0.01 * k), 3.52 - 0.07 * k, -0.02 - 0.03 * k) for k in range(je(voll=4, pc=2))), M())
            else: a += eiskristall(0.075, 0.62, 7, farbe=EISF).r(-14, 0, -s * 18).t(s * 0.23, 3.52, -0.02)
        a += dreh(spline([(0.16, 3.02), (0.20, 3.08), (0.255, 3.22), (0.275, 3.45), (0.25, 3.66), (0.15, 3.84), (0, 3.92)], 4) if v else [(0.17, 3.02), (0.27, 3.30), (0.26, 3.62), (0, 3.92)], je(voll=40, pc=11 / .62, q=7 / .3), 'eisstein', NAVY_ST[2], hart=70, laengs=False, band=1).s_(1, 1, 1.08) + (rohr([(0, 3.47 + 0.47 * np.cos(w), 0.31 * np.sin(w)) for w in np.linspace(-1.1, 1.25, 12)], 0.03, 7, 'metall', GOLD, 1.0) if S.art != 'q' else M())
        a += platte([(-0.20, 3.58), (-0.17, 3.24), (0, 3.08), (0.17, 3.24), (0.20, 3.58), (0, 3.64)], 0.07, 0.015 if v else 0, 'eisstein', HELL_ST[0], unten=False).t(0, 0, 0.235) + platte(raute2d(0.10, 0.16), 0.05, 0.01 if v else 0, 'metall', GOLD, 1.0, unten=False).t(0, 3.70, 0.25)
        # Schwert, Spitze auf dem Sockel
        a += platte([(-0.075, 0.18), (0, 0), (0.075, 0.18), (0.085, 1.22), (-0.085, 1.22)], 0.05, 0.022 if v else 0, 'eis', '#d4f8ff').stoff('eis').t(0, 0.94, 0.585) + kasten(0.60, 0.085, 0.10, GOLD, 'metall').t(0, 2.17, 0.61) + rohr([(0, 2.18, 0.61), (0, 2.56, 0.61)], 0.034, 8, 'leder', '#5a3c34')
        if v: a += sum((kugel(0.05, 12, 'metall', GOLD, 1.0).t(s * 0.30, 2.17, 0.61) for s in (-1, 1)), M()) + rohr([(0.036 * np.cos(t), 2.22 + t * 0.012, 0.61 + 0.036 * np.sin(t)) for t in np.linspace(0, 26, 90)], 0.007, 5, 'metall', GOLD, 1.0)
        a += rundhaube(0.20, 0.09, 8, 0.01, 0.05, 20, 4).t(0, 3.84, -0.03) + sum((rundhaube(0.17, 0.08, 9 + s, 0.01, 0.05, 18, 4).t(s * 0.52, 3.01, 0.02) for s in (-1, 1)), M())
    gl = platte([(-0.13, 0), (0, -0.035), (0.13, 0), (0.12, 0.045), (0, 0.015), (-0.12, 0.045)], 0.03, 0, 'metall', CYAN, unten=False).stoff('aqua').t(0, 3.43, 0.30) + kristall(0.055, 0.17, 6, 'aqua', CYAN).t(0, 2.64, 0.61) + kristall(0.055, 0.19, 6, 'aqua', CYAN).t(0, 3.70, 0.31)
    a.teil(gl, (0, 3.3, 0.40), pulst(0.035, 3)); strecken(a, 1.027); sparen(a)


@modell('Brunnen', 'Gefrorener Brunnen', 'Schloss', 'RF_Brunnen', stufen=2, ao=0.4, note='Mitten im Sprung gefroren: gewölbte Eisstrahlen mit Zapfen, Becken aus Keilsteinen mit Eisfläche (kein flüssiges Wasser); der Runenkristall schwebt und dreht sich', misch=1)
def brunnen(a):
    v = S.art == 'voll'; n = 60
    if fern(): a += felder([(1.98, 0, 1.98, 0.14, DUNKEL_ST[0]), (1.98, 0.14, 1.66, 0.20, SCHNEE[2]), (1.66, 0.20, 1.40, 0.50, NAVY_ST[1]), (1.40, 0.50, 1.80, 0.72, NAVY_ST[1]), (1.80, 0.72, 1.80, 0.95, HELL_ST[1]), (1.80, 0.95, 1.58, 0.95, SCHNEE[2]), (1.58, 0.95, 1.56, 0.78, HELL_ST[1]), (0.30, 0.80, 0.24, 1.90, STEIN[1]), (0.24, 1.90, 0.62, 2.30, HELL_ST[1]), (0.62, 2.30, 0.62, 2.42, NAVY_ST[1]), (0.62, 2.42, 0, 2.44, SCHNEE[2])], je(pcf=10, qf=7), 6, 0.05)
    else:
        a += ringprofil(spline([(1.92, 0), (1.985, 0.03), (1.985, 0.12), (1.93, 0.16), (1.60, 0.17)], 1) if v else [(1.98, 0), (1.98, 0.14), (1.60, 0.17)], n, DUNKEL_ST[0]) + ringprofil(spline([(1.70, 0.16), (1.70, 0.24), (1.60, 0.30), (1.46, 0.40), (1.42, 0.55), (1.50, 0.66), (1.62, 0.72)], 3, (1,)) if v else [(1.70, 0.16), (1.44, 0.45), (1.62, 0.72)], n, NAVY_ST[1]) + goldreif(1.69, 0.20, 0.05, 0.03, n) + goldreif(1.46, 0.60, 0.05, 0.05, n)
        L = TAU * 1.76; a += steinhaut(rund(1.76, 0.70), L, 0.24, 1, je(voll=0.55, pc=0.8, q=1.1), 4, HELL_ST, umlauf=True, vor=0.02, zelle=0.14, hinten=False) + dreh([(1.77, 0.93), (1.74, 0.965), (1.60, 0.965), (1.57, 0.94), (1.56, 0.70)] if v else [(1.78, 0.94), (1.58, 0.95), (1.56, 0.70)], n, 'eisstein', HELL_ST[0], hart=35, laengs=False, band=1) + ringprofil([(1.60, 0.70), (1.77, 0.70)], n, NAVY_ST[2]) + innen(1.572, 0.70, 0.95, n)
        a += schneekranz(1.675, 0.945, 0.105, 0.085, 5, 90, 0.09, lueckig=0.25) + schneekranz(1.82, 0.15, 0.15, 0.07, 6, 90, 0.05, lueckig=0.5) + zapfenkranz(1.75, 0.71, 34, (0.05, 0.30), 0.026, 6)
        if v: a += sum(((raute(0.06, 0.09, d=0.02) if i % 2 else flocke(0.09, 0.014, GOLD, aeste=1)).t(0, 0.50, 1.44).r(0, 360 * i / 16, 0) for i in range(16)), M())
        # Eisfläche: am Rand hochgezogen, um die Einschläge aufgewölbt
        nr, nw = je(voll=16, pc=5, q=2), je(voll=72, pc=22, q=12); w_ = np.linspace(0, TAU, nw + 1); rr = np.linspace(0.18, 1.585, nr + 1); W_, R_ = np.meshgrid(w_, rr, indexing='ij'); Y_ = 0.80 + 0.05 * np.clip((R_ - 1.45) / 0.13, 0, 1) ** 2 + 0.10 * np.exp(-((R_ - 1.24) / 0.10) ** 2) * np.clip(np.cos(8 * W_), 0, 1) ** 3 + 0.012 * np.sin(5 * W_ + 9 * R_); e = nach_oben(_netz(np.stack([np.sin(W_) * R_, Y_, np.cos(W_) * R_], -1), nw + 1, nr + 1, 'eis', TAU, 1.4, zu=True)); e.C = np.clip(rampe(EISB, 0.30 + 1.9 * (e.P[:, 1] - 0.79) / 0.15 * 0.5 + 0.10 * np.sin(9 * e.P[:, 0]) * np.cos(8 * e.P[:, 2])), 0, 1); a += e.stoff('eis')
        a += pfeiler(1.62, 0.24, 8, rauten=4, schnee=False).t(0, 0.66, 0) + dreh(spline([(0.20, 2.20), (0.40, 2.22), (0.60, 2.32), (0.64, 2.42), (0.60, 2.45), (0.50, 2.38), (0, 2.34)], 3, (3,)) if v else [(0.20, 2.20), (0.62, 2.34), (0.62, 2.44), (0, 2.38)], je(voll=48, pc=14 / .62, q=9 / .3), 'eisstein', HELL_ST[2], hart=50, laengs=False, band=1) + goldreif(0.605, 2.385, 0.035, 0.03, 40) + zapfenkranz(0.60, 2.33, 26, (0.12, 0.50), 0.03, 9)
        a += rundhaube(0.52, 0.06, 4, 0.02, 0.02, 30, 4).t(0, 2.40, 0)
    # gefrorene Strahlen
    for i in range(je(voll=8, pc=8, q=8, pcf=6, qf=4)):
        A = np.array([(0, 2.40, 0.48), (0, 2.50, 0.66), (0, 2.40, 0.86), (0, 1.95, 1.06), (0, 1.30, 1.19), (0, 0.80, 1.25)]); A[:, 0] += 0.03 * np.sin(np.arange(6) * 2.0 + i); k = je(voll=0, pc=0, q=1, pcf=2, qf=2); A = A if k == 0 else A[[0, 2, 3, 5]] if k == 1 else A[[1, 3, 5]]; ph = i * 1.7
        m = rohr(spline(A, je(voll=7, pc=2, q=1)), (lambda t: (0.050 + 0.035 * t ** 1.5) * (1 + 0.16 * np.sin(t * 34 + ph)) + 0.05 * np.clip((t - 0.93) / 0.07, 0, 1)) if v else lambda t: 0.05 + 0.045 * t, je(voll=12, pc=6 / .62, q=4 / .3, pcf=3 / .14, qf=3 / .12), 'eis', None, skal=0.9); m.C = np.clip(rampe(EISB, 0.42 + 0.35 * np.clip((m.P[:, 1] - 0.8) / 1.7, 0, 1) + 0.12 * m.N[:, 1] + 0.08 * np.sin(m.P[:, 1] * 21 + ph)), 0, 1); q = m.stoff('eis')
        if S.art in ('voll', 'pc'): q = q + sum((zapfen(l * (0.8 + 0.4 * np.sin(i + j)), 0.028, i * 9 + j).t(0, y, z) for j, (y, z, l) in enumerate(((2.36, 0.88, 0.42), (2.12, 0.98, 0.34), (1.86, 1.08, 0.26), (1.55, 1.14, 0.20))[:4 if v else 2])), M())
        if v: q = q + sum((eiskristall(0.035, 0.16, i * 7 + j, 5, farbe=EISF).mat(_kipp(np.pi / 2 - w, 40)).t(np.sin(w) * 0.10, 0.80, 1.25 + np.cos(w) * 0.10) for j, w in enumerate((0.3, 1.7, 2.9, 4.2, 5.4))), M())
        a += q.r(0, 360 * i / je(voll=8, pc=8, q=8, pcf=6, qf=4), 0)
    if fern(): e = nach_oben(dreh([(1.57, 0.86), (0, 0.86)], je(pcf=10, qf=7) / S.q, 'eis', '#a8def4', hart=180, laengs=False)); e.N = np.abs(e.N); a += e.stoff('eis')
    o = kristall(0.27, 1.02, 6 if v else 5, 'aqua', CYAN) + sum((kristall(0.045, 0.18, 6 if v else 4, 'aqua', CYAN).t(np.sin(w) * 0.40, 0.12 * np.cos(2 * w), np.cos(w) * 0.40) for w in np.arange(5) * TAU / 5), M()) if nah() else kristall(0.27, 1.02, 4, 'aqua', CYAN); a.teil(o.t(0, 3.05, 0), (0, 3.05, 0), dreht(1, (0, 1, 0), bob=0.035, bob_c=2)); sparen(a)


@modell('Bodenplatte', 'Runenplatte', 'Schloss', 'RF_Bodenplatte', stufen=2, ao=0.12, note='Mosaik 4 × 4 m: blaue Platten, Goldreif, leuchtender Runenring, eingelegte Schneeflocke; der Runenring glimmt in Bögen')
def bodenplatte(a):
    W = 4.05; v = S.art == 'voll'
    if fern(): a += quader(W, 0.10, W, 'eisstein', 0, 0, NAVY_ST[1], tl=9, skal=0.06).t(0, 0.05, 0) + flockeb(1.52, 0.10, 0.02, aeste=1) + flachring(1.80, 1.92, 0.10, 0.02, GOLD, n=je(pcf=12, qf=9) / S.q); return
    a += steinhaut(boden(0.075), W, W, 6, je(voll=0.68, pc=1.0, q=1.35), 5, NAVY_ST, fuge=0.014 if v else 0.0, fase=0.012, vor=0.008, tiefe=0.03, zelle=0.17, rau=0.004, versatz=0.0, moertel='#1c2f5c').t(0, 0, W / 2) if S.art != 'q' else quader(W, 0.08, W, 'eisstein', 0, 0, NAVY_ST[1], tl=1.01, skal=0.25).t(0, 0.042, 0)
    for i in range(4): a += quader(W, 0.075, 0.03, 'eisstein', 0, 0, DUNKEL_ST[2], tl=9).t(0, 0.0375, W / 2 - 0.015).r(0, 90 * i, 0)
    a += flachring(1.80, 1.92, 0.07, 0.045, GOLD, n=96) + (flachring(1.61, 1.80, 0.07, 0.022, HELL_ST[1], 'eisstein', 96, 0) + flachring(0.62, 0.655, 0.07, 0.03, GOLD2, n=60) if S.art != 'q' else M())
    a += flockeb(1.52, 0.078, 0.036, '#eef8ff', b=0.075, aeste=2 if S.art != 'q' else 1)
    if v: a += flockeb(0.80, 0.09, 0.028, '#a8dcf4', b=0.05, aeste=1, dreh_=30)
    k = je(voll=24, pc=12, q=6)
    for i in range(k): a += (platte(raute2d(0.055, 0.085), 0.016, 0.004 if v else 0, 'metall' if i % 2 else 'eisstein', CYAN if i % 2 else '#c8f2ff', unten=False).stoff('aqua' if i % 2 else 'atlas')).r(-90, 0, 0).t(0, 0.092, 1.705).r(0, 360 * i / k, 0)
    if S.art != 'q':
        for i in range(4):
            a += (quader(0.98, 0.012, 0.035, 'metall', 0, 0, GOLD, g=1.0, tl=9, bs=1).r(0, 45, 0).t(1.62, 0.09, 1.62) + (quader(0.62, 0.012, 0.022, 'metall', 0, 0, GOLD2, g=1.0, tl=9, bs=1).r(0, 45, 0).t(1.74, 0.09, 1.74) + flockeb(0.15, 0.085, 0.012, '#d4ecff', aeste=1).t(1.84, 0, 1.84) if v else M())).r(0, 90 * i, 0)
    if v: a += sum((schneestreu([(x, 0.085, z)], 0.10, i, 0.22) for i, (x, z) in enumerate(((-1.93, -1.90), (1.94, -1.88), (-1.9, 1.95), (1.95, 1.2)))), M())
    glimmen(a, 0.16, 3); k = je(voll=12, pc=12, q=6)   # Runenring: Bögen zwischen Goldstiften, jeder pulst für sich
    for i in range(k):
        w = np.linspace(TAU * i / k + 0.012, TAU * (i + 1) / k - 0.012, je(voll=9, pc=5, q=5)); pr = [(1.546, 0.07), (1.556, 0.104), (1.606, 0.104), (1.616, 0.07)] if S.art != 'q' else [(1.552, 0.101), (1.618, 0.101)]; P = np.stack([np.stack([np.sin(w) * r, 0 * w + y, np.cos(w) * r], -1) for r, y in pr], 1); m = nach_oben(_netz(P, len(w), len(pr), 'metall', 0.8, 0.05)).stoff('aqua').f(CYAN); mi = TAU * (i + 0.5) / k; a.teil(m, (np.sin(mi) * 1.57, 0.085, np.cos(mi) * 1.57), pulst(0.055, 2 + i % 3, sy=0.0, ph=round(i / k, 3)))
        a += platte(raute2d(0.030, 0.050), 0.040, 0.006 if v else 0, 'metall', GOLD, 1.0, unten=False).r(-90, 0, 0).t(0, 0.075, 1.594).r(0, 360 * i / k, 0)
    a.fest.P[:, 1] = np.minimum(a.fest.P[:, 1], 0.142); sparen(a)


@modell('Thron', 'Eisthron', 'Schloss', 'RF_Thron', stufen=2, ao=0.45, note='Thron des Frostkolosses: drei Stufen, Samtpolster, Goldlehnen, Fächer aus Eiskristallen; das Runenherz schwebt im Strahlenkranz')
def thron(a):
    v = S.art == 'voll'
    for i, (w, h0, h1, d, c) in enumerate(((5.36, 0.0, 0.26, 3.20, DUNKEL_ST[0]), (4.80, 0.26, 0.52, 2.94, HELL_ST[1]), (4.10, 0.52, 0.80, 2.70, NAVY_ST[1]))):
        n = je(voll=6 - i, pc=1, q=1, pcf=1, qf=1)
        for k in range(n): a += kasten(w / n - 0.012 * v, h1 - h0 - (0.008 if v else 0), d, c if not v else {0: DUNKEL_ST, 1: HELL_ST, 2: NAVY_ST}[i][k % 4], f=0.03).t((k + 0.5) * w / n - w / 2, (h0 + h1) / 2, 0)
        if nah() and S.art != 'q': a += goldleiste(w, 0.045, 0.03).t(0, h1 - 0.05, d / 2 + 0.008) + sum((schneelauf([(s * (w / 2 - 0.10), h1, -d / 2 + 0.2), (s * (w / 2 - 0.12), h1, d / 2 - 0.25)], 0.13, 0.10, i * 2 + s + 1) for s in (-1, 1)), M())
    a += kasten(3.0, 0.80, 2.2, DUNKEL_ST[3], f=0.04).t(0, 1.20, 0.0) + kasten(3.08, 0.14, 2.28, HELL_ST[2], f=0.03).t(0, 1.62, 0)
    if S.art == 'voll': a += sum((stein(0.44, 0.44, 0.05, NAVY_ST[i % 4], 0.03).t(-1.05 + 0.525 * i, 1.20, 1.11) + (flocke(0.15, 0.02, GOLD, aeste=1) if i % 2 == 0 else raute(0.07, 0.11, d=0.03)).t(-1.05 + 0.525 * i, 1.20, 1.14) for i in range(5)), M())
    a += (kissen(2.30, 1.90, 0.26, 'samt', '#b02444', 26, naht=GOLD).r(-90, 0, 0) if nah() else quader(2.3, 0.2, 1.9, 'samt', 0, 0, '#b02444', tl=9, skal=0.05)).t(0, 1.80, 0.10)
    # Lehnen
    for s in (-1, 1):
        a += kasten(0.50, 0.95, 2.05, NAVY_ST[1], f=0.04).t(s * 1.47, 1.72, 0.08) + kasten(0.62, 0.17, 2.36, GOLD, 'metall', f=0.04).t(s * 1.47, 2.28, 0.10)
        if nah(): a += raute(0.17, 0.27, d=0.07).t(s * 1.47, 1.80, 1.11) + (rohr([(s * 1.47 - 0.31, 2.28, 1.24), (s * 1.47 + 0.31, 2.28, 1.24)], 0.125, 14, 'metall', GOLD, 1.0) + schneelauf([(s * 1.47, 2.37, -0.9), (s * 1.49, 2.37, 0.5)], 0.22, 0.10, 5 + s) if S.art != 'q' else M())
        if v: a += sum((kugel(0.05, 10, 'metall', GOLD2, 1.0).t(s * 1.725, 2.05, z) + raute(0.06, 0.10, d=0.03).r(0, 90 * s, 0).t(s * 1.725, 1.70, z) for z in (-0.7, -0.3, 0.1, 0.5, 0.9)), M()) + kissen(1.6, 0.40, 0.12, 'samt', '#8c1c38', 14).r(-90, 0, 0).r(0, 90, 0).t(s * 1.47, 2.40, 0.05)
    # Rückenlehne: gekehlte Tafeln
    R = platte([(-1.16, 1.6), (1.16, 1.6), (1.16, 4.5), (0.95, 5.05), (0, 5.55), (-0.95, 5.05), (-1.16, 4.5)], 0.34, 0.05 if v else 0, 'eisstein', NAVY_ST[1], skal=0.08).t(0, 0, -0.80); a += R
    if nah():
        for i, x in enumerate((-0.88, -0.44, 0, 0.44, 0.88)):
            h = 2.75 + 0.45 * (1 - abs(x)); a += kasten(0.30, h, 0.12, NAVY_ST[2 if i % 2 else 3], f=0.035).t(x, 1.85 + h / 2, -0.42)
            if S.art != 'q': a += quader(0.035, h - 0.1, 0.05, 'metall', 0.01 if v else 0, 1, GOLD, g=1.0, tl=2, bs=1).t(x + 0.22, 1.85 + h / 2, -0.42) if i < 4 else M()
        L = [(-1.16, 1.75), (-1.16, 4.5), (-0.95, 5.05), (0, 5.55), (0.95, 5.05), (1.16, 4.5), (1.16, 1.75)]; a += rohr([(x, y, -0.42) for x, y in L], 0.065, je(voll=10, pc=5 / .62, q=4 / .3), 'metall', GOLD, 1.0) + schneelauf([(x * 0.98, y + 0.05, -0.60) for x, y in L[1:-1]], 0.18, 0.13, 7, seg=2)
        if v: a += kissen(1.7, 1.45, 0.16, 'samt', '#b02444', 22, naht=GOLD).t(0, 2.75, -0.33) + flocke(0.42, 0.03, GOLD, 1.0).t(0, 2.75, -0.245)
    # Kristallfächer
    for s in (-1, 1):
        for k, (x, y, z, r, h, w) in enumerate(((0.55, 4.6, -0.95, 0.20, 2.20, 6), (0.98, 3.5, -0.95, 0.24, 2.65, 11), (1.36, 2.2, -0.98, 0.27, 2.75, 13), (1.70, 0.75, -1.05, 0.28, 3.0, 15), (2.0, 0.45, -1.15, 0.20, 1.55, 24), (1.85, 0.45, -0.72, 0.13, 1.0, 26))[:je(voll=6, pc=5, q=4, pcf=3, qf=2)]): a += eiskristall(r, h, 11 + k * 2 + (s > 0), farbe=EISF).r(-3, 0, -s * w).t(s * x, y, z)
    a += eiskristall(0.27, 2.55, 40, farbe=EISF).t(0, 4.83, -0.95) + (zapfenreihe((-1.3, 1.56, 1.15), (1.3, 1.56, 1.15), 20, (0.05, 0.28), 0.028, 9) if nah() else M())
    # Strahlenkranz und Runenherz
    n = je(voll=72, pc=26, q=14, pcf=9, qf=7) / S.q; a += dreh([(1.27, -0.03), (1.30, 0.04), (1.35, 0.04), (1.38, -0.03), (1.27, -0.03)] if v else [(1.27, -0.03), (1.325, 0.05), (1.38, -0.03), (1.27, -0.03)], n, 'metall', GOLD, 1.0, hart=40, laengs=False).r(90, 0, 0).t(0, 4.72, -0.30)
    if nah(): a += dreh([(1.10, 0), (1.12, 0.025), (1.14, 0)], n, 'metall', CYAN, hart=60, laengs=False).stoff('aqua').r(90, 0, 0).t(0, 4.72, -0.30) + sum(((raute(0.05, 0.10, d=0.04) if S.art != 'q' else kristall(0.05, 0.2, 4)).t(0, 1.21, 0).r(0, 0, 30 * i) for i in range(12)), M()).t(0, 4.72, -0.30)
    a.teil(kristall(0.50, 1.86, 6, 'aqua', CYAN).s_(1, 1, 0.85).t(0, 4.72, -0.02), (0, 4.72, -0.02), dreht(1, (0, 1, 0), bob=0.05, bob_c=2)); a.fest.P[:, 1] = np.maximum(a.fest.P[:, 1], 0); sparen(a)


@modell('Kandelaber', 'Goldkandelaber', 'Schloss', 'RF_Kandelaber', stufen=2, ao=0.22, note='Kleine Säule mit vier geschwungenen Goldarmen, Tropfschalen und Kerzen; alle Flammen flackern')
def kandelaber(a):
    v = S.art == 'voll'; a += pfeiler(2.42, 0.222, 3, rauten=4, schnee=False)
    if nah(): a += schneekranz(0.30, 2.42, 0.045, 0.04, 3, 40, 0.05, lueckig=0.4) + dreh(spline([(0.13, 2.42), (0.15, 2.46), (0.06, 2.54), (0.05, 2.66), (0.09, 2.72), (0.05, 2.80), (0.05, 2.86)], 2) if v else [(0.14, 2.42), (0.05, 2.55), (0.05, 2.86)], je(voll=20, pc=7 / .62, q=5 / .3), 'metall', GOLD, 1.0, hart=60)
    P = [(0, 2.84, 0)] + [(np.sin(w) * 0.665, 2.50, np.cos(w) * 0.665) for w in np.radians((45, 135, 225, 315))]
    for i, (x, y, z) in enumerate(P):
        if i:
            w = np.arctan2(x, z); A = [(0, 2.36, 0.10), (0, 2.20, 0.30), (0, 2.22, 0.54), (0, 2.36, 0.665), (0, 2.50, 0.665)]; A = A if S.art in ('voll', 'pc') else [A[0], A[2], A[4]]; q = rohr(spline(A, je(voll=6, pc=2, q=1)), lambda t: 0.034 - 0.008 * t, je(voll=10, pc=5 / .62, q=4 / .3, pcf=3 / .14, qf=3 / .12), 'metall', GOLD, 1.0)
            if v: q = q + schnecke(0.085, 1.4, 0.013).r(0, 90, 0).t(0, 2.33, 0.36) + schnecke(0.055, 1.3, 0.010, spiegel=True).r(0, 90, 0).t(0, 2.13, 0.46) + kugel(0.032, 10, 'metall', GOLD, 1.0).t(0, 2.20, 0.30)
            if nah() and S.art != 'q': q = q + schneelauf([(0, 2.23, 0.34), (0, 2.25, 0.52)], 0.028, 0.025, i)
            a += q.r(0, np.degrees(w), 0)
        a += dreh(spline([(0.02, -0.02), (0.05, 0.0), (0.105, 0.045), (0.125, 0.085), (0.112, 0.085), (0.06, 0.05), (0, 0.045)], 2, (3, 4)) if v else [(0.02, -0.02), (0.12, 0.08), (0, 0.06)], je(voll=22, pc=7 / .62, q=5 / .3, pcf=4 / .14, qf=3 / .12), 'metall', GOLD, 1.0, hart=50).t(x, y, z) + dreh([(0.042, 0.04), (0.040, 0.15), (0.034, 0.165), (0, 0.16)], je(voll=16, pc=6 / .62, q=4 / .3, pcf=3 / .14, qf=3 / .12), 'papier', '#fffaf0', hart=50).t(x, y, z)
        if v: a += sum((rohr([(np.cos(w) * 0.042, 0.158 - l * t, np.sin(w) * 0.042) for t in (0, 0.5, 1)], lambda t: 0.006 + 0.005 * t, 6, 'papier', '#fffaf0').t(x, y, z) for w, l in ((0.4 + i, 0.07), (2.2 + i, 0.05), (4.1 + i, 0.085))), M()) + sum((zapfen(0.07 + 0.05 * (k % 2), 0.012, k + i * 5).t(x + np.sin(k * 1.57) * 0.115, y + 0.075, z + np.cos(k * 1.57) * 0.115) for k in range(4)), M())
        y1 = y + 0.18; a.teil(flamme(0.30 if i else 0.31, 0.062).t(x, y1, z), (x, y1, z), flackert(0.12, 20 + 2 * (i % 3), ph=(i * 0.29) % 1)); a.licht.append((x, y1 + 0.12, z))
    sparen(a)


@modell('Kronleuchter', 'Eiskronleuchter', 'Schloss', 'RF_Kronleuchter', stufen=2, ao=0.2, boden=False, note='Hängt an einer Kette: Goldreif mit acht Kerzen, Streben, Eiskristallbehang; der ganze Leuchter schwingt')
def kronleuchter(a):
    v = S.art == 'voll'; m = M(); K = je(voll=9, pc=9, q=5, pcf=0, qf=0); h = 1.42
    for i in range(K): l = h / K; t = np.linspace(0, TAU, je(voll=14, pc=7, q=5) + 1); m = m + rohr([(np.cos(x) * 0.075, 0.03 - l * (i + 0.5) - 0.0 + np.sin(x) * l * 0.66, 0) for x in t], 0.022, je(voll=8, pc=4 / .62, q=3 / .3), 'metall', GOLD if i % 2 else EISEN, 1.0, geschlossen=True).r(0, 90 * (i % 2) + 10 * i, 0)
    if fern(): m = m + rohr([(0, 0.03, 0), (0, -2.3, 0)], 0.03, 3, 'metall', GOLD2, 1.0)
    n = je(voll=72, pc=20, q=12, pcf=8, qf=6) / S.q; y = -2.46; m = m + dreh(np.array([(0.90, -0.07), (0.98, -0.085), (1.005, -0.05), (0.985, 0), (1.005, 0.05), (0.98, 0.085), (0.90, 0.07), (0.90, -0.07)]) + [0, y] if v else np.array([(0.90, -0.075), (1.0, -0.075), (1.0, 0.075), (0.90, 0.075), (0.90, -0.075)]) + [0, y], n, 'metall', GOLD, 1.0, hart=35, laengs=False)
    if nah(): m = m + dreh(spline([(0, -2.62), (0.10, -2.55), (0.13, -2.44), (0.07, -2.32), (0.05, -1.9), (0.09, -1.6), (0.05, -1.42), (0, -1.40)], 3) if v else [(0, -2.62), (0.13, -2.44), (0.05, -2.2), (0.05, -1.42), (0, -1.40)], je(voll=22, pc=7 / .62, q=5 / .3), 'metall', GOLD2, 1.0, hart=60) + schneekranz(0.95, y + 0.07, 0.05, 0.035, 4, 60, 0.04, lueckig=0.8)
    for i in range(je(voll=8, pc=8, q=8, pcf=8, qf=4)):
        g_ = 360 / je(voll=8, pc=8, q=8, pcf=8, qf=4) * i; q = M()
        if nah():
            q = q + rohr(spline([(0, -1.50, 0.05), (0, -1.72, 0.30), (0, -2.10, 0.66), (0, -2.38, 0.93)] if S.art != 'q' else [(0, -1.50, 0.05), (0, -2.38, 0.93)], je(voll=5, pc=1)), 0.020, je(voll=8, pc=4 / .62, q=3 / .3), 'metall', GOLD, 1.0) + (rohr([(0, -2.46, 0.10), (0, -2.46, 0.92)], 0.017, je(voll=8, pc=4 / .62), 'metall', GOLD2, 1.0) if S.art != 'q' else M())
            q = q + sum((zapfen(l, 0.032, i * 5 + j).r(0, 0, 0).t(np.sin(w) * 0.95, -2.53, np.cos(w) * 0.95) for j, (w, l) in enumerate(((0.0, 0.29), (0.26, 0.20), (0.52, 0.24))[:je(voll=3, pc=2, q=1)])), M())
            if v: q = q + schnecke(0.10, 1.4, 0.012).r(0, 90, 0).t(0, -2.22, 0.55) + raute(0.05, 0.075, d=0.03).t(0, y, 1.0).r(0, 22.5, 0) + sum((kristall(0.022, 0.085, 6, 'eis', '#d8f6ff').t(0, -2.52 - 0.0 * k, 0.28 + 0.18 * k) for k in range(4)), M())
            q = q + dreh([(0.03, 0.07), (0.075, 0.10), (0.085, 0.13), (0, 0.11)], je(voll=16, pc=6 / .62, q=4 / .3), 'metall', GOLD, 1.0, hart=50).t(0, y, 0.95)
        q = q + dreh([(0.034, 0.08), (0.032, 0.24), (0, 0.245)], je(voll=14, pc=5 / .62, q=4 / .3, pcf=3 / .14, qf=3 / .12), 'papier', '#fffaf0', hart=50).t(0, y, 0.95) + flamme(0.17, 0.034).t(0, y + 0.255, 0.95); m = m + q.r(0, g_, 0); w = np.radians(g_); a.licht.append((np.sin(w) * 0.95, y + 0.32, np.cos(w) * 0.95))
    m = m + kristall(0.115, 0.36, 6, 'aqua', CYAN).t(0, -2.64, 0) + (sum((eiskristall(0.03, 0.26, i, 5, farbe=EISF).r(180, 0, 0).t(0, -2.50, 0.10).r(0, 60 * i, 0) for i in range(6)), M()) if v else M()); m.P[:, 1] = np.maximum(m.P[:, 1], -2.84)
    a.teil(m, (0, 0.03, 0), pendelt(2.4, 3, (0.6, 0, 1))); sparen(a)
