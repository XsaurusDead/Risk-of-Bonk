exec(open('e1.py').read().split("s=open(D+'m_natur.py')")[0]); s=open(D+'m_lager.py').read()
s=ers(s,"import viele,","import zier_, viele,")
# Bauteile sparsamer unterhalb der vollen Fassung
s=ers(s,"[:je(voll=6, pc=6, q=2)]: e = A(*p)","[slice(None) if S.art == 'voll' else slice(0, 5, 2)]: e = A(*p)")
s=ers(s,"q = A(*p) + A(neig[0], h, neig[1]); m = rohr([p, A(*p) * 0.5 + q * 0.5, q],","q = A(*p) + A(neig[0], h, neig[1]); m = rohr([p, A(*p) * 0.5 + q * 0.5, q] if S.art in ('voll', 'pc') else [p, q],")
s=ers(s,"    return m + kugel(r * 1.35, seg(14, 6, 4), 'metall', GOLD, 1.0).t(*q)\ndef krug(","    return m + kugel(r * 1.35, seg(14, 6, 4), 'metall', GOLD, 1.0).t(*q) if not fern() else m\ndef krug(")
s=ers(s,"else None; st, g = lack(c)\n    return gefaess(P, c, n,","""else None; st, g = lack(c)
    if fern(): R_ = [(0.09, 0), (0.27 + 0.05 * art, 0.47), (0.11, 0.84), (0.13, 1.0)] if S.art == 'pcf' else [(0.10, 0), (0.26 + 0.05 * art, 0.5), (0.11, 1.0)]; return dreh(np.array(R_) * h, seg(7, 7, 6, 6, 5), st, c, g, hart=80, laengs=False) + (friesring(r(.46) + 0.004 * h, .52 * h, .15 * h, b1 if b1 in STREIFEN else 'gold', 6, r(.58) + 0.004 * h) if S.art == 'pcf' else M())
    n = n if S.art == 'voll' else min(n, 24)
    return gefaess(P, c, n,""")
s=ers(s,"n = je(voll=26, pc=8, q=3); hoe = lambda x, z: welle *","n = je(voll=26, pc=2, q=1); welle = welle if S.art == 'voll' else 0.0; hoe = lambda x, z: welle *")
s=ers(s,"nx or n, nz or max(2, int(n * 0.6))","nx or n, nz or max(1, int(n * 0.6))")
s=s.replace("seg(24, 12, 6), 'metall', c, 1.0, hart=40","seg(24, 8, 6), 'metall', c, 1.0, hart=40")
# totes
s=ers(s,"a += krug(0.30, 2, '#a86038', b2=LAPIS).t(0.62, 0.06, -0.36) if False else M(); ","")
s=ers(s,"    if S.art in ('voll', 'pc'): a += krug(0.40, 1, KARNEOL).t(0.62, 0, 0.98).s_(1) if False else M()\n","")
s=ers(s,"None if False else 1.0, rampe","1.0, rampe"); s=ers(s,"kissen(w, h, d, 'samt', c, je(voll=18, pc=6, q=3)) if True else None;","kissen(w, h, d, 'samt', c, je(voll=18, pc=6, q=3));")
# --- Zelt
s=ers(s,"nx = je(voll=6, pc=2, q=1); ny = je(voll=22, pc=6, q=3, pcf=2, qf=1); FB","nx = je(voll=6, pc=1, q=1); ny = je(voll=22, pc=5, q=3, pcf=2, qf=1); FB")
s=ers(s,"a.fest = a.fest + (wehenring(1.80, 1.75, 0.35, 0.10, 31, (0, 40)) if S.art in ('voll', 'pc') else M())","""
    if nah():   # angewehter Sand: lange, ungleiche Wehen an den Tuchwänden und um die Heringe, der Eingang bleibt frei
        for i, (x, z, w, lx, lz, h) in enumerate(((1.86, -0.35, 88, 1.45, 0.34, 0.20), (-1.88, 0.15, 93, 1.25, 0.30, 0.17), (-0.55, -1.90, 3, 1.35, 0.26, 0.19), (1.25, -1.86, -14, 0.95, 0.30, 0.15), (-1.62, 1.62, -32, 0.62, 0.26, 0.09), (1.70, 1.60, 38, 0.55, 0.24, 0.08))[:je(voll=6, pc=6, q=4)]):
            a.fest = a.fest + wehe(lx, lz, h, 31 + i, grat=0.1, nu=je(voll=40, pc=9, q=5), nv=je(voll=22, pc=5, q=3)).r(0, w, 0).t(x, -0.02, z)""")
