"""Bauteile des Schlosses: Säulen, Bögen, Türen, Geländer, Treppe, Kuppel, Fenster, Leiter, Schilder, Spiegel, Rahmen."""
from teile import *
from m_moebel import eule, band_rund, blattband
from m_licht import wulst, steinblock, kette


def hochkant(form, d, f, stoff, c=None, g=0.0, **k):
    """Wie platte(), aber mit senkrechter Faser."""
    F = np.asarray(form, float); return platte(np.c_[F[:, 1], -F[:, 0]], d, f, stoff, c, g, **k).r(0, 0, 90)


# ---------------------------------------------------------------- Clips (auf Modulebene, damit sie zwischen Prozessen wandern können)
def clip_auf(q):
    """Beide Türflügel schwingen nach innen (+z) auf und federn aus."""
    from gltf import quat_axis; t = np.linspace(0, 4, 49); e = np.clip(t / 1.6, 0, 1); f = np.clip(t - 1.6, 0, 9); w = np.radians(100) * (e * e * (3 - 2 * e) + 0.035 * np.sin(f * 5) * np.exp(-f * 2))
    return [(p['_k'], 'rotation', t, np.array([quat_axis((0, 1, 0), s * x) for x in w])) for p, s in zip(q.teile[:2], (1, -1))]


def clip_rollen(q):
    """Leiter fährt seitlich hin und her, die Räder drehen sich passend mit."""
    from gltf import quat_axis; t = np.linspace(0, 6, 73); x = 0.6 * np.sin(TAU * t / 6); x[-1] = 0; out = []
    for i, p in enumerate(q.teile[:3]):
        out.append((p['_k'], 'translation', t, np.array([p['pivot'] + [v, 0, 0] for v in x])))
        if i: out.append((p['_k'], 'rotation', t, np.array([quat_axis((0, 0, 1), -v / 0.052) for v in x])))
    return out


# ================================================================ Säule und Bogen
@modell('ColumnRound', 'Gewundene Steinsäule', 'Architektur', anzahl=16, ao=0.5, note='Mit Goldringen, Sternband und Blattkapitell')
def saeule(a):
    S.spar = True; c = '#f0e6d6'
    a += quader(0.640, 0.20, 0.640, 'stein', 0.020, 0, '#e6dac8', tl=0.4, lf=True).t(0, 0.10, 0); a += quader(0.560, 0.07, 0.560, 'stein', 0.014, 0, c, tl=0.4).t(0, 0.234, 0)
    a += dreh(spline([(0.275, 0.268), (0.300, 0.295), (0.300, 0.330), (0.262, 0.360), (0.250, 0.395), (0.272, 0.425), (0.272, 0.455), (0.232, 0.490)], 4), 40, 'stein', c, laengs=False)
    a += dreh(spline([(0.228, 0.48), (0.218, 0.54), (0.205, 1.4), (0.196, 2.4), (0.188, 3.36), (0.196, 3.42)], 9), 48, 'stein', c, mod=(lambda t, y: 1 + 0.085 * np.cos(8 * t + 4.2 * y) * np.clip((y - 0.55) / 0.12, 0, 1) * np.clip((3.32 - y) / 0.12, 0, 1)) if voll() else None)
    e = 0 if voll() else 0.007; a += band_rund(0.2165 + e, 1.62, 0.095, n=48); a += wulst(0.214 + e, 1.565, 0.012, 0.010, 48); a += wulst(0.214 + e, 1.675, 0.012, 0.010, 48)
    for y, r in ((0.515, 0.226), (3.395, 0.197)): a += wulst(r, y, 0.016, 0.012, 36)
    a += dreh(spline([(0.190, 3.41), (0.200, 3.46), (0.225, 3.58), (0.268, 3.68), (0.290, 3.72), (0.275, 3.745)], 4), 40, 'stein', c, laengs=False)
    for k in range(8):   # Blätter am Kapitell
        n = 9; p = [(0.222 + 0.100 * q ** 2.0, 3.43 + 0.265 * q - 0.05 * np.clip(q - 0.8, 0, 1) * 5 * (q - 0.8), 0) for q in np.linspace(0, 1, n)] + [(0.340, 3.672, 0), (0.336, 3.650, 0)]
        P = np.array(p); W = lambda v: 0.062 * np.sin(np.clip(v * 0.90 + 0.10, 0, 1) * np.pi) ** 0.6
        if not voll(): continue
        m = flaeche(lambda u, v: np.stack([np.interp(v, np.linspace(0, 1, len(P)), P[:, 0]) - 0.018 * (2 * u - 1) ** 2, np.interp(v, np.linspace(0, 1, len(P)), P[:, 1]), (2 * u - 1) * W(v)], -1), 4, 8, 'metall', GOLD if k % 2 else '#fff4e0', 1.0 if k % 2 else 0.0, minu=2, minv=5, uvfn=None); a += m.r(0, k * 45, 0)
    a += quader(0.600, 0.075, 0.600, 'stein', 0.018, 0, c, tl=0.4).t(0, 3.782, 0); a += quader(0.658, 0.105, 0.658, 'stein', 0.022, 0, '#e6dac8', tl=0.4, lf=True).t(0, 3.872, 0); a += quader(0.620, 0.070, 0.620, 'stein', 0.010, 0, c, tl=0.4).t(0, 3.955, 0)
    for k in range(4): a += stern(0.042, 0.008).t(0, 3.872, 0.330).r(0, k * 90, 0); a += juwel(0.040, 0.060, d=0.014).t(0, 0.115, 0.3215).r(0, k * 90, 0)


INNEN = np.array([(0.957, 1.86), (0.958, 2.02), (0.945, 2.17), (0.897, 2.31), (0.825, 2.46), (0.739, 2.60), (0.637, 2.75), (0.485, 2.89), (0.306, 3.03), (0.120, 3.13)])
AUSSEN = np.array([(1.500, 1.86), (1.500, 2.02), (1.490, 2.17), (1.475, 2.31), (1.445, 2.46), (1.394, 2.60), (1.330, 2.75), (1.240, 2.89), (1.140, 3.03), (0.980, 3.20), (0.850, 3.32), (0.662, 3.47), (0.416, 3.61), (0.190, 3.70)])


def laengs(P, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, P[:, k]) for k in range(P.shape[1])], 1)


