# fass.py <reel> <aus> <pf:t> ...: einzelne Bilder der Fassungen; fehlende Szenen werden durch d_crew ersetzt
import sys;sys.path[:0]=['reels','.']
n,o,*Q=sys.argv[1:];sys.argv=['x']
import schnitt,cv2,numpy as np,glob,importlib
a0=schnitt.anzahl
def anz(x): return a0(x) if glob.glob(f'film/{x}_0000.jpg') else 999
schnitt.anzahl=anz;r0=schnitt.roh.__wrapped__ if hasattr(schnitt.roh,'__wrapped__') else schnitt.roh
schnitt.hole_=schnitt.hole;schnitt.hole=lambda x,f,*a,**k:schnitt.hole_(x,f,*a,**k) if glob.glob(f'film/{x}_0000.jpg') else schnitt.hole_('d_crew',f%100,*a,**k)
r=importlib.import_module(n).reel();L=[cv2.resize(r.bild(min(float(t),r.d-.3),p),(400,711),interpolation=cv2.INTER_AREA) for p,t in (q.split(':') for q in Q)]
cv2.imwrite('t/'+o+'.jpg',np.hstack(L),[1,88])
