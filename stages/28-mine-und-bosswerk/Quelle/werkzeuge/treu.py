"""treu.py <PFX> <aus.jpg> <Name=var.png-Vorsatz> … : Treue jeder Fassung zum vollen Modell (0 = gleich). Tabelle nach treu/<PFX>_tab.json; Bild der schlechtesten (ENV N, NUR=regex)"""
import sys,json,pickle,os,re,numpy as np; from PIL import Image,ImageFilter,ImageDraw
T='/tmp/claude-0/s/770833075347/scratchpad/treu/'; X,aus,*V=sys.argv[1:]; Q=pickle.load(open(T+X+'_voll.pkl','rb')); Z=300
def teile(v):
    im=Image.open(T+v+'.png').convert('RGB'); return {a:(t,[im.crop(((2*j+q)%10*Z,(2*j+q)//10*Z,(2*j+q)%10*Z+Z,(2*j+q)//10*Z+Z)) for q in (0,1)]) for j,(a,t,b) in enumerate(json.load(open(T+v+'.json')))}
f=lambda im: np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)),float); hg=np.array([0xa8,0xd0,0xf0])
P={n:teile(d) for n,d in (v.split('=') for v in V)}; tab={}
for a,t,b in Q:
    e={'voll':(t,0)}
    for n,p in P.items():
        if a not in p: continue
        w=[]
        for q in (0,1):
            u=f(b[q]); g=f(p[a][1][q]); m=np.abs(np.asarray(b[q],float)-hg).sum(2)>12; D=np.abs(u-g).mean(2); D=np.maximum(D-4,0); w.append(D[m|(D>8)].sum()/max(400,m.sum())+(float(os.environ.get('FLECK','.1'))*np.abs(u-g).mean(2)[:300,:300].reshape(15,20,15,20).mean((1,3)).max()))
        e[n]=(p[a][0],round(max(w),1))
    tab[a]=e
json.dump(tab,open(T+X+os.environ.get('TAB','_tab')+'.json','w')); 
if aus!='-':
    s=V[-1].split('=')[0] if 'SORT' not in os.environ else os.environ['SORT']; L=[q for q in Q if (not os.environ.get('NUR') or re.search(os.environ['NUR'],q[0])) and s in tab[q[0]]]; L.sort(key=lambda q:-tab[q[0]][s][1]); L=L[int(os.environ.get('AB',0)):][:int(os.environ.get('N',12))]; z=int(os.environ.get('Z',220)); sp=int(os.environ.get('SP',1)); zz=(len(L)+sp-1)//sp; c=2*(1+len(P)); o=Image.new('RGB',(c*z*sp,zz*z)); d=ImageDraw.Draw(o)
    for i,(a,t,b) in enumerate(L):
        x0,y0=(i//zz)*c*z,(i%zz)*z
        for k,(n,g) in enumerate([('voll',(t,b))]+[(n,p.get(a)) for n,p in P.items()]):
            if g is None: continue
            for q in (0,1): o.paste(g[1][q].resize((z,z)),(x0+(2*k+q)*z,y0))
            d.text((x0+2*k*z+4,y0+3),f'{a if k==0 else n} {g[0]} D{tab[a][n][1]}',fill=(20,20,20))
    o.save(aus,quality=86); print(o.size)
for n in P: w=[e[n][1] for e in tab.values() if n in e]; print(X,n,len(w),'Mittel',round(np.mean(w),2),'schlimmste',[f'{a[3:]}:{e[n][1]}' for a,e in sorted(tab.items(),key=lambda q:-q[1].get(n,(0,0))[1])[:12]])
