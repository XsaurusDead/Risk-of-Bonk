import sys; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt','/tmp/claude-0/s/770833075347/scratchpad/bau2_wesen/stage/Quelle']
import numpy as np, stage, wteile, wesen as WE, k_wesen as K
for n in ('PolarFox','FrostWolf'):
    w=wteile.REG[n]['fn']()
    for g in w.gruppen.values():
        g.fertig(); P=np.random.default_rng(1).uniform(-.5,.8,(7000,3)); a=WE.oberflaeche(g,P,w.gr); b=K.stueckweise(WE.oberflaeche,1,1000)(g,P,w.gr); c=g.grundfarbe(P,.02)[0]; d=K.stueckweise(lambda Q,*x: g.grundfarbe(Q,*x)[0],0,1000)(P,.02)
        print(n,g.name,len(g.Q),[float(np.abs(x-y).max()) for x,y in zip(a,b)],float(np.abs(c-d).max()))
