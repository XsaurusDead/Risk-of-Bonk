import sys,os
os.environ['NUMBA_NUM_THREADS']='1'
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt','/home/user/Risk-of-Bonk/stages/3-erzherz/Quelle']
import numpy as np, stage, ding, gruben
from bau import S
for art in ('voll','pc','q'):
    S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(1)
    for kw in ({}, {'risse':0,'rinde':0}):
        m=gruben.stempel((0,-.5,0),(0,.5,0),.1,.1,seed=9801,krumm=0,**kw); P,F=m.P,m.F; fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); ce=P[F].mean(1); s=(fn[:,[0,2]]*ce[:,[0,2]]).sum(1); mn=(m.N[:,[0,2]]*P[:,[0,2]]).sum(1); k=np.abs(ce[:,1])<.45
        print(art,kw,len(F),'Flächen außen',(s[k]>0).mean().round(3),'Normalen außen',(mn>1e-6).mean().round(3),(mn<-1e-6).mean().round(3))