@modell('ArchGothic', 'Steinbogen mit Kristall-Schlussstein', 'Architektur', anzahl=6, ao=0.4, note='Durchgang so weit wie bisher; Schlussstein pulst')
def steinbogen(a):
    z0, z1 = -0.355, 0.085; d = z1 - z0; zm = (z0 + z1) / 2; r = np.random.default_rng(7)
    for s in (-1, 1):
        a += quader(0.400, 0.16, d + 0.055, 'stein', 0.018, 0, '#e2d6c4', tl=0.2, lf=True).t(s * 1.288, 0.08, zm); hs = np.cumsum([0.16, 0.33, 0.29, 0.31, 0.38])
        for i in range(4): b = (0.350, 0.362, 0.346, 0.358)[i]; a += steinblock(b, hs[i + 1] - hs[i], d - 0.012 * (i % 2)).t(s * 1.284, (hs[i] + hs[i + 1]) / 2, zm)
        for y, h, x0, x1 in ((1.505, 0.075, 1.075, 1.480), (1.590, 0.095, 1.015, 1.515), (1.695, 0.115, 0.968, 1.536), (1.806, 0.105, 0.985, 1.520)): a += quader(x1 - x0, h, d + 0.05 * (h > 0.08), 'stein', 0.018, 0, '#f4eada', tl=0.2, lf=True).t(s * (x0 + x1) / 2, y, zm)
        for zf in (1, -1): a += band(0.44, 0.055).r(0, 0 if zf > 0 else 180, 0).t(s * 1.252, 1.695, (z1 + 0.0255) if zf > 0 else (z0 - 0.0255)); a += juwel(0.040, 0.066, d=0.016).r(0, 0 if zf > 0 else 180, 0).t(s * 1.284, 0.95, (z1 - 0.004) if zf > 0 else (z0 + 0.004))
        n = 8; k = 5 if voll() else 2; I = laengs(INNEN, n * (k - 1) + 1); A = laengs(AUSSEN, n * (k - 1) + 1)
        for i in range(n):
            u = slice(i * (k - 1), (i + 1) * (k - 1) + 1); q = np.vstack([I[u], A[u][::-1]]); ce = q.mean(0); q = ce + (q - ce) * 0.992; v = 0.016 * (i % 2); m = platte(q, d / 2 + v, 0.016, 'stein', '#f2e8d8', streu=0.14, unten=False); h = platte(q, d / 2 + v, 0.016, 'stein', '#f2e8d8', streu=0.14, unten=False).r(0, 180, 0).sx()
            m = (m + h).t(0, 0, zm); a += m if s > 0 else m.sx()
        if voll():   # Rundstab an der Kante und Goldlinie
            for zf in (z1 + 0.012, z0 - 0.012): p = np.c_[laengs(INNEN, 30) * [s, 1] + np.array([s * 0.030, 0.012]), np.full(30, zf)]; a += rohr(p, 0.024, 10, 'stein', '#fff6e6'); p2 = np.c_[(laengs(INNEN, 30) * 0.45 + laengs(AUSSEN, 30) * 0.55) * [s, 1], np.full(30, zf + (0.008 if zf > 0 else -0.008))]; a += rohr(p2, 0.0085, 7, 'metall', GOLD, 1.0)
    ks = np.array([[-0.125, 3.075], [0.125, 3.075], [0.225, 3.755], [-0.225, 3.755]])
    for zf in (1, -1):
        R = lambda m: (m if zf > 0 else m.r(0, 180, 0)).t(0, 0, zm); a += R(platte(ks, d / 2 + 0.036, 0.020, 'stein', '#fff6e8', unten=False)); z = d / 2 + 0.036; a += R(platte(stern2d(12, 0.090, 0.160, 0.120), 0.010, 0, 'metall', GOLD, 1.0, woelb=0.020, unten=False).t(0, 3.455, z)); m = R(juwel(0.050, 0.080, d=0.026).t(0, 3.455, z + 0.010)); a.teil(m, (0, 3.455, zm + zf * (z + 0.010)), pulst(0.05, 4))
        if voll(): a += R(sum((schnecke(0.040, 1.5, 0.006, spiegel=s > 0).t(s * 0.060, 3.21, z + 0.002) for s in (-1, 1)), M()))


# ================================================================ Südportal
def torform(y, w=1.10, y0=1.62, h=3.19): return np.where(y <= y0, w, w * np.sqrt(np.clip(1 - np.clip((y - y0) / (h - y0), 0, 1) ** 1.75, 0, 1)))


@modell('DoorsGothicArch', 'Schlossportal', 'Architektur', ao=0.25, note='Zusätzlicher Clip „Oeffnen“: beide Flügel schwingen auf')
def portal(a):
    for s in (-1, 1):
        L = M(); n = 6; w = 1.10 / n; d = 0.085
        ys = np.linspace(1.62, 3.19, 40); xs = torform(ys)
        for i in range(n):
            x0, x1 = i * w + 0.002, (i + 1) * w - 0.002; top = lambda x: float(np.interp(-x, -xs, ys)) if x < 1.0999 else 1.62; t = np.linspace(x1, x0, 7 if voll() else 3); f = np.vstack([[[x0, 0.01], [x1, 0.01]], [[x, max(0.1, top(x) - 0.012)] for x in t]]); q = hochkant(f, d / 2, 0.008, 'nuss' if i % 2 else 'eiche', '#e8c8b0', streu=0.1, unten=False); L += q + q.r(0, 180, 0).sx()
        # Rahmenleiste am Bogen, Querbänder mit Schnitzerei
        p = np.vstack([[[1.075, 0.03], [1.075, 0.8]], np.c_[torform(np.linspace(1.62, 3.17, 26)) - 0.030, np.linspace(1.62, 3.17, 26) - 0.018]]); p[:, 0] = np.maximum(p[:, 0], 0.024)
        for z in (d / 2, -d / 2): L += rohr(np.c_[p, np.full(len(p), z)], 1, 0, 'nuss', None, 0.1, quer=recht2d(0.055, 0.035, 0.009, 2) if voll() else recht2d(0.055, 0.035), up=(0, 0, 1), runde=voll())
        for y in (0.10, 1.18, 2.02):
            b = float(torform(np.array(y))) - 0.06
            for z in (1, -1): L += quader(b, 0.105, 0.030, 'nuss', 0.008, 0, tl=0.2).t(b / 2 + 0.01, y, z * (d / 2 + 0.010)); L += band(b - 0.03, 0.070, 'schnitz').r(0, 0 if z > 0 else 180, 0).t(b / 2 + 0.01, y, z * (d / 2 + 0.0258))
        # Beschläge in Gold: Bandranken aus der Angel
        for y in (0.62, 1.62):
            for z in (1, -1):
                F = np.array([[0, -0.034], [0.55, -0.026], [0.62, -0.050], [0.80, 0], [0.62, 0.050], [0.55, 0.026], [0, 0.034]]); m = platte(F, 0.012, 0.003, 'metall', GOLD, 1.0, unten=False)
                if voll():
                    for q in (-1, 1): m = m + schnecke(0.075, 1.5, 0.009, spiegel=False).s_(1, q, 1).t(0.36, q * 0.078, 0.007) + schnecke(0.050, 1.4, 0.007).s_(1, q, 1).t(0.19, q * 0.056, 0.007)
                    m = m + sum(niete(0.013).t(x, 0, 0.011) for x in (0.08, 0.24, 0.40, 0.55))
                m = m.r(0, 180, 0).sx().r(0, 0, 0) if False else m.s_(-1, 1, 1); L += (m if z > 0 else m.s_(1, 1, -1)).t(1.09, y, z * (d / 2 + 0.002))
            L += dreh([(0.022, -0.07), (0.028, -0.06), (0.028, 0.06), (0.022, 0.07)], 14, 'metall', GOLD, 1.0).t(1.098, y, d / 2 + 0.012)
        # Fenster mit Stern, Türklopfer (Eule), Nägel
        for z in (1, -1):
            R = lambda m: (m if z > 0 else m.r(0, 180, 0).t(2 * 0.47, 0, 0)); L += R((platte(kreis2d(0.150, 32), 0.012, 0, 'metall', '#8fe8ff', unten=False).stoff('aqua').f('#5aa8e0') + rohr(np.vstack([np.c_[kreis2d(0.155, 32), np.zeros(det(32, 8))], [[0.155, 0, 0]]]), 0.016, 10, 'metall', GOLD, 1.0, geschlossen=True).t(0, 0, 0.010) + stern(0.150, 0.012, 8).t(0, 0, 0.012)).t(0.47, 2.33 if False else 2.36, d / 2 - 0.002))
        L += eule(0.21, 'metall', GOLD, 1.0, 6000).s_(1, 1, 0.55).t(0.155, 1.275, d / 2 + 0.030) if voll() else kugel(0.05, 8, 'metall', GOLD, 1.0).t(0.155, 1.36, d / 2 + 0.03); L += rohr([(0.155 + np.sin(t) * 0.062, 1.235 + np.cos(t) * 0.066, d / 2 + 0.052) for t in np.linspace(0, TAU, 29 if voll() else 10)], 0.011, 10, 'metall', GOLD, 1.0, geschlossen=True); L += rohr([(0.155 + np.sin(t) * 0.062, 1.235 + np.cos(t) * 0.066, -d / 2 - 0.030) for t in np.linspace(0, TAU, 29 if voll() else 10)], 0.011, 10, 'metall', GOLD, 1.0, geschlossen=True)
        if voll():
            for i in range(n):
                for y in (0.36, 0.86, 1.44, 1.86):
                    if (i + 0.5) * w < 0.24 and 1.1 < y < 1.5: continue
                    L += niete(0.012, '#d8a850').t((i + 0.5) * w, y, d / 2)
        if s < 0: L += quader(0.045, 2.95, 0.030, 'nuss', 0.008, 1, tl=0.4).t(0.0, 1.52, d / 2 + 0.012); L += stern(0.055, 0.010).t(0.0, 2.02, d / 2 + 0.030)
        a.teil(L if s > 0 else L.sx(), (s * 1.098, 0, 0), None, name=f'MO_DoorsGothicArch_{"R" if s > 0 else "L"}')
    a.clips.append(('Oeffnen', clip_auf))


