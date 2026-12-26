from beat import *
import time
t0=time.time()
S=Stueck(136,14.2,3,t60=1.3);K=S.K
S.spur('kick',-15).spur('b8',-14,sc=.5,k=1.5).spur('cow',-16,h=.18,e=.12,sc=.25).spur('sn',-18,h=.12).spur('hat',-27,p=.15).spur('oh',-28,p=-.2).spur('fx',-17,h=.3)
r='f#4';mel=[0,0,3,0,2,0,-1,-2]
for bar in range(8):
    b=bar*4
    if bar>=1:
        S.muster('kick',b,'x..x..x...x..x..',K.kick('phonk'));S.muster('sn',b,'....x.......x..-',K.snare('trap'));S.muster('hat',b,'x-x-x-xxx-x-x-xo',K.hat(.03));S.muster('oh',b,'..x...x...x...x.',K.ohat(.1))
        for i,(p,l) in enumerate([(0,3),(3,3),(6,4),(10,6)]): S.setz('b8',b+p/4,K.b808(st('f#1','phr',[0,0,1,-1+7][i]) - (12 if i==3 else 0),l/4*S.b))
    S.melo('cow',b,[(st(r,'phr',x),1) if x>-5 else (None,1) for x in [0,-9,0,3,-9,2,-9,1,0,-9,0,-2,-9,-9,-1,1]],lambda n,d:K.cow(n,.2))
S.setz('fx',0,K.wucht(2));S.setz('fx',2,K.steig(2*S.b));S.setz('fx',4,K.crash(.8),.6)
S.fertig('probe1.wav');print(round(time.time()-t0,1),'s')
