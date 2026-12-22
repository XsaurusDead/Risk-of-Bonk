"""Drei Änderungen aus dem Spieltest, mehrfach ausführbar (der Helfer legt seine Fassungen aus bau4_c/neu darüber)."""
Q='/home/user/Risk-of-Bonk/stages/4-duenenglanz/Quelle/'
def tu(f, L):
    s=open(Q+f).read(); n=0
    for alt,neu in L:
        if neu in s: continue
        assert s.count(alt)==1,(f,s.count(alt),alt[:70]); s=s.replace(alt,neu); n+=1
    if n: open(Q+f,'w').write(s)
    print(f,n,'geändert')
s=open(Q+'m_natur.py').read(); k="   # treibende Seerosen\n"
if k in s:
    i=s.rindex("\n",0,s.index(k))+1; j=s.index("    gras(a, [(np.cos(w) * 10.0",i); s=s[:i]+s[j:]
    s=s.replace("Uferring mit Steinen, Schilf, Papyrus, treibenden Seerosen und Lotus; ohne Wasserfläche","Uferring mit Steinen, Schilf und Papyrus; Wasser, Seerosen und Lotus kommen aus wasser.js"); open(Q+'m_natur.py','w').write(s); print('Seerosen raus')
tu('m_hoehle.py',[("None, F).stoff('licht')","None, F).stoff('strahl')"),
 ("w = np.linspace(-1, 1, je(voll=5, pc=3, q=2, pcf=2, qf=2)); PP = C_","w = np.linspace(-1, 1, je(voll=7, pc=5, q=3, pcf=3, qf=3)); PP = C_"),
 ("(w[None] * 0.30 * br[:, None])[..., None] + A(0, 1, 0) * (0.10 * np.minimum(br, 1.3)[:, None] + 0.05 * (1 - w[None] ** 2) + 0.03","(w[None] * (0.36 if nah() else 0.55) * br[:, None])[..., None] + A(0, 1, 0) * ((0.16 + 0.44 * (1 - w[None] ** 2)) * np.minimum(br, 1.3)[:, None] + 0.03")])
