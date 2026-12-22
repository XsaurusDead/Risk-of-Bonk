import sys,os; sys.path.insert(0,os.environ['BAU']); from alt import *
j,b=lade(os.environ['BAU']+'/raureif_auf.glb')
for n in ('RF_Bergfried','RF_Tor'):
    L=netz(n,j,b); P=np.vstack([q[2] for q in L if 'Fels' in q[0]])
    print(n,[ (q[0],np.round(q[2].min(0),2),np.round(q[2].max(0),2)) for q in L])
    # Türme: lokale Spitzen
    Q=np.unique(np.round(P,2),axis=0); Q=Q[np.argsort(-Q[:,1])]; sp=[]
    for q in Q:
        d=np.hypot(P[:,0]-q[0],P[:,2]-q[2])<0.35
        if q[1]>=P[d,1].max()-1e-2 and q[1]>6 and all(np.hypot(q[0]-s[0],q[2]-s[2])>0.5 for s in sp): sp.append(q)
    for s in sp[:22]:
        r=np.hypot(P[:,0]-s[0],P[:,2]-s[2]); z=[]
        for y in np.arange(0.25,s[1],0.75):
            m=(np.abs(P[:,1]-y)<0.4)&(r<3.2); z.append(f'{y:.1f}:{r[m].max():.2f}' if m.any() else '')
        print('  Spitze',s, ' '.join(z)[:260])
