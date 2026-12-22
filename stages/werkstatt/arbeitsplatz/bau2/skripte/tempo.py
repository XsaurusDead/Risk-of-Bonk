"""tempo.py – Lauftempo ohne Fußgleiten: Geschwindigkeit der Füße am Boden (m/s bei Clip-Tempo 1), Sterbehöhe, je Kreatur und Clip"""
import json,struct,sys,numpy as np
S='/tmp/claude-0/s/770833075347/scratchpad/'
def lies(f):
    b=open(f,'rb').read(); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); B=b[28+L:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; dt={5126:'f4',5123:'u2',5121:'u1',5125:'u4',5120:'i1',5122:'i2'}[a['componentType']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride'); sz=np.dtype(dt).itemsize*n
        if st and st!=sz: x=np.stack([np.frombuffer(B,dt,n,o+k*st) for k in range(a['count'])])
        else: x=np.frombuffer(B,dt,a['count']*n,o).reshape(-1,n)
        x=x.astype(float)
        if a.get('normalized'): x=x/{5120:127,5121:255,5122:32767,5123:65535}[a['componentType']]
        return x
    return j,acc
def mat(t,r,s):
    x,y,z,w=r; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); M=np.eye(4); M[:3,:3]=R*np.array(s); M[:3,3]=t; return M
def fk(j,acc,an,ts):
    N=j['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; K={}
    for c in an['channels']: s=an['samplers'][c['sampler']]; K[c['target']['node'],c['target']['path']]=(acc(s['input'])[:,0],acc(s['output']))
    out=[]
    for t in ts:
        G={}
        def g(i):
            if i in G: return G[i]
            n=N[i]; v={}
            for p,d in (('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])):
                if (i,p) in K:
                    T,V=K[i,p]; k=np.clip(np.searchsorted(T,t)-1,0,len(T)-2); f=np.clip((t-T[k])/(T[k+1]-T[k]),0,1); a,b=V[k],V[k+1]
                    if p=='rotation' and a@b<0: b=-b
                    q=a+(b-a)*f; v[p]=q/np.linalg.norm(q) if p=='rotation' else q
                else: v[p]=n.get(p,d)
            M=mat(v['translation'],v['rotation'],v['scale']); G[i]=g(par[i])@M if i in par else M; return G[i]
        out.append(np.array([g(i)[:3,3] for i in range(len(N))]))
    return np.array(out)
if __name__=='__main__':
    for n in sys.argv[1:] or ['FrostWolf','PolarFox','FrostKnight','FrostGiant','FrostColossus','IceScorpion','SnowWraith','FrostLantern']:
        import os; f=next(p for p in (S+f'bau2_{h}/kreaturen/{n}.glb' for h in ('wesen','boss')) if os.path.exists(p)); j,acc=lies(f); F=[i for i,x in enumerate(j['nodes']) if x.get('name','').lower().startswith(('foot','toe','fuss','ankle','leg','knee','bein','spitze'))]; ende=[i for i in F if not any(c in F for c in j['nodes'][i].get('children',[]))]
        for an in j['animations']:
            if an['name'] in ('Move','Walk','Gallop') and ende:
                T=max(acc(s['input'])[-1,0] for s in an['samplers']); ts=np.linspace(0,T,97); P=fk(j,acc,an,ts)[:,ende]; V=[]
                for k in range(len(ende)):
                    y=P[:,k,1]; lo=y<y.min()+0.12*(np.ptp(y)+1e-6); vz=np.gradient(P[:,k,2],ts); V+=list(-vz[lo])
                print(n,an['name'],'Dauer',round(T,2),'Füße',len(ende),'Tempo Mitte',round(float(np.median(V)),2),'10–90 %',np.round(np.percentile(V,[10,90]),2))
