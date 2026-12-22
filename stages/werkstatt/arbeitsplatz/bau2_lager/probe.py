import sys,os
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau; from m_lager import *
S.art='voll'; S.q=1.0; S.spar=False
S.rng=np.random.default_rng(1)
for n,f in dict(klotz_klein=lambda: klotz((.04,.03,.04),1,5,'#ffb050',tief=-2), klotz_gross=lambda: klotz((.14,.12,.11),1,11,*FELS,unten=.5), stamm=lambda: stamm_((0,0,0),(0,.7,0),.06,n=13), zunge=lambda: zunge(.9,.2), rund=lambda: rundhaube(.14,.05,1,.01,.05,18,4), eisdorn=lambda: eisdorn(.2,4), pelz=lambda: pelz([(-.4,-.4),(.4,-.4),(.4,.4),(-.4,.4)]), krist=lambda: eiskristall(.2,1), lampe=lambda: eisenlampe()).items():
    print(n, f().tris)
