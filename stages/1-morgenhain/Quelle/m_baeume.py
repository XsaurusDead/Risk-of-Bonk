"""Bäume des Graslands. Maße, Ursprung und Farbstimmung wie bei den bisherigen Bäumen gleichen Namens."""
from teile import *
from natur import *

LAUB = {'eiche': ['#2c6a26', '#62a838', '#a6d850', '#e2f58a'], 'wald': ['#1f5a28', '#4a963a', '#80c44e', '#c2ea7c'], 'birke': ['#6a9a2a', '#aed048', '#dcea6c', '#fbffb0'], 'rot': ['#8a2410', '#dc5a1c', '#ff943a', '#ffd284'],
        'kirsche': ['#b8567c', '#f09cb8', '#ffd0de', '#ffffff'], 'blau': ['#1c3486', '#3e6ad0', '#6c9cf6', '#c0dcff'], 'blut': ['#6a0e18', '#c42a34', '#f0524c', '#ffa080']}
NADEL = {'tanne': ['#145048', '#2e8468', '#5cb88e', '#b8f0cc'], 'kiefer': ['#184a22', '#357c34', '#66b048', '#b8e274'], 'riese': ['#1a4e1e', '#3f8430', '#74ba44', '#c2e872']}


def baum(a, pfad, radien, B, n, la, br, farben, form='oval', rinde='rinde', rc='#9a7050', wurzel=0.9, wh=0.55, lappen=5, seed=1, akzent=None, akz=0.0, haengen=0.25, grad=1.1, moos=None, astr=0.42, stoff='blatt', zweige=2, hell=0.0, skal=1.0, heb=0.18, weich=0.72, zottig=0.10, kernfarbe=None, ns=18):
    a += stamm(pfad, radien, ns, rinde, rc, wurzel, wh, lappen, seed=seed, skal=skal, moos=moos); a += aeste(a, pfad, radien, B, rc, rinde, rf=astr, seed=seed + 1, zweige=zweige, heb=heb)
    A = np.asarray(pfad, float)
    for i, m in enumerate(krone(B, n, la, br, farben, form, seed + 2, akzent=akzent, akz=akz, haengen=haengen, stoff=stoff, hell=hell, weich=weich, zottig=zottig, kernfarbe=kernfarbe)):
        b = B[i]; p = bei(A, 0.7); w = np.arctan2(b[2] - p[2], b[0] - p[0]); a.wiege(m, (p + b[:3]) / 2, grad, 2 + i % 3, (np.sin(w), 0, -np.cos(w)), ph=(i * 0.377) % 1)


# ---------------------------------------------------------------- Laubbäume
@modell('Oak', 'Weideneiche', 'Bäume', 'RW_Oak', stufen=1, ao=1.0, note='Laubwolken wiegen sich im Wind')
def eiche(a):
    B = np.vstack([wolken(11, (0.15, 5.7, -0.1), (2.9, 1.9, 2.8), 1.35, 3, 0.18, 0.78), [[0.1, 6.9, 0, 1.75, 1.45, 1.75], [0.1, 5.6, 0, 2.1, 1.6, 2.1]]])
    baum(a, [(0, -0.25, 0), (0.05, 0.9, 0.02), (-0.06, 2.0, 0.05), (0.05, 3.2, 0), (0.12, 4.6, -0.05), (0.1, 5.6, 0)], [0.42, 0.36, 0.33, 0.30, 0.22, 0.12], B, 8200, 0.36, 0.23, LAUB['eiche'], 'eiche', rc='#a8724e', wurzel=1.1, seed=11, moos='#6a8a34')


