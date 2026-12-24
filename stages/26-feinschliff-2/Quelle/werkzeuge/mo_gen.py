"""mo_gen.py – alle Schlossmodelle in PC- und Quest-Feinheit des Baukastens (mit geteilten Spiegelkanten) nach $S/mo_gen/p und /q"""
import sys,os,time,zlib; sys.path.insert(0,'/home/user/Risk-of-Bonk/mondschloss/Quelle'); os.chdir('/home/user/Risk-of-Bonk/mondschloss/Quelle'); sys.dont_write_bytecode=True
import numpy as np, multiprocessing as mp, bauen, teile, asset, bau
Z='/tmp/claude-0/s/770833075347/scratchpad/mo_gen/'
def f(j):
    n,art=j; q=.62 if art=='p' else .2 if n in bauen.KNAPP else .3; e=teile.REG[n]; bau.S.q=q; bau.S.spar=False; bau.S.offen=True; bau.S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=asset.Asset(n,e['de'],e['gruppe'],e['ersetzt'],e['note'],**e['k']); e['fn'](a); a.heilen(); a.falten(.05 if q>.5 else .25); a.backen(48); a.ausmisten()
    for p in a.teile:
        if p['mo'] and p['mo'].kind=='blaettern': m=p['m']; m.N=np.where(m.N[:,1:2]<0,-m.N,m.N)
    a.einzeln(f'{Z}{art}/MO_{n}.glb'); return n,art,a.tris()
if __name__=='__main__':
    for a in 'pq': os.makedirs(Z+a,exist_ok=True)
    N=sys.argv[1].split(',') if len(sys.argv)>1 else list(teile.REG)
    with mp.get_context('fork').Pool(4) as p:
        for r in p.imap_unordered(f,[(n,a) for n in N for a in 'pq']): print(*r,flush=True)