s=ers(s,"(1.20, -0.45, 70, '#f0a830'))): a += polster","(1.20, -0.45, 70, '#f0a830'))[:je(voll=4, pc=3)]): a += polster")
s=ers(s,"+ krug(0.24, 1, TUERKIS).t(0.12, 0.27, -0.58) + krug(0.13, 1, KARNEOL, henkel=False).t(-0.05, 0.27, -0.45)","+ krug(0.24, 1, TUERKIS, n=je(voll=34, pc=18)).t(0.12, 0.27, -0.58) + (krug(0.13, 1, KARNEOL, henkel=False).t(-0.05, 0.27, -0.45) if S.art == 'voll' else dreh([(0.018, 0), (0.040, 0.05), (0.022, 0.10), (0.03, 0.125)], 7 / S.q, 'email', KARNEOL, 0.3, laengs=False).t(-0.05, 0.27, -0.45))")
# --- Brunnen: alte Tiefe
s=ers(s,"q = block(b * (0.985 if nah() else 1.0),","q = block(b * (0.985 if S.art in ('voll', 'pc') else 1.0),"); s=ers(s,"r1 - r0, seed + i, farben[i % len(farben)], f, je(voll=5, pc=1, q=0), 'stein', ohne='-y', bahn=0.8,","r1 - r0, seed + i, farben[i % len(farben)], f, je(voll=5, pc=1, q=0), 'stein', ohne='-y', bahn=je(voll=0.8, pc=0.8, q=2.4, pcf=2.4, qf=2.4),")
s=ers(s,"a += ringmauer(0.70, 0.985, 0, 0.26, 14, 81, ['#dca880', '#c88c64', '#e4b890']) + ringmauer(0.72, 0.955, 0.26, 0.52, 14, 82, F, 0.5) + ringmauer(0.70, 0.99, 0.52, 0.70, 14, 83, F, 0.0, 0.03)","a += ringmauer(0.69, 0.938, 0, 0.26, 14, 81, ['#dca880', '#c88c64', '#e4b890']) + ringmauer(0.71, 0.908, 0.26, 0.52, 14, 82, F, 0.5) + ringmauer(0.69, 0.943, 0.52, 0.70, 14, 83, F, 0.0, 0.03) if nah() else dreh([(0.93, 0), (0.93, 0.70), (0.70, 0.70), (0.70, 0.45)], seg(12, 12, 10, 10, 8), 'mauer', '#e0b890', hart=30, laengs=False)")
s=ers(s,"a += friesring(0.985, 0.39,","a += friesring(0.938, 0.39,"); s=ers(s,"dreh([(0.95, y - 0.018), (0.995, y - 0.012), (0.995, y + 0.012), (0.95, y + 0.018)]","dreh([(0.905, y - 0.018), (0.948, y - 0.012), (0.948, y + 0.012), (0.905, y + 0.018)]")
s=ers(s,"a += sum((zier(1.98, 0.03, 0.02, GOLD).t(0, y, 0.155) for y in (2.40, 2.52)), M()) + zier(1.84, 0.035, 0.27, GOLD).t(0, 2.765, 0)","a += sum((zier_(1.98, 0.03, 0.02, GOLD).t(0, y, 0.155) for y in (2.40, 2.52)), M()) + zier_(1.84, 0.035, 0.27, GOLD).t(0, 2.765, 0)")
s=ers(s,"a += saeule(1.72, 0.105, 84 + s, stiele=6).t(s * 0.80, 0.66, 0) if S.art != 'qf'","a += saeule(1.72, 0.105, 84 + s, stiele=6).t(s * 0.80, 0.66, 0) if nah()")
# --- Marktstand
s=ers(s,"X * 1.09, dachh(u * X * 1.09), (-0.67 + 1.34 * v)","X * 1.075, dachh(u * X * 1.075), (-0.67 + 1.34 * v)"); s=s.replace("s * X * 1.092 + s * 0.008 + 0.014","s * X * 1.076 + s * 0.006 + 0.014").replace("dachh(X * 1.09) - v","dachh(X * 1.075) - v").replace("(-1 + 2 * (i + u) / k) * X * 1.09)","(-1 + 2 * (i + u) / k) * X * 1.075)").replace("np.linspace(-X * 1.09, X * 1.09, 33)","np.linspace(-X * 1.075, X * 1.075, 33)"); assert 'X * 1.09' not in s
s=ers(s,"inschrift(2.0, 0.15, 102 + s, je(voll=15, pc=12), HELLS, LAPIS, 0.010)","inschrift(2.0, 0.15, 102 + s, je(voll=15, pc=8), HELLS, LAPIS, 0.010)")
s=ers(s,"[:je(voll=6, pc=5, q=2)]): a += krug(h, ar, c, 'borte' if i % 2 else 'gold', GOLD if c != GOLD else LAPIS, 24)","[:je(voll=6, pc=4, q=1)]): a += krug(h, ar, c, 'borte' if i % 2 else 'gold', GOLD if c != GOLD else LAPIS, je(voll=24, pc=20))")
s=ers(s,"HOLZH if i % 2 else TUERKIS, 24, [(0.055, 0.014, GOLD)]).t(x, y, z)","HOLZH if i % 2 else TUERKIS, je(voll=24, pc=16), [(0.055, 0.014, GOLD)] if S.art in ('voll', 'pc') else []).t(x, y, z)")
s=ers(s,"'#c8904c', 26, [(0.05, 0.016, GOLD)], 'seil')","'#c8904c', je(voll=26, pc=20), [(0.05, 0.016, GOLD)], 'seil')")
s=ers(s,"(0.060, 0.45), (0.085, 0.68), (0.11, 0.75)] if nah() else","(0.060, 0.45), (0.085, 0.68), (0.11, 0.75)] if S.art in ('voll', 'pc') else")
s=ers(s,"for i, x in enumerate((-0.86, -0.72, 0.80)):   # Bünde","for i, x in enumerate((-0.86, -0.72, 0.80)[:je(voll=3, pc=2)]):   # Bünde")
# --- Kamel
s=ers(s,"k = je(voll=17, pc=6)\n","k = je(voll=17, pc=5)\n"); s=ers(s,"'gold' if s > 0 else 'borte', GOLD, 26)","'gold' if s > 0 else 'borte', GOLD, je(voll=26, pc=20), henkel=S.art != 'q')")
open(D+'m_lager.py','w').write(s)
s=open(D+'m_natur.py').read()
s=ers(s,"(1.2, 0.04, 0.15)][:je(voll=5, pc=3, q=3)]","(1.2, 0.04, 0.15)][:je(voll=5, pc=2, q=2)]"); s=ers(s,"(-0.05, 1.05, 0.7))[:je(voll=4, pc=3, q=3, pcf=1, qf=0)]","(-0.05, 1.05, 0.7))[:je(voll=4, pc=3, q=2, pcf=0, qf=0)]")
open(D+'m_natur.py','w').write(s)
s=open(D+'m_hoehle.py').read()
s=ers(s,"staender(1.12, 0.30, 0.26, 593 + s, NACHTS)","staender(1.12, 0.30, 0.26, 593 + s, NACHTS, je(voll=8, pc=6, q=6, pcf=5, qf=5), ringe=S.art != 'q')")
s=ers(s,"n=je(voll=8, pc=5, q=3, pcf=1, qf=1))\n","n=je(voll=8, pc=5, q=2, pcf=1, qf=1))\n"); s=ers(s,"(4.1, -3.2, 0.45))[:je(voll=6, pc=3, q=2)]","(4.1, -3.2, 0.45))[:je(voll=6, pc=2, q=1)]")
s=ers(s,"(15000, 1100, 300, 100, 60), 'knochen'","(15000, 1000, 290, 90, 60), 'knochen'")
s=ers(s,"in range(je(voll=22, pc=9, q=5, pcf=0)): w = i * 2.399963","in range(je(voll=22, pc=9, q=4, pcf=0)): w = i * 2.399963")
open(D+'m_hoehle.py','w').write(s)