@modell('Birch', 'Lichtbirke', 'Bäume', 'RW_Birch', stufen=1, ao=0.9, note='Laubwolken wiegen sich im Wind')
def birke(a):
    B = np.array([[0.1, 9.3, 0, 1.15, 1.35, 1.15], [0.9, 8.2, 0.4, 1.25, 1.2, 1.2], [-0.9, 7.9, -0.3, 1.25, 1.25, 1.2], [0.2, 7.5, -1.0, 1.2, 1.15, 1.15], [-0.3, 7.0, 1.0, 1.2, 1.2, 1.15], [1.3, 6.3, -0.3, 1.2, 1.1, 1.15], [-1.35, 6.0, 0.3, 1.1, 1.05, 1.05], [0.4, 5.6, 1.2, 1.05, 0.95, 1.0], [0.0, 5.4, -1.1, 1.0, 0.9, 1.0], [0.0, 6.8, 0, 1.4, 1.9, 1.4]])
    baum(a, [(0, -0.25, 0), (0.10, 1.4, 0.03), (0.02, 3.0, -0.05), (-0.08, 4.8, 0.02), (0.05, 6.6, 0.05), (0.08, 8.6, 0)], [0.27, 0.22, 0.19, 0.16, 0.11, 0.04], B, 7600, 0.26, 0.19, LAUB['birke'], 'spitz', 'birke', '#fffaf2', wurzel=0.75, wh=0.35, seed=21, haengen=0.55, grad=1.5, astr=0.34)


@modell('Cherry', 'Blütenkirsche', 'Bäume', 'RW_Cherry', stufen=1, ao=1.1, note='Blütenwolken wiegen sich; helle Einzelblüten')
def kirsche(a):
    B = np.vstack([wolken(13, (0.1, 6.6, -0.2), (4.6, 2.3, 4.2), 1.75, 5, 0.18, 0.82, 0.65), [[0.1, 8.8, -0.2, 2.5, 1.9, 2.4], [0.1, 6.9, -0.2, 3.1, 2.0, 3.0]]])
    baum(a, [(0, -0.3, 0), (0.12, 0.9, 0.05), (-0.18, 2.0, -0.02), (0.05, 3.2, 0.08), (0.15, 4.8, -0.05), (0.1, 6.6, -0.1)], [0.58, 0.48, 0.44, 0.38, 0.27, 0.12], B, 9600, 0.34, 0.31, LAUB['kirsche'], 'keil', rc='#a06a60', wurzel=1.0, seed=31, akzent='#ffffff', akz=0.10, stoff='bluete', haengen=0.1, hell=0.10, heb=0.28)


@modell('CommonTree_2', 'Knorrige Linde', 'Bäume', stufen=1, ao=0.9, note='Laubwolken wiegen sich im Wind')
def linde(a):
    B = np.array([[-0.1, 6.35, 0.4, 1.05, 0.95, 1.05], [0.75, 5.6, 0.9, 1.0, 0.85, 1.0], [-0.95, 5.4, 0.2, 1.0, 0.85, 1.0], [0.3, 5.3, -0.7, 1.0, 0.85, 0.95], [-0.5, 4.75, 1.25, 0.95, 0.8, 0.95], [1.05, 4.6, 0.0, 0.8, 0.7, 0.85], [-1.1, 4.2, -0.6, 0.75, 0.65, 0.75], [0.0, 5.2, 0.3, 1.2, 1.1, 1.2]])
    baum(a, [(0, -0.3, 0), (0.10, 0.8, 0.02), (0.02, 1.8, 0.08), (-0.10, 2.9, 0.1), (0.02, 4.0, 0.2), (0.0, 5.4, 0.35)], [0.44, 0.33, 0.27, 0.23, 0.18, 0.07], B, 6200, 0.27, 0.19, LAUB['wald'], 'spitz', rc='#a07050', wurzel=1.2, wh=0.5, seed=41, moos='#5f8030')


@modell('CommonTree_4', 'Schlanke Esche', 'Bäume', stufen=1, ao=0.9, note='Laubwolken wiegen sich im Wind')
def esche(a):
    B = np.array([[0.35, 7.75, 0.1, 0.95, 0.8, 0.95], [0.95, 7.1, 0.35, 0.8, 0.65, 0.8], [-0.4, 7.15, -0.3, 0.85, 0.7, 0.85], [0.1, 6.7, 0.75, 0.75, 0.6, 0.75], [0.55, 6.55, -0.75, 0.8, 0.62, 0.8], [-0.95, 5.6, -0.9, 0.5, 0.42, 0.5], [0.3, 7.1, 0.0, 1.0, 0.9, 1.0]])
    baum(a, [(0, -0.3, 0), (0.16, 1.0, 0.03), (0.02, 2.4, -0.02), (-0.16, 3.8, 0.02), (-0.02, 5.2, 0.05), (0.25, 6.9, 0.05)], [0.40, 0.27, 0.22, 0.19, 0.15, 0.07], B, 4800, 0.27, 0.17, LAUB['wald'], 'lanze', rc='#ac7452', wurzel=1.1, wh=0.45, seed=51, astr=0.5)


