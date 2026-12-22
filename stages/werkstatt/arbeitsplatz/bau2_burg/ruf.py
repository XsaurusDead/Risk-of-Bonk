"""Ruhende und bewegte Leuchtflächen je Modell (Zeichenaufrufe)"""
import sys,os; exec(open(os.environ['BAU']+'/kurz.py').read().split("N=[n for n")[0])
for n in sys.argv[1].split(','):
    e=teile.REG[n]; k=dict(e['k']); k.pop('stufen',0); out=[]
    for art in ('pc','q'):
        S.art=art; S.q=ding.STUFEN[art][0]; S.rng=np.random.default_rng(1); a=ding.Ding(n,'','',None,'',**k); e['fn'](a); f={bau.MATS[i]:int((a.fest.K==i).sum()) for i in np.unique(a.fest.K)}; b={}
        for t in a.teile:
            for i in np.unique(t['m'].K): b[bau.MATS[i]]=b.get(bau.MATS[i],0)+int((t['m'].K==i).sum())
        out.append(f'{art}: ruhig {f} bewegt {b} Teile {len(a.teile)}')
    print(n,' | '.join(out))
