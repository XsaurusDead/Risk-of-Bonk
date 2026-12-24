"""Schatz und Beute im Winterkleid: Truhe, Trank, Schatzhaufen, Zauberrolle, Münze, Goldschlüssel. Dazu die Frostmine: Gleis, Lore, Grubenlampe, Minentor, Eissperre."""
from m_lager import *
from m_lager import _aussen, _dreh, _netz
from asset import Motion
A3 = lambda *v: np.array(v, float)
HOLZT = ('#b08468', '#c89a78', '#dcb490')


# ------------------------------------------------------------------ Schatztruhe
def truhe_unten(a):
    B, T, H = .555, .375, .545
    for i in range(4):
        y0, y1 = .055 + .485 * i / 4, .055 + .485 * (i + 1) / 4
        for s in (-1, 1): a += holz((-B + .02, (y0 + y1) / 2, s * (T - .012)), (B - .02, (y0 + y1) / 2, s * (T - .012)), y1 - y0 - .006, .028, HOLZT[(i + (s > 0)) % 3]); a += holz((s * (B - .012), (y0 + y1) / 2, -T + .02), (s * (B - .012), (y0 + y1) / 2, T - .02), y1 - y0 - .006, .028, HOLZT[(i + 2) % 3], n=(s, 0, 0))
    a += quader(2 * B - .03, .03, 2 * T - .03, 'eiche', 0, 0, HOLZ_D, bs=1).t(0, .06, 0)
    for y, h, u in ((.040, .080, .035), (.575, .070, .040)):   # Sockel und Rand in Nachtblau mit Goldkante
        for s in (-1, 1): a += quader(2 * B + 2 * u, h, .060, 'metall', .014, 0, NAVY2, g=.3, tl=.12).t(0, y, s * (T + u - .025)); a += quader(.060, h, 2 * T + .02, 'metall', .014, 2, NAVY2, g=.3, tl=.12).t(s * (B + u - .025), y, 0)
        if nah():
            for s in (-1, 1): a += quader(2 * B + 2 * u - .02, .012, .012, 'metall', .003, 0, GOLD, g=1.0).t(0, y + (h / 2 - .006) * (1 if y < .3 else -1), s * (T + u + .006)); a += quader(.012, .012, 2 * T + .03, 'metall', .003, 2, GOLD, g=1.0).t(s * (B + u + .006), y + (h / 2 - .006) * (1 if y < .3 else -1), 0)
    for sx in (-1, 1):
        for sz in (-1, 1): a += quader(.085, .50, .085, 'metall', .014, 1, NAVY2, g=.3, tl=.15).t(sx * (B - .012), .305, sz * (T - .012)); a += quader(.115, .085, .115, 'metall', .014, 0, GOLD, g=1.0).t(sx * (B + .000), .045, sz * (T + .000)) if nah() else M(); a += nieten([((sx * (B - .012), y, sz * (T + .032)), (0, 0, sz)) for y in (.14, .30, .46)] + [((sx * (B + .032), y, sz * (T - .012)), (sx, 0, 0)) for y in (.14, .30, .46)], .013, GOLD)
        if nah(): a += rohr([(sx * (B + .020 + .040 * np.sin(t)), .36 - .070 * np.sin(t), .10 * np.cos(t)) for t in np.linspace(0, np.pi, je(voll=17, pc=8, q=5))], .013, 8, 'metall', EI, .8); a += sum((quader(.03, .06, .06, 'metall', .008, 1, GOLD, g=1.0).t(sx * (B + .012), .365, z * .10) for z in (-1, 1)), M())
    for x in (-.30, .30): a += quader(.075, .50, .022, 'metall', .008, 1, GOLD, g=1.0, tl=.2).t(x, .305, T + .012); a += quader(.075, .50, .018, 'metall', .007, 1, GOLD, g=1.0, tl=.2).t(x, .305, -T - .012) if nah() else M(); a += sum((raute(.017, .027, d=.010).t(x, y, T + .022) for y in (.17, .31, .45)), M()) if S.art in ('voll', 'pc') else M()
    if S.art in ('voll', 'pc'): a += sum((flocke(.080, .008, '#e6f6ff', .3, b=.12).t(x, .30, T + .002) for x in (-.165, .165)), M())
    a += platte(np.array([[-.075, -.08], [.0, -.125], [.075, -.08], [.082, .07], [.045, .095], [-.045, .095], [-.082, .07]]), .034, .008 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).t(0, .475, T + .006); a += (dreh([(0, .004), (.019, 0)], 12, 'metall', '#1c2038').r(90, 0, 0).t(0, .465, T + .0405) + quader(.013, .045, .004, 'metall', 0, 1, '#1c2038').t(0, .437, T + .0405)) if nah() else M()
    def hf(u, v): w = u * TAU; x, z = np.cos(w) * .50 * v, np.sin(w) * .325 * v; return np.stack([x, .40 + .20 * (1 - v ** 1.7) + .012 * np.sin(x * 40) * np.cos(z * 47), z], -1)
    m = nach_oben(flaeche(hf, je(voll=48, pc=18, q=9) / S.q, je(voll=16, pc=5, q=3) / S.q, 'metall', '#ffd048', 1.0, beid=False)); a += m; g = np.random.default_rng(500)
    for i in range(je(voll=170, pc=42, q=11, qf=0)): r = np.sqrt(g.uniform()) * .95; w = g.uniform(0, TAU); a += muenzchen(g, .034).r(g.uniform(-28, 28) + 30 * np.sin(w) * r, g.uniform(0, 360), g.uniform(-28, 28) - 30 * np.cos(w) * r).t(np.cos(w) * .49 * r, .408 + .20 * (1 - r ** 1.7), np.sin(w) * .315 * r)
    for x, z, r, c in ((.20, .10, .050, '#8ff6ff'), (-.22, .08, .044, '#c8a0ff'), (.02, -.10, .046, '#ff6a88'), (-.05, .16, .038, '#8ff6ff')): a += edelstein(r, c).r(18, 0, 14).t(x, .592 - 1.2 * (x * x + z * z), z) if S.art != 'qf' else M()


def muenzchen(g, r=.03): return dreh([(0.0, .16 * r), (.72 * r, .16 * r), (.84 * r, .26 * r), (.96 * r, .22 * r), (r, 0.0), (.96 * r, -.16 * r)] if S.art == 'voll' else [(0, .18 * r), (.93 * r, .20 * r), (r, -.10 * r)], je(voll=12, pc=8, q=6) / max(S.q, 1e-6), 'metall', ['#ffd860', '#ffc838', '#ffe890'][int(g.integers(3))], 1.0, laengs=False)
def edelstein(r, c, mat='atlas'): m = dreh([(0, .62 * r), (.58 * r, .56 * r), (r, .12 * r), (0, -r)], 8 / max(S.q, 1e-6), 'weiss', c, hart=5, streu=0); m.C = np.clip(m.C * (.70 + .6 * np.clip(m.N[:, 1:2] * .5 + m.N[:, :1] * .4 + .3, 0, 1)), 0, 1); return m.stoff(mat)


