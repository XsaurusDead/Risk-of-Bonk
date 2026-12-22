import sys,os,time,traceback,importlib,zlib
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile; import numpy as np; from bau import S
for m in sys.argv[1].split(','): importlib.import_module(m)
arts=sys.argv[2].split(','); nur=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
for n,e in teile.REG.items():
    if nur is not None and n not in nur or nur is None and e['fn'].__module__ not in sys.argv[1].split(','): continue
    for art in arts:
        k=dict(e['k']); st=k.pop('stufen',0); k.pop('fein',None)
        if art in('pcf','qf') and not st: continue
        S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(n.encode())); t=time.time()
        try:
            a=ding.Ding(n,e['de'],e['gruppe'],e['ersetzt'],e['note'],**k); e['fn'](a); N=a.netze(); P=np.vstack([m.P for m in N if len(m.P)])
            print(f'{n:15s} {art:5s} {sum(m.tris for m in N):7d}',P.min(0).round(2),P.max(0).round(2),'teile',len(a.teile),f'{time.time()-t:.1f}s',flush=True)
        except Exception as x: z=traceback.extract_tb(x.__traceback__); print('FEHLER',n,art,' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}:{q.name}' for q in z[::-1][:4]),repr(x)[:200],flush=True)
