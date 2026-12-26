from beat import *
import sys
for p in sys.argv[1:]:
    x=lies(p);P=(np.abs(np.fft.rfft(x,axis=1))**2).sum(0);f=np.fft.rfftfreq(x.shape[1],1/SR);b=[(20,60,'sub'),(60,150,'bass'),(150,400,'warm'),(400,1000,'mitte'),(1000,2500,'praes'),(2500,6000,'klar'),(6000,16000,'luft')];t=P.sum();c=20*np.log10(np.abs(x).max()/np.sqrt((x**2).mean()));M=x.mean(0);D=(x[0]-x[1])/2
    print(p,' '.join(f'{n} {10*np.log10(P[(f>=a)&(f<z)].sum()/t+1e-9):.0f}' for a,z,n in b),f'| Crest {c:.1f} Seite {20*np.log10(np.sqrt((D**2).mean())/np.sqrt((M**2).mean())+1e-9):.0f} dB, {lufs(x):.1f} LUFS')
