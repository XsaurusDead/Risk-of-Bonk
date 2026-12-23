"""packen.py – fertige Bilder nach assets/himmel schreiben; name.jpg für den PC, name_m.jpg (halbe Kantenlänge) für die Quest"""
import numpy as np, sys, os, json; from PIL import Image; from scipy.ndimage import distance_transform_edt
Z='/tmp/claude-0/s/770833075347/scratchpad/himmel/probe/'; A=sys.argv[1]; os.makedirs(A,exist_ok=True); nur=set(sys.argv[2].split(',')) if len(sys.argv)>2 else None; r=np.random.default_rng(1)
def b8(I): return np.clip(np.clip(I,0,1)*255+0.5+(r.uniform(-0.5,0.5,I.shape) if I.shape[0]>64 else 0),0,255).astype(np.uint8)
def raus(n,I,q=88,m=2,qm=86):
    if nur and n not in nur: return
    im=Image.fromarray(b8(I)); im.save(f'{A}/{n}.jpg',quality=q,subsampling=0,optimize=True); w,h=im.size; H=I.astype(np.float32); hm=min(m,h) if h>16 else 1
    if m>1: H=H[:h//m*m,:w//m*m].reshape(h//m,m,w//m,m,3).mean((1,3))
    Image.fromarray(b8(H)).save(f'{A}/{n}_m.jpg',quality=qm,subsampling=0,optimize=True); print(n,im.size,os.path.getsize(f'{A}/{n}.jpg')//1024,'KB |',os.path.getsize(f'{A}/{n}_m.jpg')//1024,'KB',flush=True)
L=lambda n: np.load(Z+n+'.npy').astype(np.float32); will=lambda *n: not nur or nur&set(n)
if will('wolken_a','wolken_b'): q=np.load(Z+'atlas.npz'); raus('wolken_a',q['A'].astype(np.float32),87); raus('wolken_b',q['B'].astype(np.float32),87)
if will('zirrus'): raus('zirrus',L('zirrus_2048'),86)
for i in (0,1,2):
    if will(f'decke_{i}_l',f'decke_{i}_d'): D=L(f'decke{i}_2048'); 
    else: continue
    if i==0:   # Licht über den Rand fortsetzen
        al=D[...,5]; k=distance_transform_edt(al<0.06,return_indices=True,return_distances=False); D[...,:5]=D[...,:5][k[0],k[1]]
    raus(f'decke_{i}_l',D[...,:3],86); raus(f'decke_{i}_d',D[...,3:6],86)
if will('dunst'): raus('dunst',L('dunst'),88)
if will('milch'): raus('milch',L('milch'),88)
if will('mond'): raus('mond',L('g_mond'),90)
if will('planeten'):
    P=np.zeros((3072,4096,3),np.float32); 
    for n,x,y in (('gas1',0,0),('gas2',1,0),('gestein',0,1),('ozean',1,1),('lava',0,2)): P[y*1024:(y+1)*1024,x*2048:(x+1)*2048]=L('g_'+n)
    raus('planeten',P,87)
if will('ringe'): R=L('g_ringe'); raus('ringe',np.vstack([np.repeat(R[:1],128,0),np.repeat(R[-1:],128,0)]),92)
if will('tafel'): raus('tafel',L('tafel'),88)
if will('korona'): raus('korona',L('korona'),90,2)
if will('kristalle'): raus('kristalle',L('kristalle'),88)
if will('loch'):
    O=np.load(Z+'loch.npy')[::2,::2]; T=[]
    for q in (0,4):
        h=O[...,q:q+3].copy(); m=h[...,0]>0; k=distance_transform_edt(~m,return_indices=True,return_distances=False); f=h[k[0],k[1]]; f[...,1:]=f[...,1:]*m[...,None]*0.5+0.5; T.append(f)   # ohne Treffer: Richtung null (0.5, 0.5), Abstand vom nächsten Treffer
    I=np.hstack(T); Image.fromarray(np.clip(I*255+0.5,0,255).astype(np.uint8)).save(A+'/loch.png',optimize=True); Image.fromarray(np.clip(I[::2,::2]*255+0.5,0,255).astype(np.uint8)).save(A+'/loch_m.png',optimize=True); print('loch',os.path.getsize(A+'/loch.png')//1024,os.path.getsize(A+'/loch_m.png')//1024)
if will('tal') and os.path.exists(Z+'tal.npz'): q=np.load(Z+'tal.npz'); raus('tal',np.vstack([q['O'].astype(np.float32)**0.80,q['P'].astype(np.float32)]),88)