# ================================================================ Geländer und Treppe
@modell('Gelaenderstab', 'Geländerstab', 'Architektur', 'Goldstäbe von Empore und Treppen (aus Code)', anzahl=170, ao=0.12)
def gstab(a):
    S.spar = True; a += dreh(spline([(0.014, 0.08), (0.024, 0.105), (0.012, 0.135), (0.011, 0.24), (0.026, 0.36), (0.030, 0.42), (0.018, 0.50), (0.011, 0.60), (0.011, 0.80), (0.022, 0.845), (0.013, 0.90), (0.013, 0.94)], 4), 12, 'metall', GOLD, 1.0, mod=(lambda t, y: 1 + 0.12 * np.cos(4 * t + 34 * y) * np.exp(-((y - 0.41) / 0.09) ** 2)) if voll() else None)


@modell('Gelaenderpfosten', 'Geländerpfosten mit Kristall', 'Architektur', 'Pfosten von Empore und Treppen (aus Code)', anzahl=60, ao=0.2)
def gpfosten(a):
    S.spar = True; a += quader(0.105, 0.20, 0.105, 'nuss', 0.010, 1, lf=True).t(0, 0.10, 0); a += quader(0.105, 0.17, 0.105, 'nuss', 0.010, 1, lf=True).t(0, 0.905, 0)
    a += dreh(spline([(0.046, 0.195), (0.050, 0.215), (0.030, 0.245), (0.040, 0.33), (0.046, 0.42), (0.032, 0.60), (0.028, 0.72), (0.048, 0.785), (0.046, 0.825)], 4), 18, 'nuss', None, 0.12, mod=(lambda t, y: 1 + 0.10 * np.cos(4 * t + 22 * y) * np.exp(-((y - 0.46) / 0.13) ** 2)) if voll() else None)
    for y, r in ((0.235, 0.034), (0.735, 0.032)): a += wulst(r, y, 0.012, 0.009, 18)
    for k in range(4): a += stern(0.036, 0.005).t(0, 0.905, 0.0525).r(0, k * 90, 0)
    a += dreh(spline([(0.058, 0.990), (0.060, 1.000), (0.030, 1.012), (0.026, 1.022), (0.040, 1.034), (0.030, 1.046), (0, 1.046)], 3), 18, 'metall', GOLD, 1.0); a += kristall(0.030, 0.105, 6, 'aqua', '#8ff6ff', 0.32).t(0, 1.085, 0)


@modell('Handlauf', 'Handlauf (Meterstück)', 'Architektur', 'Handläufe von Empore und Treppen (aus Code)', anzahl=230, boden=False, ao=0.05, note='1 m lang in x, wird im Spiel auf Länge gestreckt')
def handlauf(a):
    S.spar = True
    q = np.array([[-0.030, -0.030], [0.030, -0.030], [0.036, -0.010], [0.048, 0.002], [0.046, 0.018], [0.030, 0.030], [0, 0.035], [-0.030, 0.030], [-0.046, 0.018], [-0.048, 0.002], [-0.036, -0.010]]); q = q if voll() else q[[0, 1, 3, 5, 7, 9]]; m = rohr([(-0.5, 0, 0), (0.5, 0, 0)], 1, 0, 'nuss', None, 0.15, quer=q, up=(0, 1, 0), runde=voll(), zu=False)
    if m.P[m.P[:, 1].argmax(), 1] < 0.034: m = m.r(180, 0, 0)
    a += m
    for s in (-1, 1): a += quader(1.0, 0.006, 0.006, 'metall', 0, 0, GOLD, g=1.0, tl=2).t(0, -0.012, s * 0.0375) if voll() else M()


