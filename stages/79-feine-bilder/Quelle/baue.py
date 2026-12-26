# baue.py: alle feinen Bilder erzeugen (parallel), Liste für feinbild.js schreiben
import sys,json,re,os; sys.path.insert(0,'ARBEIT/fein'); from hol import *
from concurrent.futures import ProcessPoolExecutor
P=[l.split() for l in open('ARBEIT/tx/paare.txt')]
# Zeile: datei bildname (w, h) bytes (w, h) bytes korrelation abweichung
J=[]
for l in open('ARBEIT/tx/paare.txt'):
    m=re.match(r'(\S+)\s+(\S*)\s*\((\d+), (\d+)\) (\d+) \((\d+), (\d+)\) (\d+) (\S+) (\S+)',l)
    f,n,w,h,b,W,H,B,k,a=m.groups(); w,W,k=int(w),int(W),float(k)
    if not f.endswith('.glb') or W<=w or f.startswith(('magier/','lebenswelt/w')): continue
    if k<.9 or re.match(r'(dorf|firnwerk|glutwerk|grubenwerk|wuestenwerk|wiesenwerk)',f) or 'figuren' in f or 'SkeletonCoalMiner' in f: continue
    st=f[:-len('_mobil.glb')]; kurz=st.split('/')[-1]; big=f.startswith(('arena/','bauten/'))
    art='farbe' if n.lower().endswith('farbe') else 'relief' if 'relief' in n else 'glut'
    gr={'farbe':3072,'relief':2048,'glut':2048}[art] if big else W
    if gr<=w: continue
    q=74 if gr==3072 else {'farbe':80,'relief':84,'glut':82}[art]
    J.append((st+'.glb',n,f'{kurz}_{art}.webp',gr,q,kurz))
def tu(j):
    f,n,z,gr,q,_=j; r=bilder(f); return j,schreib(r[n],'ARBEIT/rw_d/v2/assets/fein/'+z,gr,q)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p: R=list(p.map(tu,J))
    L={}; s=0
    for (f,n,z,gr,q,k),b in R: L.setdefault(k,{})[n]=z; s+=b
    json.dump(L,open('ARBEIT/fein/liste.json','w')); print(len(R),'Bilder',round(s/1e6,1),'MB')
    G={}
    for (f,n,z,gr,q,k),b in R: g=('gross ' if gr>=3072 else '')+z.split('_')[-1]+(' Bau' if f.startswith(('arena','bauten')) else ''); G[g]=G.get(g,0)+b
    print({k:round(v/1e6,1) for k,v in G.items()})
