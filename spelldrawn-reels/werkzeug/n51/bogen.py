import cv2,numpy as np,sys
o,*N=sys.argv[1:];Z=[]
for n in N:
    z=cv2.imread(f't/V_{n}.jpg');z=cv2.resize(z,None,fx=.44,fy=.44,interpolation=cv2.INTER_AREA);cv2.putText(z,n,(4,18),0,.6,(0,0,0),4);cv2.putText(z,n,(4,18),0,.6,(80,255,255),1);Z.append(z)
m=max(z.shape[1] for z in Z);cv2.imwrite('t/'+o+'.jpg',np.vstack([cv2.copyMakeBorder(z,0,0,0,m-z.shape[1],cv2.BORDER_CONSTANT) for z in Z]),[1,86])