@modell('Treppenstufe', 'Treppenstufe mit rotem Läufer', 'Architektur', 'Stufen der beiden Treppen (aus Code)', anzahl=52, ao=0.12, note='Ringausschnitt um die Hallenmitte: Radius 7,55 bis 9,0 m')
def stufe(a):
    dA = 0.82 / 26; H = 4.5 / 26; R0, R1 = 7.552, 8.998; n = 6 if voll() else 1
    def ringstueck(r0, r1, w0, w1, y0, y1, stoff, c=None, f=0.0, g=0.0, vf=1.0):
        """Kreisringausschnitt-Block: innen r0, außen r1, Winkel w0..w1 (z-Richtung), mit runder Vorder- und Hinterkante."""
        pr = [(w0 * 1.0, y0)] + ([(w0, y1 - f), (w0, y1)] if f == 0 else []) ; m = M(); L = np.linspace(r0, r1, n + 1); k = 4 if voll() and f else 1
        q = [(-1, y0, -1, 0)] + [(-1, y1 - f + f * np.sin(t), -np.cos(t), np.sin(t)) for t in np.linspace(0, np.pi / 2, k + 1)] if f else [(-1, y0, -1, 0), (-1, y1, -1, 0), (-1, y1, 0, 1)]
        pts = []
        for sgn in (-1, 1):
            for (_, y, nz, ny) in (q if sgn < 0 else q[::-1]): ein = f * (1 + nz) if f else 0; pts.append((sgn, y, abs(nz), ny, ein))
        P, N, U = [], [], []
        for r in L:
            for (sgn, y, nz, ny, ein) in pts: w = (w1 if sgn > 0 else w0); z = np.sin(w) * r - sgn * ein; x = np.sqrt(r * r - z * z); P.append((x, y, z)); N.append((0, ny, sgn * nz)); U.append((r, z * vf + 1 + (y if ny < 0.5 else 0)))
        P, N, U = np.array(P), np.array(N), np.array(U); F = _g(len(L), len(pts)); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if (fn * N[F[:, 0]]).sum() > 0 else F[:, ::-1]; ok = np.linalg.norm(fn, axis=1) > 1e-12; m = M(P, N, uv(stoff, U[:, 0], U[:, 1]), None, np.full(len(P), g), F[ok]); m.C = m.C * (1 + zuf(-0.05, 0.05)); m = m.f(c) if c else m; return m
    w = dA / 2; a += ringstueck(R0, R1, -w, w, 0, H - 0.030, 'nuss'); ue = 0.0022
    for i in range(3 if voll() else 1): N = 3 if voll() else 1; z0, z1 = -w - ue + (2 * w + 2 * ue) * i / N, -w - ue + (2 * w + 2 * ue) * (i + 1) / N - (0.0001 if voll() else 0); a += ringstueck(R0, R1, z0, z1, H - 0.034, H, 'eiche', None, 0.010 if voll() else 0)
    a += ringstueck(R0 + 0.32, R1 - 0.32, -w - ue - 0.0007, w + ue + 0.0007, H - 0.036, H + 0.007, 'samt', WEIN, 0.008 if voll() else 0); a += ringstueck(R0 + 0.32, R1 - 0.32, -w - 0.0007, w + 0.0007, 0.001, H - 0.035, 'samt', WEIN)
    for r in (R0 + 0.375, R1 - 0.375): a += ringstueck(r - 0.018, r + 0.018, -w - ue - 0.0010, w + ue + 0.0010, H - 0.037, H + 0.0085, 'samt', '#ffcf60', 0.008 if voll() else 0); a += ringstueck(r - 0.018, r + 0.018, -w - 0.0010, w + 0.0010, 0.001, H - 0.035, 'samt', '#ffcf60')
    if voll():
        for z in (-w,): rr = (R0 + R1) / 2; a += stern(0.045, 0.004).r(0, 180, 0).t(rr, H * 0.42, np.sin(z) * rr - 0.007); a += rohr([(R0 + 0.30, 0.012, np.sin(z) * R0 - 0.014), (R1 - 0.30, 0.012, np.sin(z) * R1 - 0.010)], 0.006, 7, 'metall', GOLD, 1.0)
        for z in (w,): rr = (R0 + R1) / 2; a += stern(0.045, 0.004).t(rr, H * 0.42, np.sin(z) * rr + 0.007)


import bau as _b
_g = _b._gitter


@modell('Deckenbalken', 'Geschnitzter Deckenbalken', 'Architektur', 'Balken unter der Empore und in den Zimmern (aus Code)', anzahl=44, boden=False, ao=0.2, note='2,4 m lang in z, Mitte im Ursprung')
def balken(a):
    S.spar = True; a += quader(0.20, 0.24, 2.40, 'nuss', 0.022, 2, tl=0.6, lf=True); a += band(2.10, 0.075, 'schnitz').r(0, 90, 0).t(0.1012, -0.01, 0); a += band(2.10, 0.075, 'schnitz').r(0, -90, 0).t(-0.1012, -0.01, 0)
    a += leiste(2.20, 0.010, 0.012).r(0, 90, 0).t(0, -0.123, 0)
    for z in (-0.8, 0, 0.8): a += stern(0.052, 0.008).r(90, 0, 0).t(0, -0.124, z)
    for s in (-1, 1): a += quader(0.225, 0.265, 0.050, 'metall', 0.010, 0, GOLD, g=1.0, tl=1).t(0, 0, s * 1.02)


# ================================================================ Kuppel
RL, HL, DH = 11.5, 9.6, 7.2
def kup(e): return RL * np.cos(e) * 0.985, DH * np.sin(e)


@modell('Kuppelrippe', 'Kuppelrippe aus Bronze', 'Architektur', 'Rippen der Glaskuppel (aus Code)', anzahl=16, boden=False, ao=0.3, note='Ursprung am Kuppelfuß in der Hallenmitte')
def rippe(a):
    S.spar = True; e = np.linspace(0.0, 1.44, det(34, 14)); R, Y = np.array([kup(x) for x in e]).T; p = np.c_[R, Y, 0 * R]
    q = np.array([[-0.045, -0.060], [0.045, -0.060], [0.060, -0.030], [0.034, 0.0], [0.050, 0.040], [0.022, 0.085], [-0.022, 0.085], [-0.050, 0.040], [-0.034, 0.0], [-0.060, -0.030]]) if voll() else recht2d(0.095, 0.13); a += rohr(p, lambda t: 1.15 - 0.45 * t, 0, 'metall', KUPFER, 1.0, quer=q, up=(0, 0, 1), runde=voll(), zu=False)
    for k, x in enumerate((0.42, 0.82, 1.16)):   # Rosetten an den Ringen, zeigen zur Hallenmitte
        r, y = kup(x); n = np.array([-np.cos(x) / RL, -np.sin(x) / DH, 0]); n /= np.linalg.norm(n); w = np.degrees(np.arctan2(n[1], -n[0])); s = 0.20 - 0.035 * k
        m = platte(stern2d(8, s * 0.42, s, s * 0.66), 0.02, 0, 'metall', GOLD, 1.0, woelb=0.04, unten=False) + juwel(s * 0.22, s * 0.34, d=0.04).t(0, 0, 0.045); m = m.r(0, -90, 0).r(0, 0, -w if False else w * -1); a += m.t(r + n[0] * 0.09, y + n[1] * 0.09, 0)
    a += dreh(spline([(0.10, -0.30), (0.16, -0.24), (0.10, -0.16), (0.13, -0.08), (0.19, 0.02), (0.15, 0.10), (0.06, 0.14)], 4), 18, 'metall', GOLD, 1.0).t(kup(0)[0] - 0.02, 0, 0)


