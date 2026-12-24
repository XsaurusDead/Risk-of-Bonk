"""weitwahl.py <PFX> <D> <Lambda> [schreib] – dritte Stufe je Baustein wählen (Bilder aus weitvar.sh)"""
import sys,json,os,pickle,re,numpy as np; from PIL import Image,ImageFilter
X,D0,LA=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); T='/tmp/claude-0/s/770833075347/scratchpad/treu/'; G=300; PX=1260; V='ABCDE'
def teile(v):
    im=Image.open(T+v+'.png').convert('RGB'); return {a:(n,[im.crop(((2*j+q)%10*G,(2*j+q)//10*G,(2*j+q)%10*G+G,(2*j+q)//10*G+G)) for q in (0,1)]) for j,(a,n,b) in enumerate(json.load(open(T+v+'.json')))}
K=json.load(open(T+X+'_kisten.json')); B=teile(('pn_' if os.environ.get('T') else 'qn_')+X); E={}; W={}; su=[0,0,0,0]
for v in V:
    for a,(n,im) in teile(f'fw_{os.environ.get('T','')}{X}{v}').items():
        D=max(75,D0) if '_rand' in a else D0; b=K.get(a); r=np.linalg.norm(np.subtract(b[3:],b[:3]))/2 if b else 1; sg=float(min(6,max(.8,.11*D/r))); ab=(2.17*r/15*PX/D)**2; f=lambda q: np.asarray(q.filter(ImageFilter.GaussianBlur(sg)),float)
        E[a,v]=(max((np.maximum(0,np.abs(f(im[q])-f(B[a][1][q])).mean(2).reshape(15,20,15,20).mean((1,3))-5)**2/40).sum()*ab for q in (0,1)),n)
for a in B:
    c={v:E[a,v][0]+LA*E[a,v][1] for v in V}; v=min(c,key=lambda q:(c[q],q)); W[a]=v; su[0]+=E[a,'A'][1]; su[1]+=E[a,v][1]; su[2]+=E[a,'A'][0]; su[3]+=E[a,v][0]
print(X,D0,LA,'Dreiecke %d → %d, Fehler %d → %d'%tuple(su),{v:list(W.values()).count(v) for v in V})
if len(sys.argv)>4: json.dump(W,open(T+X+'.'+os.environ.get('T','q')+'weit','w'))
