"""Höllenwächter, gefesselter Titan, Wasserspeier und Runenobelisk."""
from kern import *
from m_ketten import _pfeilerfuss, _auge
from kern import _ST, _strich
_W = [k[:-2] for k in _ST if k.endswith('_P')][0]

GW = 'Wächter'


def _risse(P, seed, b=.05, k=5.):
    """Glühende Risse als Farbmaske (0 bis 1) aus den Kanten einer Zellteilung."""
    F1, F2, _ = sdf.worley(P * [1., .8, 1.], 1. / k * 5, seed); return np.clip(1 - (F2 - F1) / b, 0, 1)


@modell('Hoellenwaechter', 'Höllenwächter', GW, stufen=2, ao=.8, note='Geflügelter Drachenwächter aus dunklem Stein mit goldenen Kanten auf einem Quadersockel mit Dornen und Glutsteinen; Augen und Rachen glühen. Grundfläche 4,4 × 3,6 m, Flügelspannweite 6,2 m, 8,2 m hoch.')
def hoellenwaechter(a):
    n = je(voll=23000, pc=17000, q=5200, pcf=1300, qf=900); fest, licht = statue(_W, n, .9, .70); H = 2.05
    st = fest.G < .5; l = (fest.C @ [.3, .5, .2])[:, None]; fest.C = np.where(st[:, None], np.clip(.15 * fest.C + 2.3 * l * lin('#b89a9e') + .010, 0, 1), fest.C)   # dunkler Stein mit einem Rest der alten Bemalung
    a += fest.t(0, H, .1); a += licht.t(0, H, .1)
    a += (block(2.05, .60, 2.5, 1, .8, 9, SAND, .06) if nah() else kasten_(2.05, .60, 2.5, SAND[0], 1., SAND[1])).t(-.25, H - .02, .18)
    B, T = 3.7, 3.1; Q = rechteck(B, T); a += leiste(Q, [(.34, -.2), (.34, .28), (.20, .42), (.06, .46)], 'stein', SAND[1], deckel=SAND[1]); a += block(B, H - .80, T, 3, .95, 5, SAND, .07).t(0, .44, 0)
    a += leiste(Q, [(-.05, H - .40), (.12, H - .34), (.18, H - .20), (.18, H - .08), (.06, H)], 'stein', SAND[2], deckel=SAND[2])
    if nah():
        a += goldband(Q, H - .30, .09, .165) + summe(dorn(.80, .24, .18, FE, True, .25).r(38, 0, 0).t(x, H - .10, T / 2 + .05) for x in (-1.7, 1.7)) + summe(dorn(.80, .24, .18, FE, True, .25).r(38, 0, 0).t(z, H - .10, B / 2 + .05).r(0, w, 0) for w in (90, -90) for z in (-1.3, 1.3))
        a += platte(raute2d(.62, .42), .07, .015 if pc_() else 0, 'eisen', FED, .45).stoff('glanz').t(0, 1.05, T / 2 + .03) + edelglut(.80, .56, .13).t(0, 1.05, T / 2 + .07); a += summe(_strich(np.array(z, float) * [.17, .22], .055, MITT).t(x, 1.05, T / 2 + .04) for x, r in ((-1.15, 2), (1.15, 4)) for z in RUNEN[r % len(RUNEN)])
        g = rng(6)
        for i in range(je(voll=7, pc=7, q=4)): s = -1 if i % 2 else 1; a += steinchen((g.uniform(.12, .28), g.uniform(.10, .2), g.uniform(.12, .26)), 60 + i).t(s * g.uniform(1.9, 2.4), .06, g.uniform(-1.2, 1.9))
    a.licht.append((0, 1.1, 2.4)); a.licht.append((0, 6.6, 2.0))


