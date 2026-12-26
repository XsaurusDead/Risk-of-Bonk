import cv2,glob,os,sys,numpy as np
ids=sorted({os.path.basename(p)[2:-6] for p in glob.glob('z_*_7.jpg')});done=open('../alt.txt').read().split()
ids=[i for i in ids if i not in done];b=118;h=b*16//9;c=[]
for i in ids:
    r=np.hstack([cv2.resize(cv2.imread(f'z_{i}_{k}.jpg'),(b,h),interpolation=cv2.INTER_AREA) for k in (1,2,3,4,6)]);cv2.putText(r,i,(4,18),0,.55,(0,0,0),4);cv2.putText(r,i,(4,18),0,.55,(80,255,255),1);c.append(r)
per=27
for n in range(0,len(c),per):
    l=c[n:n+per]
    while len(l)%3:l.append(np.zeros_like(l[0]))
    cv2.imwrite(f'_s{n//per}.jpg',np.vstack([np.hstack(l[j:j+3]) for j in range(0,len(l),3)]),[1,82])
print(len(ids))
