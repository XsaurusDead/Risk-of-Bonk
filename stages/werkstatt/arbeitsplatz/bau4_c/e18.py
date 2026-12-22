D='/tmp/claude-0/s/770833075347/scratchpad/bau4_c/neu/'
def ers(s,a,b,n=1): assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
p=D+'m_lager.py'; s=open(p).read()
i=s.index("    if not f: return block(*q, seed, c, 0, 0, 'eiche', bahn=0.12, ohne="); j=s.index("\n",i)+1; s=s[:i]+s[j:]
s=ers(s,"f = min(f, b * 0.6, t * 0.6); R = np.array([(b - f, t)","f = min(f, b * 0.6, t * 0.6); R = np.array([(b, t), (b, -t), (-b, -t), (-b, t)]) if not f else np.array([(b - f, t)")
s=ers(s,"    for i in range(8):\n        a, e = R[i], R[(i + 1) % 8]","    for i in range(len(R)):\n        a, e = R[i], R[(i + 1) % len(R)]")
s=ers(s,"kante = i % 2 == 0\n","kante = f > 0 and i % 2 == 0\n")
s=ers(s,"    if S.art != 'q':\n        for s in (-1, 1): m = m + sum((abgewetzt(balken(","    if nah():\n        for s in ((-1, 1) if S.art != 'q' else (1,)): m = m + sum((abgewetzt(balken(")
s=ers(s,"0.13 + 0.05 * np.sin(5 * u + 1)","je(voll=0.13, pc=0.13, q=0.56) + 0.05 * np.sin(5 * u + 1)")
s=ers(s,"p = A(1.0 + g.uniform(-0.26, 0.26), 0.24 + 0.09 * (i % 4)","p = A(1.0 + g.uniform(-0.26, 0.26), je(voll=0.24, pc=0.24, q=0.50) + 0.09 * (i % 4) * je(voll=1, pc=1, q=0.4)")
s=ers(s,"g.uniform(-22, 32)).t(*p)\n        a += krug(0.42, 0, TUERKIS).r(-14, 0, 12).t(1.25, 0.30, -0.18)","g.uniform(-22, 32) * je(voll=1, pc=1, q=0.5)).t(*p)\n        a += krug(0.42, 0, TUERKIS).r(-14, 0, 12).t(1.25, je(voll=0.30, pc=0.30, q=0.48), -0.18)")
open(p,'w').write(s)
p=D+'m_natur.py'; s=open(p).read()
# Sandfall pc unter 6000
s=ers(s,"p = (r * np.cos(w), 0.72, r * np.sin(w)); a.teil(staub(0.40, 150 + i)","p = (r * np.cos(w), 0.72, r * np.sin(w)); a.teil(staub(0.42, 150 + i)")
s=ers(s,"for i in range(je(voll=6, pc=5, q=3, pcf=0, qf=0)): w = i * TAU / je(voll=6, pc=5, q=3, pcf=3, qf=3) + 0.4;","for i in range(je(voll=6, pc=4, q=3, pcf=0, qf=0)): w = i * TAU / je(voll=6, pc=4, q=3, pcf=3, qf=3) + 0.4;")
open(p,'w').write(s)
