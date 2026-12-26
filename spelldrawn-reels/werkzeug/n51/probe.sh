#!/bin/bash
# probe.sh <port> <anteile> <bogen> <szenen...>: Probebilder und Bogen t/<bogen>.jpg
P=$1;A=$2;B=$3;shift 3;S=/tmp/reelwerkstatt;cd $S/studio
curl -s "localhost:$P/size?w=540&h=960" >/dev/null
for n in "$@";do rm -f $S/n51/t/p_${n}_*.jpg;echo "try{return await F.drehe('$n',[$A])}catch(e){F.kp=null;return '$n FEHLER '+e.stack.slice(0,500)}"|./r.sh $P -|cut -c1-700;done
$S/tr/v/bin/python - $B "$@" <<'Y'
import cv2,sys,glob,numpy as np
T='/tmp/reelwerkstatt/n51/t/';b=300;h=533;Z=[]
for n in sys.argv[2:]:
    l=[cv2.resize(cv2.imread(p),(b,h),interpolation=cv2.INTER_AREA) for p in sorted(glob.glob(T+f'p_{n}_*.jpg'))]
    if not l:continue
    r=np.hstack(l);cv2.putText(r,n,(6,22),0,.6,(0,0,0),4);cv2.putText(r,n,(6,22),0,.6,(80,255,255),1);Z.append(r)
if Z:
    m=max(z.shape[1] for z in Z);Z=[cv2.copyMakeBorder(z,0,0,0,m-z.shape[1],cv2.BORDER_CONSTANT) for z in Z];sp=2 if m<=900 else 1
    while len(Z)%sp:Z.append(np.zeros_like(Z[0]))
    cv2.imwrite(T+sys.argv[1]+'.jpg',np.vstack([np.hstack(Z[i:i+sp]) for i in range(0,len(Z),sp)]),[1,84])
Y