def truhe_oben(a, z0=0.0):
    """Deckel; Scharnierachse im Ursprung, reicht nach +z."""
    n = je(voll=9, pc=9, q=6, qf=4); T = .80; w = np.linspace(0, np.pi, n + 1); hy = .375; R = [(T / 2 - .012 - (T / 2) * np.cos(t), .055 + hy * np.sin(t) ** .88) for t in w]; k = [NAVY2, NAVY]
    for s in (-1, 1): a += quader(1.18, .060, .055, 'metall', .012, 0, NAVY2, g=.3, tl=.12).t(0, .030, T / 2 - .012 + s * (T / 2 - .012)); a += quader(.055, .060, T - .04, 'metall', .012, 2, NAVY2, g=.3, tl=.12).t(s * .562, .030, T / 2 - .012)
    for i, ((za, ya), (zb, yb)) in enumerate(zip(R[:-1], R[1:])): l = np.hypot(zb - za, yb - ya); nn = norm(A3(0, zb - za, -(yb - ya))); a += balken((-.555, (ya + yb) / 2, (za + zb) / 2), (.555, (ya + yb) / 2, (za + zb) / 2), l - .004, .026, k[i % 2], n=nn, fein=True, stoff='metall').t(*(-nn * .022))
    for s in (-1, 1):
        q = np.array([(z, y - .014 * (y > .07)) for z, y in R] + [(R[-1][0], .0), (R[0][0], .0)]); a += platte(q[::-1], .026, .004 if S.art == 'voll' else 0, 'eiche', HOLZ).r(0, -90, 0).t(s * .535 + .013, 0, 0); a += (flocke(.13, .010, GOLD, b=.11).r(0, 90 * s, 0).t(s * .549, .20, T / 2 - .012) if S.art != 'q' else M()) if nah() else M()
    for x, b, c in ((-.30, .095, GOLD), (.30, .095, GOLD), (-.548, .050, GOLD), (.548, .050, GOLD)):
        for (za, ya), (zb, yb) in zip(R[:-1], R[1:]): l = np.hypot(zb - za, yb - ya); nn = norm(A3(0, zb - za, -(yb - ya))); a += balken((x, ya, za), (x, yb, zb), b, .013, c, n=nn, stoff='metall', f=.004).t(*(nn * .002))
        if abs(x) < .4: a += nieten([((x + dx, y + .013 * y / .4, z + .010 * np.sign(z - .4)), (0, max(.05, y - .05) / hy, (z - .39) / .4)) for z, y in R[1:-1] for dx in (-.034, .034)], .010, '#fff0b0')
        if abs(x) < .4 and nah(): i = -3 if S.art != 'q' else -2; z, y = (np.array(R[i]) + np.array(R[i - 1])) / 2; nn = norm(A3(0, R[i][0] - R[i - 1][0], -(R[i][1] - R[i - 1][1]))); a += raute(.046, .068, d=.026, fein=True).mat(_dreh(nn)).t(x, y + nn[1] * .012, z + nn[2] * .012)
    a += platte(np.array([[-.055, -.10], [.055, -.10], [.065, .06], [0, .11], [-.065, .06]]), .026, .007 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).t(0, .035, T + .005); a += raute(.032, .048, d=.020, fein=True).t(0, .035, T + .029) if nah() else M()
    a += rohr([(-.46, .012, -.012), (.46, .012, -.012)], .016, 8, 'metall', GOLD, 1.0)
    if nah(): a += auflage(lambda A, B: (np.stack([A * .50, .06 + hy * np.cos(B * .62) ** .9, T / 2 - .012 + .40 * np.sin(B * .62)], -1), np.stack([0 * A, np.cos(B * .62), np.sin(B * .62)], -1)), .030, 30, 12, 505)


def deckel_auf(q):
    p = next(t for t in q.teile if t.get('name') == 'RK_Truhe_Teil0'); t = A3(0, .12, .25, .6, 1.0, 1.25, 1.5); w = np.radians([0, 3, 2, -68, -112, -104, -108]); return [(p['_k'], 'rotation', t, [quat_axis(A3(1, 0, 0), x) for x in w])]


@modell('Truhe', 'Frosttruhe', 'Schatz', 'RF_Truhe', ao=0.30, note='Deckel klappt auf (Clip „Oeffnen“), klappert leicht; Gold, Edelsteine, Eisrauten')
def truhe(a): truhe_unten(a); b = Ding('d', '', ''); truhe_oben(b); a.teil(b.fest.t(0, .60, -.375), (0, .60, -.375), Motion('deckel', axis=(-1, 0, 0), osc=.5, osc_c=3), name='RK_Truhe_Teil0'); a.clips.append(('Oeffnen', deckel_auf)); a += rundhaube(.10, .05, 507, .01, .02, 16, 3).t(.52, .60, -.33) if False else M()


# ------------------------------------------------------------------ Tränke
@modell('Trank', 'Frosttrank', 'Schatz', 'RF_Trank', ao=0.04, note='Bauchige Flasche, Eisraute in Goldfassung, Inhalt pulsiert', misch=1)
def trank(a):
    n = je(voll=52, pc=22, q=11) / max(S.q, 1e-6); f = dreh(spline([(0, .004), (.050, .004), (.078, .035), (.100, .085), (.103, .118), (.092, .152), (.078, .170), (0, .170)], je(voll=5, pc=2, q=1), (1, 6)), n, 'weiss', '#58dcf4', hart=60, streu=0); f.C = np.clip(f.C * (.42 + 4.2 * np.clip(f.P[:, 1:2], 0, .16)), 0, 1); a.teil(f.stoff('aqua'), (0, .085, 0), pulst(.012, 6))
    a += dreh(spline([(.0795, .168), (.062, .192), (.044, .212), (.0385, .228), (.038, .258), (.046, .268), (.045, .276), (.034, .277), (.032, .262)], je(voll=4, pc=2, q=1)), n, 'weiss', '#d8f4fc', hart=180, streu=0)
    a += dreh([(.036, .214), (.0455, .214), (.0475, .2205), (.0455, .227), (.036, .227)], n, 'metall', GOLD, 1.0, laengs=False) + dreh(spline([(0, 0), (.058, 0), (.066, .006), (.062, .016), (.052, .020)], 2), n, 'metall', GOLD, 1.0, laengs=False) + dreh([(.076, .164), (.0845, .1695), (.074, .176)], n, 'metall', GOLD, 1.0, laengs=False)
    a += dreh(spline([(0, .262), (.0315, .262), (.0335, .284), (.047, .288), (.049, .318), (.043, .334), (0, .338)], je(voll=3, pc=1, q=1), (1, 3)), n, 'stein', '#d8a070', hart=50); a += dreh([(.0475, .294), (.0525, .300), (.0475, .306)], n, 'seil', SEIL, laengs=False) if nah() else M()
    for k in range(4 if nah() else 2): w = k * TAU / 4 + TAU / 8; r = [(.064, .012), (.080, .034), (.102, .085), (.105, .118), (.094, .152), (.082, .171)]; a += rohr([(np.cos(w) * x, y, np.sin(w) * x) for x, y in r], .0028, 6, 'metall', GOLD, 1.0)
    a += raute(.021, .031, d=.013).t(0, .098, .101); a += sum((kugel(.0050, 7, 'weiss', '#e8ffff').t(np.cos(w) * .090, y, np.sin(w) * .090) for w, y in ((.5, .06), (1.1, .12), (2.3, .08), (4.0, .11), (5.0, .07))), M()) if S.art == 'voll' else M()
    if S.art == 'voll': a += sum((rohr([(.047 * np.cos(t), .221 - .010 * np.sin(2 * t) - .02 * q, .047 * np.sin(t)) for t in (1.35, 1.57)], .003, 5, 'seil', SEIL) for q in (0,)), M()); a += rundhaube(.036, .012, 510, .002, .006, 14, 3).t(0, .334, 0)


def flakon(a, c='#ff3048'):
    n = je(voll=48, pc=20, q=11) / max(S.q, 1e-6); f = dreh(spline([(0, .004), (.030, .004), (.044, .022), (.0465, .042), (.040, .062), (.030, .073), (0, .073)], je(voll=5, pc=2, q=1), (1,)), n, 'weiss', c, hart=180, streu=0).stoff('inhalt'); f.C = np.clip(f.C * (.62 + 9.0 * np.clip(f.P[:, 1:2] - .01, 0, .07)), 0, 1); a.teil(f, (0, .040, 0), pulst(.014, 5, sy=-1.0))   # schwappt: wird abwechselnd breiter und höher, dabei glimmt es
    if S.art != 'q': a.teil(sum((kugel(s * .8, 8 / S.q, 'weiss', '#ffc4cc').t(np.cos(w) * .0445, y, np.sin(w) * .0445) for w, y, s in ((1.05, .024, .0024), (2.2, .030, .0019), (3.6, .022, .0023), (5.3, .028, .0020))[:je(voll=4, pc=3)]), M()).stoff('aqua'), (0, .026, 0), Motion('starr', bob=.012, bob_c=4, smin=.985, smax=1.015, s_c=3))
    a += dreh(spline([(.0295, .0735), (.0235, .083), (.0185, .092), (.0175, .105), (.0180, .118), (.0215, .126), (.0205, .131), (.0160, .131), (.0150, .122)], je(voll=4, pc=2, q=1)), n, 'weiss', '#d8f0f8', hart=180, streu=0) + dreh([(0, .096), (.0146, .096), (.0152, .124)], n, 'weiss', '#8fb4c6', streu=0, hohl=True); a += dreh([(.0170, .0915), (.0212, .0915), (.0222, .0940), (.0212, .0965), (.0170, .0965)], n, 'metall', GOLD, 1.0, laengs=False) + dreh([(.031, .0705), (.0345, .0735), (.030, .0765)], n, 'metall', GOLD, 1.0, laengs=False) + dreh(spline([(0, .0), (.033, .0), (.0375, .004), (.035, .010), (.030, .012)], 2), n, 'metall', GOLD, 1.0, laengs=False)
    for k in range(4 if nah() else 2): w = k * TAU / (4 if nah() else 2) + .4; a += rohr([(np.cos(w) * x, y, np.sin(w) * x) for x, y in ((.036, .010), (.0462, .022), (.0486, .042), (.0420, .063), (.0320, .074))], .0016, 6, 'metall', GOLD, 1.0)
    a += platte(np.array([[np.cos(t) * .0165, np.sin(t) * .0165] for t in np.linspace(0, TAU, je(voll=25, pc=13, q=7))[:-1]]), .0022, .0008 if S.art == 'voll' else 0, 'papier', '#f4faff').t(0, .042, .0468); a += flocke(.0135, .0016, '#3a78d8', 0, 'weiss', b=.15).t(0, .042, .0490)
    if S.art == 'voll': a += rundhaube(.030, .006, 511, .002, .004, 16, 3).t(0, .0745, 0) if False else M(); a += sum((zapfen(l, .0022, 512 + i, 5).t(np.cos(w) * .0205, .0915, np.sin(w) * .0205) for i, (w, l) in enumerate(((.9, .012), (1.5, .018), (2.3, .010), (4.1, .015), (5.2, .011)))), M())


