import time,klang
from klang import *
t0=time.time()
for n in 'wusch einschlag explosion feuer eis frost donner blitz rune_zug rune_fest wurf schwert grollen leere ticken fluegel kraehe stein holz tor glanz herz wasser wind regen schritt klick'.split():
    a=time.time();x=getattr(klang,n)();x=st2(x);assert np.isfinite(x).all(),n;P=(np.abs(np.fft.rfft(x,axis=1))**2).sum(0);f=np.fft.rfftfreq(x.shape[1],1/SR);print(f'{n}: {x.shape[1]/SR:.2f}s spitze {np.abs(x).max():.2f} schwerpunkt {np.sqrt((P*f*f).sum()/P.sum()):.0f} Hz {time.time()-a:.1f}s',end=' | ')
print(round(time.time()-t0,1))
