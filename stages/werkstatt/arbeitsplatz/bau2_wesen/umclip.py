"""Neue Clips auf das zuletzt gebaute Netz setzen (Vorschau ohne Backen): umclip.py Name[:q] … → $BAU/film/<Name>.glb"""
import sys, os; B='/tmp/claude-0/s/770833075347/scratchpad/bau2_wesen'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',B+'/stage/Quelle','/tmp/claude-0/s/770833075347/scratchpad/tools']
import importlib.util, io, contextlib, json, struct, numpy as np, stage, wteile, k_wesen, k_wesen_skorpion, k_wesen_geist
arg=sys.argv[1:]; sys.argv=['boden']; sp=importlib.util.spec_from_file_location('boden','/tmp/claude-0/s/770833075347/scratchpad/tools/boden.py'); bo=importlib.util.module_from_spec(sp); sp.loader.exec_module(bo)
os.makedirs(B+'/vor/kreaturen',exist_ok=True)
for a in arg:
    n,_,q=a.partition(':'); p=f'{B}/kreaturen/{n}{"Quest" if q else ""}.glb'; j,acc=bo.lade(p); b=open(p,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; BIN=b[20+l+8:]
    w=wteile.REG[n]['fn'](); me=next(x for x in j['nodes'] if 'mesh' in x)['mesh']; pr=j['meshes'][me]['primitives'][0]; at=pr['attributes']; g=lambda k: acc(at[k])
    nam=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]; assert nam==list(w.K),(nam,w.K)
    V=g('POSITION')*w.mal; N=g('NORMAL'); UV=g('TEXCOORD_0'); J=g('JOINTS_0').astype(int); W=g('WEIGHTS_0'); F=acc(pr['indices']).astype(int).reshape(-1,3)
    w.V=V; w.F=F; w.FG=np.zeros(len(F),int); w.haut_gewichte=lambda P,G,UVidx=None: (J,W); w.federn(); [w.am_boden(*x) for x in getattr(w,'boden',[])]
    m=j['materials'][pr['material']]; im=lambda t: None if t is None else (lambda bv: BIN[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])(j['bufferViews'][j['images'][(lambda T: T.get('source',T.get('extensions',{}).get('EXT_texture_webp',{}).get('source')))(j['textures'][t['index']])]['bufferView']])
    bi=[im(m['pbrMetallicRoughness'].get('baseColorTexture')),im(m.get('normalTexture')),im(m.get('emissiveTexture'))]; z=w.export(f'{B}/vor/kreaturen/{n}{"Quest" if q else ""}.glb',V,N,UV,F,J,W,bi,j['images'][0]['mimeType']); print(n,z,{k:round(float(c['t'][-1]),2) for k,c in w.clips.items()},flush=True)