@modell('CommonTree_5', 'Hainbuche', 'Bäume', stufen=1, ao=0.9, note='Laubwolken wiegen sich im Wind')
def hainbuche(a):
    B = np.array([[0.15, 5.65, -0.1, 0.95, 0.85, 0.95], [0.75, 4.95, 0.35, 0.95, 0.85, 0.95], [-0.7, 4.8, -0.35, 0.95, 0.85, 0.95], [0.1, 4.6, -0.95, 0.85, 0.75, 0.85], [-0.1, 4.45, 0.85, 0.85, 0.75, 0.85], [0.75, 3.95, -0.4, 0.8, 0.7, 0.8], [-0.75, 3.8, 0.4, 0.75, 0.65, 0.75], [0.05, 4.7, 0, 1.15, 1.2, 1.15]])
    baum(a, [(0, -0.3, 0), (-0.05, 0.8, 0.04), (0.08, 1.7, 0.0), (0.0, 2.7, -0.05), (0.02, 3.8, 0.02), (0.1, 5.0, 0)], [0.42, 0.30, 0.25, 0.22, 0.16, 0.06], B, 6000, 0.25, 0.17, LAUB['wald'], 'oval', rc='#a06e4e', wurzel=1.25, wh=0.5, seed=61, moos='#5f8030')


@modell('Birch_2', 'Feuerbirke', 'Bäume', stufen=1, ao=0.9, note='Laubwolken wiegen sich im Wind')
def feuerbirke(a):
    B = np.array([[0.1, 12.1, -0.5, 0.9, 0.95, 0.9], [0.7, 11.1, -0.2, 1.05, 0.9, 1.0], [-0.7, 10.7, -0.8, 1.05, 0.95, 1.0], [0.3, 9.9, -1.5, 1.0, 0.85, 0.95], [1.2, 9.5, -0.6, 1.05, 0.9, 1.0], [-0.9, 9.1, 0.0, 1.1, 0.95, 1.0], [0.4, 8.6, 0.5, 1.0, 0.85, 0.95], [2.0, 7.9, -0.9, 1.0, 0.8, 0.95], [-1.6, 7.7, -1.1, 0.95, 0.8, 0.9], [0.8, 7.2, -1.8, 0.9, 0.75, 0.9], [0.1, 9.8, -0.5, 1.2, 1.9, 1.2]])
    baum(a, [(0, -0.45, 0), (0.12, 2.0, -0.02), (-0.05, 4.4, -0.1), (0.10, 6.8, -0.3), (0.05, 9.2, -0.45), (0.1, 11.8, -0.5)], [0.30, 0.23, 0.19, 0.15, 0.10, 0.04], B, 7800, 0.30, 0.22, LAUB['rot'], 'spitz', 'birke', '#fffaf2', wurzel=0.8, wh=0.4, seed=71, haengen=0.45, grad=1.4, astr=0.36)


def blaubaum(a, pfad, radien, B, seed):
    baum(a, pfad, radien, B, 9200, 0.42, 0.24, LAUB['blau'], 'lanze', rc='#94684e', wurzel=1.3, wh=1.0, lappen=6, seed=seed, haengen=0.15, grad=0.9, heb=0.10, moos='#3a6a6a', hell=0.04)


@modell('TallThick_1', 'Mondblauer Wolkenbaum', 'Bäume', stufen=1, ao=1.4, note='Laubwolken wiegen sich im Wind')
def blau1(a):
    B = np.array([[0, 13.3, 0, 2.0, 1.25, 1.9], [1.9, 12.3, 0.8, 1.7, 1.0, 1.6], [-1.8, 12.1, -0.6, 1.8, 1.05, 1.6], [0.3, 12.0, -1.9, 1.6, 0.95, 1.6], [-0.4, 11.7, 2.0, 1.7, 1.0, 1.6], [2.9, 10.5, -0.8, 1.45, 0.85, 1.35], [-2.9, 10.2, 0.7, 1.5, 0.85, 1.35], [1.0, 9.9, 2.6, 1.4, 0.8, 1.35], [-1.0, 9.5, -2.9, 1.35, 0.8, 1.3], [2.0, 8.2, 1.6, 1.15, 0.7, 1.1], [-2.1, 8.0, -1.2, 1.1, 0.65, 1.05], [0, 11.6, 0, 2.1, 1.5, 2.0]])
    blaubaum(a, [(0, -0.3, 0), (0.05, 2.0, 0.03), (-0.05, 4.5, 0), (0.05, 7.0, 0.02), (0, 9.8, 0), (0, 12.8, 0)], [0.72, 0.52, 0.45, 0.40, 0.30, 0.10], B, 81)