def _titan():
    def f(P):
        x = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; Q = np.stack([x, y, z], 1); K = cone; E = ellipsoid; v = A3
        d = K(Q, v(0, 1.9, -.55), v(0, 4.2, -.10), 1.15, 1.10, 1.05, .72); d = smin(d, E(Q, (0, 5.55, -.05), (1.75, 1.15, .95)), .45)                          # Bauch, Brustkorb
        d = smin(d, E(Q, (.74, 5.72, .62), (.80, .56, .42)), .12); d = smin(d, E(Q, (1.75, 6.25, -.05), (.72, .72, .70)), .22)                                 # Brust, Schulter
        for k in range(3): d = smin(d, E(Q, (.36, 4.62 - .52 * k, .62 - .06 * k), (.33, .27, .22)), .06)                                                        # Bauchmuskeln
        d = smin(d, K(Q, v(1.15, 5.1, .15), v(.85, 3.7, .10), .34, .24, 1., .6), .12)                                                                          # Flanke
        d = smin(d, K(Q, v(.55, 6.55, -.05), v(1.55, 6.60, -.05), .42, .38), .25); d = smin(d, K(Q, v(0, 6.3, .0), v(0, 7.05, .38), .52, .44), .22)                # Nacken, Hals
        d = smin(d, K(Q, v(1.95, 6.45, .0), v(2.75, 7.35, .25), .56, .44), .16); d = smin(d, E(Q, (2.40, 6.75, .32), (.46, .42, .36)), .12)                      # Oberarm
        d = smin(d, K(Q, v(2.75, 7.35, .25), v(2.10, 8.85, .10), .46, .30), .12); d = smin(d, E(Q, (2.62, 7.85, .22), (.40, .55, .40)), .12)                     # Unterarm
        d = smin(d, E(Q, (1.98, 9.12, .12), (.48, .26, .50)), .10)                                                                                            # Hand
        for k in range(4): d = smin(d, K(Q, v(1.62 + .24 * k, 9.16, .42), v(1.58 + .26 * k, 9.42, .72), .13, .10), .05)
        h = E(Q, (0, 7.55, .62), (.56, .66, .62)); h = smin(h, K(Q, v(0, 7.15, .85), v(0, 6.95, 1.02), .40, .30, 1.1, .9), .14); h = smin(h, K(Q, v(.08, 7.84, 1.14), v(.56, 8.02, .70), .12, .13), .08)   # Kopf, Kiefer, Brauen
        h = smin(h, K(Q, v(0, 7.72, 1.18), v(0, 7.42, 1.34), .10, .16), .06); h = smin(h, K(Q, v(.28, 7.42, 1.06), v(.52, 7.40, .72), .13, .16), .07)                                  # Nase, Jochbein
        h = smax(h, -E(Q, (.25, 7.66, 1.20), (.16, .085, .17)), .04); h = smax(h, -E(Q, (0, 7.08, 1.32), (.30, .085, .26)), .05)                                                     # Augen, Mund
        for k in range(5): h = smin(h, K(Q, v(.08 + .11 * k, 6.98 + .02 * k, 1.16 - .10 * k), v(.05 + .16 * k, 6.28 + .10 * k, 1.12 - .12 * k), .12, .03), .05)                          # Bart
        d = smin(d, h, .10); w = (y - 2.1) / 1.3; d = smax(d, -(z + .95), .1); d = smax(d, 1.75 - y, .15)
        F1, F2, _ = sdf.worley(P * [1., .8, 1.], .95, 5); return d + .035 * np.clip(1 - (F2 - F1) / .09, 0, 1) + .012 * np.sin(x * 7 + 3 * np.sin(y * 3)) * np.sin(y * 9 + z * 5)
    return f


