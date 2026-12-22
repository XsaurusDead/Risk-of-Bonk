import sys,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/770833075347/scratchpad/bau4'); from messe import *
W={'MummyGuard':('mumie',.6,['Attack']),'SandScorpion':('sandskorpion',.45,['Attack','Pinch']),'SandCobra':('wuestenkobra',.7,['Attack','Bite']),'DesertJackal':('schakal',.42,['Attack']),'TombWraith':('grabgeist',.75,['Attack','Claw']),'TombGuardian':('grabwaechter',.6,['Attack','Sweep']),'SandGolem':('sandgolem',None,['Attack','Stomp','Roar']),'SwarmScarab':('skarabaeus_klein',.3,['Attack']),'ScarabKing':('skarabaeus',None,['Attack','Burrow','Volley','Whirl','Swarm','Roar'])}
for d,ordner in (('neu','bau4_a/kreaturen/%sQuest.glb'),):
    for n,(k,w,cl) in W.items():
        f=F(S+ordner%n)
        for c in cl:
            T=f.dauer(c); ts=np.linspace(0,T,31); X=np.stack([f.haut(c,t)[::7] for t in ts]); z=np.sort(X[:,:,2],1)[:,-8:].mean(1); sp=np.linalg.norm(np.diff(X,axis=0),axis=2); v=np.sort(sp,1)[:,-max(4,sp.shape[1]//40):].mean(1)/(ts[1]); i=v.argmax()
            print(k,c,'Dauer %.2f | weiteste Reichweite bei %.2f | schnellste Bewegung bei %.2f'%(T,ts[z.argmax()],ts[i]+ts[1]/2),'| Zeitfenster',w,'s → Clipzeit' ,None if w is None else round(w*1.2,2))
