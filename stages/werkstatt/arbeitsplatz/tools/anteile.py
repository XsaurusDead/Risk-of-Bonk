"""Wer verbraucht die Dreiecke? python3 anteile.py <stage> <Modell> <Stufe>"""
import sys,os,collections,time
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.path.join(sys.argv[1],'Quelle')]
import stage,bau,teile,ding,importlib,glob,numpy as np
import dach,natur,gestein
T=collections.Counter()
def wrap(mod,n):
    f=getattr(mod,n)
    def g(*a,**k):
        r=f(*a,**k); fr=sys._getframe(1); T[(n,fr.f_code.co_name,fr.f_lineno)]+=r.tris if hasattr(r,'tris') else 0; return r
    return g
W={n:wrap(m,n) for m,ns in ((bau,['quader','platte','dreh','rohr','flaeche']),(gestein,['brocken']),(natur,['blaetter','halme']),(dach,['putzflaeche'])) for n in ns}
for m in (bau,teile,natur,gestein,dach): 
    for n,f in W.items():
        if hasattr(m,n): setattr(m,n,f)
for f in sorted(glob.glob(os.path.join(sys.argv[1],'Quelle','m_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
e=teile.REG[sys.argv[2]]; k={a:b for a,b in e['k'].items() if a not in('stufen','fein')}; bau.S.art=sys.argv[3]; bau.S.q=ding.STUFEN[sys.argv[3]][0]; bau.S.rng=np.random.default_rng(1); t=time.time(); a=ding.Ding(sys.argv[2],e['de'],e['gruppe'],e['ersetzt'],e['note'],**k); e['fn'](a); print(a.tris(),round(time.time()-t,1),'s')
for k,v in T.most_common(14): print(v,k)
