import sys,os
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding; from m_lager import *
S.spar=False; S.rng=np.random.default_rng(1)
for art in ('voll','pc','q','pcf','qf'):
    S.art=art; S.q=ding.STUFEN[art][0]
    print(art,{n:f().tris for n,f in dict(kl=lambda: klotz((.04,.03,.04),1,5,'#ffb050',tief=-2), kg=lambda: klotz((.14,.12,.11),1,11,*FELS,unten=.5), br=lambda: brocken((.14,.12,.11),1,8,11,4,.25,c=FELS[0]), stamm=lambda: stamm_((0,0,0),(0,.7,0),.06,n=13), zunge=lambda: zunge(.9,.2), rund=lambda: rundhaube(.14,.05,1,.01,.05,18,4)).items()})
