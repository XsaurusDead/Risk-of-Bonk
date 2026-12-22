exec(open('e1.py').read().split("s=open(D+'m_natur.py')")[0]); s=open(D+'m_natur.py').read()
s=open(D+'m_hoehle.py').read()
# --- Felssäule
s=ers(s,"a += felsstock(32.0, 4.55, 4.45, 321, 25, 10, pf, 0.11, 0.045, -0.45, 2.6,","a += felsstock(32.0, 4.55, 4.45, 321, je(voll=25, pc=20, q=22), je(voll=10, pc=10, q=9, pcf=8), pf, 0.11, 0.045, -0.45, 2.6 * je(voll=1, pc=1.25, q=1.35, pcf=1.6),")
s=ers(s,"a += felsstock(h, k, k * 0.95, 323 + i, max(3, int(h / 0.95)), 7, y0=-0.4, bahn=2.0,","a += felsstock(h, k, k * 0.95, 323 + i, max(3, int(h / je(voll=0.95, pc=1.35, q=1.5))), 7, y0=-0.4, bahn=2.0 * je(voll=1, pc=1.3, q=1.6, pcf=2),")
s=ers(s,"in enumerate(L[:je(voll=10, pc=7, q=5, pcf=4, qf=3)]): a += felsstock(h, k, k * 0.95","in enumerate(L[:je(voll=10, pc=7, q=5, pcf=3, qf=3)]): a += felsstock(h, k, k * 0.95")
s=ers(s,"nr=26, ny=22, bahn=1.4, fein=0.7)","nr=26, ny=22, bahn=1.4 * je(voll=1, pc=1.5, q=2.5), fein=0.7 if S.art != 'pc' else 0.6)")
# --- Höhlenwand
s=ers(s,"a += felsstock(h, rx, rz, 542 + i, 11, 7, lambda t: 1 - 0.18 * t ** 2, 0.10, 0.045, -0.05, 2.0,","a += felsstock(h, rx, rz, 542 + i, je(voll=11, pc=9, q=9), je(voll=7, pc=7, q=6, pcf=5, qf=5), lambda t: 1 - 0.18 * t ** 2, 0.10, 0.045, -0.05, 2.0 * je(voll=1, pc=1.25, q=1.3, pcf=2.4),")
s=ers(s,"grus(110, 1.4, 0.06, 557, 0.03)","grus(je(voll=110, pc=60), 1.4, 0.06, 557, 0.03)")
s=ers(s,"nr=30, ny=22, fein=0.8).t(x, 0, z)","nr=30, ny=22, fein=0.8 if S.art != 'pc' else 0.6, bahn=je(voll=None, pc=0.8, q=1.0)).t(x, 0, z)")
# --- Felsbogen: Fuß auf dem Boden
s=ers(s,"(-4.72, -0.55, 0.05, 1.05, 1.35)","(-4.72, -0.10, 0.05, 1.05, 1.35)"); s=ers(s,"(4.62, 0.4, 0.05, 1.02, 1.30), (4.72, -0.55, 0.05, 1.06, 1.35)","(4.60, 0.6, 0.05, 1.02, 1.30), (4.72, -0.10, 0.05, 1.06, 1.35)"); s=ers(s,"an_mass(a, (-5.64, -0.56, -1.52)","an_mass(a, (-5.64, -0.12, -1.52)")
# --- Riesengerippe: flache Sandwehe in alter Breite, weniger Netz
s=ers(s,"W = [(-8.9, -0.2, 2.0, 1.7, 0.42), (-3.6, -0.6, 3.6, 2.7, 0.46), (2.0, 0.6, 3.8, 2.7, 0.48), (7.6, -0.1, 2.9, 1.6, 0.52)]","W = [(-2.6, -1.35, 7.6, 3.95, 0.50), (2.2, 1.45, 7.9, 3.85, 0.52), (-8.6, 0.1, 2.05, 2.3, 0.42), (7.7, -0.3, 2.60, 2.0, 0.50)]")
s=ers(s,"nu=je(voll=60, pc=14, q=7, pcf=5), nv=je(voll=34, pc=8, q=4, pcf=3)).t(x, -0.04, z)","nu=je(voll=70, pc=14, q=8, pcf=6), nv=je(voll=36, pc=7, q=4, pcf=3)).t(x, -0.04, z)")
s=ers(s,"for i, (x, z, lx, lz, h) in enumerate(W if S.art != 'qf' else ()):","for i, (x, z, lx, lz, h) in enumerate(W[:je(voll=4, pc=4, q=3, pcf=2, qf=0)]):")
s=ers(s,"a += grus(130, 1.0, 0.07, 636, 0.03).s_(8.5, 1, 3.6)","a += grus(130, 1.0, 0.07, 636, 0.03).s_(8.5, 1, 4.6) if S.art == 'voll' else M()")
s=ers(s,"an_mass(a, (-10.66, -0.16, -4.2), (10.33, 3.95, 4.2))","an_mass(a, (-10.66, -0.10, -5.36), (10.33, 3.90, 5.36))")
s=ers(s,"n = je(voll=30, pc=24, q=15, pcf=9, qf=6); t = (np.arange(n)","n = je(voll=30, pc=20, q=12, pcf=7, qf=5); t = (np.arange(n)"); s=ers(s,"np.stack([gr * 24 / n ** 1.0 * 1.0, gr, gr], 1)","np.stack([gr * 1.15, gr, gr], 1)"); s=ers(s,"k = je(voll=18, pc=7); w = dreh([(0, -0.27)","k = je(voll=18, pc=6); w = dreh([(0, -0.27)")
s=ers(s,"nr = je(voll=17, pc=14, q=10, pcf=7, qf=5); g = rng(621)","nr = je(voll=17, pc=13, q=9, pcf=6, qf=5); g = rng(621)")
s=ers(s,"je(pc=5, q=3) / S.q, 'knochen', KN, zu=False)","je(pc=4, q=3, pcf=3, qf=3) / S.q, 'knochen', KN, zu=False)")
s=ers(s,"(15000, 1100, 330, 110, 70), 'knochen', 0.7, None, malen, 0.12, 622)","(15000, 1100, 300, 100, 60), 'knochen', 0.7, None, malen, 0.12, 622)")
# --- Tunnel
i=s.index("def tunnel(a):"); j=s.index("# ------------------------------------------------------------------ Knochen")
s=s[:i]+'''def tunnel(a):
    for s in (-1, 1):   # Fels links und rechts, Pfeiler mit Inschrift, Laibung
        a += felsstock(4.72 if s < 0 else 4.45, 1.42, 2.30, 571 + s, je(voll=8, pc=7, q=7), 8, lambda t: 1 - 0.05 * t ** 2, 0.08, 0.045, -0.05, 1.8 * je(voll=1, pc=1.25, q=1.5, pcf=2.4), nth=76, fein=0.55 if S.art == 'pc' else 1).t(s * 3.03, 0, -1.80)
        a += block(0.62, 4.02, 0.92, 575 + s, HELLS, 0.035, je(voll=8, pc=2, q=0), 'stein', ohne='-y', bahn=je(voll=1.3, pc=1.3, q=4.2, pcf=4.2, qf=4.2), lf=S.art == 'q').t(s * 1.82, 2.01, 0.28)
        a += block(1.70, 4.95, 0.55, 583 + s, '#e0b088', 0.0, 0, 'mauer', ohne='-y', bahn=je(voll=1.2, pc=1.2, q=5, pcf=5, qf=5)).t(s * 2.38, 2.475, -0.16)   # Rücklage: schließt den Spalt zwischen Pfeiler und Fels
        if S.art in ('voll', 'pc', 'q'): a += inschrift(0.40, 3.1, 577 + s, je(voll=7, pc=5, q=4), HELLS, LAPIS, 0.02, 0.10, spalten=True).t(s * 1.82, 2.15, 0.748)
        if S.art in ('voll', 'pc'): a += zier(0.60, 0.10, 0.05, GOLD).t(s * 1.82, 0.42, 0.76) + zier(0.60, 0.10, 0.05, TUERKIS).t(s * 1.82, 3.84, 0.76); a += tafel(4.0, 4.0, 'mauer', '#b88c68', 1.0).r(0, -s * 90, 0).t(s * 1.51, 0.02, -1.95)
        else: a += feld4((s * 1.51, 0, 0 if s < 0 else -4.0), (s * 1.51, 0, -4.0 if s < 0 else 0), (s * 1.51, 4.0, -4.0 if s < 0 else 0), (s * 1.51, 4.0, 0 if s < 0 else -4.0), 'mauer', '#8a6448', 4.1)
    a += block(4.46, 0.86, 1.06, 580, HELLS, 0.04, je(voll=10, pc=2, q=0), 'stein', ohne='', bahn=je(voll=1.1, pc=1.1, q=2.4, pcf=2.4, qf=2.4), lf=S.art == 'q').t(0, 4.44, 0.24); a += inschrift(4.0, 0.46, 581, je(voll=12, pc=7, q=6), HELLS, LAPIS, 0.02).t(0, 4.24, 0.778) if nah() else M()
    if S.art in ('voll', 'pc'): f = fluegelsonne(2.6, 0.50, 0.05, n=je(voll=8, pc=5), schlangen=S.art == 'voll'); a += sum((q for q in f if q is not None), M()).t(0, 4.68, 0.80)
    a += hohlkehle(4.46, 0.42, 0.20).t(0, 4.86, 0.77) if nah() else M()
    a += felsstock(5.33, 4.35, 2.14, 589, 3, je(voll=11, pc=10, q=8, pcf=7, qf=6), lambda t: 0.97 + 0.05 * np.sin(np.pi * t) - 0.10 * t ** 3, 0.07, 0.035, 4.06, 2.2 * je(voll=1, pc=1.3, q=1.3, pcf=1.5), kuppe=0.045, nth=150, versatz=0.0, streck=0.03, fuss=0.05, fein=0.55 if S.art == 'pc' else 1).t(-0.03, 0, -1.88)   # Deckfels aus denselben Lagen
    du = feld4((-1.52, 0.0, -3.95), (1.52, 0.0, -3.95), (1.52, 4.02, -3.95), (-1.52, 4.02, -3.95), 'weiss', '#140c0a', 5.0); a += du.stoff('farbe') if hasattr(du, 'stoff') else du; a += feld4((-1.52, 4.01, -3.95), (1.52, 4.01, -3.95), (1.52, 4.01, 0.0), (-1.52, 4.01, 0.0), 'mauer', '#7a5840', je(voll=1.3, pc=1.3, q=4.1, pcf=4.1, qf=4.1))
    if nah(): a += feld4((-1.52, 0.01, 0.75), (1.52, 0.01, 0.75), (1.52, 0.01, -3.95), (-1.52, 0.01, -3.95), 'mauer', '#c8a078', 1.3)
    if nah(): a += sum((wackerstein(s_, 585 + i, flach=0.62).t(x, 0, z) for i, (x, z, s_) in enumerate(((-4.05, 0.40, 0.50), (4.0, 0.25, 0.52), (-2.62, 0.62, 0.30), (2.66, 0.60, 0.26), (-4.2, -3.3, 0.45), (4.1, -3.2, 0.45))[:je(voll=6, pc=3, q=2)])), M())
    if S.art in ('voll', 'pc'): a += viele(brocken_(1.0, 592, '#ffffff', 0.65, ab=2) if S.art == 'voll' else kristall(1.0, 1.3, 5, 'atlas', '#ffffff'), *(lambda g, z: (np.stack([np.concatenate([g.uniform(-4.4, -1.7, z // 2), g.uniform(1.7, 4.3, z - z // 2)]), np.full(z, 0.02), g.uniform(0.70, 1.52, z)], 1), achsen(g.normal(0, 0.5, (z, 3)) + [0, 1, 0], g.uniform(0, 6, z)), g.uniform(0.025, 0.065, z), rampe(['#a06440', '#e8bc90', '#fff0dc'], g.uniform(0, 1, z))))(rng(592), je(voll=70, pc=12)))
    an_mass(a, (-4.72, -0.05, -4.37), (4.61, 5.35, 1.55))
    for s in (-1, 1):
        if S.art != 'qf': a += (staender(1.12, 0.30, 0.26, 593 + s, NACHTS) + gefaess([(0, 0), (0.12, 0.02), (0.30, 0.12), (0.34, 0.22), (0.30, 0.22), (0.10, 0.12), (0, 0.10)] if S.art in ('voll', 'pc') else [(0, 0), (0.12, 0.02), (0.34, 0.22), (0, 0.14)], GOLD, 30, stoff='metall', g=1.0).t(0, 1.12, 0)).t(s * 3.3, 0, 1.15)
        if S.art == 'pc': a += dreh([(0.27, 0.20), (0.12, 0.25), (0, 0.26)], 9 / S.q, 'weiss', '#ff7a2c', laengs=False).stoff('gluehen').t(s * 3.3, 1.10, 1.15)
        feuer(a, (s * 3.3, 1.28, 1.15), 0.24, 0.62, 595 + s, S.art == 'voll', n=je(voll=8, pc=5, q=3, pcf=1, qf=1))


'''+s[j:]
open(D+'m_hoehle.py','w').write(s)
