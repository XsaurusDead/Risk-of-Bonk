# pc-Fassung ohne neues Backen: Grundform neu rechnen (gleiche UV?), schonender vereinfachen, Bilder aus der vorhandenen Datei nehmen
import sys,os
os.environ['NUMBA_NUM_THREADS']='1'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import json,struct,numpy as np,stage,wteile,wesen,importlib; importlib.import_module('k_boss'); importlib.import_module('k_boss_riese')
n=sys.argv[1]; pfad=os.environ['BAU']+f'/kreaturen/{n}.glb'
def lies(p):
    d=open(p,'rb').read(); L=struct.unpack_from('<I',d,12)[0]; j=json.loads(d[20:20+L]); b=d[28+L:]; return j,b
j,b=lies(pfad); A=j['accessors']; V=j['bufferViews']
def acc(i): a=A[i]; v=V[a['bufferView']]; t={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(b,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
pr=j['meshes'][0]['primitives'][0]; P=acc(pr['attributes']['POSITION']).astype(float); U=acc(pr['attributes']['TEXCOORD_0']).astype(float)
w=wteile.REG[n]['fn'](); w.netz(); w.abwickeln(); K=lambda P,U: set(map(tuple,np.round(np.c_[P,U]*1e4).astype(int))); a,c=K(P,U),K(w.V/w.mal,w.UV); print(n,'Grund',len(w.F),'pc-Punkte',len(a),'davon in neuer Grundform wiedergefunden',len(a&c))

if len(a&c)<.99*len(a): sys.exit('Grundform stimmt nicht überein, neu bauen')
im=[]; mat=j['materials'][pr['material']]; roh=lambda t: (lambda v: bytes(b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]))(V[j['images'][j['textures'][t].get('source', j['textures'][t].get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]['bufferView']])
fa=roh(mat['pbrMetallicRoughness']['baseColorTexture']['index']); re=roh(mat['normalTexture']['index']) if 'normalTexture' in mat else None; gl=roh(mat['emissiveTexture']['index']) if 'emissiveTexture' in mat else None; mime=j['images'][0]['mimeType']
w.federn(); [w.am_boden(*x) for x in getattr(w,'boden',[])]
G1=np.zeros(len(w.V),int); G1[w.F.ravel()]=np.repeat(w.FG,3); J1,W1=w.haut_gewichte(w.V,G1); Fp=wesen.vereinfachen(w._warp(w.V)/w.gr,w.N,w.UV,w.F,w.tri[0]) if len(w.F)>1.08*w.tri[0] else w.F; us,iv=np.unique(Fp,return_inverse=True)
aus=sys.argv[2] if len(sys.argv)>2 else pfad
print(aus,mime,w.export(aus,w.V[us],w.N[us],w.UV[us],iv.reshape(-1,3),J1[us],W1[us],[fa,re,gl],mime),'versenkt',int((w._tief[0]>.003*w.gr).sum()),'von',len(w.V))
