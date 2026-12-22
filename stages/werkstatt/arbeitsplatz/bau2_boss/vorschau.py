# Schnelle Formvorschau ohne Browser und ohne Texturen: vorschau.py ziel.png Name breite hoehe [q] 'dir:x,y,z' 'Clip:t,t,t@x,y,z'
import sys,os
os.environ['NUMBA_NUM_THREADS']='1'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import numpy as np, stage, wteile, wesen, k_boss_teile as T
from PIL import Image, ImageDraw
from natur import norm
ziel,name,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); arg=sys.argv[5:]; q='q' in arg; arg=[a for a in arg if a!='q']; z0=1.0
import importlib; importlib.import_module('k_boss'); importlib.import_module('k_boss_riese')
if q: T.LOD['q']=True
w=wteile.REG[name]['fn']()
if q: w.leib0=w.leib1
for g in w.gruppen.values(): g.vox=(g.vox or .0085*w.gr)*(1.35 if q else 1.15)
w.netz(); print(name,'Dreiecke',len(w.F),'davon Teile',(w.FG>=1000).sum(),'Kasten',w.V.min(0).round(2),w.V.max(0).round(2))
A=wesen.stage_atlas(); PG=np.zeros(len(w.V),int); PG[w.F.ravel()]=np.repeat(w.FG,3); C=np.ones((len(w.V),3)); E=np.zeros((len(w.V),3))
for i,g in enumerate(w.gl):
    m=PG==i
    if not m.any(): continue
    c,_=g.grundfarbe(w.V[m],g.saum*.06*w.gr); h,t=wesen.oberflaeche(g,w.V[m],w.gr); c=c*t
    for f in g.malen: c=f(w.V[m],c,w.N[m],g)
    C[m]=c
    if g.glut: E[m]=g.glut(w.V[m],c,w.N[m],g)
m=PG>=1000; C[m]=wesen.probe(A[0],w.U[m])**2.2*np.clip(w.C[m],0,1.6)
for i,p in enumerate(w.teile):
    k=PG==1000+i
    if not k.any(): continue
    if p['mal']: C[k]=p['mal'](w.V[k],w.N[k],C[k])
    if p['glut'] is not None: E[k]=p['glut'](w.V[k],w.N[k],C[k]) if callable(p['glut']) else wesen.lin(p['glut'])*.9
def bild(P,d,ce,r):
    d=norm(np.array(d,float)); x=norm(np.cross([0,1,0],d)); y=np.cross(d,x); s=min(W,H)*.5/r; Q=(P-ce); X=np.stack([W/2+Q@x*s,H/2-Q@y*s],1); D=Q@d; f=w.F; fn=norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]])); vis=fn@d>0; f=f[vis]; fn=fn[vis]; o=np.argsort(D[f].mean(1)); L=.42+.75*np.clip(fn@norm(np.array([-.5,1,.75])@np.stack([[1,0,0],[0,1,0],[0,0,1]]) if d[2]>=0 else np.array([.5,1,-.75])/1.35),0,1)+.1*fn[:,1]; c=C[f].mean(1)*L[:,None]*1.5+E[f].mean(1); c=(np.clip(c/(1+.25*c),0,1)**(1/2.2)*255).astype(int); im=Image.new('RGB',(W,H),(168,196,222)); dr=ImageDraw.Draw(im); g=H/2+ce[1]*s
    dr.rectangle([0,min(g,H),W,H],fill=(206,216,230)); XX=X[f]
    for i in o: dr.polygon([tuple(v) for v in XX[i]],fill=tuple(c[i]))
    return im
[w.am_boden(*b) for b in getattr(w,'boden',[]) if any(a.startswith(b[0]) for a in arg)]
if os.environ.get('FEDER'): w.federn()
lo,hi=w.V.min(0),w.V.max(0); ce=(lo+hi)/2; r=(hi-lo)[1]*.56; Z=[]
for a in arg:
    k,_,v=a.partition(':')
    if k=='dir': Z.append([bild(w.V,[float(x) for x in s.split(',')],ce,r) for s in v.split('/')]); continue
    if k=='nah': u,s=v.split('@'); d,rr=s.split('/'); Z.append([bild(w.V,[float(x) for x in d_.split(',')],np.array([float(x) for x in u.split(',')]),float(rr)) for d_ in d.split('|')]); continue
    ts,_,d=v.partition('@'); d=[float(x) for x in (d or '.8,.25,1').split(',')]; ts=[float(x) for x in ts.split(',')]
    if 'JW' not in globals(): JW=w.haut_gewichte(w.V,PG)
    c=w.clips[k]; R,Tt=w.welt(c); J,Wg=JW; zeile=[]
    for t in ts:
        i=int(round(t*30)); i=min(i,len(c['t'])-1); M=np.stack([R[b][i] for b in w.K]); tr=np.stack([Tt[b][i]-R[b][i]@w.P[b] for b in w.K]); P=np.einsum('nk,nkij,nj->ni',Wg,M[J],w.V)+np.einsum('nk,nki->ni',Wg,tr[J]); im=bild(P,d,ce+[0,.02*r,0],r*1.25); ImageDraw.Draw(im).text((4,4),f'{k} {t}  min {np.partition(P[:,1],6)[6]:+.2f}',fill=(20,20,20)); zeile.append(im)
    Z.append(zeile)
B=Image.new('RGB',(max(len(z) for z in Z)*W,len(Z)*H)); [[B.paste(im,(i*W,j*H)) for i,im in enumerate(z)] for j,z in enumerate(Z)]; B.save(ziel)