@modell('TallThick_3', 'Geneigter Wolkenbaum', 'Bäume', stufen=1, ao=1.4, note='Laubwolken wiegen sich im Wind')
def blau3(a):
    B = np.array([[-2.6, 13.6, 0, 1.9, 1.2, 1.8], [-1.0, 12.9, 0.7, 1.7, 1.0, 1.6], [-4.0, 12.4, -0.5, 1.7, 1.0, 1.6], [-2.4, 12.2, -1.9, 1.7, 0.95, 1.6], [-2.8, 11.9, 1.9, 1.7, 0.95, 1.6], [0.6, 11.4, -0.6, 1.5, 0.85, 1.4], [-4.4, 10.6, 1.0, 1.35, 0.8, 1.3], [-0.6, 10.4, 2.3, 1.4, 0.8, 1.3], [-3.0, 10.2, -2.7, 1.3, 0.75, 1.25], [1.2, 9.3, 0.6, 1.1, 0.65, 1.05], [-2.2, 12.0, 0, 2.0, 1.4, 1.9]])
    blaubaum(a, [(0, -0.3, 0), (0.45, 1.8, 0.05), (0.35, 4.2, 0.08), (-0.35, 6.8, 0.02), (-1.35, 9.6, 0), (-2.4, 12.8, 0)], [0.74, 0.54, 0.46, 0.41, 0.31, 0.10], B, 91)


@modell('TwistedTree_1', 'Drehahorn, vom Wind geneigt', 'Bäume', stufen=1, ao=1.4, note='Laubwolken wiegen sich im Wind')
def ahorn1(a):
    B = np.array([[5.0, 13.6, -1.0, 2.1, 1.35, 2.0], [7.6, 12.6, -1.4, 2.0, 1.25, 1.9], [3.0, 12.4, 0.2, 1.8, 1.2, 1.7], [5.4, 12.0, 1.4, 1.9, 1.2, 1.8], [4.6, 11.6, -3.4, 1.9, 1.15, 1.8], [9.0, 10.9, -2.2, 1.6, 1.0, 1.5], [7.4, 10.4, 0.6, 1.6, 1.0, 1.5], [2.0, 10.4, -1.9, 1.5, 0.95, 1.4], [6.6, 9.8, -4.0, 1.4, 0.9, 1.4], [3.6, 9.4, 1.9, 1.35, 0.85, 1.3], [5.2, 11.8, -1.0, 2.6, 1.7, 2.4]])
    baum(a, [(0, -0.3, 0), (0.5, 1.4, 0.2), (0.4, 3.0, -0.1), (1.3, 4.8, -0.4), (2.4, 6.8, -0.3), (3.6, 9.0, -0.7), (4.8, 12.4, -1.0)], [0.92, 0.66, 0.58, 0.52, 0.42, 0.30, 0.10], B, 9000, 0.40, 0.33, LAUB['blut'], 'keil', rc='#a2928a', wurzel=1.2, wh=0.9, lappen=6, seed=101, grad=0.9, akzent='#ff9a50', akz=0.06, moos='#5a7034', heb=0.22)


