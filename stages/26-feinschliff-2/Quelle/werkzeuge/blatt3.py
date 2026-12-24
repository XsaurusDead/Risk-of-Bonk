"""blatt3.py <PFX> <aus-Vorsatz> <je Reihe> <Z> <Name=Vorsatz>… – alle Bausteine groß, nur Vorderansicht, erstes Bild = volles Modell; mit NUR=regex. Größter Fleck (24er-Kachel) als Zahl, sortiert danach (nach Name SORT)"""
import sys,json,pickle,os,re,numpy as np; from PIL import Image,ImageDraw,ImageFilter
T='/tmp/claude-0/s/770833075347/scratchpad/treu/'; X,aus,je,Z,*V=sys.argv[1:]; je=int(je); Z=int(Z); G=300
def teile(v):
    im=Image.open(T+v+'.png').convert('RGB'); return {a:(t,[im.crop(((2*j+q)%10*G,(2*j+q)//10*G,(2*j+q)%10*G+G,(2*j+q)//10*G+G)) for q in (0,1)]) for j,(a,t,b) in enumerate(json.load(open(T+v+'.json')))}
f=lambda im: np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)),float)
P={n:teile(d) for n,d in (v.split('=') for v in V)}; B=os.environ.get('BEZUG'); Q={a:(t,b) for a,t,b in pickle.load(open(T+X+'_voll.pkl','rb'))} if not B else teile(B); W={}
for a,(t,b) in Q.items():
    for n,p in P.items():
        if a not in p: continue
        m=0;w=0
        for q in (0,1):
            d=np.abs(f(b[q])-f(p[a][1][q])).mean(2); k=d[:G//20*20,:G//20*20].reshape(G//20,20,G//20,20).mean((1,3)); 
            if k.max()>m: m=k.max(); w=q
        W[a,n]=(m,w)
N=[a for a in Q if (not os.environ.get('NUR') or re.search(os.environ['NUR'],a)) and any(a in p for p in P.values())]; s=os.environ.get('SORT',V[0].split('=')[0]); N.sort(key=lambda a:-W.get((a,s),(0,0))[0]); N=N[int(os.environ.get('AB',0)):int(os.environ.get('BIS',999))]
c=1+len(P); R=(len(N)+je-1)//je; o=Image.new('RGB',(je*c*Z,R*Z)); d=ImageDraw.Draw(o)
for i,a in enumerate(N):
    q=W.get((a,s),(0,0))[1]
    for k,(n,g) in enumerate([('',Q[a])]+[(n,p.get(a)) for n,p in P.items()]):
        if g is None: continue
        x,y=(i%je*c+k)*Z,i//je*Z; o.paste(g[1][q].resize((Z,Z)),(x,y)); d.text((x+3,y+2),(a[3:]+' ' if k==0 else n+' ')+str(g[0])+('' if k==0 else ' F%.0f'%W[a,n][0]),fill=(0,0,0))
o.save(aus,quality=88); print(o.size,[(a[3:],round(W.get((a,s),(0,0))[0])) for a in N][:40])