def korken(a): n = je(voll=24, pc=12, q=8) / max(S.q, 1e-6); a += dreh(spline([(0, .112), (.0145, .112), (.0155, .130), (.0200, .133), (.0205, .148), (.0180, .155), (0, .156)], je(voll=3, pc=1, q=1), (1, 3)), n, 'stein', '#e0a868', hart=50); a += dreh([(.0195, .1365), (.0218, .1395), (.0195, .1425)], n, 'seil', SEIL, laengs=False); a += rundhaube(.0165, .006, 513, .0015, .004, 14, 3).t(0, .1545, 0) if S.art != 'q' else M()


modell('Beutetrank', 'Heiltrank, Flakon', 'Schatz', 'Trank', boden=False, ao=0.02, note='Beute; Etikett mit Schneeflocke, Inhalt färbbar')(flakon)
modell('Beutetrank_Korken', 'Heiltrank, Korken', 'Schatz', 'Trank_Korken', boden=False, ao=0.02, note='Beute; verschneiter Korken')(korken)


# ------------------------------------------------------------------ Schatzhaufen
@modell('Schatzhaufen', 'Schatzhaufen', 'Schatz', 'RF_Schatzhaufen', stufen=2, ao=0.18, note='Münzen, Kelch, Krone und Schmuck; Kristalle glimmen, Goldfunken steigen')
def schatzhaufen(a):
    g = np.random.default_rng(520); hh = lambda x, z: .44 * np.clip(1 - np.hypot(x, z) / .80, 0, 1) ** .85 + .035 * np.sin(x * 9 + 1) * np.cos(z * 8)
    def hf(u, v): w = u * TAU; r = v * .78 * (1 + .05 * np.sin(5 * w) + .04 * np.sin(8 * w + 1)); x, z = np.cos(w) * r, np.sin(w) * r; return np.stack([x, np.where(v > .995, -.05, hh(x, z)), z], -1)
    m = nach_oben(flaeche(hf, je(voll=90, pc=30, q=14, qf=9) / S.q, je(voll=34, pc=8, q=4, qf=3) / S.q, 'metall' if S.art in ('voll', 'pc') else 'weiss', '#eab040' if S.art in ('voll', 'pc') else '#dc9c30', 1.0, beid=False, uvfn=lambda u, v: uv('metall' if S.art in ('voll', 'pc') else 'weiss', np.cos(u * TAU) * v * 7.0, np.sin(u * TAU) * v * 1.1, .3))); m.C = np.clip(m.C * (1 + .7 * rauschen(m.P, 9, 6, 2))[:, None], 0, 1); a += m; N = je(voll=500, pc=90, q=38, qf=0)
    def liegt(m, x, z, dy): n = A3(hh(x - .03, z) - hh(x + .03, z), .06, hh(x, z - .03) - hh(x, z + .03)) * [1 if np.hypot(x, z) < .62 else .3, 1, 1 if np.hypot(x, z) < .62 else .3]; return m.r(90, 0, 0).mat(_dreh(n)).t(x, max(.012, hh(x, z) + dy), z)   # flach auf den Hang gelegt
    for i in range(N): r = .80 * np.sqrt(g.uniform()) * .98; w = g.uniform(0, TAU); x, z = np.cos(w) * r, np.sin(w) * r; a += liegt(muenzchen(g, je(voll=.046, pc=.068, q=.085) * g.uniform(.85, 1.1)).r(g.uniform(-1, 1) * je(voll=24, pc=16, q=10), g.uniform(0, 360), g.uniform(-1, 1) * je(voll=24, pc=16, q=10)), x, z, .012)
    for i in range(je(voll=0, pc=140, q=60, qf=0)):   # Spielfassungen: flache Scheiben füllen den Hang, sechs bis acht Dreiecke je Stück
        r = .66 * np.sqrt(g.uniform(.004, 1)); w = g.uniform(0, TAU); x, z = np.cos(w) * r, np.sin(w) * r; R_ = je(pc=.066, q=.085, voll=.05) * g.uniform(.85, 1.1); a += liegt(dreh([(0, .16 * R_), (R_, 0)], je(voll=8, pc=8, q=6) / max(S.q, 1e-6), 'metall', ['#ffd860', '#ffc838', '#ffe890'][i % 3], 1.0, laengs=False).r(g.uniform(-9, 9), 0, g.uniform(-9, 9)), x, z, .012)
    for x, z, k in ((.55, .42, 6), (-.60, .30, 4), (-.32, .62, 5)) if nah() else (): a += sum((muenzchen(g, .052).t(x + g.uniform(-.006, .006), max(.01, hh(x, z)) + .012 + .021 * i, z + g.uniform(-.006, .006)) for i in range(k)), M())
    if nah():   # Kelch, Krone, Dolch, Perlen
        n = je(voll=40, pc=18, q=9) / S.q; K = dreh(spline([(0, 0), (.070, .0), (.074, .010), (.040, .025), (.016, .045), (.014, .10), (.026, .115), (.014, .130), (.030, .150), (.072, .190), (.082, .245), (.086, .275)], je(voll=4, pc=2, q=1)), n, 'metall', GOLD, 1.0, hart=60) + dreh([(.080, .273), (.070, .20), (0, .165)][::-1], n, 'metall', '#c88a28', 1.0, hohl=True) + reifen(.0835, .262, .020, .005, '#fff0b0', n, 1.0) + sum((raute(.012, .018, d=.008).r(-8, 0, 0).t(0, .222, .078).r(0, w, 0) for w in np.arange(6) * 60), M()); a += K.r(24, 30, -38).t(-.30, .235, .30)
        nz = je(voll=8, pc=6, q=5); KR = reifen(.112, .022, .044, .009, GOLD, n, 1.0) + dreh([(.104, .0), (.104, .044)], n, 'metall', '#c88a28', 1.0, hohl=True)
        for i in range(nz): z = platte(np.array([[-.040, 0], [.040, 0], [.012, .045], [0, .085], [-.012, .045]]), .008, .002 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).t(0, .042, .110) + kugel(.012, 8, 'weiss', '#f4faff').t(0, .132, .114) + raute(.011, .016, d=.008).t(0, .022, .121) if S.art == 'voll' else platte(np.array([[-.050, 0], [.050, 0], [.012, .045], [0, .098], [-.012, .045]]), .008, 0, 'metall', GOLD, 1.0).t(0, .042, .110) + dreh([(0, -.014), (.012, 0), (0, .014)], 4 / S.q, 'weiss', '#8ff6ff', hart=5).t(0, .020, .122); KR = KR + z.r(0, i * 360 / nz, 0)
        a += KR.r(-14, 10, 12).t(.02, .435, -.02); D = eisschwert_klein().r(0, 0, 118).r(0, -35, 0); a += D.t(.42, .285, -.20)
        q = np.linspace(0, 1, je(voll=34, pc=18, q=9)); P = np.stack([.10 + .34 * q + .05 * np.sin(q * 9), 0 * q, .40 + .22 * np.sin(q * 5.5)], 1); a += sum((kugel(.0165 if i % 5 else .021, je(voll=9, pc=6, q=5) / S.q, 'weiss' if i % 5 else 'metall', '#f4faff' if i % 5 else GOLD, 0 if i % 5 else 1).t(p[0], max(.018, hh(p[0], p[2]) + .030), p[2]) for i, p in enumerate(P)), M())
    for i, (x, z, r, c) in enumerate(((.30, .28, .060, '#ff5c7c'), (-.48, -.12, .055, '#b890ff'), (.05, .55, .050, '#70e8a0'), (-.12, -.48, .058, '#ff5c7c'), (.62, .05, .045, '#b890ff'), (-.58, .45, .040, '#8ff6ff'))): a += edelstein(r, c).r(g.uniform(-25, 25), 30 * i, g.uniform(-25, 25)).t(x, hh(x, z) + r * .45, z) if S.art != 'qf' else M()
    L = [(.16, -.24, .062, .43, 12), (-.20, -.06, .057, .40, 15), (.34, .06, .045, .24, 26), (-.05, .22, .048, .25, 14), (-.38, -.34, .040, .20, 28), (.44, -.38, .038, .17, 26), (.02, -.44, .035, .16, 30)]; K = [M(), M()]
    for i, q in enumerate(L[:je(voll=7, pc=7, q=5, qf=3)]): x, z, r, h, ne = q; K[i % 2] = K[i % 2] + druse([(.0001 * np.sign(x), 0, r, h, 0), (r * .9, r * .5, r * .55, h * .55, 24), (-r * .9, r * .2, r * .5, h * .45, 26)][:je(voll=3, pc=3 if i < 4 else 1, q=1, qf=1)], 'aqua' if i % 2 == 0 else 'lila', ['#4cc4e4', '#98ecfa', '#dcffff', '#ffffff'] if i % 2 == 0 else ['#8a5ce0', '#b898ff', '#e8dcff', '#ffffff'], 530 + i).mat(frost_kipp(np.arctan2(z, x), ne)).t(x, hh(x, z) - .03, z)
    for i, k in enumerate(K): regt(a, k, (0, .05, 0), pulst(.018, 4, ph=.5 * i))
    if nah():
        for i in range(je(voll=5, pc=3, q=2)): w = i * 2.5; p = (np.cos(w) * .38, .35, np.sin(w) * .38); a.teil(stern(.024, .006, 4, '#fff4c0').stoff('flamme' if False else 'aqua').t(*p), p, funkelt(.5, 5 + i % 3, ph=i * .21))
        a += sum((rundhaube(r, .035, 540 + i, .015, .03, 18, 4).t(x, hh(x, z) + .015, z) for i, (x, z, r) in enumerate(((-.62, -.30, .13), (.50, -.50, .12), (.66, .30, .09)))), M()) if S.art != 'q' else M()