@modell('Kuppelringe', 'Kuppelringe mit Sternknauf', 'Architektur', 'Ringe, Speichen und Knauf der Glaskuppel (aus Code)', boden=False, ao=0.4, note='Stern in der Kuppelspitze dreht sich')
def kuppelringe(a):
    for e, t in ((0.42, 0.070), (0.82, 0.062), (1.16, 0.055), (1.44, 0.080)):
        r, y = kup(e); n = 96 if voll() else 48; a += dreh(spline([(r - t * 0.3, y - t), (r - t, y - t * 0.6), (r - t * 0.6, y), (r - t, y + t * 0.6), (r - t * 0.3, y + t), (r + t * 0.8, y + t * 0.7), (r + t * 0.8, y - t * 0.7), (r - t * 0.3, y - t)][::-1], 2), n / (1 if voll() else S.q), 'metall', KUPFER, 1.0, laengs=False, hart=60)
    r, y = kup(1.44); H = DH - 0.05
    for k in range(8): m = rohr(bogen([(r, y, 0), (r * 0.72, y - 0.06, 0), (r * 0.38, H - 0.14, 0), (0.12, H - 0.04, 0)], 6), 0.034, 9, 'metall', KUPFER, 1.0); m = m + (schnecke(0.17, 1.5, 0.018).t(r * 0.62, y - 0.20, 0) if voll() else M()); a += m.r(0, k * 45, 0)
    a += dreh(spline([(0, H - 0.52), (0.05, H - 0.48), (0.03, H - 0.42), (0.15, H - 0.34), (0.24, H - 0.20), (0.27, H - 0.06), (0.20, H + 0.08), (0.10, H + 0.16), (0, H + 0.18)], 5), 36, 'metall', GOLD, 1.0, laengs=False); a += band_rund(0.272, H - 0.06, 0.09)
    m = M()
    for k in range(6): m = m + platte(raute2d(0.10, 0.42), 0.03, 0.006, 'metall', GOLD, 1.0).t(0, 0, -0.015).r(0, k * 30, 0) if k < 3 else m + platte(raute2d(0.42, 0.10), 0.03, 0.006, 'metall', GOLD, 1.0).t(0, 0, -0.015).r(0, k * 30, 0)
    m = m + kristall(0.13, 0.36, 8, 'aqua', '#a8f4ff', 0.3); a.teil(m.t(0, H - 0.98, 0), (0, H - 0.98, 0), dreht(1)); a += rohr([(0, H - 0.50, 0), (0, H - 0.60, 0)], 0.012, 8, 'metall', GOLD, 1.0)


# ================================================================ Fenster, Leiter, Schilder
@modell('Fensterrahmen', 'Rundbogenfenster mit Bleistern', 'Architektur', 'Fensterrahmen aus Balken (aus Code)', anzahl=5, boden=False, wand=True, ao=0.2, note='Für 1,7 × 2,3 m Glas, Mitte im Ursprung; Blumenkasten auf der Fensterbank')
def fenster(a):
    w, h = 0.85, 1.15; ys = -h + 0.78 * 2 * h; b = 0.22 * 2 * h; t = np.linspace(0, np.pi, det(28, 9))
    def kontur(o): return np.vstack([[[w + o, -h - 0.02]], np.c_[np.cos(t) * (w + o), ys + np.sin(t) * (b + o)], [[-w - o, -h - 0.02]]])
    n = 0
    for o, br, tf, z, st, c in ((0.055, 0.110, 0.10, 0.045, 'nuss', None), (0.012, 0.030, 0.06, 0.080, 'nuss', '#c8a898')): p = kontur(o); a += rohr(np.c_[p, np.full(len(p), z)], 1, 0, st, c, 0.1, quer=recht2d(br, tf, 0.010, 2) if voll() else recht2d(br, tf), up=(0, 0, 1), runde=voll())
    p = kontur(0.055); a += rohr(np.c_[p, np.full(len(p), 0.097)], 0.0075, 7, 'metall', GOLD, 1.0) if voll() else M()
    for x in (-w / 3, w / 3): y1 = ys + b * np.sqrt(1 - (x / w) ** 2); a += quader(0.026, y1 + h, 0.026, 'metall', 0.006, 1, '#8a7a60', g=0.6, tl=0.5).t(x, (y1 - h) / 2, 0.022)   # Sprossen
    for y in (-h + 0.60, -h + 1.22, ys): a += quader(2 * w, 0.026, 0.026, 'metall', 0.006, 0, '#8a7a60', g=0.6, tl=0.5).t(0, y, 0.022)
    a += platte(stern2d(8, 0.075, 0.185, 0.125), 0.010, 0, 'metall', GOLD, 1.0, woelb=0.022).t(0, ys + b * 0.42, 0.028)
    for x in (-w / 3, w / 3):
        for y in (-h + 0.60, -h + 1.22, ys): a += platte(raute2d(0.040, 0.040), 0.012, 0.003, 'metall', GOLD, 1.0).t(x, y, 0.034) if voll() else M()
    a += platte(np.array([[-0.10, 0], [0.10, 0], [0.13, 0.17], [-0.13, 0.17]]), 0.11, 0.012, 'nuss').t(0, ys + b - 0.02, 0.010); a += juwel(0.030, 0.045, d=0.014).t(0, ys + b + 0.065, 0.120)
    a += quader(2 * w + 0.36, 0.055, 0.29, 'nuss', 0.014, 0, tl=0.16, lf=True).t(0, -h - 0.045, 0.135); a += band(2 * w + 0.26, 0.030).t(0, -h - 0.045, 0.2812)
    for s in (-1, 1): a += kurvbrett((-0.13, 0.08), lambda x: -0.17 + 0.9 * np.clip(0.08 - x - 0.06, 0, 1) if False else -0.16 + 0.14 * ((0.08 - x) / 0.21) ** 1.4 * 0 + 0.13 * np.clip((x + 0.13) / 0.21, 0, 1) ** 0.8, lambda x: -0.005 + 0 * x, 0.050, 0.008, 'nuss').r(0, -90, 0).t(s * 0.70, -h - 0.068, 0.135)
    a += quader(0.74, 0.115, 0.120, 'eiche', 0.010, 0, lf=True).t(0.0, -h + 0.045, 0.185); a += quader(0.70, 0.010, 0.095, 'erde', 0, 0).t(0.0, -h + 0.102, 0.185); a += band(0.66, 0.040).t(0.0, -h + 0.045, 0.2465); r = np.random.default_rng(3)
    for k in range(17 if voll() else 7):
        x = r.uniform(-0.32, 0.32); z = 0.185 + r.uniform(-0.03, 0.03); l = r.uniform(0.12, 0.22); w_ = r.uniform(0, TAU); p = [(np.cos(w_) * l * 0.42 * q, 0.95 * l * q - 0.55 * l * q * q, np.sin(w_) * l * 0.25 * q + 0.02 * q) for q in np.linspace(0, 1, 6)]; a += blattband(p, 0.016, TANNE, hell='#7ac070').t(x, -h + 0.10, z)
        if k % 2 == 0: e = p[-2]; a += blume(0.030, ('#ff9ab8', '#ffd870', '#c8a0ff')[k % 3]).r(30, 0, 0).t(x + e[0], -h + 0.10 + e[1] + 0.035, z + e[2] + 0.01)


def blume(r=0.03, c='#ff9ab8', n=6):
    if not voll(): return platte(stern2d(5, r * 0.6, r), 0.004, 0, 'samt', c).r(-90, 0, 0)
    m = kugel(r * 0.30, 10, 'samt', '#ffd040', sy=0.7).t(0, r * 0.12, 0)
    for k in range(n): m = m + flaeche(lambda u, v: np.stack([(u - 0.5) * r * 0.85 * np.sin(np.clip(v * 0.9 + 0.1, 0, 1) * np.pi) ** 0.6, r * 0.32 * v ** 1.6 + 0.10 * r * (2 * u - 1) ** 2, r * (0.15 + 0.95 * v)], -1), 3, 5, 'samt', c, minu=2, minv=3).r(0, k * 360 / n, 0)
    return m