@modell('Titan', 'Gefesselter Titan', GW, stufen=2, ao=.9, boden=False, note='Ein versteinerter Titan steckt bis zur Hüfte im Basalt und stemmt die Decke. Lava glüht in seinen Rissen, schwingende Ketten hängen an den Handgelenken, die Augen pulsieren langsam. Wandteil: Rückseite z = −1, 6,4 m breit, 2,6 m tief, 9,9 m hoch.')
def titan(a):
    def col(P, N): t = np.clip(.46 + .30 * N[:, 1] + .16 * N[:, 2] + .30 * rauschen(P, .8, 4, 3), 0, 1); C = rampe(('#4a4046', '#7c7076', '#a2949a', '#c4b4b4'), t); r = _risse(P, 5, .10, 5 / .95)[:, None] ** 1.2; return C * (1 - .72 * r) + lin('#ff6a18') * .0 * r
    a += skulptur('titan', _titan(), (-3.4, 1.6, -1.1), (3.4, 9.75, 1.9), .058, dict(voll=56000, pc=17000, q=5200, pcf=1000, qf=640), 'stein', col, mat='atlas', b=.8)
    if nah():   # Lava in den Rissen: Wege von vorn auf die Oberfläche geworfen
        f = a.fest; a += risse_auf(f, (0, .05, 1), [[(-.9, 6.3), (-.55, 5.9), (-.70, 5.4), (-.2, 5.05), (-.3, 4.5), (.15, 4.1), (0, 3.4), (.3, 2.7)], [(-.2, 5.05), (.35, 5.25), (.8, 5.0), (1.2, 5.3), (1.7, 5.2)], [(1.6, 6.6), (2.1, 6.5), (2.45, 7.0), (2.8, 7.4), (2.55, 8.0)], [(-1.7, 6.3), (-2.2, 6.8), (-2.55, 7.2), (-2.75, 7.7), (-2.3, 8.4)], [(.15, 4.1), (.7, 3.9), (1.0, 3.3)], [(-.30, 8.1), (-.12, 7.9), (-.30, 7.35), (-.42, 7.0)]], .11, 7, .014, .10)
    for s in (-1, 1):
        a.teil(kugel(.115, voll_(je(voll=14, pc=9, q=6, pcf=4, qf=4)), 'weiss', HELL).stoff('gluehen').s_(1.2, .7, .7).t(s * .25, 7.655, 1.09), (s * .25, 7.655, 1.09), pulst(.16, 2)) if nah() else a.__iadd__(kugel(.14, voll_(4), 'weiss', MITT).stoff('gluehen').t(s * .25, 7.655, 1.13))
        a += horn([(s * .42, 8.0, .55), (s * .92, 8.30, .45), (s * 1.18, 8.75, .65), (s * 1.02, 9.10, 1.0)], .21, HORN, voll_(je(voll=18, pc=12, q=7, pcf=5, qf=4)), ringe=.09, seg=je(voll=7, pc=5, q=3, pcf=1, qf=1))
        # Fesseln an den Handgelenken, Kette zur Wand
        W = A3(s * 2.20, 8.62, .12); T = norm(A3(-s * .65, 1.5, -.15)); a += entlang(dreh([(.34, -.20), (.42, -.16), (.42, .16), (.34, .20)], voll_(je(voll=26, pc=16, q=10, pcf=6, qf=5)), 'eisen', FE, .5, hart=30, laengs=False, skal=.2).stoff('glanz') + (reif(.40, .05, .03, AU, -.02, voll_(je(voll=26, pc=16, q=10)), False, 'metall') if nah() else M()), T).t(*W)
        k = kettenweg([W + [s * .42, -.05, .05], (s * 3.0, 6.9, .30), (s * 3.05, 4.9, -.1), (s * 2.65, 3.1, -.35)], .50, .32, .075, FE, 6 if pc_() else 0, 80 + s); a.teil(k, tuple(W), pendelt(.7, 5, (0, 0, 1), ph=.2 * s)) if nah() else a.__iadd__(k)
    if nah(): a += dreh([(.46, -.16), (.60, -.12), (.60, .12), (.46, .16)], voll_(je(voll=30, pc=18, q=11)), 'eisen', FE, .5, hart=30, laengs=False, skal=.2).stoff('glanz').r(24, 0, 0).t(0, 6.72, .14) + summe(dorn(.30, .13, .10, FE, False, 0).r(114, 0, 0).t(0, 0, .58).r(0, w, 0).r(24, 0, 0).t(0, 6.72, .14) for w in (-60, -20, 20, 60))
    # Basalt, aus dem er wächst, und der Balken über den Händen
    g = rng(33); n = je(voll=17, pc=17, q=11, pcf=6, qf=5)
    for i in range(n): x = -2.9 + 5.8 * i / (n - 1); r = 5.8 / (n - 1) * g.uniform(.70, .95) * (1 if nah() else 1.1); h = 2.45 + .65 * abs(np.sin(i * 2.1)); a += saeule(h + .3, r, 6 if nah() else 5, 330 + i, y0=-.3, kopf=('bruch', 'schraeg', 'flach')[i % 3], fein=.6).t(x, 0, -.35 + .85 * np.cos(x * .5) + g.uniform(-.1, .1))
    for i in range(je(voll=9, pc=9, q=6, pcf=0, qf=0)): x = -2.4 + 4.8 * i / (je(voll=9, pc=9, q=6) - 1); a += saeule(g.uniform(.5, 1.5), g.uniform(.26, .40), 6, 360 + i, y0=-.2, kopf='bruch').t(x + g.uniform(-.1, .1), 0, 1.02 * np.cos(x * .42) + g.uniform(0, .25))
    a += block(6.2, .62, 1.9, 1, 1.05, 34, SAND, .07).t(0, 9.38, -.05) if nah() else kasten_(6.2, .62, 1.9, SAND[0], 1., SAND[1], boden=True).t(0, 9.38, -.05)
    if nah(): a += kasten_(6.08, .04, 1.78, SAND[1], .8, None, boden=True).t(0, 9.36, -.05)
    a.licht.append((0, 5.2, 2.6)); a.licht.append((0, 7.6, 2.2))


