import sys,re,time,zlib,traceback,glob; S0='/tmp/claude-0/s/770833075347/scratchpad'; sys.dont_write_bytecode=True
sys.path[:0]=[S0+'/bau4_c/neu','/home/user/Risk-of-Bonk/stages/werkstatt','/home/user/Risk-of-Bonk/stages/4-duenenglanz/Quelle']
import numpy as np, stage, bau, ding, teile, importlib
from bau import S
for f in glob.glob(S0+'/bau4_c/neu/m_*.py'): importlib.import_module(f.split('/')[-1][:-3])
alt={}
for f in glob.glob(S0+'/bau4/alt*.txt'):
    for l in open(f):
        m=re.match(r'(S[GZ]_\w+) (\[.*?\]) (\[.*?\]) (\d+)',l)
        if m: alt[m[1]]=(eval(m[2]),eval(m[3]),int(m[4]))
nur=[n for n in (sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else teile.REG)]; arten=sys.argv[2].split(',') if len(sys.argv)>2 else ['voll','pc','q','pcf','qf']
for name in nur:
    e=teile.REG[name]; z=[]; t0=time.time(); bb=None
    for art in arten:
        k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(name.encode())); a=ding.Ding(name,e['de'],e['gruppe'],e['ersetzt'],e['note'],**k)
        try: e['fn'](a)
        except Exception: print(name,art); traceback.print_exc(limit=-3); z.append('FEHLER'); continue
        N=a.netze(); T=sum(len(m.F) for m in N); z.append(T); Q=[m.P[np.unique(m.F)] for m in N if len(m.F)]; Q=np.concatenate(Q)
        if not np.isfinite(Q).all(): print(name,art,'NaN')
        l,h=Q.min(0),Q.max(0)
        if art==arten[0]: bb=(l,h)
        elif np.abs(np.r_[l-bb[0],h-bb[1]]).max()>0.12*np.ptp(np.stack(bb),0).max(): z[-1]=f'{T}! {np.round(l,2)}{np.round(h,2)}'
    x=alt.get(e['ersetzt']); d=''
    if x: gr=np.array(x[1])-np.array(x[0]); d='  alt %s %s %d  Abw%% %s'%(np.round(x[0],2),np.round(x[1],2),x[2],np.round(100*np.ptp(np.stack(bb),0)/gr-100,0)) if bb else ''
    print(f'{name:14s}',*z,'%.1fs'%(time.time()-t0),'Teile',len(a.teile),'\n    neu',*(np.round(bb[0],2),np.round(bb[1],2)) if bb else '',d,flush=True)
