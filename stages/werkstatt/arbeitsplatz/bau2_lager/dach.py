import sys,os
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile; from bau import *; import m_lager2, numpy as np
from teile import modell
import teile as T
for i,(sp,rh) in enumerate(((11,5),(16,5),(24,7))):
    def f(a,sp=sp,rh=rh): a+=m_lager2.kegeldach(.335,.60,rh,sp,321,spitze=.04,schnee=.55)
    T.REG[f'D{i}']=dict(T.REG['Glocke'],fn=f,k={}); 
sys.argv=['x','dach','3']+[f'D{i}:voll@{d}' for d in ('0,.12,1','1,.12,0') for i in range(3)]
exec(open(os.environ['S0']+'/bau2_lager/lochbild.py').read().split('import stage,',1)[1].join(['import stage,','']) if 0 else open(os.environ['S0']+'/bau2_lager/lochbild.py').read())