from frost import _kipp as frost_kipp
def eisschwert_klein():
    from m_lager2 import eisschwert; return eisschwert(.46, .034, 5, .13).t(0, -.10, 0)


# ------------------------------------------------------------------ Beute
@modell('Zauberrolle', 'Winterrolle', 'Schatz', 'Zauberrolle', boden=False, ao=0.03, note='Pergament mit blauem Rand, Goldknäufe, Siegel aus Eis')
def zauberrolle(a):
    t = np.linspace(0, 1, je(voll=90, pc=36, q=22)); w = t * 2.6 * TAU; r = .013 + .0125 * t; Q = np.c_[np.cos(w) * r, np.sin(w) * r]; L = .108; Z = np.array([-1, -.955, -.950, -.905, -.900, -.45, 0, .45, .900, .905, .950, .955, 1.0] if S.art != 'q' else [-1, -.955, -.950, -.905, -.900, .900, .905, .950, .955, 1.0]) * L; nz = len(Z) - 1
    m = flaeche(lambda u, v: np.stack([np.interp(v * nz, np.arange(nz + 1), Z), np.interp(u, t, Q[:, 0]), np.interp(u, t, Q[:, 1])], -1), (len(t) - 1) / S.q, nz / S.q, 'papier', '#f8f4e4', beid=False); x = np.abs(m.P[:, 0]); m.C = np.where(((x > L * .902) & (x < L * .953))[:, None], lin('#3a68c8'), m.C); a += zwei(m); a += rohr([(-.140, 0, 0), (.140, 0, 0)], .0085, je(voll=14, pc=8, q=6) / max(S.q, 1e-6), 'eiche', HOLZ_D)
    for s in (-1, 1): a += dreh(spline([(.0085, .108), (.0165, .111), (.0185, .117), (.0120, .121), (.0100, .126), (.0145, .134), (.0125, .142), (.0050, .148), (0, .149)], 2), je(voll=20, pc=10, q=6) / max(S.q, 1e-6), 'metall', GOLD, 1.0).r(0, 0, -90 * s); a += raute(.0045, .0062, d=.003).r(0, 0, 0).t(s * .117, 0, .0180) if S.art == 'voll' else M()
    a += dreh([(.0225, -.0085), (.0285, -.0085), (.0285, .0085), (.0225, .0085)], je(voll=32, pc=16, q=9) / max(S.q, 1e-6), 'samt', NAVY2, laengs=False, hart=30).r(0, 0, 90); a += dreh(spline([(0, .006), (.010, .0055), (.0135, .003), (.0140, .0)], 2), je(voll=24, pc=12, q=7) / max(S.q, 1e-6), 'metall', GOLD, 1.0, laengs=False).r(90, 0, 0).t(0, 0, .0275); a.teil(flocke(.0105, .0022, CYAN, 0, 'metall', 'aqua', b=.17).t(0, 0, .0330), (0, 0, .0330), pulst(.13, 4))   # Rune im Siegel glimmt
    B = sum((zwei(flaeche(lambda u, v, s=s: np.stack([s * (.003 + .013 * v) + (u - .5) * (.011 + .003 * v), -.010 - .034 * v + .005 * (1 - np.abs(2 * u - 1)) * (v > .99), .0285 + .002 * np.sin(v * 5)], -1), je(voll=4, pc=2, q=2) / S.q, je(voll=12, pc=6, q=3) / S.q, 'samt', NAVY2, beid=False, minu=2, minv=3)) for s in (-1, 1)), M()); a.tuch(B, .009, 5, (.4, 0, 1), oben=-.010)
    if S.art == 'voll': a += sum((flocke(.0075, .0006, '#6aa0e8', 0, 'weiss', b=.14).t(x, 0, .0254) for x in (-.070, -.045, .045, .070)), M())


@modell('KeyGold', 'Goldener Winterschlüssel', 'Schatz', 'KeyGold', boden=False, ao=0.02, note='Reide als Ring mit Schneeflocke, Eisraute, Kristall im Schaft')
def schluessel(a):
    n = je(voll=14, pc=8, q=6) / max(S.q, 1e-6); k = je(voll=41, pc=21, q=11); t = np.linspace(0, TAU, k); ring = lambda x, z, r, d: rohr(np.c_[x + np.cos(t) * r, 0 * t, z + np.sin(t) * r], d, n, 'metall', GOLD, 1.0, geschlossen=True)
    a += ring(0, -.0335, .0170, .0030); a.teil((flocke(.0148, .0030, CYAN, 0, 'metall', 'aqua', b=.13).t(0, 0, -.0015) + raute(.0034, .0046, d=.0022).t(0, 0, .0012)).r(-90, 0, 0).t(0, 0, -.0335), (0, 0, -.0335), pulst(.075, 4)); a += sum((raute(.0030, .0042, d=.0022).r(-90, 0, 0).t(np.cos(w) * .0170, .0028, -.0335 + np.sin(w) * .0170) for w in np.radians([0, 90, 180, 270])), M()) if S.art == 'voll' else M()
    a += sum((ring(s * .0190, -.0195, .0050, .0018) for s in (-1, 1)), M()) if nah() else M()
    a += dreh(spline([(.0030, -.018), (.0062, -.0135), (.0038, -.0105), (.0070, -.0065), (.0040, -.002), (.0034, .0), (.0032, .035), (.0050, .037), (.0050, .040), (.0032, .042), (.0032, .064), (.0015, .071), (0, .0715)], je(voll=3, pc=1, q=1)), je(voll=20, pc=10, q=6) / max(S.q, 1e-6), 'metall', GOLD, 1.0).r(90, 0, 0)
    if S.art == 'voll': q = np.linspace(0, 1, 60); a += rohr(np.c_[np.cos(q * 4 * TAU) * .0036, np.sin(q * 4 * TAU) * .0036, .004 + q * .028], .0007, 5, 'metall', '#fff0b0', 1.0)
    B = np.array([[.002, .042], [.019, .042], [.019, .050], [.013, .050], [.013, .0535], [.019, .0535], [.019, .066], [.010, .066], [.010, .060], [.006, .060], [.006, .066], [.002, .066]])
    for s in (1, -1): Q = B * [s, 1]; Q = Q if s > 0 else Q[::-1]; a += platte(Q, .0045, .0008 if S.art == 'voll' else 0, 'weiss', '#dc9c28', 1.0).t(0, 0, -.00225).r(90, 0, 0)


