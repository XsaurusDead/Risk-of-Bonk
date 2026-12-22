import sys,numpy as np
src=open('/tmp/claude-0/s/770833075347/scratchpad/bau2/skripte/tief.py').read(); exec(src[:src.index("for n in 'FrostWolf")])
j,acc=lies(S+'bau2_boss/kreaturen/FrostColossusQuest.glb'); sk=j['skins'][0]; IB=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); PR=[p for m in j['meshes'] for p in m['primitives']]; an=[a for a in j['animations'] if a['name']=='Leap'][0]
Ts=np.arange(.7,2.01,.06)
for T,G in zip(Ts,fk(j,acc,an,Ts)):
    M=np.stack([G[a]@IB[q] for q,a in enumerate(sk['joints'])]); lo=9
    for p in PR:
        P=acc(p['attributes']['POSITION']); J=acc(p['attributes']['JOINTS_0']).astype(int); W=acc(p['attributes']['WEIGHTS_0']); W=W/W.sum(1,keepdims=True); H=np.c_[P,np.ones(len(P))]; lo=min(lo,np.einsum('vk,vkj,vj->v',W,M[J][:,:,1,:],H).min())
    t=(T/1.2-.8)/.8; hub=np.sin(np.clip(t,0,1)*np.pi)*4.5; print(f'{T:.2f} Clip {lo:.2f} Hub {hub:.2f} Fuß {lo+hub:.2f}')
