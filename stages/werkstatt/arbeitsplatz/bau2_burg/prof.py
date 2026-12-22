import sys,os; sys.path.insert(0,os.environ['BAU']); from alt import *
R=os.environ['S']+'/rw_2/v2/assets/'
j,b=lade(os.environ['BAU']+'/raureif_auf.glb'); print('ext',j.get('extensionsRequired'), len(j['nodes']))
for n in sys.argv[1:]:
    if n.startswith('NZ'): j2,b2=lade(os.environ['BAU']+'/'+n+'.glb'); L=netz(n,j2,b2) if any(x.get('name')==n for x in j2['nodes']) else [q for x in j2['scenes'][0]['nodes'] for q in netz(j2['nodes'][x]['name'],j2,b2)]
    else: L=netz(n,j,b)
    print('=====',n)
    for nm,ma,P,ex in L: print(nm,ma,len(P),np.round(P.min(0),2),np.round(P.max(0),2),ex)
    P=np.vstack([q[2] for q in L])
    for y in np.unique(np.round(P[:,1],1)):
        Q=P[np.abs(P[:,1]-y)<=0.051]; print(f'  y{y:.1f} n{len(Q)} x[{Q[:,0].min():.2f},{Q[:,0].max():.2f}] z[{Q[:,2].min():.2f},{Q[:,2].max():.2f}] r[{np.hypot(Q[:,0],Q[:,2]).min():.2f},{np.hypot(Q[:,0],Q[:,2]).max():.2f}]')
