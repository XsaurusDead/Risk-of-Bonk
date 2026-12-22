"""Prüft die Stufen: Umriss je Stufe gegen pc (bewegliche Teile am richtigen Platz), UV-Streckung (Flächenanteil mit Verzerrung > 5), je Modell und Teilknoten."""
import sys,glob,os,re,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/770833075347/scratchpad/bau4'); from messe import lade,quat
S='/tmp/claude-0/s/770833075347/scratchpad/bau4/stufen/'; D={}
def lies(p):
    j,acc=lade(p); o={}
    def geh(i,M):
        q=j['nodes'][i]; T=np.eye(4)
        if 'matrix' in q: T=np.array(q['matrix'],float).reshape(4,4).T
        else: T[:3,:3]=quat(q.get('rotation',[0,0,0,1]))*np.array(q.get('scale',[1,1,1]),float); T[:3,3]=q.get('translation',[0,0,0])
        M=M@T
        if 'mesh' in q:
            for pr in j['meshes'][q['mesh']]['primitives']:
                a=pr['attributes']; P=acc(a['POSITION'])@M[:3,:3].T+M[:3,3]; U=acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else None; I=acc(pr['indices']).astype(int).reshape(-1,3) if 'indices' in pr else np.arange(len(P)).reshape(-1,3)
                o.setdefault(q.get('name',str(i)),[]).append((P,U,I,j['materials'][pr['material']]['name'] if 'material' in pr else ''))
        for c in q.get('children',[]): geh(c,M)
    for i in j['scenes'][0]['nodes']: geh(i,np.eye(4))
    return o
def streck(P,U,I):
    a,b,c=P[I[:,0]],P[I[:,1]],P[I[:,2]]; e1,e2=b-a,c-a; n=np.cross(e1,e2); A=np.linalg.norm(n,axis=1)/2; ok=A>1e-7; e1,e2,n,A=e1[ok],e2[ok],n[ok],A[ok]; x=e1/np.linalg.norm(e1,axis=1)[:,None]; y=np.cross(n/(2*A)[:,None],x)
    M=np.stack([np.stack([(e1*x).sum(1),(e1*y).sum(1)],1),np.stack([(e2*x).sum(1),(e2*y).sum(1)],1)],1); u=(U[I[ok]]); T=np.stack([u[:,1]-u[:,0],u[:,2]-u[:,0]],1); J=np.linalg.solve(M+np.eye(2)*1e-12,T); s=np.linalg.svd(J,compute_uv=False); return s,A
if __name__=='__main__':
    N=sorted({m[1] for f in glob.glob(S+"DG_*.glb") if (m:=re.match(r'DG_(.+)_(pc|pcm|pcf|q|qm|qf)\.glb$',os.path.basename(f)))}); U=os.environ.get('UV','').split(',')
    for n in N:
        B={}; L=[]
        for st in ('pc','pcm','pcf','q','qm','qf'):
            f=S+f'DG_{n}_{st}.glb'
            if not os.path.exists(f): continue
            o=lies(f); P=np.vstack([p[0] for k in o.values() for p in k]); B[st]=(P.min(0),P.max(0))
            s=[streck(p[0],p[1],p[2]) for k in o.values() for p in k if p[1] is not None]
            if s: a=np.concatenate([q[1] for q in s]); r=np.concatenate([q[0] for q in s]); v=r[:,0]/np.maximum(r[:,1],1e-9); fl=r[:,0]>1e-5; g=(a*(v>5)*fl).sum()/a.sum(); L.append(f'{st}:{g*100:.0f}')
        if 'pc' not in B or n.endswith('VOR'): continue
        r=B['pc']; d=np.linalg.norm(r[1]-r[0]); ab=[f'{st}:{np.abs(np.r_[x[0]-r[0],x[1]-r[1]]).max()/d*100:.0f}%' for st,x in B.items() if np.abs(np.r_[x[0]-r[0],x[1]-r[1]]).max()>.06*d]
        if ab or any(int(q.split(':')[1])>12 for q in L): print(n,'Umriss',ab,'| gestreckt %',' '.join(L))
