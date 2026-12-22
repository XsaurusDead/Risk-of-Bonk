import sys,os; sys.dont_write_bytecode=True; W='/home/user/Risk-of-Bonk/stages/werkstatt'; Q='/home/user/Risk-of-Bonk/stages/5-glutthron/Quelle'; sys.path[:0]=[Q,W]; os.chdir(W)
import numpy as np, stage; from formen import *; import ding
class A:
    def __init__(s): s.l=[]; s.licht=[]
    def __iadd__(s,m): s.l.append(m); return s
    def teil(s,m,*k): s.l.append(m)
for art in ('pc','q','pcm','pcf','qf'):
    S.art=art; a=A(); feuer(a,0,1.08,0,1.75,.44,5,7,takt=14); m=a.l[0]; t=m.P[m.F]; print(art,len(a.l),'Dreiecke',len(m.F),'Volumen %.4f'%(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6),'y',m.P[:,1].min().round(2),m.P[:,1].max().round(2),'Farbe',m.C.mean(0).round(2),'Fläche %.2f'%(np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum()/2))
