import sys,os
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding; from m_lager import *; from m_lager2 import eisschwert
S.spar=False
for art in ('pc','q'):
    S.art=art; S.q=ding.STUFEN[art][0]; S.rng=np.random.default_rng(1); n8=8/S.q
    print(art, {k:f().tris for k,f in dict(kd=lambda: kegeldach(.335,.60,4,9,321,spitze=.04,schnee=.55), raute=lambda: raute(.034,.056), ring=lambda: dreh([(.2 - .01, 0 - .025), (.2 + .012,  - .025), (.2 + .020, 0), (.2 + .012, .025), (.2 - .01, .025)], n8, 'metall', GOLD, 1.0, hart=20, laengs=False), sockel=lambda: dreh([(0, 0), (.36, 0), (.36, .13), (.33, .16), (.29, .20), (0, .20)], n8, 'eisstein', hart=20, laengs=False), schwert=lambda: eisschwert(.46,.034,5,.13), kris=lambda: eiskristall(.06,.4)).items()})
