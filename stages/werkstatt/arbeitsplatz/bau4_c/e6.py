exec(open('e1.py').read().split("s=open(D+'m_natur.py')")[0]); s=open(D+'m_lager.py').read()
s=ers(s,"def krug(h, art=0, c=KARNEOL, b1='borte', b2=GOLD, n=34, henkel=True, voll_=None):","""def topf(prof, c, n, baender=(), stoff='email', g=0.35, henkel=None):
    \"\"\"Gefäß fürs PC-Spiel ohne Zwischenringe; alle anderen Stufen wie wueste.gefaess.\"\"\"
    if S.art != 'pc': return gefaess(prof, c, n, baender, stoff, g, henkel)
    P = np.asarray(prof, float); k = max(8, n // 3); i = int(np.argmax(P[:, 1])) + 1; R = lambda y: float(np.interp(y, P[:i, 1], P[:i, 0])); m = ohne_unten(dreh(P, k / S.q, stoff, c, g, hart=70, laengs=False))
    for y, b, f in baender:
        if f in STREIFEN: m = m + friesring(R(y - b / 2) + 0.005, y, b, f, k, R(y + b / 2) + 0.005)
        else: st, gg = lack(f); m = m + dreh([(R(y - b / 2) + 0.004, y - b / 2), (R(y + b / 2) + 0.004, y + b / 2)], k / S.q, st, f, gg, hart=80, laengs=False)
    for L, d in henkel or (): q = rohr([(x, y, 0) for x, y in L], d, 4 / S.q, 'metall' if not edel(c) else 'email', GOLD if not edel(c) else LAPIS, 1.0); m = m + q + q.sx()
    return m
def krug(h, art=0, c=KARNEOL, b1='borte', b2=GOLD, n=34, henkel=True, voll_=None, glatt=False):""")
i=s.index("    if fern(): R_ = [(0.09, 0)"); j=s.index("\n",i)
s=s[:i]+"""    if fern(): q = 0.27 + 0.04 * art; R_ = [(0.09, 0), (q, 0.40), (q, 0.60), (0.11, 0.84), (0.13, 1.0)] if S.art == 'pcf' else [(0.10, 0), (q, 0.5), (0.11, 1.0)]; return dreh(np.array(R_) * h, seg(7, 7, 6, 6, 5), st, c, g, hart=80, laengs=False) + (dreh([(q * h * 1.03, 0.42 * h), (q * h * 1.03, 0.58 * h)], seg(7, 7, 6, 6, 5), 'samt', b2 if c != b2 else LAPIS, laengs=False) if S.art == 'pcf' else M())"""+s[j:]
s=ers(s,"    return gefaess(P, c, n, [(.52 * h, .13 * h, b1), (.44 * h, .022 * h, b2), (.60 * h, .022 * h, b2)] + (","    return (gefaess if glatt else topf)(P, c, n, [(.52 * h, .13 * h, b1)] + ([(.44 * h, .022 * h, b2), (.60 * h, .022 * h, b2)] if S.art != 'q' or glatt else []) + (")
s=ers(s,"LAPIS if c != LAPIS else TUERKIS), (.905 * h, .03 * h, b2)] if nah() else []), st, g, hk)","LAPIS if c != LAPIS else TUERKIS), (.905 * h, .03 * h, b2)] if S.art in ('voll', 'pc') or glatt and nah() else []), st, g, hk)")
s=ers(s,"a += krug(h, ar, c, b1, b2, na, voll_=","a += krug(h, ar, c, b1, b2, na, glatt=True, voll_=")
s=ers(s,"a += krug(0.46, 1, GOLD, 'borte', LAPIS, 34).t(0.28, 0.03, 0)","a += krug(0.46, 1, GOLD, 'borte', LAPIS, 34, glatt=True).t(0.28, 0.03, 0)")
i=s.index("def marktstand(a):"); s=s[:i]+s[i:].replace("a += gefaess(","a += topf(")
s=s.replace("np.array(","np.array(")
s=ers(s,"[slice(None) if S.art == 'voll' else slice(0, 5, 2)]","[slice(None) if S.art == 'voll' else slice(0, 5, 2) if S.art == 'pc' else slice(0, 5, 4)]")
# Brunnen
s=ers(s,"f = f if S.art == 'voll' or f > 0.025 else 0.0","f = f if S.art == 'voll' or (f > 0.025 and S.art == 'pc') else 0.0"); s=ers(s,"bahn=je(voll=0.8, pc=0.8, q=2.4, pcf=2.4, qf=2.4), lf=S.art == 'q', fein=0.4)","bahn=je(voll=0.8, pc=0.8, q=2.4, pcf=2.4, qf=2.4), fein=0.4)")
s=ers(s,"seg(12, 12, 10, 10, 8), 'mauer', '#e0b890', hart=30, laengs=False)","seg(12, 12, 10, 10, 8), 'stein', '#e8c4a0', hart=30, laengs=False) + (dreh([(0.945, 0.31), (0.945, 0.47)], seg(12, 12, 10, 10, 8), lack(TUERKIS)[0], TUERKIS, laengs=False) if S.art == 'pcf' else M())")
# Zelt
s=ers(s,"a += ankh(0.24, 0.024).t(0, Hf + 0.0, Zv + 0.10) if nah() else M()","a += ankh(0.24, 0.024).t(0, Hf + 0.0, Zv + 0.10) if S.art in ('voll', 'pc') else M()")
s=ers(s,"a += seil([p, (p + q) / 2 - A(0, 0.05, 0), q], 0.013); a += rohr([q + A(s * 0.03, 0.10, 0), q - A(s * 0.04, 0.26, 0)], lambda t: 0.028 - 0.015 * t, seg(8, 4, 3), 'eiche', HOLZH)","a += seil([p, (p + q) / 2 - A(0, 0.05, 0), q] if nah() else [p, q], 0.013); a += rohr([q + A(s * 0.03, 0.10, 0), q - A(s * 0.04, 0.26, 0)], lambda t: 0.028 - 0.015 * t, seg(8, 4, 3), 'eiche', HOLZH) if nah() else M()")
s=ers(s,"[:je(voll=6, pc=6, q=4)]):\n            a.fest","[:je(voll=6, pc=5, q=3)]):\n            a.fest"); s=ers(s,"nu=je(voll=40, pc=9, q=5), nv=je(voll=22, pc=5, q=3)","nu=je(voll=40, pc=8, q=5), nv=je(voll=22, pc=4, q=2)")
# Handkarren fern
s=ers(s,"HOLZH, 0, 0, 'eiche', bahn=.2).t(r * .45, 0, 0).r(0, 0, np.degrees(w)) for w in np.arange(n) * TAU / n), M()) + dreh([(r * .15, -b), (r * .15, b), (0, b)], seg(18, 8, 5), 'eiche', HOLZH, laengs=False).r(90, 0, 0)","HOLZH, 0, 0, 'eiche', bahn=.2).t(r * .45, 0, 0).r(0, 0, np.degrees(w)) for w in np.arange(n) * TAU / n), M()) + (dreh([(r * .15, -b), (r * .15, b), (0, b)], seg(18, 8, 5), 'eiche', HOLZH, laengs=False).r(90, 0, 0) if nah() else M())")
s=ers(s,"a += rohr(spline([(-0.45, y0 - 0.06, s * 0.36), (0.55, y0 - 0.05, s * 0.36), (1.10, y0 - 0.03, s * 0.31), (1.58, y0 + 0.02, s * 0.28)], je(voll=5, pc=1, q=1)),","a += rohr(spline([(-0.45, y0 - 0.06, s * 0.36), (0.55, y0 - 0.05, s * 0.36), (1.10, y0 - 0.03, s * 0.31), (1.58, y0 + 0.02, s * 0.28)][::je(voll=1, pc=1, q=1, pcf=3, qf=3)], je(voll=5, pc=1, q=1)),")
# Lagerfeuer
s=ers(s,"['#ffe8d0', '#e0b898', '#f4d0a8'][i % 3], 0.60)","['#ffe8d0', '#e0b898', '#f4d0a8'][i % 3], 0.60, ecken=je(voll=7, pc=7, q=6, pcf=5, qf=5), dbahn=je(voll=1, pc=1, q=1.5, pcf=2.5, qf=2.5))")
# Kamel auf altes Maß
s=ers(s,"(lambda P: 0.007 * rauschen","(lambda P: 0.007 * rauschen"); s=s.rstrip('\n'); assert s.endswith("'leder', KARNEOL, zu=False)"); s+="\n    an_mass(a, (-0.747, -0.03, -1.20), (0.744, 1.88, 1.81))\n"
open(D+'m_lager.py','w').write(s)
s=open(D+'m_hoehle.py').read()
s=ers(s,"577 + s, je(voll=7, pc=4, q=3)","577 + s, je(voll=7, pc=3, q=3)"); s=ers(s,"je(voll=12, pc=6, q=5), HELLS, LAPIS, 0.02).t(0, 4.24","je(voll=12, pc=5, q=5), HELLS, LAPIS, 0.02).t(0, 4.24"); s=ers(s,"bahn=je(voll=1.3, pc=1.3, q=4.2, pcf=4.2, qf=4.2)","bahn=je(voll=1.3, pc=2.1, q=4.2, pcf=4.2, qf=4.2)")
open(D+'m_hoehle.py','w').write(s)
