import sys,os,time
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,wteile, k_boss_teile as T
import traceback
from collections import defaultdict
import inspect
if len(sys.argv)>2 and sys.argv[1]=='q': T.LOD['q']=True; sys.argv.pop(1)
import k_boss,k_boss_riese
art=defaultdict(lambda:[0,0])
for n in ('zapfen','flocke','panzer','nieten','kugelteil','dorn','reif','stein','blatt3','rohr','platte','quader','kugel','dreh'):
    for mod in (T,k_boss,k_boss_riese):
        f=getattr(mod,n,None)
        if f and not hasattr(f,'_z'):
            def mk(f,n):
                def g(*a,**k):
                    r=f(*a,**k); t=sum(x.tris for x in (r if isinstance(r,tuple) else (r,))); art[n][0]+=t; art[n][1]+=1; return r
                g._z=1; return g
            setattr(mod,n,mk(f,n))
for n in sys.argv[1:]:
    t=time.time(); art.clear()
    try: w=wteile.REG[n]['fn']()
    except Exception: traceback.print_exc(); continue
    print(n,'Teile',len(w.teile),'Dreiecke',sum(p['m'].tris for p in w.teile),'Knochen',len(w.K),{k:tuple(v) for k,v in art.items()},round(time.time()-t,1),'s')