def _speier():
    def f(P):
        x = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; Q = np.stack([x, y, z], 1); K = cone; E = ellipsoid; v = A3
        d = K(Q, v(0, .52, -.42), v(0, 1.30, -.05), .44, .50, 1.05, .9); d = smin(d, K(Q, v(0, 1.30, -.05), v(0, 1.72, .34), .46, .24), .2)                           # Rumpf nach vorn geduckt
        d = smin(d, K(Q, v(.34, .50, -.25), v(.78, .82, .42), .32, .24), .12); d = smin(d, K(Q, v(.78, .82, .42), v(.62, .14, .22), .22, .12), .07); d = smin(d, K(Q, v(.62, .12, .20), v(.66, .07, .62), .13, .11, 1.3, .7), .06)   # Schenkel, Unterschenkel, Fuß
        for k in (-1, 0, 1): d = smin(d, K(Q, v(.66 + .11 * k, .09, .58), v(.68 + .17 * k, .05, .90), .075, .03), .03)
        d = smin(d, E(Q, (.50, 1.42, .06), (.26, .27, .27)), .10); d = smin(d, K(Q, v(.54, 1.40, .08), v(.62, .86, .52), .175, .13), .06); d = smin(d, K(Q, v(.62, .86, .52), v(.30, .16, .82), .135, .085), .05)                       # Schulter, Arme
        d = smin(d, K(Q, v(.30, .14, .80), v(.28, .08, 1.02), .11, .09, 1.3, .7), .04)
        for k in (-1, 0, 1): d = smin(d, K(Q, v(.28 + .08 * k, .08, 1.0), v(.28 + .12 * k, .03, 1.22), .05, .02), .02)
        h = E(Q, (0, 1.92, .52), (.27, .25, .30)); h = smin(h, K(Q, v(0, 1.84, .70), v(0, 1.74, 1.04), .18, .115, 1.15, .85), .07); h = smin(h, K(Q, v(.05, 2.01, .82), v(.29, 2.10, .52), .055, .085), .035); h = smin(h, K(Q, v(.18, 1.80, .55), v(.40, 1.74, .30), .07, .02), .04)
        h = smin(h, K(Q, v(.23, 1.95, .40), v(.52, 2.08, .12), .075, .012, .5, 1.3), .04); h = smin(h, K(Q, v(0, 1.62, .62), v(0, 1.50, .96), .12, .085, 1.3, .7), .05); h = smax(h, -E(Q, (.155, 1.93, .82), (.075, .045, .09)), .02); h = smax(h, -K(Q, v(0, 1.66, .74), v(0, 1.61, 1.10), .055, .055, 1.7, .7), .02)
        d = smin(d, h, .07); 
        for k in range(6): t = k / 5; d = smin(d, K(Q, v(0, .70 + 1.0 * t, -.72 + .56 * t ** 1.4), v(0, .86 + 1.05 * t, -.98 + .52 * t), .075, .01, .5, 1.), .03)
        for k in range(3): d = smin(d, E(Q, (.13, 1.08 - .16 * k, .36 - .06 * k), (.12, .085, .08)), .03)
        # Schwanz um den Block
        w = np.arctan2(P[:, 0], -z); 
        return d + .010 * np.sin(x * 16 + 5 * np.sin(y * 7)) * np.sin(y * 18 + z * 11)
    return f


