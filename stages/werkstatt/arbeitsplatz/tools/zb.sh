#!/bin/bash
# zb.sh <name> <spalten> <b> <h> [leicht] -- Ansichten   -> outh/<name>.png
cd /tmp/claude-0/s/770833075347/scratchpad; mkdir -p outz; n=$1; shift; tools/schwer.sh bild node tools/zb.cjs outz/$n.png "$@" && python3 - outz/$n.png <<'P'
import sys, json; from PIL import Image
o=sys.argv[1]; sp,L=json.load(open(o+'.json')); I=[Image.open(p).convert('RGB') for p in L]; w,h=I[0].size; K=Image.new('RGB',(w*sp,h*(-(-len(I)//sp))))
for i,b in enumerate(I): K.paste(b,(i%sp*w,i//sp*h))
K.save(o); print(o,K.size)
P
