import sys,os,zlib
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile,m_lager,m_lager2,m_lager3; import numpy as np; from bau import S,MATS
nur=sys.argv[1].split(',') if len(sys.argv)>1 else [n for n,e in teile.REG.items() if e['fn'].__module__.startswith('m_lager')]
for n in nur:
    e=teile.REG[n]; Z=[]
    for art in ('voll','pc','q'):
        k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=ding.Ding(n,'','',None,'',**k); e['fn'](a); N=[m for m in a.netze() if len(m.F)]
        roh=sum(len(set(m.K.tolist())) for m in N); spiel=len(set(a.fest.K.tolist()))+len({MATS[q] for p in a.teile+a.tuecher for q in set(p['m'].K.tolist())}); Z.append(f'{art} {sum(m.tris for m in N)} Netze {roh} (im Spiel je Stoff {spiel})')
    print(n,' | '.join(Z),flush=True)
