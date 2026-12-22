"""Kurzprobe ohne Schatten: Fehler, Dreiecke, Maße (ein Prozess)."""
import sys,os,time,zlib,traceback,numpy as np
W='/home/user/Risk-of-Bonk/stages/werkstatt'; ST=os.environ['ST']; sys.path[:0]=[W,ST+'/Quelle']
import stage,bau,asset,teile,ding,glob,importlib
from bau import S
for f in sorted(glob.glob(ST+'/Quelle/m_burg*.py')): importlib.import_module(os.path.basename(f)[:-3])
N=[n for n in teile.REG if any(n==x or x.endswith('*') and n.startswith(x[:-1]) for x in sys.argv[1].split(','))]
arten=sys.argv[2].split(',') if len(sys.argv)>2 else ['voll','pc','q','pcf','qf']
for n in N:
    e=teile.REG[n]; z=[]; t=time.time(); bx=None
    for art in arten:
        k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=ding.Ding(n,e['de'],e['gruppe'],e['ersetzt'],e['note'],**k)
        try: e['fn'](a); z.append(f'{art}:{a.tris()}'); bx=bx or [np.round(v,2).tolist() for v in a.ganz().box()]
        except Exception as x: tb=traceback.extract_tb(x.__traceback__); z.append(f'{art}:FEHLER '+' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}' for q in tb[::-1][:4])+' '+repr(x)[:140])
    print(n,' '.join(z),bx,round(time.time()-t,1),'s',flush=True)
