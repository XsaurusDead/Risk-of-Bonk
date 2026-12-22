import sys,os; exec(open(os.environ['BAU']+'/kurz.py').read().split("N=[n for n")[0])
e=teile.REG['Bergfried']; k=dict(e['k']); k.pop('stufen',0); S.art='q'; S.q=ding.STUFEN['q'][0]; S.rng=np.random.default_rng(1); a=ding.Ding('Bergfried','','',None,'',**k); e['fn'](a)
P,F=a.fest.P,a.fest.F; w=a.weg; print(type(w), getattr(w,'shape',None), len(F)); c=P[F].mean(1); z=P[F][:,:,2]; o=(np.ptp(z,axis=1)<.002)&(c[:,2]>3.9)&(c[:,2]<4.08)&(np.abs(c[:,0])<4.2)&(c[:,1]>5.4)&(c[:,1]<8.5)
for i in np.flatnonzero(o): print(i, P[F[i]].min(0).round(2), P[F[i]].max(0).round(2))