@modell('TwistedTree_2', 'Drehahorn, hochgewachsen', 'Bäume', stufen=1, ao=1.4, note='Laubwolken wiegen sich im Wind')
def ahorn2(a):
    B = np.array([[-1.2, 16.2, -1.0, 1.9, 1.35, 1.8], [0.7, 15.0, -0.4, 1.8, 1.2, 1.7], [-3.0, 14.6, -1.4, 1.8, 1.2, 1.7], [-1.0, 14.2, -2.9, 1.7, 1.1, 1.6], [-1.6, 13.8, 0.9, 1.75, 1.15, 1.65], [2.0, 12.9, -1.0, 1.5, 0.95, 1.4], [-4.3, 12.6, -0.6, 1.5, 0.95, 1.4], [0.4, 12.2, 1.5, 1.5, 0.95, 1.4], [-2.4, 11.8, -3.5, 1.4, 0.9, 1.35], [1.8, 10.8, -2.4, 1.3, 0.85, 1.25], [-1.0, 14.2, -0.9, 2.3, 1.8, 2.2]])
    baum(a, [(0, -0.3, 0), (-0.3, 1.6, 0.15), (0.35, 3.6, 0.1), (0.1, 5.8, -0.35), (-0.55, 8.2, -0.3), (-0.4, 11.0, -0.7), (-1.1, 14.8, -1.0)], [0.90, 0.64, 0.56, 0.50, 0.41, 0.29, 0.10], B, 9000, 0.40, 0.33, LAUB['blut'], 'keil', rc='#a2928a', wurzel=1.2, wh=0.9, lappen=6, seed=111, grad=0.9, akzent='#ff9a50', akz=0.06, moos='#5a7034', heb=0.22)


# ---------------------------------------------------------------- Nadelbäume
def tanne(a, h0, h, R, farben, stamm_r, seed, quirle=22, je_q=10, haeng=0.42, rc='#a27052', profil=None, achse=None, br=0.36, auf=0.0, grad=0.8, paare=10, neig=-0.05, ab=0.72, wurzel=0.9):
    A = [(0, -0.28, 0)] + [((achse(y)[0] if achse else 0), y, (achse(y)[1] if achse else 0)) for y in (h * 0.12, h * 0.35, h * 0.62, h * ab)]; a += stamm(A, [stamm_r * 1.15, stamm_r, stamm_r * 0.8, stamm_r * 0.5, stamm_r * 0.22], 14, 'rinde', rc, wurzel, 0.45, 5, seed=seed, moos='#4f7a3a')
    for i, m in enumerate(nadelkrone(h0, h, R, farben, quirle, je_q, seed, haeng, profil, neig, achse, paare, br, auf)): a.wiege(m, (0, h0 + (h - h0) * i / 3, 0), grad * (0.6 + 0.4 * i), 2 + i, (0.6, 0, 0.8), ph=i * 0.13)
    if nah(): a.holz += [(np.cos(w) * R * 0.5, h0 + 0.5 * k, np.sin(w) * R * 0.5) for k, w in enumerate((0.4, 2.5, 4.4, 1.4, 5.5))]


@modell('Pine', 'Silbertanne', 'Bäume', 'RW_Pine', stufen=1, ao=0.8, note='Zweiglagen wiegen sich im Wind')
def silbertanne(a): tanne(a, 0.95, 8.15, 2.2, NADEL['tanne'], 0.21, 121, 24, 11, 0.40)


@modell('Pine_2', 'Bergkiefer', 'Bäume', stufen=1, ao=0.8, note='Zweiglagen wiegen sich im Wind')
def kiefer2(a): tanne(a, 1.35, 7.1, 2.3, NADEL['kiefer'], 0.22, 131, 17, 9, 0.52, profil=lambda t: (1 - t) ** 0.8 * (0.82 + 0.18 * np.cos(t * 31)) + 0.05, br=0.40)


@modell('Pine_4', 'Hohe Bergkiefer', 'Bäume', stufen=1, ao=0.8, note='Zweiglagen wiegen sich im Wind')
def kiefer4(a): tanne(a, 2.3, 9.95, 2.45, NADEL['kiefer'], 0.26, 141, 20, 9, 0.50, profil=lambda t: (1 - t) ** 0.75 * (0.80 + 0.20 * np.cos(t * 34 + 1)) + 0.05, br=0.42)


@modell('Pine_5', 'Schiefe Bergkiefer', 'Bäume', stufen=1, ao=0.8, note='Zweiglagen wiegen sich im Wind')
def kiefer5(a): tanne(a, 1.7, 8.45, 2.5, NADEL['kiefer'], 0.25, 151, 19, 9, 0.50, profil=lambda t: (1 - t) ** 0.75 * (0.82 + 0.18 * np.cos(t * 29 + 2)) + 0.05, br=0.41, achse=lambda y: (0.42 * np.sin(y / 8.45 * 2.2), -0.30 * np.sin(y / 8.45 * 1.6)))