@modell('Muenze', 'Wintermünze', 'Schatz', 'Muenze', boden=False, ao=0.05, note='Geprägte Schneeflocke, Perlrand, geriffelte Kante; dreht sich')
def muenze(a):
    n = je(voll=96, pc=32, q=14) / max(S.q, 1e-6); m = M(); k = dreh(spline([(0, .045), (.262, .045), (.275, .060), (.290, .085), (.330, .088), (.358, .075), (.366, .050), (.366, -.050)], je(voll=2, pc=1, q=1)), n, 'metall', '#ffd048', 1.0, laengs=False, mod=(lambda t, y: 1 + .010 * np.sign(np.sin(48 * t)) * (np.abs(y) < .055)) if S.art == 'voll' else None)
    for s in (0, 180):
        q = k + flocke(.225, .032, '#fff0a8', b=.12, aeste=2).r(-90, 0, 0).t(0, .043, 0)
        if nah(): z = 24 if S.art == 'voll' else 12; q = q + sum((kugel(.013, je(voll=8, pc=5, q=4), 'metall', '#fff0b0', 1.0).t(np.cos(w) * .252, .048, np.sin(w) * .252) for w in (np.arange(z) + .5) * TAU / z), M())
        m = m + q.r(90, 0, 0).r(0, s, 0)
    a.teil(m, (0, 0, 0), dreht(3))


# ------------------------------------------------------------------ Frostmine
@modell('Gleis', 'Grubengleis', 'Mine', 'NZ_Gleis', stufen=2, ao=0.25, note='Schwellen, geschmiedete Schienen mit Nägeln, Schnee und Schotter')
def gleis(a):
    g = np.random.default_rng(550); n = 5
    for i in range(n): z = -1.02 + 2.04 * i / (n - 1); a += holz((-.85, .055 + .004 * (i % 2), z + g.uniform(-.015, .015)), (.85, .055, z + g.uniform(-.02, .02)), .185, .105, [HOLZ_D, '#a87c64', HOLZ][i % 3], n=(0, 1, 0), f=.016); a += rundhaube(.10, .035, 551 + i, .01, .02, 16, 3, oval=.75).t((-.72, .70, .02, -.70, .74)[i], .108, z) if nah() else M()
    PR = np.array([[-.044, 0], [.044, 0], [.044, .012], [.012, .022], [.012, .058], [.030, .066], [.030, .092], [-.030, .092], [-.030, .066], [-.012, .058], [-.012, .022], [-.044, .012]]) if nah() else np.array([[-.03, 0], [.03, 0], [.03, .092], [-.03, .092]])
    for s in (-1, 1):
        a += rohr([(s * .565, .154, -1.20), (s * .565, .154, 1.20)] if S.art != 'voll' else [(s * .565, .154, z) for z in np.linspace(-1.2, 1.2, 9)], 1.0, quer=PR - [0, .046], stoff='metall', c=EI, g=.8, up=(0, 1, 0), runde=False)
        if nah():
            for i in range(n):
                z = -1.02 + 2.04 * i / (n - 1); a += quader(.20, .014, .115, 'metall', .004, 0, EI2, g=.6).t(s * .565, .113, z) if S.art != 'q' else M()
                a += sum((dreh([(0, .034), (.013, .030), (.017, .020), (.010, .014), (.010, 0)], 8, 'metall', '#c4c8d8', .8).t(s * .565 + dx, .118, z + dz) for dx, dz in ((-.066, .03), (.066, -.03))), M()) if S.art in ('voll', 'pc') else M()
            a += quader(.018, .05, .30, 'metall', .005, 2, EI2, g=.6).t(s * .565 + .022, .150, .26) + quader(.018, .05, .30, 'metall', .005, 2, EI2, g=.6).t(s * .565 - .022, .150, .26) if S.art != 'q' else M(); a += nieten([((s * .565 + .031, .150, .26 + dz), (1, 0, 0)) for dz in (-.11, -.04, .04, .11)], .012)
    if nah():
        for i in range(je(voll=46, pc=16, q=0)): x, z = g.uniform(-.80, .80), g.uniform(-1.15, 1.15); s = g.uniform(.025, .055); a += kiesel((s, s * .7, s), 560 + i, 7, *(FELS, FELS2, FELS3)[i % 3], winzig=True).r(0, g.uniform(0, 360), 0).t(x, s * .4, z)
        for i, (x, z, r) in enumerate(((-.10, -.52, .26), (.20, .50, .30), (-.74, .02, .13), (.76, -.55, .12), (.0, 1.0, .16))): a += rundhaube(r, .045 + .03 * (r > .2), 610 + i, .02, .03, 24, 5, oval=.66).t(x, .012, z)
        glitzer(a, [(-.565, .215, -.70), (.565, .215, .25), (-.565, .215, .62), (.565, .215, -.95), (.18, .10, .50), (-.12, .10, -.50)][:je(voll=6, pc=5, q=3)], .018, .06, 616); riesel(a, [(.62, .20, .60), (-.62, .20, -.30)][:je(voll=2, pc=2, q=1)], .17, 617, .010)


