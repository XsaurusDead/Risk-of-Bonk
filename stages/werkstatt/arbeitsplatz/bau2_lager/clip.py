import sys,os
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile,m_lager3; import numpy as np; from bau import S
S.art='q'; S.q=.3; S.spar=False; S.rng=np.random.default_rng(1); e=teile.REG['Minentor']; k=dict(e['k']); a=ding.Ding('Minentor','','',None,''); e['fn'](a)
for i,p in enumerate(a.teile): p['_k']=i
K=a.clips[0][1](a); print(len(K),'Kanäle, tiefste Endlage Drehpunkt',min(v[-1][1] for k_,w,t,v in K if w=='translation'),'Dauer',max(t[-1] for _,_,t,_ in K))