@modell('Rollleiter', 'Bibliotheksleiter auf Rollen', 'Architektur', 'Leitern vor den Regalen (aus Code)', anzahl=8, ao=0.2, note='Zusätzlicher Clip „Rollen“; oben am Regal ist z = 0, der Fuß steht bei z = 0,75')
def leiter(a):
    S.spar = not ganz()
    L = M(); H, T, B = 2.90, 0.75, 0.26; n = np.array([0, H, -T]) / np.hypot(H, T); w = np.degrees(np.arctan2(T, H)); l = np.hypot(H, T)
    for s in (-1, 1):
        L += quader(0.052, l - 0.10, 0.075, 'nuss', 0.010, 1, tl=0.25, lf=True).r(-w, 0, 0).t(s * B, H / 2 + 0.03, T / 2); L += dreh(spline([(0.020, 0), (0.030, 0.012), (0.014, 0.028), (0.028, 0.055), (0.022, 0.078), (0, 0.098)], 4), 16, 'metall', GOLD, 1.0).r(-w, 0, 0).t(s * B, H - 0.02, 0.005)
        L += quader(0.066, 0.13, 0.090, 'metall', 0.008, 1, GOLD, g=1.0).r(-w, 0, 0).t(s * B, 0.135, T - 0.022)
        # Haken an der Laufstange
        L += rohr(bogen([(s * B, H - 0.30, 0.075), (s * B, H - 0.24, 0.02), (s * B, H - 0.20, -0.05), (s * B, H - 0.26, -0.085)], 5), 0.011, 9, 'metall', GOLD, 1.0)
    for i in range(1, 10):
        k = i / 10.0; y = H * k; z = T * (1 - k); L += quader(2 * B - 0.03, 0.028, 0.095, 'eiche', 0.007, 0, tl=0.2, lf=True).t(0, y, z); L += leiste(2 * B - 0.05, 0.008, 0.006).t(0, y - 0.004, z + 0.0495) if voll() else M()
        for s in (-1, 1): L += niete(0.0085).t(s * B, y, z + 0.043) if voll() else M()
    L += kurvbrett((-0.235, 0.235), lambda x: 0 * x, lambda x: 0.10 + 0.075 * np.cos(np.clip(x / 0.235, -1, 1) * np.pi / 2) ** 1.4, 0.028, 0.007, 'nuss').r(-w, 0, 0).t(0, H - 0.17, 0.045); L += juwel(0.022, 0.034, d=0.010).r(-w, 0, 0).t(0, H - 0.075, 0.036)
    if voll():
        for s in (-1, 1): L += schnecke(0.030, 1.5, 0.004, spiegel=s > 0).r(-w, 0, 0).t(s * 0.085, H - 0.10, 0.043)
    a.teil(L, (0, 0, 0), None, name='MO_Rollleiter_Leiter')
    for s in (-1, 1):   # Räder mit Speichen
        R = dreh(spline([(0.036, -0.012), (0.052, -0.010), (0.052, 0.010), (0.036, 0.012)], 2), 26, 'metall', GOLD, 1.0, laengs=False) + dreh([(0.0365, 0.012), (0.036, -0.012)], 26, 'metall', GOLD2, 1.0, hohl=True, laengs=False) + dreh([(0, -0.018), (0.014, -0.018), (0.014, 0.018), (0, 0.018)], 14, 'metall', GOLD, 1.0)
        for k in range(6 if voll() else 3): R = R + rohr([(0.01, 0, 0), (0.04, 0, 0)], 0.005, 6, 'metall', GOLD, 1.0, zu=False).r(0, k * 360 / (6 if voll() else 3), 0)
        a.teil(R.r(90, 0, 0).t(s * B, 0.053, T), (s * B, 0.053, T), None, name=f'MO_Rollleiter_Rad{"R" if s > 0 else "L"}')
    a.clips.append(('Rollen', clip_rollen))


@modell('Wegweiser', 'Wegweiser mit Laterne', 'Architektur', 'Pfosten „Zur Empore“ (aus Code)', anzahl=2, ao=0.25, note='Laterne schaukelt; die Schrift kommt wie bisher aus dem Spiel')
def wegweiser(a):
    a += dreh(spline([(0, 0), (0.17, 0), (0.185, 0.02), (0.165, 0.05), (0.10, 0.075), (0.062, 0.12), (0.045, 0.16)], 4, (1,)), 28, 'stein', '#f0e6d6', laengs=False); a += dreh(spline([(0.042, 0.14), (0.050, 0.20), (0.040, 0.26), (0.036, 1.0), (0.048, 1.06), (0.036, 1.12), (0.034, 1.95), (0.048, 2.02), (0.036, 2.08), (0.036, 2.62), (0.046, 2.66)], 5), 22, 'nuss', None, 0.1, mod=(lambda t, y: 1 + 0.08 * np.cos(5 * t + 12 * y) * ((y > 0.3) & (y < 1.9))) if voll() else None)
    for y, r in ((0.26, 0.042), (1.06, 0.050), (2.02, 0.050)): a += wulst(r, y, 0.014, 0.009, 22)
    a += dreh(spline([(0.040, 2.655), (0.062, 2.675), (0.026, 2.70), (0.050, 2.74), (0.030, 2.79), (0, 2.80)], 4), 20, 'metall', GOLD, 1.0); a += kristall(0.035, 0.15, 6, 'aqua', '#8ff6ff', 0.3).t(0, 2.86, 0)
    a += rohr(bogen([(0.03, 2.58, 0), (0.18, 2.66, 0), (0.33, 2.66, 0), (0.40, 2.60, 0)], 6), lambda t: 0.013 - 0.004 * t, 10, 'metall', GOLD, 1.0); a += rohr(bogen([(0.036, 2.45, 0), (0.13, 2.50, 0), (0.22, 2.655, 0)], 6), 0.008, 8, 'metall', GOLD, 1.0)
    p = (0.40, 2.60, 0); m = kette((0, 0, 0), (0, -0.07, 0), 0.030, d=0.0035, b=0.016) + dreh(spline([(0.072, -0.145), (0.066, -0.125), (0.030, -0.095), (0.012, -0.075), (0, -0.07)], 3), 18, 'metall', GOLD, 1.0, laengs=False) + dreh([(0, -0.29), (0.050, -0.285), (0.062, -0.27), (0, -0.265)], 18, 'metall', GOLD, 1.0, laengs=False) + kugel(0.045, 18, 'metall', '#ffd070').stoff('flamme').verlauf('#ff9030', '#fff0b0').t(0, -0.205, 0)
    for k in range(5): w = k * TAU / 5; m = m + rohr([(np.cos(w) * 0.058, -0.14, np.sin(w) * 0.058), (np.cos(w) * 0.062, -0.205, np.sin(w) * 0.062), (np.cos(w) * 0.052, -0.275, np.sin(w) * 0.052)], 0.004, 6, 'metall', GOLD, 1.0, zu=False)
    a.teil(m.t(*p), p, pendelt(5, 4, (0.3, 0, 1))); a.licht.append((0.40, 2.395, 0))


def rahmenprofil(): return np.array([[-0.5, -0.4], [0.5, -0.4], [0.5, 0.15], [0.30, 0.5], [0.05, 0.28], [-0.22, 0.42], [-0.5, 0.05]])