def _fluegel(s, sp=1.):
    """Halb gespreizter Fledermausflügel: Arm und vier Finger, dazwischen gewölbte Haut."""
    v = A3; S0 = v(.30, 1.38, -.34); E0 = v(1.02, 2.30, -.72); H = v(1.30, 3.05, -.52); T = [v(2.55, 2.70, -.90), v(2.42, 1.62, -1.05), v(1.72, .86, -1.02), v(.92, .62, -.86)]; m = M(); r = rohr
    f = lambda A, r0, n=(12, 8, 5): rohr(spline(A, je(voll=6, pc=4, q=2, pcf=1, qf=1)), lambda t: r0 * (1 - .55 * t), voll_(je(voll=n[0], pc=n[1], q=n[2], pcf=4, qf=3)), 'stein', '#8a7c82', 0, skal=.6)
    m = m + f([S0, (S0 + E0) / 2 + [.12, -.05, -.05], E0], .13) + f([E0, (E0 + H) / 2 + [.05, 0, .03], H], .10) + horn([H, H + [.02, .22, .02], H + [-.10, .42, .10]], .075, HORN, voll_(je(voll=10, pc=7, q=4, pcf=3, qf=3)), seg=je(voll=5, pc=3, q=1, pcf=1, qf=1))
    for t in T[:3]: m = m + f([H, (H + t) / 2 + (t - H)[[1, 0, 2]] * [-.10, .10, 0] + [.10, .10, .0], t], .062, (10, 6, 4))
    K = [H] + []; n, k = je(voll=10, pc=6, q=3, pcf=2, qf=2), je(voll=8, pc=4, q=3, pcf=1, qf=1)
    def finger(t_, u): c = (H + t_) / 2 + (t_ - H)[[1, 0, 2]] * [-.10, .10, 0] + [.10, .10, .0]; return (1 - u) ** 2 * H + 2 * u * (1 - u) * c + u * u * t_
    paare = [(lambda u: finger(T[0], u), lambda u: finger(T[1], u)), (lambda u: finger(T[1], u), lambda u: finger(T[2], u)), (lambda u: finger(T[2], u), lambda u: H + (E0 - H) * min(1, u * 1.6) if u < .625 else E0 + (T[3] - E0) * (u - .625) / .375)]
    for A, B in paare:
        P = np.array([[A(u) * (1 - w) + B(u) * w + [0, .30 * u * u * np.sin(np.pi * w), -.16 * np.sin(np.pi * w) * u] for w in np.linspace(0, 1, n + 1)] for u in np.linspace(.02, .985, k + 1)]); F = gitter(k + 1, n + 1); q = P.reshape(-1, 3); N = normalen(q, F); C = rampe(('#5a3a38', '#7a4a42', '#96625a'), np.clip(.5 + .5 * rauschen(q, 2.4, 5, 2), 0, 1)); U = uv('leder', q[:, 0], q[:, 1], 0, .1); o = netz(q, N, U, F, C); b = netz(q - N * .012, -N, U, F[:, ::-1], C * .8); m = m + o + b
    if s < 0: m = m.s_(-1, 1, 1); fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); m.F = np.where(((fn * m.N[m.F].sum(1)).sum(1) < 0)[:, None], m.F[:, ::-1], m.F)
    return m