@modell('Lore', 'Kristalllore', 'Mine', 'NZ_Lore', stufen=2, ao=0.35, note='Voll Eiskristalle, die leise glimmen; Kettenglied schaukelt')
def lore(a):
    for sz in (-1, 1):
        for sx in (-1, 1):
            R = .205; n = je(voll=44, pc=15, q=11, qf=6) / max(S.q, 1e-6); m = dreh([(.0, -.045), (.05, -.045), (.055, -.028), (R * .72, -.022), (R * .74, -.050), (R * 1.0, -.050), (R * 1.0, .018), (R * 1.14, .024), (R * 1.14, .046), (R * .74, .046), (R * .72, .022), (.055, .028), (.05, .060), (0, .060)] if S.art != 'qf' else [(0, -.050), (R, -.050), (R * 1.14, .024), (R * 1.14, .046), (0, .046)], n, 'metall', EI2, .7, hart=30)
            if nah(): m = m + sum((quader(R * .56, .030, .030, 'metall', .006, 0, GOLD, g=1.0).t(R * .46, -.032 if False else -.030, 0).r(0, w, 0) for w in np.arange(6) * 60), M()) + dreh(spline([(0, .02), (.03, .016), (.045, 0)], 2), 14, 'metall', GOLD, 1.0).r(180, 0, 0).t(0, -.045, 0) + nieten([((np.cos(w) * R * .86, -.050, np.sin(w) * R * .86), (0, -1, 0)) for w in np.arange(8) * TAU / 8], .010)
            a += m.r(0, 0, 90 * sx).t(sx * .575, .235, sz * .47)
        a += rohr([(-.66, .235, sz * .47), (.66, .235, sz * .47)], .036, 10, 'metall', EI, .8); a += sum((quader(.10, .16, .15, 'metall', .02, 0, EI2, g=.6).t(sx * .42, .275, sz * .47) for sx in (-1, 1)), M())
    for sx in (-1, 1): a += holz((sx * .42, .385, -.80), (sx * .42, .385, .80), .12, .13, HOLZ_D, f=.02); a += quader(.15, .14, .04, 'metall', .012, 0, EI, g=.7).t(sx * .42, .385, .81) if nah() else M()
    for z in (-.62, 0, .62): a += holz((-.44, .40, z), (.44, .40, z), .09, .09, HOLZ_D) if nah() else M()
    y0, y1, b0, b1, t0, t1 = .455, 1.18, .47, .635, .60, .735; f = lambda y, p, q: p + (q - p) * (y - y0) / (y1 - y0); C = [HOLZ, HOLZ_H, '#d8ac88', '#f0c8a0']; r = 5 if S.art != 'qf' else 2
    for i in range(r):   # Bretterkasten, nach oben weiter
        u, v = y0 + (y1 - y0) * i / r, y0 + (y1 - y0) * (i + 1) / r; ym = (u + v) / 2; h = (v - u) * 1.03 - .008
        for s in (-1, 1): a += holz((s * f(ym, b0, b1), ym, -f(ym, t0, t1)), (s * f(ym, b0, b1), ym, f(ym, t0, t1)), h, .042, C[(i + (s > 0)) % 4], n=(s, -.23, 0)); a += holz((-f(ym, b0, b1), ym, s * f(ym, t0, t1)), (f(ym, b0, b1), ym, s * f(ym, t0, t1)), h, .042, C[(i + 2 + (s > 0)) % 4], n=(0, -.19, s))
    a += quader(2 * b0, .04, 2 * t0, 'eiche', 0, 2, HOLZ_D).t(0, y0, 0); a += quader(2 * b1 - .05, .02, 2 * t1 - .05, 'stein', 0, 2, '#5c84b0').t(0, 1.05, 0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            p, q = A3(sx * (b0 + .015), y0 - .02, sz * (t0 + .015)), A3(sx * (b1 + .02), y1 + .01, sz * (t1 + .02)); a += balken(p, q, .085, .02, EI2, n=(sx, -.23, 0), stoff='metall', f=.005) + balken(p, q, .085, .02, EI2, n=(0, -.19, sz), stoff='metall', f=.005) if nah() else M()
        for z in (-.30, .30): a += balken((sx * (b0 + .022), y0, z * .85), (sx * (b1 + .022), y1, z), .07, .018, EI, n=(sx, -.23, 0), stoff='metall', f=.005) if nah() else M(); a += nieten([((sx * (f(y, b0, b1) + .045), y, z * f(y, .85, 1)), (sx, -.2, 0)) for y in (.54, .74, .94, 1.12)], .014, GOLD)
        a += quader(.085, .075, 2 * t1 + .15, 'metall', .018, 2, NAVY2, g=.35, tl=.2).t(sx * (b1 + .012), y1 + .030, 0); a += (quader(.095, .085, .05, 'metall', .012, 0, GOLD, g=1.0).t(sx * (b1 + .012), y1 + .03, sz * (t1 + .05)) for sz in (-1, 1)) and sum((quader(.095, .085, .05, 'metall', .012, 0, GOLD, g=1.0).t(sx * (b1 + .012), y1 + .03, sz * (t1 + .05)) for sz in (-1, 1)), M()) if nah() else M()
        a += quader(2 * b1, .055, .06, 'metall', .014, 0, NAVY2, g=.35, tl=.2).t(0, y1 + .02, sx * (t1 + .010))
    if nah(): a += flocke(.155, .016, GOLD, b=.12).r(11, 0, 0).t(0, .82, f(.82, t0, t1) + .020); a += raute(.035, .052, d=.022).r(11, 0, 0).t(0, .82, f(.82, t0, t1) + .036)
    g = np.random.default_rng(620); L = [(0, .05, .135, .76, 0), (.22, -.12, .100, .58, 11), (-.24, .10, .095, .54, 13), (.10, .34, .085, .40, 14), (-.12, -.32, .090, .43, 14), (.34, .26, .070, .33, 24), (-.36, -.22, .070, .31, 24), (.30, -.44, .070, .30, 24), (-.32, .44, .070, .31, 26), (.02, .58, .055, .24, 24), (.0, -.58, .055, .24, 24), (.46, .02, .050, .24, 30), (-.48, .10, .050, .22, 30)]; L = L[:je(voll=13, pc=13, q=8, qf=4)]
    a += druse(L[::2], 'eis', None, 621).t(0, 1.03, 0); regt(a, druse(L[1::2], 'aqua', ['#3cb0dc', '#80e0f8', '#d0fcff', '#ffffff'], 622).t(0, 1.03, 0) + (druse([(np.cos(w) * .16, np.sin(w) * .20 + .05, .030, .26 + .05 * (i % 3), 20) for i, w in enumerate(np.arange(7) * .9)], 'aqua', ['#3cb0dc', '#80e0f8', '#d0fcff', '#ffffff'], 623).t(0, 1.03, 0) if S.art in ('voll', 'pc') else M()), (0, 1.03, 0), pulst(.014, 4))
    if nah():
        for i in range(je(voll=26, pc=9, q=3)): x, z = g.uniform(-.56, .56), g.uniform(-.66, .66); s = g.uniform(.05, .095); a += kiesel((s, s * .8, s), 640 + i, 7, '#a8dcf4', '#6cb4dc', stoff='eis', mat='eis', winzig=True).r(0, g.uniform(0, 360), 0).t(x, 1.075, z)
        for s in (-1, 1): a += schneelauf([(s * (b1 + .012), y1 + .066, -t1 - .04), (s * (b1 + .012), y1 + .066, t1 + .04)], .042, .045, 625 + s, enden=.2); a += zapfenreihe((-.55, y1 - .01, s * (t1 + .040)), (.55, y1 - .01, s * (t1 + .040)), 14, (.03, .18), .014, 627 + s) if S.art != 'q' else M()
        t = np.linspace(0, TAU, je(voll=21, pc=11, q=7)); a += quader(.12, .10, .06, 'metall', .015, 0, EI2, g=.7).t(0, .40, .80); a.teil(rohr(np.c_[np.cos(t) * .040, .355 + np.sin(t) * .055, 0 * t + .815], .011, 8, 'metall', EI, .8, geschlossen=True) + kette((0, .31, .815), (0, .15, .815), .065, EI, .009, .020), (0, .40, .815), pendelt(9, 4, (1, 0, 0)))


@modell('Grubenlampe', 'Grubenlampe', 'Mine', 'NZ_Grubenlampe', boden=False, ao=0.10, note='Clip „Idle“ (8 s): schwingt am Haken, Flamme flackert')
def grubenlampe(a):
    n = je(voll=40, pc=18, q=10) / max(S.q, 1e-6); L = rohr(spline([(.0, .0, 0), (.030, -.022, 0), (.0, -.050, 0), (-.026, -.030, 0), (-.018, -.012, 0)], je(voll=5, pc=3, q=2)), .0085, 7, 'metall', EI, .8) + kette((0, -.045, 0), (0, -.165, 0), .050, EI, .007, .014)
    L = L + dreh(spline([(.0, -.150), (.028, -.156), (.032, -.175), (.050, -.190), (.095, -.215), (.185, -.255), (.212, -.285), (.216, -.300), (.200, -.302), (0, -.285)][::-1], je(voll=4, pc=2, q=1), (1,)), n, 'metall', NAVY2, .4, hart=50) + dreh([(.206, -.294), (.224, -.300), (.224, -.314), (.196, -.318)][::-1], n, 'metall', GOLD, 1.0, laengs=False)
    g_ = dreh(spline([(.120, -.575), (.166, -.572), (.176, -.585), (.172, -.625), (.160, -.655)][::-1], je(voll=4, pc=2, q=1)), n, 'weiss', None, hart=180, streu=0); g_.C = np.tile(SCHEIBE, (len(g_.P), 1)); L = L + g_.stoff('fenster')
    L = L + dreh(spline([(0, -.815), (.120, -.815), (.150, -.800), (.172, -.755), (.186, -.700), (.186, -.665), (.165, -.650), (0, -.645)], je(voll=4, pc=2, q=1), (1, 6)), n, 'metall', NAVY2, .4, hart=45) + sum((dreh([(r - .012, y - .009), (r + .004, y - .009), (r + .010, y), (r + .004, y + .009), (r - .012, y + .009)], n, 'metall', GOLD, 1.0, laengs=False) for y, r in ((-.672, .190), (-.760, .174))), M())
    for k in range(6 if S.art != 'q' else 4): w = k * TAU / (6 if S.art != 'q' else 4); L = L + rohr(spline([(np.cos(w) * x, y, np.sin(w) * x) for x, y in ((.180, -.665), (.202, -.58), (.206, -.48), (.196, -.38), (.196, -.305))], je(voll=4, pc=2, q=1)), .0085, 7, 'metall', GOLD, 1.0)
    L = L + rohr(rund_(je(voll=44, pc=20, q=11), .208, -.485), .0075, 6, 'metall', GOLD, 1.0, geschlossen=True)
    if S.art in ('voll', 'pc'):
        L = L + sum(((flocke(.030, .006, GOLD, b=.15) if k % 2 else raute(.014, .021, d=.008)).t(0, -.722, .186).r(0, k * 45, 0) for k in range(8)), M()) + sum((dreh([(.013, -.012), (.016, 0), (.013, .012)], 10, 'metall', '#fff0b0', 1.0, laengs=False).r(90, 0, 90).t(0, 0, 0).t(.19, -.24, 0).r(0, k * 60 + 30, 0) for k in range(0)), M())
        g = np.random.default_rng(650); L = L + sum((zapfen(g.uniform(.02, .075), .007, 651 + i, 6).t(np.cos(w) * .218, -.314, np.sin(w) * .218) for i, w in enumerate(np.arange(je(voll=16, pc=8)) * TAU / je(voll=16, pc=8))), M()); L = L + auflage(lambda A, B: ((lambda r: (np.stack([np.cos(A * np.pi) * r, np.interp(r, [.05, .095, .185, .212], [-.190, -.215, -.255, -.285]), np.sin(A * np.pi) * r], -1), np.stack([np.cos(A * np.pi) * .4, 0 * A + .9, np.sin(A * np.pi) * .4], -1)))(np.clip(.135 + .075 * B, .055, .212))), .018, 30, 7, 652)
    F = zunge(.315, .105, 653, '#ffc040', '#e84808') + sum((zunge(h, .055, 654 + i, '#ffd860', '#f06818').t(np.cos(w) * .062, 0, np.sin(w) * .062) for i, (w, h) in enumerate(((.6, .20), (2.8, .23), (4.7, .17))[:je(voll=3, pc=3, q=2)])), M()); a.teil(L, (0, 0, 0), None, name='Lampe'); a.teil(F.t(0, -.625, 0), (0, -.625, 0), None, name='Glut'); a.licht.append((0, -.5, 0)); a.clips.append(('Idle', _lampe_schwingt))


def _qrot(ax, w): return quat_axis(A3(*ax), w)
def _lampe_schwingt(s):
    t = np.linspace(0, 8, 97); x = np.radians(5.0) * np.sin(TAU * t / 4) + np.radians(1.2) * np.sin(TAU * t * 3 / 8); z = np.radians(2.6) * np.sin(TAU * t / 8 + .8) - np.radians(2.6) * 0; L, G = (next(p for p in s.teile if p.get('name') == n) for n in ('Lampe', 'Glut')); R = [rot(np.degrees(a_), 0, np.degrees(b_)) for a_, b_ in zip(x, z)]; Q = [_mq(r) for r in R]; fl = 1 + .10 * np.sin(TAU * t * 11 / 8) + .07 * np.sin(TAU * t * 19 / 8 + 1.3); Q[-1] = Q[0]
    return [(L['_k'], 'rotation', t, Q), (G['_k'], 'rotation', t, Q), (G['_k'], 'translation', t, [r @ G['pivot'] for r in R]), (G['_k'], 'scale', t, [(1 + (f - 1) * .5, f, 1 + (f - 1) * .5) for f in fl])]


def _mq(R):
    w = np.sqrt(max(0, 1 + np.trace(R))) / 2; return np.array([(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w])


@modell('Minentor', 'Vernageltes Minentor', 'Mine', 'NZ_Minentor', ao=0.40, note='Clip „Break“ (1,5 s): fünf Bohlen zerbersten in zehn Stücke, Splitter und Eis fliegen')
def minentor(a):
    for s in (-1, 1):
        a += holz((s * 2.42, -.07, 0), (s * 2.36, 3.42, 0), .46, .46, HOLZ_D, f=.05); a += quader(.56, .16, .56, 'metall', .03, 1, EI2, g=.6, tl=.2).t(s * 2.415, .12, 0); a += sum((quader(.52, .10, .52, 'metall', .02, 1, GOLD if y > 3 else EI, g=1.0 if y > 3 else .7, tl=.2).t(s * (2.42 - .017 * y), y, 0) for y in (1.05, 2.15, 3.22)), M()); a += holz((s * 2.18, 2.52, 0), (s * 1.46, 3.40, 0), .20, .22, HOLZ, krumm=.03 * s, fein=False)
        a += nieten([((s * (2.42 - .017 * y) + dx, y, .262), (0, 0, 1)) for y in (.12, 1.05, 2.15, 3.22) for dx in (-.17, 0, .17)], .028, '#c8ccdc'); a += kiesel((.20, .13, .17), 660 + s, 11, *FELS, unten=.4).t(s * 2.10, .04, .16) if nah() else M(); a += kiesel((.15, .10, .13), 662 + s, 11, *FELS2, unten=.4).t(s * 2.46, .02, .24) if False else M()
        if nah(): a += rundhaube(.32, .13, 664 + s, .0, .02, 26, 5, spitz=.10, e=1.6, oval=.62).t(s * 2.36, -.03, .10)
    a += holz((-2.67, 3.60, 0), (2.67, 3.60, 0), .44, .50, HOLZ, f=.05, krumm=.0); a += sum((quader(.11, .47, .54, 'metall', .02, 1, EI2, g=.6, tl=.2).t(x, 3.60, 0) for x in (-2.60, -1.36, 1.36, 2.60)), M()); a += nieten([((x, 3.60 + dy, .275), (0, 0, 1)) for x in (-2.60, -1.36, 1.36, 2.60) for dy in (-.15, .15)], .028, GOLD)
    a += schneelauf([(-2.64, 3.81, 0), (2.64, 3.81, 0)], .245, .10, 666, enden=.12); a += schneelauf([(-2.4, 3.80, .14), (.6, 3.80, .14)], .12, .09, 667) if False else M()
    if S.art in ('voll', 'pc'): a += zapfenreihe((-2.05, 3.385, .20), (2.05, 3.385, .20), 26, (.06, .42), .026, 668); a += zapfenreihe((-2.05, 3.385, -.20), (2.05, 3.385, -.20), 17, (.06, .34), .024, 669)
    # Zeichen der Bergleute: Schlägel und Eisen über einer Eisraute
    if nah():
        for s in (-1, 1): E = rohr([(-.36, -.17, 0), (.30, .15, 0)], 1.0 * .030, 9, 'eiche', '#ffe4c0') + (quader(.26, .11, .10, 'metall', .022, 0, EI, g=.9).r(0, 0, 116).t(.30, .15, 0) if s > 0 else platte(np.array([[-.15, -.03], [.0, -.055], [.12, -.045], [.12, .045], [.0, .055], [-.15, .03], [-.21, 0]]), .09, .012 if S.art == 'voll' else 0, 'metall', EI, .9).t(0, 0, -.045).r(0, 0, 116).t(.30, .15, 0)); a += (E if s > 0 else E.sx() if True else E).t(0, 3.60, .315 + .03 * s)
        a += raute(.075, .115, d=.05).t(0, 3.60, .355)
    g = np.random.default_rng(670); C = [HOLZ_H, '#d8ac88', HOLZ, '#f0c8a0', HOLZ_H]
    for i in range(5):   # Bohlen: je zwei Stücke mit gesplitterter Bruchkante
        y = (.49, 1.168, 1.846, 2.524, 3.202)[i]; w = (3.0, -2.4, 2.0, -3.0, 1.6)[i]; xb = (.35, -.55, .20, -.25, .55)[i]; h = .175
        for s in (-1, 1):
            k = je(voll=9, pc=7, q=5); yy = np.linspace(-h, h, k); zx = xb + np.where(np.arange(k) % 2 == 0, .05, -.05) * g.uniform(.6, 1.6, k) * 1.0; g2 = np.random.default_rng(675 + i); zx = xb + np.where(np.arange(k) % 2 == 0, .06, -.06) * g2.uniform(.5, 1.7, k); U = np.vstack([np.c_[zx, yy], [[2.24, h - .02], [2.26, 0], [2.23, -h + .01]]]) if s > 0 else np.vstack([np.c_[zx, yy][::-1], [[-2.25, -h + .015], [-2.23, 0], [-2.26, h - .01]]]); U = U if kreuz_(U) > 0 else U[::-1]
            m = platte(U, .115, .016 if S.art == 'voll' else 0, 'eiche', C[(i + (s > 0)) % 5]); m = wackel(m, .006, 4) if S.art == 'voll' else m; x0, x1 = (xb + .05, 2.20) if s > 0 else (-2.20, xb - .05)
            if S.art == 'voll': m = m + sum((leiste(abs(x1 - x0) * q, .008, .008, '#5c4038', 'eiche', 0).t((x0 + x1) / 2 + dx, yq, .114) for q, dx, yq in ((.8, .05, -.07), (.6, -.1, .02), (.7, .1, .09))), M()) + sum((platte(np.array([[0, -.012], [g.uniform(.10, .22), 0], [0, .012]]) * [-s, s * -1 if s > 0 else 1] if False else np.array([[-.012, 0], [.012, 0], [.002, g.uniform(.08, .18)]]), .02, 0, 'eiche', '#ffe0b8').r(0, 0, 90 * s + g.uniform(-14, 14)).t(xb + s * .03, q, .05) for q in (-.10, -.02, .07, .12)), M())
            m = m + sum((schraubkopf(.045).t(s * 2.10 + dx, dy, .118) for dx, dy in ((-.06, .07), (.05, -.07))), M()) if nah() else m; m = m + schneelauf([(x0, h - .01, .058), (x1, h - .01, .058)], .062, .060, 680 + 2 * i + (s > 0), enden=.2)
            if S.art != 'q': m = m + zapfenreihe((x0 + .03, -h + .01, .075), (x1 - .03, -h + .01, .075), 9, (.06, .30), .022, 690 + 2 * i + (s > 0))
            p = A3(s * 1.15, y + s * 1.15 * np.sin(np.radians(w)), .38); m = m if S.art == 'voll' else m.stoff('atlas')   # ein Stoff je Bohlenstück: ein Aufruf
            a.teil(m.r(0, 0, w).t(0, y, .32 + .012 * (i % 2)), p, None, name=f'Bohle{i}' + ('' if s < 0 else 'b'))
    a.clips.append(('Break', _tor_bricht))


def kreuz_(U): e = np.roll(U, -1, 0); return (U[:, 0] * e[:, 1] - e[:, 0] * U[:, 1]).sum()
def schraubkopf(r=.03): return dreh([(0, r * .55), (r * .7, r * .45), (r, 0)], 8, 'metall', '#aab0c8', .9, hart=30, laengs=False).r(90, 0, 0)


def _tor_bricht(s):
    """Erst ein Ruck nach innen, dann reißen die Bohlen in der Mitte auf, schwingen wie Türflügel nach vorn außen, prallen auf und bleiben links und rechts liegen. Der Weg in der Mitte (|x| < 1 m) bleibt frei."""
    out = []; T = 1.5; t = np.linspace(0, T, 46); G_ = 9.0; platz = {0: 1, 1: 3, 2: 0, 3: 4, 4: 2}   # Bohle -> Liegeplatz von innen nach außen
    for p in s.teile:
        n = p.get('name') or ''
        if not n.startswith('Bohle'): continue
        i = int(n[5]); re = n.endswith('b'); sg = 1 if re else -1; g = np.random.default_rng(700 + 2 * i + re); p0 = p['pivot']; k = platz[i] if re else platz[4 - i]; schief = g.uniform(-1, 1) * (3 + 4 * k); ziel = np.array([sg * (1.42 + .44 * k), .085 + (.120 if k % 2 else 0) + .004 * k, (1.95, 2.35, 1.75, 2.20, 1.60)[k] + g.uniform(-.12, .12)])
        tb = .10 + .045 * (4 - i if i > 2 else 2 - i if i < 2 else 0) + g.uniform(0, .03); te = min(T - .22, tb + .50 + .13 * i + g.uniform(0, .06)); d = te - tb; vy = (ziel[1] - p0[1] + .5 * G_ * d * d) / d; wobbel = g.uniform(-1, 1, 2); tr, ro = [], []; P = p['m'].P - p0
        for q in t:
            ruck = np.sin(np.clip(q / .10, 0, 1) * np.pi) * -.045; f = np.clip((q - tb) / d, 0, 1); u = f * d; nach = np.clip((q - te) / (T - te), 0, 1); huepf = .085 * np.sin(np.clip(nach / .62, 0, 1) * np.pi) + .02 * np.sin(np.clip((nach - .62) / .38, 0, 1) * np.pi)
            x = p0[0] + (ziel[0] - p0[0]) * f ** .92; z = p0[2] + (ziel[2] - .14 - p0[2]) * f + .14 * (1 - (1 - nach) ** 2); y = max(ziel[1], p0[1] + vy * u - .5 * G_ * u * u) + huepf; e = f ** .85; kipp = np.sin(np.clip(nach / .62, 0, 1) * np.pi) * 5 * wobbel[0]
            D = rot(0, sg * (90 * e) + schief * e, 0) @ rot(-90 * e + 30 * np.sin(e * np.pi) * wobbel[0] + kipp, 0, 0) @ rot(0, 0, 38 * np.sin(e * np.pi) * wobbel[1]); y = max(y, .012 - (P @ D[1]).min()); tr.append([x, y, z + ruck]); ro.append(_mq(D))   # nie in den Boden
        out += [(p['_k'], 'translation', t, tr), (p['_k'], 'rotation', t, ro)]
    return out


@modell('Eissperre', 'Eissperre im Schlosstor', 'Schloss', 'NZ_Eissperre', ao=0.22, note='Clip „Open“ (2,2 s): dreizehn Eisdornen beben, bekommen Sprünge und fahren in den Boden')
def eissperre(a):
    H = (3.40, 3.89, 4.29, 4.60, 4.82, 4.96, 5.00, 4.96, 4.82, 4.60, 4.29, 3.89, 3.40); g = np.random.default_rng(710)
    for i, h in enumerate(H):
        x = -1.645 + i * .2795; r = .168 * (1.10 if i % 3 == 0 else 1.0); z = (.0, .045, -.045)[i % 3]; m = eisdorn(r, h, 711 + i, 6, (g.uniform(-.03, .03), g.uniform(-.03, .03)), .22, .92, ringe=je(voll=34, pc=5, q=4), hell=(1.22, .86, 1.02)[i % 3]).s_(1, 1, .98).t(x, 0, z)
        for j in range(je(voll=4, pc=2, q=1)):   # Nebenspitzen am Fuß, wachsen an der Säule hoch
            w = g.uniform(.3, np.pi - .3) * (1 if j % 3 else -1); hh = h * g.uniform(.16, .46); rr = r * g.uniform(.32, .48); m = m + eisdorn(rr, hh, 740 + 5 * i + j, 6, (np.cos(w) * .03, np.sin(w) * .05), .40, .9, ringe=je(voll=9, pc=2, q=2), hell=.95).t(x + np.cos(w) * r * .55, 0, z + np.clip(np.sin(w) * r * .80, -.13, .14))
        if S.art in ('voll', 'pc'):   # glimmende Adern, Reifkrusten, Zapfen
            P = [(x + g.uniform(-.05, .05), h * q, z + r * .90) for q in np.linspace(.10, .62, 7)]; m = m if S.art == 'pc' and i % 2 else m + rohr(P, lambda t: .0085 * np.sin(np.pi * (.08 + .84 * t)), 5, 'weiss', '#c8f8ff').stoff('aqua')
            for q in (.24 + .30 * g.uniform(), .58 + .14 * g.uniform())[:1 + i % 2 if S.art == 'voll' else 1]: y = h * q; m = m + rundhaube(r * g.uniform(.45, .80), .05, 780 + i, .01, .09, 16, 4, oval=.50).t(x + g.uniform(-.05, .05), y, z + r * .66); m = m + zapfen(g.uniform(.10, .24), .016, int(g.integers(1e6)), 7).t(x + g.uniform(-.06, .06), y, z + r * .92)
        m = m + rundhaube(r * 1.12, .09, 800 + i, .0, .02, 18, 4, spitz=.06, oval=.95).t(x, .0, z)
        if i in (2, 6, 10): y = {2: 2.05, 6: 3.05, 10: 1.75}[i]; m = m + (flocke(.33, .030, GOLD, b=.105) + (raute(.055, .080, d=.040).t(0, 0, .024) if nah() else M()) + (reifen(.16, 0, .02, .012, GOLD, je(voll=40, pc=18, q=10) / S.q, 1.0).r(90, 0, 0).t(0, 0, .015) if S.art in ('voll', 'pc') else M())).t(x, y, z + r + .055)
        m = m if S.art == 'voll' else m.stoff('eis')   # ein Stoff je Dorn: dreizehn Aufrufe statt neununddreißig
        a.teil(m, (0, 0, 0), None, name=f'Eis{i}')
    a.clips.append(('Open', _sperre_auf))


def _sperre_auf(s):
    out = []; T = 2.2; t = np.linspace(0, T, 67)
    for p in s.teile:
        i = int(p['name'][3:]); ab = .42 + .085 * abs(i - 6); d = T - .02 - ab - (6 - abs(i - 6)) * .05; g = np.random.default_rng(820 + i); ph = g.uniform(0, TAU, 2); tr = []
        for q in t: beb = np.clip(q / .15, 0, 1) * np.clip((ab + .30 - q) / .30, 0, 1); u = np.clip((q - ab) / d, 0, 1); f = u * u * (3 - 2 * u); f = f * .85 + .15 * u ** 3; hub = .06 * np.sin(np.clip((q - ab + .22) / .30, 0, 1) * np.pi); tr.append((.018 * beb * np.sin(q * 71 + ph[0]), hub - 5.35 * f, .014 * beb * np.sin(q * 83 + ph[1])))
        out.append((p['_k'], 'translation', t, tr))
    return out
