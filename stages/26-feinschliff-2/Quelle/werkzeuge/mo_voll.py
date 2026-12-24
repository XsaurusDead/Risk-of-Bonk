"""mo_voll.py – alle Schlossmodelle in voller Feinheit, aber ohne unsichtbare Rückseiten (wie im Spiel), nach $S/mo_voll"""
import sys,os,time,zlib; sys.path.insert(0,'/home/user/Risk-of-Bonk/mondschloss/Quelle'); os.chdir('/home/user/Risk-of-Bonk/mondschloss/Quelle'); sys.dont_write_bytecode=True
import numpy as np, multiprocessing as mp, bauen, teile, asset, bau
Z='/tmp/claude-0/s/770833075347/scratchpad/mo_voll/'
def f(n):
    e=teile.REG[n]; bau.S.q=1.0; bau.S.spar=False; bau.S.offen=True; bau.S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=asset.Asset(n,e['de'],e['gruppe'],e['ersetzt'],e['note'],**e['k']); e['fn'](a); a.heilen(); a.falten(0.05); a.backen(48); a.ausmisten()
    for p in a.teile:
        if p['mo'] and p['mo'].kind=='blaettern': m=p['m']; m.N=np.where(m.N[:,1:2]<0,-m.N,m.N)
    a.einzeln(f'{Z}MO_{n}.glb'); return n,a.tris()
if __name__=='__main__':
    t=time.time(); N=sys.argv[1].split(',') if len(sys.argv)>1 else list(teile.REG)
    with mp.get_context('fork').Pool(4) as p:
        for n,k in p.imap_unordered(f,N): print(n,k,flush=True)
    print('fertig',round(time.time()-t))