def haengekiefer(a, h0, h, R, seed, quirle, je_q, r, profil):
    A = [(0, -0.35, 0), (0.05, h * 0.1, 0), (-0.05, h * 0.35, 0.03), (0.05, h * 0.65, 0), (0, h * 0.9, 0)]; a += stamm(A, [r * 1.3, r, r * 0.8, r * 0.5, r * 0.2], 18, 'rinde', '#9a6a4c', 1.1, 0.9, 6, seed=seed, moos='#4f7a3a'); g = np.random.default_rng(seed)
    # lange Äste, an denen Zweigvorhänge herabhängen
    q_ = max(4, int(quirle * je(voll=1, pc=0.8, pcm=0.6, pcf=0.6, q=0.6, qm=0.6, qf=0.5))); teile_ = [[], [], []]
    for i in range(q_):
        t = (i + 0.4) / q_; y = h0 + (h - h0) * t; z = max(3, int(je_q * je(voll=1, pc=0.85, pcm=0.7, pcf=0.6, q=0.7, qm=0.65, qf=0.6) * (1 - 0.45 * t)))
        for k in range(z):
            w = k * TAU / z + i * 0.9 + g.uniform(-0.2, 0.2); l = R * profil(t) * g.uniform(0.82, 1.08); d = np.array([np.cos(w), 0, np.sin(w)]); p1 = np.array([0, y, 0]) + d * l + np.array([0, -0.10 * l, 0]); pm = np.array([0, y, 0]) + d * l * 0.55 + np.array([0, 0.14 * l, 0]); Q = np.array([[0, y, 0], pm, p1])
            if nah() or mittel(): a += stamm(Q, [r * 0.28 * (1 - 0.6 * t), r * 0.18 * (1 - 0.6 * t), 0.012], 6, 'rinde', '#9a6a4c', rille=0, seg=2, zu=False, dunkel=1.0)
            m_ = max(2, int(9 * je(voll=1, pc=0.6, pcm=0.4, pcf=0.25, q=0.4, qm=0.33, qf=0.22)))
            for j in range(m_):
                u = 0.25 + 0.75 * (j + g.uniform(0.2, 0.8)) / m_; p = bei(Q, min(1, u)); s = np.array([-d[2], 0, d[0]]) * (1 if j % 2 else -1); rr = norm(d * 0.55 + s * g.uniform(0.2, 0.8) + np.array([0, -0.15, 0])); L = l * g.uniform(0.30, 0.46) * (1.1 if j == m_ - 1 else 1) * (1.45 if fern() else 1)
                teile_[min(2, int(t * 3))].append(nadelzweig(p, rr, L, 0.62 * L ** 0.5 * (1 if nah() else 1.5 if mittel() else 2.1), NADEL['riese'], 0.10 + 0.34 * t + 0.16 * u + g.normal(0, 0.05), g, 1.05, 8, 0.10))
            if j == 0 and nah(): a.holz.append(pm)
    for i, L in enumerate(teile_):
        if not L: continue
        X = [np.concatenate([o[k] for o in L]) for k in range(6)]; P = X[0]; aus = norm(np.c_[P[:, 0], np.full(len(P), R * 0.35), P[:, 2]]); a.wiege(blaetter(P, X[1], X[2], X[3], X[4], X[5], 'nadel', je(voll=1, pc=0), 'halm', 'laub', 0.6, g, falz=0.22, haeng=0.2, licht=aus, quer=1.0, verl=(0.62, 1.30)), (0, h0 + (h - h0) * (i / 3 + 0.2), 0), 0.8 + 0.3 * i, 2 + i, (0.6, 0, 0.8), ph=i * 0.13)


@modell('GiantPine_1', 'Trauerkiefer, uralt', 'Bäume', stufen=1, ao=1.2, note='Hängende Zweigvorhänge wiegen sich')
def riese1(a): haengekiefer(a, 4.2, 16.6, 4.4, 161, 11, 9, 0.52, lambda t: 0.95 * (1 - t) ** 0.62 * (0.75 + 0.45 * t * (1 - t) * 2.2) + 0.08)


