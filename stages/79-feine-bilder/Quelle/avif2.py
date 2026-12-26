# avif.py: eigene Dateien nach assets/fein als AVIF: (1) große Bauten- und Arenabilder verkleinert, (2) Bilder aus gepackten PC-Modellen, (3) übertragene Bilder. Ausgabe nach fein/avif/q<q>
import re,json,os,sys,io,time; sys.path.insert(0,'ARBEIT/fein'); from hol import *
from dazu import misch,K
from concurrent.futures import ProcessPoolExecutor
S='ARBEIT/'; Z=S+'fein/avif2/'; os.makedirs(Z,exist_ok=True)
def art(n): l=n.lower(); return 'farbe' if l.endswith('farbe') else 'relief' if 'relief' in l else 'glut'
A=set('dorf b2 b2d b3 b3d b3e b4 b4d b5 b5f hb sb sm fs firnwerk'.split()); RAUS=re.compile(r'^(wuestenwerk|lamp_louse|mine_mouse|pit_rat|glowfly|ladybug|blue_wing|blumenwerk)_|^wi_relief|^(BrambleSpider|ThornBoar|DesertJackal)_glut')
def QQ(z): return 45 if z.rsplit('_',1)[0] in A else 39
def tu(j):
    z,q,wie=j; ziel=Z+z
    if os.path.exists(ziel): return z,os.path.getsize(ziel),0
    t=time.time()
    if wie[0]=='pc': _,p,n,gr=wie; im=Image.open(io.BytesIO(bilder(p)[n])).convert('RGB'); im=im if im.width==gr else im.resize((gr,im.height*gr//im.width),Image.LANCZOS)
    else:
        _,k,n=wie; a=art(n); im=Image.open(S+f"trans/aus/{k.split('/')[-1]}_{a}.png").convert('RGB'); alt=Image.open(io.BytesIO(bilder(k+'_mobil.glb')[n])).convert('RGB'); im,_=misch(im,alt,5 if max(im.size)<3000 else 6,{'farbe':15,'relief':18,'glut':15}[a])
    im.save(ziel+'.t','AVIF',quality=q,speed=4,subsampling='4:2:0',max_threads=1); os.rename(ziel+'.t',ziel); return z,os.path.getsize(ziel),time.time()-t
if __name__=='__main__':
    L=json.load(open(S+'fein/liste.json')); T=json.load(open(S+'fein/wo.json')); J=[]
    for k,n,p,g,W,_,w,_ in T:
        if g or W!=w: J.append((L[k][n][:-5]+'.avif',QQ(L[k][n]),('pc',p,n,w)))
    kurz={k.split('/')[-1]:k for k in K}
    for k in kurz:
        for n,z in L[k].items(): J.append((z[:-5]+'.avif',QQ(z),('ueb',kurz[k],n)))
    ohne=[j[0] for j in J if RAUS.search(j[0])]; json.dump(ohne,open(S+'fein/ohne.json','w')); J=[j for j in J if j[0] not in ohne]; s=0
    with ProcessPoolExecutor(4) as p:
        for z,b,t in p.map(tu,J): s+=b; print(z,b//1024,'KB %.0fs'%t,flush=True)
    print('FERTIG',len(J),round(s/1e6,2),'MB')