@modell('Schild', 'Schilderrahmen mit Ranken', 'Architektur', 'Rahmen um Orts- und Namensschilder (bisher ohne)', anzahl=12, boden=False, wand=True, ao=0.1, note='Für Schilder im Format 4 : 1, 1 m breit; wird auf die Schildbreite skaliert')
def schild(a):
    w, h = 0.5, 0.125; q = recht2d(2 * w + 0.030, 2 * h + 0.030, 0.030, 4); p = np.vstack([q, q[:1]]); a += rohr(np.c_[p, 0 * p[:, 0]], 0.0125, 10 if voll() else 10, 'metall', GOLD, 1.0, geschlossen=True)
    a += platte(recht2d(2 * w + 0.03, 2 * h + 0.03, 0.030, 4), 0.014, 0.003, 'nuss').t(0, 0, -0.022)
    for s in (-1, 1): a += platte(raute2d(0.024, 0.036), 0.014, 0.003, 'metall', GOLD, 1.0).t(s * (w + 0.018), 0, 0.004); a += juwel(0.011, 0.018, d=0.008).t(s * (w + 0.018), 0, 0.016)
    a += juwel(0.018, 0.026, d=0.010).t(0, h + 0.032, 0.006); a += juwel(0.013, 0.018, d=0.008).t(0, -h - 0.024, 0.006)
    if voll():
        for s in (-1, 1):
            for t, x in ((1, 0.062), (-1, 0.055)): a += schnecke(0.024, 1.5, 0.0045, spiegel=s > 0).s_(1, t, 1).t(s * x, t * (h + 0.030), 0.006); a += schnecke(0.017, 1.4, 0.0036, spiegel=s < 0).s_(1, t, 1).t(s * (x + 0.052), t * (h + 0.024), 0.006)


@modell('Spiegel', 'Zauberspiegel', 'Architektur', 'Goldrahmen des Spiegels im Zimmer (aus Code)', wand=True, ao=0.25, note='Kristalle pulsen, Runensterne kreisen; das Spiel legt sein schimmerndes Glas davor')
def spiegel(a):
    w, y0, y1 = 0.79, 0.26, 2.84; ym = 1.55
    q = recht2d(1.58 + 0.12, 2.58 + 0.12, 0.05, 4); p = np.vstack([q, q[:1]]); P = np.c_[p[:, 0], p[:, 1] + ym, np.full(len(p), 0.035)]
    a += rohr(P, 1, 0, 'nuss', None, 0.1, quer=recht2d(0.150, 0.070, 0.016, 3) if voll() else recht2d(0.15, 0.07), up=(0, 0, 1), geschlossen=True, runde=voll())
    for o, r, z in ((0.012, 0.013, 0.068), (0.115, 0.016, 0.068), (0.062, 0.0075, 0.074)): q = recht2d(1.58 + 2 * o, 2.58 + 2 * o, 0.03 + o * 0.5, 4); p = np.vstack([q, q[:1]]); a += rohr(np.c_[p[:, 0], p[:, 1] + ym, np.full(len(p), z)], r, 9, 'metall', GOLD, 1.0, geschlossen=True)
    a += platte(recht2d(1.66, 2.66), 0.014, 0, 'email', '#ffffff', 0.35, u0=0.36).verlauf('#a0b0d8', '#ffffff').t(0, ym, 0.027)   # Glas (im Spiel verdeckt)
    for s in (-1, 1):
        for y in np.linspace(0.62, 2.48, 5): a += stern(0.034, 0.006).t(s * 0.852, y, 0.071) if voll() else M()
        a += kurvbrett((-0.16, 0.16), lambda x: 0 * x, lambda x: 0.16 - 0.35 * np.abs(x) ** 1.2, 0.30, 0.016, 'nuss').t(s * 0.72, 0.0, 0.10); a += tatze(0.075, 0.055).t(s * 0.72, 0, 0.235)
        a.teil(juwel(0.046, 0.070, d=0.020).t(s * 0.852, y1 + 0.062, 0.074), (s * 0.852, y1 + 0.062, 0.074), pulst(0.05, 4, ph=0.25 * (s + 1))); a.teil(juwel(0.046, 0.070, d=0.020).t(s * 0.852, y0 - 0.062, 0.074), (s * 0.852, y0 - 0.062, 0.074), pulst(0.05, 4, ph=0.25 * (s + 1) + 0.2))
    a += kurvbrett((-0.62, 0.62), lambda x: 2.93 + 0 * x, lambda x: 2.965 + 0.20 * np.cos(np.clip(x / 0.62, -1, 1) * np.pi / 2) ** 1.5 + 0.012 * np.cos(x * 18), 0.055, 0.012, 'nuss').t(0, 0, 0.035)
    a += platte(mond2d(0.105), 0.022, 0.006, 'metall', GOLD, 1.0).r(0, 0, -20).t(-0.015, 3.06, 0.062); a += stern(0.055, 0.012).t(0.065, 3.07, 0.064)
    if voll():
        for s in (-1, 1): a += schnecke(0.075, 1.6, 0.011, spiegel=s > 0).t(s * 0.225, 3.02, 0.068); a += schnecke(0.052, 1.5, 0.008, spiegel=s < 0).t(s * 0.385, 2.985, 0.068); a += eule(0.24, 'metall', GOLD, 1.0, 6000).t(s * 0.80, 2.945, 0.045)
    a += quader(1.30, 0.075, 0.070, 'nuss', 0.014, 0, lf=True).t(0, 0.10, 0.06); a += band(1.20, 0.040).t(0, 0.10, 0.0957)
    for k in range(4): w_ = k * TAU / 4; x, y = 0.60 * np.cos(w_ + 0.6), 1.75 + 0.75 * np.sin(w_ + 0.6); a.teil(platte(stern2d(8, 0.012, 0.032, 0.020), 0.006, 0.001, 'metall', '#8ff6ff').t(0, 0, -0.003).stoff('aqua').t(x, y, 0.13), (x, y, 0.13), dreht(2 + k, (0, 1, 0), bob=0.05, bob_c=2 + k % 2, ph=k * 0.25))


def rahmenleiste(l):
    q = np.array([[-0.046, -0.026], [0.046, -0.026], [0.046, 0.006], [0.030, 0.030], [0.010, 0.012], [-0.016, 0.020], [-0.034, 0.004], [-0.046, 0.004]]); m = rohr([(-l / 2, 0, 0), (l / 2, 0, 0)], 1, 0, 'metall', GOLD, 1.0, quer=q if voll() else q[[0, 1, 3, 5, 7]], up=(0, 0, 1), runde=False, zu=False)
    return m


@modell('Bilderrahmen_Leiste', 'Bilderrahmen: Leiste', 'Architektur', 'Gemälderahmen (aus Code)', anzahl=24, boden=False, ao=0.05, note='1 m lang in x, Bildseite unten; wird gestreckt')
def rleiste(a):
    m = rahmenleiste(1.0); a += m if m.P[m.P[:, 1].argmin(), 1] < -0.04 else m; a += band(1.0, 0.026, 'schnitz').r(0, 0, 0).t(0, -0.010, 0.0218) if False else M()