@modell('GiantPine_3', 'Trauerkiefer, breit', 'Bäume', stufen=1, ao=1.2, note='Hängende Zweigvorhänge wiegen sich')
def riese3(a): haengekiefer(a, 4.6, 12.2, 6.0, 171, 8, 10, 0.60, lambda t: 0.98 * np.sqrt(np.maximum(0, 1 - (t * 0.96) ** 2.2)) + 0.05)


# ---------------------------------------------------------------- abgestorbene Bäume
def kahl(a, pfad, radien, rc, seed, n1=9, n2=4, l=0.36, ab=0.34, wurzel=1.0, wh=0.6, stoff='rinde', auf=0.55, haengend=0.0, bruch=False, rf=0.52):
    A = np.asarray(pfad, float); H = A[-1, 1]; g = np.random.default_rng(seed); a += stamm(pfad, radien, 18, stoff, rc, wurzel, wh, 6, rille=0.08, seed=seed, dunkel=0.8); n1_ = je(voll=n1, pcm=n1, pcf=max(5, int(n1 * 0.7)), q=n1, qm=max(5, int(n1 * 0.7)), qf=max(4, int(n1 * 0.5)))
    for i in range(n1_):
        t = ab + (0.97 - ab) * (i + 0.5) / n1_; p = bei(A, t); w = i * GOLDW + g.uniform(-0.4, 0.4); L = H * l * (1.15 - 0.75 * t) * g.uniform(0.75, 1.2); r = float(np.interp(t, np.linspace(0, 1, len(radien)), radien)) * rf; d = np.array([np.cos(w), auf + g.uniform(-0.15, 0.25) - haengend, np.sin(w)]); d /= np.linalg.norm(d)
        Q = [p]; q = p.copy(); dd = d.copy(); m_ = 5
        for k in range(m_): q = q + dd * L / m_; Q.append(q.copy()); dd = norm(dd + g.normal(0, 0.24, 3) + np.array([0, 0.10 - haengend * 0.3, 0]))
        a += stamm(Q, list(r * np.array([1.25, 0.95, 0.72, 0.5, 0.30, 0.08])), 9, stoff, rc, rille=0.06 if S.art == 'voll' else 0, seg=2, zu=False, seed=i, dunkel=1.0); a.holz += [bei(Q, 0.4), bei(Q, 0.65)]
        if fern() : continue
        for j in range(je(voll=n2, pc=n2 - 1, pcm=1, q=2, qm=1)):
            u = 0.3 + 0.6 * (j + 0.5) / n2; e = bei(Q, u); s = norm(d + g.normal(0, 0.75, 3) + np.array([0, 0.25 - haengend, 0])); l2 = L * g.uniform(0.28, 0.5) * (1.2 - u * 0.5); R2 = r * 0.42 * (1.1 - u * 0.6); z = [e, e + s * l2 * 0.5 + g.normal(0, 0.06 * l2, 3), e + norm(s + g.normal(0, 0.35, 3)) * l2]
            a += stamm(z, [R2, R2 * 0.6, R2 * 0.12], 6, stoff, rc, rille=0, seg=2, zu=False, seed=j, dunkel=1.0)
            if S.art == 'voll':
                for k in range(2): f = bei(z, 0.45 + 0.35 * k); a += stamm([f, f + norm(s + g.normal(0, 0.8, 3)) * l2 * 0.4], [R2 * 0.4, R2 * 0.06], 4, stoff, rc, rille=0, zu=False, dunkel=1.0)
    if bruch and nah():   # abgebrochene Spitze mit hellen Splittern
        p = A[-1]; n = je(voll=11, pc=7, q=4); r = radien[-1]
        for k in range(n): w = k * TAU / n; q = p + np.array([np.cos(w), 0, np.sin(w)]) * r * 0.6; a += rohr([q - [0, 0.1, 0], q + [np.cos(w) * 0.02, g.uniform(0.12, 0.42), np.sin(w) * 0.02]], lambda t: r * 0.42 * (1 - t) + 0.002, 4 / max(S.q, 1e-6) if not voll() else 5, 'eiche', '#ffe2b0')


