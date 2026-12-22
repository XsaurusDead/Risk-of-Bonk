# Nahbilder ohne Browser: strahl.py ziel.png breite hoehe spalten 'datei.glb|dir=x,y,z|mitte=x,y,z|r=1.2|clip=Attack|t=0.6' … (Embree, ein Prozess, mit Farb-, Relief- und Glutbild)
import sys,json,struct,io,numpy as np
from PIL import Image,ImageDraw
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
norm=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
_L={}
def lade(p):
    if p in _L: return _L[p]
    d=open(p,'rb').read(); L=struct.unpack_from('<I',d,12)[0]; j=json.loads(d[20:20+L]); b=d[28+L:]; A=j['accessors']; V=j['bufferViews']
    def acc(i):
        a=A[i]; v=V[a['bufferView']]; t=np.dtype({5126:'<f4',5121:'u1',5120:'i1',5122:'<i2',5123:'<u2',5125:'<u4'}[a['componentType']]); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); z=v.get('byteStride') or k*t.itemsize; x=np.lib.stride_tricks.as_strided(np.frombuffer(b,'u1',(a['count']-1)*z+k*t.itemsize,o),(a['count'],k*t.itemsize),(z,1)).copy().view(t).reshape(-1,k); return x.astype(float)/{'u1':255,'i1':127,'<i2':32767,'<u2':65535}[t.str.replace('|','')] if a.get('normalized') else x
    def bild(t):
        q=j['textures'][t]; v=V[j['images'][q.get('source',q.get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]['bufferView']]; return np.asarray(Image.open(io.BytesIO(b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB'),np.float32)/255
    pr=j['meshes'][0]['primitives'][0]; a=pr['attributes']; m=j['materials'][pr['material']]; o=dict(j=j,acc=acc,P=acc(a['POSITION']).astype(float),N=acc(a['NORMAL']).astype(float),U=acc(a['TEXCOORD_0']).astype(float),J=acc(a['JOINTS_0']).astype(int),W=acc(a['WEIGHTS_0']).astype(float),F=acc(pr['indices']).reshape(-1,3).astype(int),fa=bild(m['pbrMetallicRoughness']['baseColorTexture']['index']),re=bild(m['normalTexture']['index']) if 'normalTexture' in m else None,gl=bild(m['emissiveTexture']['index']) if 'emissiveTexture' in m else None); _L[p]=o; return o
def rq(q): x,y,z,w=norm(np.asarray(q,float)); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def pose(o,clip,t):
    if not clip: return o['P'],o['N']
    j=o['j']; N=j['nodes']; T={i:[np.array(n.get('translation',(0,0,0)),float),n.get('rotation',(0,0,0,1)),np.array(n.get('scale',(1,1,1)),float)] for i,n in enumerate(N)}; a=[a for a in j['animations'] if a['name']==clip][0]
    for c in a['channels']:
        s=a['samplers'][c['sampler']]; tt=o['acc'](s['input'])[:,0]; v=o['acc'](s['output']).astype(float); i=min(np.searchsorted(tt,t),len(tt)-1); k=max(i-1,0); w=0 if i==k else np.clip((t-tt[k])/(tt[i]-tt[k]),0,1); q=v[i] if (v[i]*v[k]).sum()>=0 else -v[i]; T[c['target']['node']][{'translation':0,'rotation':1,'scale':2}[c['target']['path']]]=v[k]*(1-w)+q*w
    G={}; el={k:i for i,n in enumerate(N) for k in n.get('children',[])}
    def g(i):
        if i not in G: M=np.eye(4); M[:3,:3]=rq(T[i][1])*T[i][2]; M[:3,3]=T[i][0]; G[i]=g(el[i])@M if i in el else M
        return G[i]
    sk=j['skins'][0]; I=o['acc'](sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); B=np.stack([g(k)@I[i] for i,k in enumerate(sk['joints'])]); M=np.einsum('nk,nkij->nij',o['W'],B[o['J']]); return np.einsum('nij,nj->ni',M[:,:3,:3],o['P'])+M[:,:3,3],norm(np.einsum('nij,nj->ni',M[:,:3,:3],o['N']))
def tex(T,uv): h,w=T.shape[:2]; x=np.clip(uv[:,0]*w-.5,0,w-1.001); y=np.clip(uv[:,1]*h-.5,0,h-1.001); a,b=x.astype(int),y.astype(int); f,g=(x-a)[:,None],(y-b)[:,None]; return (T[b,a]*(1-f)+T[b,a+1]*f)*(1-g)+(T[b+1,a]*(1-f)+T[b+1,a+1]*f)*g
def rendere(sp,W,H):
    q=sp.split('|'); k=dict(x.split('=',1) for x in q[1:]); o=lade(q[0]); P,N=pose(o,k.get('clip'),float(k.get('t',0))); F=o['F']; lo,hi=P.min(0),P.max(0); f3=lambda s:np.array([float(x) for x in s.split(',')]); d=norm(f3(k.get('dir','.75,.28,1'))); c=f3(k['mitte']) if 'mitte' in k else (lo+hi)/2; r=float(k.get('r',(hi-lo).max()*.56)); x=norm(np.cross([0,1,0],d)); y=np.cross(d,x); ss=2; w,h=W*ss,H*ss; X,Y=np.meshgrid((np.arange(w)+.5-w/2)/(h/2)*r,-(np.arange(h)+.5-h/2)/(h/2)*r); au=c+d*r*7; O=np.tile(au,(w*h,1)); D=norm(c+X.reshape(-1,1)*x+Y.reshape(-1,1)*y-au)
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); sc=rtcs.EmbreeScene(); TriangleMesh(sc,P[F].astype(np.float32)); col=np.ones((w*h,3))*np.array([.38,.58,.80]); gr=(au[1]+D[:,1]*1e3)<0; col[gr]=(.62,.70,.82); lebt=np.arange(w*h); O=O.astype(np.float32)
    for _ in range(6):   # Rückseiten überspringen (einseitiges Material)
        R=sc.run(O[lebt],D[lebt].astype(np.float32),query='INTERSECT',output=True); i=R['primID']; m=i>=0; back=np.zeros(len(i),bool); back[m]=(fn[i[m]]*D[lebt][m]).sum(1)>0; v=m&~back
        if v.any():
            t=i[v]; u,vv=R['u'][v],R['v'][v]; b=np.stack([1-u-vv,u,vv],1); f=F[t]; ip=lambda A:np.einsum('nc,ncd->nd',b,A[f]); n=norm(ip(N)); uv=ip(o['U']); C=tex(o['fa'],uv)**2.2
            if o['re'] is not None:
                e1,e2=P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]; U=o['U']; d1,d2=U[f[:,1]]-U[f[:,0]],U[f[:,2]]-U[f[:,0]]; de=(d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]); de=np.where(np.abs(de)<1e-14,1e-14,de)[:,None]; T_=(e1*d2[:,1:2]-e2*d1[:,1:2])/de; B_=(e2*d1[:,:1]-e1*d2[:,:1])/de; T_=norm(T_-n*(T_*n).sum(1,keepdims=True)); Bi=np.cross(n,T_); Bi*=np.sign((Bi*B_).sum(1,keepdims=True)); r_=tex(o['re'],uv)*2-1; n=norm(T_*r_[:,:1]-Bi*r_[:,1:2]+n*r_[:,2:3])
            p=au+(D[lebt][v])*R['tfar'][v][:,None]; Ls=norm(np.array([.45,.9,.55]) if d[2]>=0 else np.array([-.45,.9,-.55])); sh=sc.run((p+n*.004*r+Ls*.004*r).astype(np.float32),np.tile(Ls,(len(p),1)).astype(np.float32),query='OCCLUDED')>=0; di=np.clip(n@Ls,0,1)*np.where(sh,.25,1); am=np.array([.42,.48,.58])*(.72+.28*n[:,1:2]); hv=norm(Ls-D[lebt][v]); sp_=np.clip((n*hv).sum(1),0,1)**22*.10*np.where(sh,0,1); c_=C*(am+di[:,None]*np.array([2.0,1.9,1.7]))+sp_[:,None]
            if o['gl'] is not None: c_=c_+tex(o['gl'],uv)**2.2
            col[lebt[v]]=c_
        z=lebt[back]; 
        if not len(z): break
        O=np.array(O); O[z]=O[z]+(D[z]*(R['tfar'][back][:,None]+1e-4*r)); lebt=z
    a=1.05; col=col*(2.51*col*a+.03)/(col*(2.43*col*a+.59)+.14); im=(np.clip(col,0,1)**(1/2.2)*255).reshape(h,w,3).astype(np.uint8); im=Image.fromarray(im).resize((W,H),Image.LANCZOS); ImageDraw.Draw(im).text((5,4),q[0].split('/')[-1]+f' {len(F)} '+k.get('clip','')+' '+k.get('t','')+f'  tief {P[:,1].min():+.2f} hoch {P[:,1].max():.2f}',fill=(10,10,20)); return im
if __name__=='__main__':
    z,W,H,sp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); L=[rendere(s,W,H) for s in sys.argv[5:]]; n=len(L); B=Image.new('RGB',(W*min(sp,n),H*((n+sp-1)//sp))); [B.paste(im,(i%sp*W,i//sp*H)) for i,im in enumerate(L)]; B.save(z)
