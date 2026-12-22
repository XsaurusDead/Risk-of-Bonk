# Tiefster/höchster Punkt je Clip (Haut + Gelenke), aus der Quest-Datei
import sys, json, struct, numpy as np
def lade(p):
    b=open(p,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); B=b[20+l+8:]
    T={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def a(i):
        A=j['accessors'][i]; V=j['bufferViews'][A['bufferView']]; o=V.get('byteOffset',0)+A.get('byteOffset',0); k=K[A['type']]; d=np.dtype(T[A['componentType']]); s=V.get('byteStride',0) or d.itemsize*k
        r=np.stack([np.frombuffer(B,d,k,o+n*s) for n in range(A['count'])]) if s!=d.itemsize*k else np.frombuffer(B,d,k*A['count'],o).reshape(-1,k)
        r=r.astype(float)
        if A.get('normalized'): r=np.maximum(r/{'u1':255,'i1':127,'<i2':32767,'<u2':65535}[T[A['componentType']]],-1)
        return r
    return j,a
def mat(t,r,s):
    x,y,z,w=r/np.linalg.norm(r); M=np.eye(4); M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*s; M[:3,3]=t; return M
for p in sys.argv[1:]:
    j,a=lade(p); N=j['nodes']; sk=j['skins'][0]; ib=a(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); par={c:i for i,n in enumerate(N) for c in n.get('children',[])}
    mi=next(i for i,n in enumerate(N) if 'mesh' in n); P=[a(q['attributes']['POSITION']) for q in j['meshes'][N[mi]['mesh']]['primitives']]; J=[a(q['attributes']['JOINTS_0']).astype(int) for q in j['meshes'][N[mi]['mesh']]['primitives']]; W=[a(q['attributes']['WEIGHTS_0']) for q in j['meshes'][N[mi]['mesh']]['primitives']]
    P=np.concatenate(P);J=np.concatenate(J);W=np.concatenate(W);W/=W.sum(1,keepdims=True); P4=np.c_[P,np.ones(len(P))]; print(p.split('/')[-1])
    for an in j['animations']:
        ch=[(c['target']['node'],c['target']['path'],a(an['samplers'][c['sampler']]['input'])[:,0],a(an['samplers'][c['sampler']]['output'])) for c in an['channels']]; T=max(c[2][-1] for c in ch); out=[]
        for t in np.linspace(0,T,10):
            loc={i:[np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float)] for i,n in enumerate(N)}
            for n,pa,ti,v in ch:
                k=np.clip(np.searchsorted(ti,t),1,len(ti)-1) if len(ti)>1 else 0
                if len(ti)>1: f=np.clip((t-ti[k-1])/(ti[k]-ti[k-1]),0,1); x,y=v[k-1],v[k]; y=-y if pa=='rotation' and x@y<0 else y; val=x*(1-f)+y*f
                else: val=v[0]
                loc[n][['translation','rotation','scale'].index(pa)]=val
            G={}
            def g(i):
                if i not in G: M=mat(*loc[i]); G[i]=g(par[i])@M if i in par else M
                return G[i]
            M=np.stack([g(q)@ib[k] for k,q in enumerate(sk['joints'])]); y=np.einsum('nk,nkj,nj->n',W,M[J][:,:,1,:],P4); out.append((y.min(),y.max()))
        o=np.array(out); print(f"  {an['name']:14s} {T:.2f}s tief "+' '.join(f'{v:+.2f}' for v in o[:,0])+f"  hoch {o[:,1].max():.2f}")
