import sys,os
os.environ['NUMBA_NUM_THREADS']='1'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,wteile,importlib,k_boss_teile as T,numpy as np; importlib.import_module('k_boss'); importlib.import_module('k_boss_riese')
for n in sys.argv[1:]:
    w=wteile.REG[n]['fn'](); w.netz(); w.UV=np.c_[np.arange(len(w.V)),np.zeros(len(w.V))]*1e-3; 
    for e in (.001,.0015,.002,.003): w.eben=e; r=w.feiner(2); print(e,n,'Grund',len(w.F),'Leib',(w.FG<1000).sum(),'voll',len(r[3]),'nan',np.isnan(r[0]).any(),np.isnan(r[1]).any())
