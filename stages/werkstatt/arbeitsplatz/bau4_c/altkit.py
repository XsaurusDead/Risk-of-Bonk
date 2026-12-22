import sys,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/770833075347/scratchpad/tools')
from kreatur import lade, mat
T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5120:'i1',5122:'<i2'}
def acc(j,B,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; t=np.dtype(T[a['componentType']]); s=t.itemsize*n; st=v.get('byteStride',s); q=np.frombuffer(B,np.uint8,offset=o,count=st*(a['count']-1)+s); ix=(np.arange(a['count'])[:,None]*st+np.arange(s)[None]); r=np.frombuffer(q[ix].tobytes(),t).reshape(-1,n).astype(float); return r/{5122:32767,5123:65535,5120:127,5121:255}[a['componentType']] if a.get('normalized') else r
def modell(j,B,name):
    N=j['nodes']; out=[]
    def go(k,W):
        n=N[k]; W=W@mat(n)
        if 'mesh' in n:
            for q in j['meshes'][n['mesh']]['primitives']: P=acc(j,B,q['attributes']['POSITION']); out.append((np.c_[P,np.ones(len(P))]@W.T[:, :3],acc(j,B,q['indices']).reshape(-1,3).astype(int)))
        for c in n.get('children',[]): go(c,W)
    i=[k for k,n in enumerate(N) if n.get('name')==name][0]; go(i,np.eye(4)); return out
if __name__=='__main__':
    j,B=lade('/tmp/claude-0/s/770833075347/scratchpad/rw_4/v2/assets/sonnengrab.glb')
    for arg in sys.argv[1:]:
        n,ax,*hh=arg.split(':'); ax=int(ax); M=modell(j,B,'SG_'+n); P=np.concatenate([p for p,_ in M]); print(n,P.min(0).round(2),P.max(0).round(2))
        for h in map(float,hh):
            X=[]
            for P,F in M:
                V=P[F]; d=V[:,:,ax]-h
                for a,b in ((0,1),(1,2),(2,0)): q=d[:,a]*d[:,b]<0; X.append(V[q,a]+(V[q,b]-V[q,a])*(d[q,a]/(d[q,a]-d[q,b]))[:,None])
            X=np.concatenate(X); print('  %.1f'%h,X.min(0).round(2) if len(X) else '-',X.max(0).round(2) if len(X) else '-')