def rahmenecke():
    m = platte(np.array([[-0.052, -0.052], [0.085, -0.052], [0.060, -0.010], [0.052, 0.052], [-0.010, 0.060], [-0.052, 0.085]])[:, ::1], 0.030, 0.006, 'metall', GOLD, 1.0).t(0, 0, -0.024) + stern(0.036, 0.006).t(0.004, 0.004, 0.006) + juwel(0.010, 0.010, d=0.008).t(0.004, 0.004, 0.013)
    if voll(): m = m + schnecke(0.024, 1.5, 0.005).r(0, 0, -90).t(0.095, -0.004, 0.008) + schnecke(0.024, 1.5, 0.005, spiegel=True).r(0, 0, 0).t(-0.004, 0.095, 0.008)
    return m


@modell('Bilderrahmen_Ecke', 'Bilderrahmen: Ecke', 'Architektur', 'Gemälderahmen (aus Code)', anzahl=24, boden=False, ao=0.05, note='Untere linke Ecke; für die anderen Ecken drehen')
def recke(a): a += rahmenecke()


@modell('Bilderrahmen', 'Gemälderahmen', 'Architektur', 'Beispiel, zusammengesetzt aus Leiste und Ecke', anzahl=6, kit='einzeln', boden=False, wand=True, ao=0.1, note='Fertiger Rahmen für 1,2 × 0,9 m; im Spiel werden Leiste und Ecke für jede Bildgröße gesetzt')
def bilderrahmen(a):
    w, h = 0.6, 0.45
    for k, (x, y, l) in enumerate(((0, -h - 0.04, 2 * w), (w + 0.04, 0, 2 * h), (0, h + 0.04, 2 * w), (-w - 0.04, 0, 2 * h))): a += rahmenleiste(l).r(0, 0, k * 90).t(x, y, 0)
    for k, (x, y) in enumerate(((-w - 0.04, -h - 0.04), (w + 0.04, -h - 0.04), (w + 0.04, h + 0.04), (-w - 0.04, h + 0.04))): a += rahmenecke().r(0, 0, k * 90).t(x, y, 0)
    a += quader(2 * w, 2 * h, 0.01, 'papier', 0, 0, '#e8dcc0', tl=0.3).t(0, 0, -0.016); a += platte(mond2d(0.16), 0.004, 0.001, 'email', '#ffffff', 0.2, u0=0.36).t(-0.03, 0.02, -0.010); a += stern(0.07, 0.005).t(0.08, 0.05, -0.010)


@modell('Kuppelgesims', 'Sternengesims unter der Kuppel', 'Architektur', 'Steinkranz am Kuppelfuß (aus Code)', boden=False, ao=0.4, note='Voller Ring, Ursprung am Kuppelfuß in der Hallenmitte')
def gesims(a):
    n = 128 if voll() else 48; q = [(11.50, -0.70), (11.40, -0.70), (11.36, -0.62), (11.40, -0.56), (11.42, -0.30), (11.34, -0.24), (11.24, -0.20), (11.12, -0.10), (11.09, 0.02), (11.14, 0.14), (11.26, 0.22), (11.48, 0.25)]
    a += dreh(spline(q, 2, (1, 4, 11)) if voll() else q, n / S.q, 'stein', '#f0e6d6', laengs=False, hart=30, skal=0.7)
    a += dreh([(11.425, -0.545), (11.385, -0.535), (11.395, -0.325), (11.43, -0.315)], n / S.q, 'gold', None, 0.3, laengs=False, hart=30, band=True, skal=0.4) if False else M()
    for y, r in ((-0.545, 11.405), (-0.315, 11.405), (0.02, 11.085)): a += wulst(r, y, 0.020, 0.018, n / S.q)
    for k in range(32):
        m = stern(0.105, 0.014, 8) if k % 2 == 0 else platte(raute2d(0.045, 0.080), 0.014, 0.003, 'metall', GOLD, 1.0); a += m.r(0, 180, 0).t(0, -0.43, 11.405).r(0, k * 11.25, 0)
    if voll():
        for k in range(96): a += quader(0.16, 0.085, 0.10, 'stein', 0.010, 0, '#fff6e6', bs=1).t(0, -0.165, 11.32).r(0, k * 3.75, 0)


@modell('Wandpfosten', 'Fachwerkpfosten', 'Architektur', 'Holzpfosten in Laden und Zimmer (aus Code)', anzahl=20, ao=0.2, note='4,8 m hoch; wird auf die Raumhöhe skaliert')
def pfosten(a):
    S.spar = True; H = 4.8; a += quader(0.185, H, 0.185, 'nuss', 0.020, 1, tl=0.7, lf=True).t(0, H / 2, 0); a += quader(0.235, 0.26, 0.235, 'nuss', 0.018, 1, lf=True).t(0, 0.13, 0); a += quader(0.225, 0.16, 0.225, 'nuss', 0.018, 1, lf=True).t(0, H - 0.08, 0)
    for y in (0.29, 1.15, H - 0.20): a += quader(0.202, 0.034, 0.202, 'metall', 0.006, 0, GOLD, g=1.0, tl=1).t(0, y, 0)
    for k in range(4): a += (stern(0.055, 0.007).t(0, 0.13, 0.118) + band(0.62, 0.060, 'schnitz').r(0, 0, 90).t(0, 0.72, 0.0940) + juwel(0.020, 0.034, d=0.010).t(0, 2.3, 0.0925)).r(0, k * 90, 0)
    for k in range(4): a += (kurvbrett((0.0, 0.34), lambda x: -0.36 * (1 - np.clip(x / 0.34, 0, 1)) ** 1.8, lambda x: 0 * x, 0.075, 0.010, 'nuss').t(0.09, H - 0.17, 0)).r(0, k * 90, 0) if k % 2 == 0 else M()
    if not ganz(): m = a.fest; z = m.P[m.F][:, :, 2].max(1) > 0.004; m.F = m.F[z]; m.K = m.K[z]   # Rückseite steckt in der Wand (Vorderseite +z)


@modell('Holzscheite', 'Kaminholz im Korb', 'Architektur', 'Brennholz neben der Tür (aus Code)', ao=0.12, note='Vier Scheite, Mitte unten im Ursprung')
def scheite(a):
    from m_moebel import scheit
    for i in range(4): a += scheit(0.60, 0.072, 5 + i).r(0, 90, 0).t((i % 2 - 0.5) * 0.158, 0.072 + (i // 2) * 0.135, 0.010 * (i % 3))
    for z in (-0.17, 0.17): a += rohr([(-0.155, 0.075, z), (-0.10, 0.004, z), (0.10, 0.004, z), (0.158, 0.075, z), (0.150, 0.215, z), (0.08, 0.285, z), (-0.08, 0.285, z), (-0.150, 0.215, z)], 0.008, 7, 'seil', KORDEL, geschlossen=False); a += kugel(0.016, 8, 'seil', KORDEL).t(0.0, 0.290, z)


@modell('Schilderkette', 'Goldkette für die Hängeschilder', 'Architektur', 'Ketten der beiden Hängeschilder (aus Code)', anzahl=4, boden=False, ao=0.03, note='0,42 m lang, Mitte im Ursprung')
def skette(a): a += kette((0, 0.21, 0), (0, -0.21, 0), 0.052)
