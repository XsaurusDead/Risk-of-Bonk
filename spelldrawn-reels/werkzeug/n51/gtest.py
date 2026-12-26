import sys,time;sys.path[:0]=['musik','.']
import genres as G
n=sys.argv[1];t=time.time();S=getattr(G,n)(20,ende=16);S.fertig(f't/g_{n}.wav');print(n,round(time.time()-t,1),'s')