@modell('Speier', 'Wasserspeier', GW, stufen=2, ao=.35, note='Geflügelter Dämon hockt sprungbereit auf einem Pfeiler und bläst Glut aus dem Maul; die Schwingen heben sich langsam. Pfeiler 1,8 m Grundfläche, Hocker bei 3,2 m, gesamt 6,3 m hoch, Spannweite 5,6 m.')
def speier(a):
    H = 3.2; a += _pfeilerfuss(1.75, .95, 44); a += block(1.36, 1.35, 1.36, 3, .60, 45, SAND, .055).t(0, 1.25, 0); Q = rechteck(1.36, 1.36)
    a += leiste(Q, [(-.02, 2.50), (.10, 2.58), (.34, 2.84), (.40, 2.90), (.40, H - .06), (.34, H)], 'stein', SAND[2], deckel=SAND[2]); a += (goldband(Q, 2.92, .10, .42) + summe(edelglut(.22, .30, .07).t(0, 1.95, .69).r(0, w, 0) for w in (0, 90, 180, 270)) + summe(dorn(.44, .15, .12, FE, True, .35).r(150, 0, 0).t(x, 2.62, .80).r(0, w, 0) for w in (0, 90, 180, 270) for x in (-.55, .55))) if nah() else M()
    s_ = 1.0; col = lambda P, N: rampe(('#4e444a', '#7a6e74', '#a09298', '#c0b0b0'), np.clip(.48 + .34 * N[:, 1] + .12 * N[:, 2] + .26 * rauschen(P, 2.2, 4, 3), 0, 1)); k = skulptur('speier', _speier(), (-1.0, -.06, -1.15), (1.0, 2.30, 1.30), .021, dict(voll=30000, pc=9000, q=2800, pcf=600, qf=420), 'stein', col, mat='atlas', b=.4)
    for s in (-1, 1):
        k = k + horn([(s * .15, 2.12, .44), (s * .30, 2.34, .30), (s * .46, 2.44, .36), (s * .52, 2.60, .56)], .072, HORN, voll_(je(voll=12, pc=9, q=5, pcf=4, qf=3)), seg=je(voll=6, pc=4, q=2, pcf=1, qf=1)) + kugel(.052, voll_(je(voll=10, pc=7, q=5, pcf=3, qf=3)), 'weiss', HELL).stoff('gluehen').s_(1.2, .7, .8).t(s * .155, 1.93, .755)
        if nah(): k = k + summe(zahn((s * x, 1.70, z), (s * x * 1.02, 1.70 - l, z + .01), .018) for x, z, l in ((.05, 1.10, .10), (.10, 1.04, .15), (.135, .94, .09), (.15, .84, .08))) + summe(zahn((s * x, 1.60, z), (s * x, 1.60 + l, z + .01), .015) for x, z, l in ((.07, 1.00, .10), (.11, .90, .07)))
    sc = lambda m: m.s_(1.05, 1.05, 1.05).t(0, H - .02, -.05); a += sc(k)
    if nah(): a += sc(rohr(spline([(0, .55, -.80), (.35, .20, -.98), (.85, .06, -.80), (1.02, .05, -.20), (.98, -.15, .35), (.96, -.62, .62)], je(voll=8, pc=5, q=3)), lambda t: .15 * (1 - .80 * t), voll_(je(voll=12, pc=8, q=5)), 'stein', '#8a7c82', 0, skal=.6)) + sc(platte_(sg.Polygon([(0, .24), (.13, .02), (0, -.06), (-.13, .02)]), .03, '#6a5e64').r(0, 60, 180).t(.96, -.62, .62))
    for s in (-1, 1): w = sc(_fluegel(s)); p = (s * .30, H + 1.4, -.40); a.teil(w, p, Gleichtakt('starr', osc=5 * s, osc_c=2, axis=(.25, .6 * 1, 1))) if nah() else a.__iadd__(w)
    if nah(): o = A3(0, H + 1.05 * 1.62, 1.02); a.teil(kugel(.10, voll_(8), 'weiss', MITT).stoff('gluehen').s_(1.3, .7, 1).t(*(o - [0, 0, .16])), tuple(o - A3(0, 0, .16)), pulst(.2, 5)); funken(a, 0, o[1], o[2] + .05, 1.0, 5, .02, .10, 12, 5)
    a.licht.append((0, H + 1.75, 1.7))


