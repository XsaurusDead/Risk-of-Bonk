"""Clipdauer alt/neu, Schrittgeschwindigkeit aus der Standphase der Füße, Absinken im Tod (aus den Spieldateien)."""
import json, struct, sys, numpy as np
S='/tmp/claude-0/s/770833075347/scratchpad/'; ART={5126:'<f4',5120:'i1',5121:'u1',5123:'<u2',5122:'<i2',5125:'<u4'}
def lade(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o=28+n
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(ART[a['componentType']]); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; st=v.get('byteStride') or t.itemsize*k
        x=np.ndarray((a['count'],k),t,b,o+v.get('byteOffset',0)+a.get('byteOffset',0),(st,t.itemsize)).astype(float)
        return np.maximum(x/{5120:127.,5121:255.,5122:32767.,5123:65535.}[a['componentType']],-1) if a.get('normalized') else x
    return j,acc
def quat(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class F:
    def __init__(s,p):
        s.j,s.acc=lade(p); s.el={}; [s.el.update({c:i}) for i,q in enumerate(s.j['nodes']) for c in q.get('children',[])]; s.an={a['name']:a for a in s.j.get('animations',[])}; s.c={}
        for n,a in s.an.items():
            s.c[n]={(c['target']['node'],c['target']['path']):(s.acc(a['samplers'][c['sampler']]['input']).ravel(),s.acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']}
    def dauer(s,n): return max(t[-1] for t,_ in s.c[n].values())
    def welt(s,n,t):
        L={}
        def trs(i):
            q=s.j['nodes'][i]; o=[]
            for p,d in (('translation',(0,0,0)),('rotation',(0,0,0,1)),('scale',(1,1,1))):
                k=(i,p)
                if n and k in s.c[n]:
                    T,V=s.c[n][k]; h=np.clip(np.searchsorted(T,t)-1,0,max(len(T)-2,0)); f=0 if len(T)<2 else np.clip((t-T[h])/(T[h+1]-T[h]),0,1); a=V[h]; b=V[min(h+1,len(T)-1)]
                    if p=='rotation' and a@b<0: b=-b
                    v=a*(1-f)+b*f; o.append(v/np.linalg.norm(v) if p=='rotation' else v)
                else: o.append(np.array(q.get(p,d),float))
            M=np.eye(4); M[:3,:3]=quat(o[1])*o[2]; M[:3,3]=o[0]; return M
        def w(i):
            if i not in L: L[i]=(w(s.el[i]) if i in s.el else np.eye(4))@trs(i)
            return L[i]
        return {q.get('name',str(i)):w(i) for i,q in enumerate(s.j['nodes'])}
    def haut(s,n,t):
        W=s.welt(n,t); sk=s.j['skins'][0]; ib=s.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); nm=[s.j['nodes'][i].get('name',str(i)) for i in sk['joints']]; J=np.stack([W[k]@b for k,b in zip(nm,ib)]); o=[]
        for m in s.j['meshes']:
            for p in m['primitives']:
                a=p['attributes']
                if 'JOINTS_0' not in a: continue
                P=np.c_[s.acc(a['POSITION']),np.ones(s.j['accessors'][a['POSITION']]['count'])]; o.append(np.einsum('nk,nkij,nj->ni',s.acc(a['WEIGHTS_0']),J[s.acc(a['JOINTS_0']).astype(int)],P)[:,:3])
        return np.vstack(o)
if __name__=='__main__':
    N={'MummyGuard':1,'TombGuardian':1,'SandGolem':1,'SandScorpion':1,'SandCobra':.85,'DesertJackal':.9,'Fennec':1,'SwarmScarab':1.2,'ScarabKing':.8,'TombWraith':1}
    for n,m in N.items():
        f=F(f'{S}bau4_a/kreaturen/{n}Quest.glb'); b=open(f'{S}rw2/v2/assets/creatures/{n}.glb','rb').read(); j=json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]]); a={x['name']:max(j['accessors'][q['input']]['max'][0] for q in x['samplers']) for x in j['animations']}; print('==',n,' '.join(f'{k}:{a.get(k,0):.2f}/{f.dauer(k):.2f}' for k in f.c), 'fehlt', [k for k in a if k not in f.c])
        for c in ('Move','Walk','Gallop'):
            if c not in f.c or n in ('SandCobra','TombWraith'): continue
            T=f.dauer(c); ts=np.linspace(0,T,41); fuss=[k for k in f.welt(None,0) if k.startswith('Foot')] or [k for k in f.welt(None,0) if k.startswith('Knie')]; Hs=[f.haut(c,t) for t in ts]; # Standpunkt: Ecken nahe Boden
            H=np.stack(Hs); tief=H[:,:,1]; g=(tief[1:]<.035)&(tief[:-1]<.035); vz=-(H[1:,:,2]-H[:-1,:,2])/(ts[1]-ts[0]); v=vz[g]; print('  ',c,'Standpunkte',g.sum(),'Tempo Median %.2f  25%%–75%% %.2f–%.2f m/s (im Spiel ×%s = %.2f)'%(np.median(v),*np.percentile(v,[25,75]),m,np.median(v)*m) if g.any() else 'keine')
        T=f.dauer('Death'); y0=f.haut('Idle',0)[:,1]; y1=f.haut('Death',T-1e-4)[:,1]; print('   Tod: tiefster Punkt %.2f → %.2f, höchster %.2f → %.2f'%(y0.min(),y1.min(),y0.max(),y1.max()))
