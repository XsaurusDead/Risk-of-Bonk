# Probefläche: gewölbte Platte blau und gold, einzelne Anteile
import sys,os; exec(open(os.environ['BAU']+'/klein.py').read().split('for n in')[0]) if 0 else None
sys.path[:0]=[os.environ['ST']+'/Quelle','/home/user/Risk-of-Bonk/stages/werkstatt','/home/user/Risk-of-Bonk/stages/2-reifkrone/Quelle']
import stage; import numpy as np; from PIL import Image; import k_boss_metall as K; from natur import lin,norm; import sdfn as S3
n=520; gr=float(sys.argv[2]) if len(sys.argv)>2 else 2.5; X,Y=np.meshgrid(np.linspace(-1,1,n),np.linspace(1,-1,n)); r2=X**2+Y**2; Z=np.sqrt(np.clip(2.2**2-r2,0,9)); N=norm(np.stack([X,Y,Z],-1).reshape(-1,3)); P=N*.22*gr/2.2*2.2/1.0*.5
dP=K.neigung(lambda Q:K.dellen(Q,gr),P,N,.0022*gr); ND=norm(N-dP); h,d=K.kratzer(P,gr); print('Neigung',np.percentile(np.linalg.norm(dP,axis=1),[50,90,99,100]).round(3)); L=[]
C1=np.tile(lin('#3f78c0'),(n*n,1)); C2=np.tile(lin('#e8b048'),(n*n,1)); f=np.zeros(n*n,bool)
b=lambda c:(np.clip(c,0,1)**(1/2.2)*255).reshape(n,n,3).astype(np.uint8)
H=K.dellen(P,gr); H=(H-H.min())/(H.max()-H.min()); L=[b(np.repeat(H[:,None],3,1)),b(ND*.5+.5),b(np.repeat((h-.5*d+.5)[:,None],3,1)),b(K.glanz(C1,ND,f)),b(K.glanz(C2,ND,~f)),b(np.repeat(np.clip((ND@norm(np.array([.4,.7,.6])))[:,None],0,1),3,1))]
Image.fromarray(np.vstack([np.hstack(L[:3]),np.hstack(L[3:])])).save(sys.argv[1])
