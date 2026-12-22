import sys,os
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding; from m_lager import *
S.spar=False; S.rng=np.random.default_rng(1)
for art in ('voll','pc','q','qf'):
    S.art=art; S.q=ding.STUFEN[art][0]; m=stamm_((0,0,0),(0,0,1),.1,n=22); f=np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]); z=m.P[m.F][:,:,2].mean(1)
    print(art,'vorn',round(f[z>1.001][:,2].sum()/2,4),'hinten',round(f[z<-.001][:,2].sum()/2,4),'soll +-',round(np.pi*.01,4))
