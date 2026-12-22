"""tief.py – tiefster und höchster Punkt je Kreatur und Clip (Haut mitgerechnet), am Anfang, in der Mitte und am Ende"""
import sys,numpy as np,glob,os
sys.argv=['x']; src=open('/tmp/claude-0/s/770833075347/scratchpad/bau2/skripte/tempo.py').read(); exec(src[:src.index('def fk')]); 
i=src.index('def fk'); k=src.index('    return',i); exec(src[i:src.index('\n',k)+1].replace('g(i)[:3,3]','g(i)'))
for n in 'FrostWolf PolarFox SnowWraith IceScorpion FrostLantern FrostKnight FrostGiant FrostColossus'.split():
    f=S+('bau2_boss' if n in('FrostKnight','FrostGiant','FrostColossus') else 'bau2_wesen')+f'/kreaturen/{n}Quest.glb'; j,acc=lies(f); out=[]
    sk=j['skins'][0]; IB=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); PR=[p for m in j['meshes'] for p in m['primitives']]
    for an in j['animations']:
        T=max(acc(s['input']).max() for s in an['samplers']); r=[]
        for G in fk(j,acc,an,[0,T/2,T]):
            G=G if isinstance(G,dict) else dict(enumerate(G)); lo,hi=9,-9
            M=np.stack([G[a]@IB[q] for q,a in enumerate(sk['joints'])])
            for p in PR:
                P=acc(p['attributes']['POSITION']); J=acc(p['attributes']['JOINTS_0']).astype(int); W=acc(p['attributes']['WEIGHTS_0']); W=W/W.sum(1,keepdims=True); H=np.c_[P,np.ones(len(P))]
                y=np.einsum('vk,vkj,vj->v',W,M[J][:,:,1,:],H); lo=min(lo,y.min()); hi=max(hi,y.max())
            r.append(f'{lo:.2f}/{hi:.2f}')
        out.append(f"{an['name']} {T:.2f}s "+' '.join(r))
    print(n,'|',' | '.join(out))
