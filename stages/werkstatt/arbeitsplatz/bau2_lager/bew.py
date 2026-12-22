import sys,os,zlib
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile,m_lager,m_lager2,m_lager3; import numpy as np; from bau import S; from collections import Counter
for n,e in teile.REG.items():
    if not e['fn'].__module__.startswith('m_lager'): continue
    Z=[]
    for art in ('pc','q'):
        k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=ding.Ding(n,'','',None,'',**k); e['fn'](a)
        Z.append(art+' '+' '.join(f'{x}×{y}' for x,y in Counter([p['mo'].kind for p in a.teile if p['mo']]+['tuch']*len(a.tuecher)+['Clip '+c[0] for c in a.clips]).items()))
    print(n,'|',' | '.join(Z))