@modell('Dead', 'Gebrochener Baum', 'Bäume', 'RW_Dead', stufen=1, ao=0.9, note='Mit gesplitterter Spitze; Nester und Pilze finden Halt')
def tot(a):
    kahl(a, [(0, -0.3, 0), (0.08, 1.2, 0.04), (-0.08, 2.8, -0.05), (0.10, 4.6, 0.02), (0.02, 6.2, -0.05), (0.12, 7.6, 0)], [0.50, 0.40, 0.35, 0.30, 0.23, 0.15], '#96705a', 181, 9, 4, 0.46, 0.26, bruch=True, rf=0.66)
    if nah():
        for k, (w, y, r) in enumerate(((0.6, 1.1, 0.20), (0.9, 1.38, 0.15), (0.3, 1.62, 0.12))): a += dreh(spline([(0, 0.0), (r * 0.7, -0.012), (r, 0.0), (r * 0.8, 0.035), (0, 0.05)], 3), 16, 'pilz', '#e0a860', hart=180).t(np.cos(w) * 0.42, y, np.sin(w) * 0.42)


@modell('DeadTree_2', 'Verkohlter Baum, ausladend', 'Bäume', stufen=1, ao=0.9, note='Feines Astwerk; brennt im Gewitter')
def tot2(a): kahl(a, [(0, -0.35, 0), (0.15, 1.4, 0.05), (0.02, 3.0, 0.15), (0.35, 5.0, 0.30), (0.75, 7.4, 0.45), (0.95, 10.4, 0.6)], [0.52, 0.40, 0.34, 0.27, 0.18, 0.05], '#6a5c5c', 191, 12, 4, 0.40, 0.24, wurzel=1.1)


@modell('DeadTree_3', 'Verkohlte Kiefer', 'Bäume', stufen=1, ao=0.9, note='Kahler Mast mit hängenden Aststümpfen; brennt im Gewitter')
def tot3(a): kahl(a, [(0, -0.35, 0), (-0.08, 2.0, 0.03), (0.05, 4.6, -0.05), (-0.15, 7.4, 0.0), (-0.35, 10.2, -0.08), (-0.55, 12.9, -0.1)], [0.46, 0.35, 0.30, 0.24, 0.16, 0.05], '#6c5e5e', 201, 16, 3, 0.24, 0.40, wurzel=0.9, auf=0.05, haengend=0.45)


# ---------------------------------------------------------------- Waldrand (steht immer weit weg: schlanke Fassungen)
def rand_(fn):
    def d(a):
        alt = (S.art, S.q); S.art, S.q = {'voll': ('pc', 0.62), 'pc': ('pcf', 0.14)}.get(S.art, ('qf', 0.12))
        try: fn(a)
        finally: S.art, S.q = alt
    return d


modell('Pine_1_rand', 'Waldrand: Bergkiefer', 'Waldrand', ao=0.8, kit='kit', note='Schlanke Fassung für den Horizont')(rand_(lambda a: tanne(a, 1.3, 7.0, 1.9, NADEL['kiefer'], 0.2, 211, 16, 9, 0.5)))
modell('Pine_3_rand', 'Waldrand: Schmalkiefer', 'Waldrand', ao=0.8, kit='kit', note='Schlanke Fassung für den Horizont')(rand_(lambda a: tanne(a, 1.5, 7.1, 1.55, NADEL['kiefer'], 0.2, 221, 16, 8, 0.55)))
modell('Pine_5_rand', 'Waldrand: Schiefe Kiefer', 'Waldrand', ao=0.8, kit='kit', note='Schlanke Fassung für den Horizont')(rand_(kiefer5))
modell('CommonTree_3_rand', 'Waldrand: Linde', 'Waldrand', ao=0.9, kit='kit', note='Schlanke Fassung für den Horizont')(rand_(lambda a: baum(a, [(0, -0.3, 0), (0.1, 2, 0), (0, 4.2, 0.1), (0.1, 6.6, 0.1)], [0.4, 0.25, 0.18, 0.07], np.array([[0.1, 7.1, 0.1, 1.0, 0.9, 1.0], [0.6, 6.2, 0.6, 1.0, 0.85, 1.0], [-0.6, 5.9, -0.4, 1.0, 0.85, 1.0], [0.1, 5.2, 0.2, 1.3, 1.0, 1.3]]), 5200, 0.27, 0.19, LAUB['wald'], 'spitz', rc='#a07050', seed=231)))
modell('CommonTree_5_rand', 'Waldrand: Hainbuche', 'Waldrand', ao=0.9, kit='kit', note='Schlanke Fassung für den Horizont')(rand_(hainbuche))
