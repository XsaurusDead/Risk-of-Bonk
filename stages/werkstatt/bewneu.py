"""Nur die Bewegungen einer Kreatur neu rechnen und in vorhandene GLBs einsetzen (Netz und Bilder bleiben): bewneu.py <Stage-Ordner> <Name> <datei.glb> …   (schreibt die Datei an Ort und Stelle)"""
import sys,os,glob,importlib,json,struct,numpy as np
os.environ.setdefault('NUMBA_NUM_THREADS','2'); ST=os.path.abspath(sys.argv[1]); W=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[W,os.path.join(ST,'Quelle')]
import stage,wteile
for f in sorted(glob.glob(os.path.join(ST,'Quelle','k_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
from gltf import qfix
w=wteile.REG[sys.argv[2]]['fn'](); f_=1.0/w.mal; BEIN={B[k] for B in w.beine.values() for k in 'abf' if B.get(k)}; print('Beine',sorted(BEIN))
for pfad in sys.argv[3:]:
    B=bytearray(open(pfad,'rb').read()); L=struct.unpack('<I',B[12:16])[0]; j=json.loads(B[20:20+L]); o0=28+L; n=0; mx=0; fehl=[]
    for A in j['animations']:
        c=w.clips[A['name']]
        for ch in A['channels']:
            b=j['nodes'][ch['target']['node']]['name']; p=ch['target']['path']
            if p!='rotation' or b not in BEIN: continue
            s=A['samplers'][ch['sampler']]; a=j['accessors'][s['output']]; v=j['bufferViews'][a['bufferView']]; o=o0+v.get('byteOffset',0)+a.get('byteOffset',0); m={'rotation':4}.get(p,3)
            alt=np.frombuffer(B,'<f4',a['count']*m,o).reshape(-1,m).copy()
            if p=='rotation': q=c['rot'][b]; neu=np.asarray(qfix(list(q)) if a['count']==len(q) else [q[0],q[0]],np.float32)
            else: neu=np.asarray(c['pos' if p=='translation' else 'scl'][b]*(f_ if p=='translation' else 1),np.float32)
            if neu.shape!=alt.shape: fehl.append((A['name'],b,p,neu.shape,alt.shape)); continue
            if p=='rotation': d=np.degrees(2*np.arccos(np.clip(np.abs((neu*alt).sum(1)),0,1))).max()
            else: d=0 if np.allclose(neu,alt,atol=1e-4) else 999
            if d>1: n+=1; mx=max(mx,d)
            B[o:o+neu.nbytes]=neu.astype('<f4').tobytes()
        neue={b for b,q in c['rot'].items() if b in BEIN and np.abs(q-q[0]).max()>1e-5}-{j['nodes'][ch['target']['node']]['name'] for ch in A['channels'] if ch['target']['path']=='rotation'}
        if neue: fehl.append((A['name'],'neue Kanäle',neue))
    open(pfad,'wb').write(B); print(os.path.basename(pfad),'geänderte Kanäle',n,'größte Drehung',round(float(mx)),'Fehler',fehl)
