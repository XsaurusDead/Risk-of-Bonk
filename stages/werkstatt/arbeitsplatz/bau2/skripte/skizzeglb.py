"""Vorschau der fertigen Kitmodelle ohne Browser: skizzeglb.py <Bild> <Spalten> <Kante> pc|q Name[@x,y,z] …  -> outh/rk_g_<Bild>.png (liest bau2/kit, zeigt also genau, was das Spiel bekommt)"""
import os,sys,json,struct
os.environ['NUMBA_NUM_THREADS']='1'
import numpy as np, numba as nb
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/770833075347/scratchpad/'
src=open(S+'bau2_eis/skizze.py').read(); a=src.index('@nb.njit'); b=src.index('norm=lambda'); exec(src[a:b])
norm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9); lin=lambda c:np.array([int(c[i:i+2],16)/255 for i in (1,3,5)])**2.2
at=np.asarray(Image.open('/home/user/Risk-of-Bonk/stages/2-reifkrone/Modelle/RK_Farbe.jpg').convert('RGB'))/255.
B_=open(os.environ.get('DATEI') or S+'bau2/kit/reifkrone'+('_mobil' if sys.argv[4]=='q' else '')+'.glb','rb').read(); L=struct.unpack('<I',B_[12:16])[0]; j=json.loads(B_[20:20+L]); D=B_[28+L:]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; dt={5126:'f4',5123:'u2',5121:'u1',5125:'u4',5120:'i1',5122:'i2'}[a['componentType']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or np.dtype(dt).itemsize*n
    x=np.lib.stride_tricks.as_strided(np.frombuffer(D,np.uint8,offset=o)[:],(a['count'],np.dtype(dt).itemsize*n),(st,1)).copy().view(dt).reshape(a['count'],n)
    if a.get('normalized'): x=x/{5120:127,5121:255,5122:32767,5123:65535}[a['componentType']]
    return x
W={j['nodes'][i]['name']:i for i in j['scenes'][0]['nodes']}
def netz(name):
    P,N,U,C,F,K=[],[],[],[],[],[]; o=0
    def rec(i,off):
        nonlocal o; n=j['nodes'][i]; off=off+np.array(n.get('translation',[0,0,0]))
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                A=p['attributes']; x=acc(A['POSITION'])+off; P.append(x); N.append(acc(A['NORMAL']).astype(float)); U.append(acc(A['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in A else np.zeros((len(x),2))); C.append(acc(A['COLOR_0'])[:,:3].astype(float) if 'COLOR_0' in A else np.ones((len(x),3))); f=acc(p['indices']).reshape(-1,3).astype(np.int64); F.append(f+o); K.extend([p['material']]*len(f)); o+=len(x)
        for c in n.get('children',[]): rec(c,off)
    rec(W['RK_'+name] if not os.environ.get('DATEI') else j['scenes'][0]['nodes'][0],np.zeros(3)); return [np.concatenate(q) for q in (P,N,U,C,F)]+[np.array(K)]
def bild(q,B):
    n,_,bl=q.partition('@'); d=norm(np.array([float(x) for x in bl.split(',')]) if bl else np.array([.55,.30,1.0])); P,N,UV,C,F,K=netz(n)
    x=norm(np.cross([0,1,0],d)); y=np.cross(d,x); G=np.stack([P@x,P@y,P@d],1); lo,hi=G.min(0),G.max(0); sc=.94/max((hi-lo)[:2]); uv=np.c_[(G[:,0]-(lo[0]+hi[0])/2)*sc+.5,.5-(G[:,1]-(lo[1]+hi[1])/2)*sc]
    fn=np.cross(G[F[:,1]]-G[F[:,0]],G[F[:,2]]-G[F[:,0]])[:,2]; tid=np.full((B,B),-1,np.int64); BB=np.zeros((B,B,3),np.float32); T=np.full((B,B),-1e9); ras(uv,G[:,2],F,fn,B,tid,BB,T,True); T+=.012*(hi-lo).max()/4; ras(uv,G[:,2],F,fn,B,tid,BB,T,False)
    yy,xx=np.where(tid>=0); t=tid[yy,xx]; b=np.clip(BB[yy,xx],0,1)[...,None]; k=F[t]; ip=lambda Q:(b*Q[k]).sum(1); nn=norm(ip(N)); Li=norm(np.array([.5,.9,.6])); li=.34+.18*nn[:,1:2]+.95*np.clip(nn@Li,0,1)[:,None]; c=ip(C); M=j['materials']; tex=np.array(['baseColorTexture' in m.get('pbrMetallicRoughness',{}) for m in M])[K[t]]; gl=np.array([bool(np.any(np.array(m.get('emissiveFactor',[0]))>0)) for m in M])[K[t]][:,None]
    u=ip(UV)[tex]; h,w,_=at.shape; c[tex]*=at[(np.clip(u[:,1]%1,0,.9999)*h).astype(int),((u[:,0]%1)*w).astype(int)]**2.2*1.15
    c=c*(li*(1-gl)+gl*1.05); blatt=np.array([('Leaves' in m['name'] or 'Grass' in m['name']) for m in M])[K[t]]; r=(fn[t]<0)&~blatt; c[r]=[.30,0,0]
    im=np.zeros((B,B,3))+lin('#5d7196'); im[yy,xx]=c; I=Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8)); ImageDraw.Draw(I).text((4,3),f'{n} {sys.argv[4]} {len(F)}',fill=(255,255,255)); return np.asarray(I)
sp,B=int(sys.argv[2]),int(sys.argv[3]); bil=[]
for q in sys.argv[5:]:
    try: bil.append(bild(q,B))
    except Exception as x: print(q,repr(x)[:300]); bil.append(np.zeros((B,B,3),np.uint8))
while len(bil)%sp: bil.append(bil[0]*0)
Image.fromarray(np.concatenate([np.concatenate(bil[i:i+sp],1) for i in range(0,len(bil),sp)],0)).save(S+f'outh/rk_g_{sys.argv[1]}.png'); print('fertig',sys.argv[1])