@modell('Runenobelisk', 'Runenobelisk', GW, stufen=2, ao=.35, note='Gebrochener Obelisk aus Vulkanglas: Die Spitze schwebt über der Bruchstelle, Splitter kreisen, Runen glühen. Grundfläche 2,6 m, 7,6 m hoch.')
def runenobelisk(a):
    Q = vieleck(4, 1.3 * 1.18, 45); a += leiste(Q, [(.20, -.2), (.20, .22), (.06, .36), (.06, .62), (-.06, .74), (-.30, .78)], 'stein', SAND[1], deckel=SAND[2], dl=.6)
    if nah(): a += goldband(Q, .42, .10, .065) + summe(klaue(.20, FE).t(0, .76, 1.02).r(0, w + 45, 0) for w in (0, 90, 180, 270))
    def stueck(y0, y1, r0, r1, seed, oben=None):
        g = rng(seed); n = 4; m = je(voll=10, pc=5, q=2, pcf=1, qf=1); yy = np.linspace(y0, y1, m + 1); E = []
        for j in range(n):   # vier Flächen mit gebrochenen Kanten
            A, B = np.array([np.sin(np.radians(45 + 90 * j)), np.cos(np.radians(45 + 90 * j))]), np.array([np.sin(np.radians(135 + 90 * j)), np.cos(np.radians(135 + 90 * j))]); E.append((A, B))
        o = M()
        for j, (A, B) in enumerate(E):
            P = []
            for y in yy:
                r = r0 + (r1 - r0) * (y - y0) / (y1 - y0)
                for w in (0., .09, .5, .91, 1.): p = (A * (1 - w) + B * w) * r; ab = .94 if w in (0., 1.) else 1.; dy = .22 * np.sin(j * 2 + w * 4 + seed) if oben == 'bruch' and y == yy[-1] else -.22 * np.sin(j * 2 + w * 4 + seed) if oben == 'unten' and y == yy[0] else 0; P.append((p[0] * ab, y + dy, p[1] * ab))
            P = np.array(P); F = gitter(m + 1, 5); fn = norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); nn = norm(A3((A + B)[0], .1, (A + B)[1])); F = F if (fn @ nn).mean() > 0 else F[:, ::-1]; N = np.tile(nn, (len(P), 1)); w5 = np.tile([-.55, -.2, 0, .2, .55], m + 1)[:, None]; N = norm(N + norm(A3((B - A)[0], 0, (B - A)[1])) * w5); C = lin(OBS) * (1.0 + .5 * np.abs(w5) + .18 * rauschen(P, 1.5, seed + j, 2)[:, None]); o = o + netz(P, N, bahnuv('obsidian', P[:, 1], np.tile([0, .09, .5, .91, 1.], m + 1) * 2, r0 * 1.2, j * .2), F, np.clip(C, 0, 1), 'obsidian')
        for y, r, s in ((y1, r1, 1), (y0, r0, -1)):
            R = np.array([[np.sin(np.radians(45 + 90 * j)) * r * .94, y, np.cos(np.radians(45 + 90 * j)) * r * .94] for j in range(4)] + [[0, y + (.20 * s if oben else 0), 0]]); f = np.array([(j, (j + 1) % 4, 4) for j in range(4)]); fn = np.cross(R[f[0, 1]] - R[f[0, 0]], R[f[0, 2]] - R[f[0, 0]])[1]; f = f if fn * s > 0 else f[:, ::-1]; o = o + netz(R, np.tile([0, s, 0.], (5, 1)), bahnuv('obsidian', R[:, 0], R[:, 2], 1.), f, np.tile(lin('#8a74a0'), (5, 1)), 'obsidian')
        return o
    a += stueck(.76, 4.55, 1.04, .80, 3, 'bruch')
    sp = stueck(5.05, 6.55, .77, .66, 4, 'unten') + stueck(6.55, 7.45, .66, .02, 5); q = (0, 5.9, 0)
    if nah(): sp = sp + summe(_strich(np.array(z, float) * [.18, .26], .06, '#c08cff').t(0, 5.85, .535).r(0, w, 0) for w in (0, 90, 180, 270) for z in RUNEN[w // 90 % len(RUNEN)])
    a.teil(sp, q, Gleichtakt('starr', bob=.09, bob_c=2, osc=3, osc_c=1)) if nah() else a.__iadd__(sp)
    a += kristall(.26, 1.0, je(voll=8, pc=6, q=5, pcf=4, qf=4), 'lila', '#b070ff').t(0, 4.80, 0)
    if nah():
        for w in (0, 90, 180, 270):
            for i, y in enumerate((1.75, 2.75, 3.75)): a += summe(_strich(np.array(z, float) * [.24 - .02 * i, .34], .07, ('#ff8a28', '#c08cff', '#ff8a28')[i]).t(0, 0, 0) for z in RUNEN[(w // 90 + i * 2) % len(RUNEN)]).r(-4.2, 0, 0).t(0, y, (1.04 + (.80 - 1.04) * (y - .76) / 3.79) * .7071 + .012).r(0, w, 0)
        g = rng(8)
        for i in range(je(voll=9, pc=9, q=5)): w = i * 2.4; r = 1.15 + .35 * (i % 3); y = 4.2 + 1.5 * (i % 4) / 3; p = A3(np.cos(w) * r, y, np.sin(w) * r); a.teil(zacke(p - [0, .16, 0], p + [g.uniform(-.1, .1), .24, g.uniform(-.1, .1)], .10, 5, 90 + i) + zacke(p - [0, .15, 0], p - [0, .34, 0], .09, 5, 95 + i), (0, y, 0), Motion('starr', spin=1 if i % 3 else -1, bob=.08, bob_c=2 + i % 2, ph=i / 9))
    else: a += summe(_strich(np.array(z, float) * [.24, .34], .10, '#ff8a28').t(0, y, .80).r(0, w, 0) for w in (0, 180) for y in (1.9, 3.4) for z in RUNEN[1])
    a.licht.append((0, 4.8, 0)); a.licht.append((0, 2.6, 1.5))
