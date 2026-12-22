exec(open('e1.py').read().split("s=open(D+'m_natur.py')")[0]); s=open(D+'m_natur.py').read()
s=ers(s,"        if S.art == 'qf': b = max(b, 1.01 * np.ptp(v)); v = v - v.min() + 0.002 * b; v0_ = 0\n        else: v0_ = v0\n","""        w_ = 1.01 * np.ptp(v); b = max(b, w_) if S.art == 'qf' or (S.art == 'pcf' and b > 0.72 * w_) else b; v0_ = v0
        if not nah() or S.art == 'q':   # passt der Stein in eine Bahn, wird er gar nicht zerschnitten
            if b >= w_: v = v - v.min() + 0.002 * b + (b - w_) * (v0 / 9); v0_ = 0
""")
s=ers(s,"def sandkorn(r=0.03, c=SANDH):","""def zier_(l, h, d, c=GOLD, stoff=None):
    \"\"\"Zierleiste; unterhalb der vollen Fassung ein Stab ohne Fasen (12 statt 94 Dreiecke).\"\"\"
    return zier(l, h, d, c, stoff) if S.art == 'voll' else block(l, h, d, 3, c, 0.0, 0, stoff or lack(c)[0], ohne='-z', g=lack(c)[1], rau=0, fein=0.3, bahn=max(h, 0.03) * 1.01)
def sandkorn(r=0.03, c=SANDH):""")
s=ers(s,"np.linspace(0, TAU, je(voll=19, pc=13, q=8, pcf=6, qf=4))[:-1] + 0.2], 0.55, 760, 18, br=0.030)","np.linspace(0, TAU, je(voll=19, pc=11, q=8, pcf=5, qf=4))[:-1] + 0.2], 0.55, 760, je(voll=18, pc=12, q=18), br=0.030)")
s=ers(s,"dbahn=je(voll=1, pc=1.6, q=3.0, pcf=4, qf=4)","dbahn=je(voll=1, pc=2.4, q=3.0, pcf=4, qf=4)")
s=ers(s,"60, je(voll=16, pc=9, q=16))","60, je(voll=16, pc=12, q=16), br=je(voll=0.018, pc=0.022, q=0.018))"); s=ers(s,"(1.2, 0.04, 0.15)][:je(voll=5, pc=4, q=3)]","(1.2, 0.04, 0.15)][:je(voll=5, pc=3, q=3)]")
open(D+'m_natur.py','w').write(s)
s=open(D+'m_hoehle.py').read(); s=ers(s,"import felsnetz,","import zier_, felsnetz,")
s=s.replace("a += zier(0.60, 0.10, 0.05, GOLD).t(s * 1.82, 0.42, 0.76) + zier(0.60, 0.10, 0.05, TUERKIS).t(s * 1.82, 3.84, 0.76)","a += zier_(0.60, 0.10, 0.05, GOLD).t(s * 1.82, 0.42, 0.76) + zier_(0.60, 0.10, 0.05, TUERKIS).t(s * 1.82, 3.84, 0.76)")
s=ers(s,"a += block(1.70, 4.95, 0.55, 583 + s, '#e0b088', 0.0, 0, 'mauer', ohne='-y', bahn=je(voll=1.2, pc=1.2, q=5, pcf=5, qf=5)).t(s * 2.38, 2.475, -0.16)","a += block(1.15, 4.75, 0.50, 583 + s, '#d8a880', 0.0, 0, 'mauer', ohne='-y', bahn=je(voll=1.2, pc=1.2, q=4.8, pcf=4.8, qf=4.8)).t(s * 2.12, 2.375, -0.20)")
i=s.index("    a += felsstock(5.33, 4.35, 2.14, 589,"); j=s.index("\n",i)
s=s[:i]+"""    for i, (x, z, h, rx, rz) in enumerate(((-2.05, -1.98, 5.33, 2.45, 2.25), (1.95, -1.90, 5.12, 2.45, 2.10), (0.0, -2.25, 5.24, 1.9, 1.75))[:je(voll=3, pc=2, q=2, pcf=2, qf=2)]):   # Deckfels in Lagen über Laibung und Seiten
        a += felsstock(h, rx, rz, 588 + i, 3, je(voll=8, pc=8, q=7, pcf=6, qf=6), lambda t: 0.96 + 0.06 * np.sin(np.pi * t) - 0.08 * t ** 3, 0.09, 0.04, 3.98, 1.8 * je(voll=1, pc=1.25, q=1.3, pcf=1.5), kuppe=0.05, nth=100, versatz=0.02, streck=0.10, fuss=0.05, fein=0.55 if S.art == 'pc' else 1).t(x, 0, z)"""+s[j:]
s=ers(s,"577 + s, je(voll=7, pc=5, q=4)","577 + s, je(voll=7, pc=4, q=3)"); s=ers(s,"je(voll=12, pc=7, q=6), HELLS, LAPIS, 0.02).t(0, 4.24","je(voll=12, pc=6, q=5), HELLS, LAPIS, 0.02).t(0, 4.24")
s=ers(s,"2.0 * je(voll=1, pc=1.25, q=1.3, pcf=2.4),","2.0 * je(voll=1, pc=1.25, q=1.3, pcf=1.25),")
# Wirbel: Abstand folgt der Größe, damit der Schwanz nicht in Punkte zerfällt
s=ers(s,"t = (np.arange(n) + 0.5) / n; at =","tt = np.linspace(0, 1, 201); gk = np.interp(tt, [0, 0.25, 0.6, 0.85, 1], [0.80, 1.0, 0.95, 0.6, 0.30]); kum = np.r_[0, np.cumsum(2 / (gk[1:] + gk[:-1]))]; kum /= kum[-1]; t = np.interp((np.arange(n) + 0.5) / n, kum, tt); at =")
s=ers(s,"np.stack([gr * 1.15, gr, gr], 1) if S.art == 'pc' else np.stack([gr * 0.86, gr, gr], 1)","np.stack([np.gradient(t) * ss[-1] * 0.86 / 0.54, gr, gr], 1)")
s=ers(s,"n = je(voll=30, pc=20, q=12, pcf=7, qf=5); tt","n = je(voll=30, pc=20, q=12, pcf=6, qf=4); tt")
s=ers(s,"nr = je(voll=17, pc=13, q=9, pcf=6, qf=5)","nr = je(voll=17, pc=13, q=8, pcf=6, qf=5)")
s=ers(s,"L = spline(L, je(voll=8, pc=3, q=1)); L = L[:max(3, int(len(L) * ab))]","L = spline(L, je(voll=8, pc=3, q=1)) if nah() else L[[0, 2, 4]]; L = L[:max(3, int(len(L) * ab))]")
s=ers(s,"a.teil(koerner(je(voll=20, pc=7, q=2), (0.06, 0.40, 0.06)","a.teil(koerner(je(voll=20, pc=5, q=2), (0.06, 0.40, 0.06)")
open(D+'m_hoehle.py','w').write(s)
