import sys,os
os.environ['NUMBA_NUM_THREADS']='1'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,wteile,numpy as np,k_boss
w=wteile.REG['FrostColossus']['fn'](); w.netz(); PG=np.zeros(len(w.V),int); PG[w.F.ravel()]=np.repeat(w.FG,3)
for g in np.unique(PG[w.V[:,1]<-.045]): m=(PG==g)&(w.V[:,1]<-.045); print(g,m.sum(),w.V[m].min(0).round(3),w.V[m].max(0).round(3), w.teile[g-1000]['kn'] if g>=1000 else 'Leib')
