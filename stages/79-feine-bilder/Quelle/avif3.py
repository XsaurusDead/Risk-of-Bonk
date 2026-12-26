# avif3.py: fünf Reliefs schonender (4:4:4, Qualität 58) aus den PC-Vorlagen
import sys; sys.path.insert(0,'ARBEIT/fein')
import json,io,os
from hol import *
S='ARBEIT/'; Z=S+'fein/avif3/'; os.makedirs(Z,exist_ok=True)
L=json.load(open(S+'fein/liste.json')); T=json.load(open(S+'fein/wo.json'))
W='a1 b2d b3 b3d b3e'.split()
def tu(j):
    z,p,n,w=j; im=Image.open(io.BytesIO(bilder(p)[n])).convert('RGB'); im=im if im.width==w else im.resize((w,im.height*w//im.width),Image.LANCZOS)
    im.save(Z+z,'AVIF',quality=50,speed=4,subsampling='4:4:4',max_threads=1); return z,im.size,os.path.getsize(Z+z)//1024
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    J=[(L[k][n][:-5]+'.avif',p,n,w) for k,n,p,g,W_,_,w,_ in T if L[k][n][:-5] in [x+'_relief' for x in W]]
    print(len(J)); 
    with ProcessPoolExecutor(2) as e:
        for r in e.map(tu,J): print(*r,flush=True)
