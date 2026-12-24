#!/bin/bash
# paarbild.sh <alt> <neu> <q|p> <Ebene> <aus.jpg> "x,z,w[,Neigung[,Höhe]]" … – dieselben Blicke in zwei Spielkopien nebeneinander
S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; a=$1 b=$2 t=$3 e=$4 o=$5; shift 5; Q="seed=7"; [ $t = q ] && Q="seed=7&leicht=1"; A=(); i=0
for p in "$@"; do IFS=, read -r x z w n h <<< "$p"; A+=("B$i@4=g.G.paused=true; const y=g.G.sim.H($x,$z)||0; KAMERA=kam($x,y+${h:-1.6},$z,$x+Math.sin($w),y+${h:-1.6}+(${n:-0}),$z+Math.cos($w),75);"); i=$((i+1)); done
for k in $a $b; do W=1000 HH=640 MAX=280 timeout 285 node tools/szene.cjs $k pb_${k}_$t$e "$Q" $e "${A[@]}" 2>&1 | grep "ehler\|rror" & done; wait
ls -t $S | head -0; python3 - $a $b $t$e $i $o <<'P'
import sys,glob,os; from PIL import Image; a,b,te,n,o=sys.argv[1:]; S='/tmp/claude-0/s/770833075347/scratchpad/'; n=int(n); Z=[]
for i in range(n):
    r=[]
    for k in (a,b):
        f=[x for x in glob.glob(f'{S}**/zs/pb_{k}_{te}_{i}.jpg',recursive=True) if x.endswith(('png','jpg'))]; r.append(Image.open(max(f,key=os.path.getmtime)).convert('RGB'))
    Z.append(r)
w,h=Z[0][0].size; O=Image.new('RGB',(2*w,h*n)); [O.paste(im,(j*w,i*h)) for i,r in enumerate(Z) for j,im in enumerate(r)]; O.save(o,quality=88); print(O.size)
P
