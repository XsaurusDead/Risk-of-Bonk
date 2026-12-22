import sys,os
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding; from m_lager import *; from m_lager import _dreh
S.spar=False
for art in ('voll','pc'):
    S.art=art; S.q=ding.STUFEN[art][0]; S.rng=np.random.default_rng(1)
    print(art, {k:f().tris for k,f in dict(kd=lambda: kegeldach(.335,.60,je(voll=5,pc=4),je(voll=11,pc=9),321,spitze=.04,schnee=.55), flg=lambda: flocke(.215,.020,NAVY2,.5,b=.11), fl33=lambda: flocke(.33,.03,GOLD,b=.105), raute=lambda: raute(.03,.042,d=.02), kris=lambda: eiskristall(.06,.4,1,mat='aqua'), dorn=lambda: eisdorn(.17,4.5,1,6,ringe=je(voll=36,pc=6)), dk=lambda: eisdorn(.06,1.5,1,6,ringe=je(voll=10,pc=2)), rh=lambda: rundhaube(.19,.09,1,.0,.02,18,4,spitz=.06), rh2=lambda: rundhaube(.1,.05,1,.01,.09,16,4), zapf=lambda: zapfen(.2,.02), holz=lambda: holz((0,0,0),(5.3,0,0),.44,.5,HOLZ,f=.05), holzn=lambda: holz((0,0,0),(5.3,0,0),.44,.5,HOLZ,f=.05,fein=False), holz3=lambda: holz((0,0,0),(3.4,0,0),.46,.46,HOLZ,f=.05), sl=lambda: schneelauf([(-2.6,0,0),(2.6,0,0)],.24,.1,1,enden=.12)).items()})
