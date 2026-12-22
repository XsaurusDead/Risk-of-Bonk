#!/bin/bash
# w2e.sh <root> <prefix> <seed> <query> – Eisfläche: stehend, flach, ganz, mit offenem Loch
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 ZEIT=${ZEIT:-24} MAX=${MAX:-300} tools/schwer.sh bild node tools/wst.cjs $1 $2 2 "$4" \
 'steh=(()=>{const p=L.lake;return [p.x-p.r*.35,p.y+1.7,p.z+p.r*.45,p.x+1.5,p.y,p.z-1.5]})()' \
 'nah=(()=>{const p=L.lake;return [p.x+1,p.y+1.55,p.z+1,p.x+2.2,p.y,p.z+.2]})()' \
 'see=(()=>{const p=L.lake;return [p.x-p.r*.9,p.y+4,p.z+p.r*.9,p.x,p.y,p.z]})()' \
 'loch=(()=>{L.thin.forEach((q,i)=>W.onObj({k:"eisbruch",i}));const p=L.thin[0],x=p.x-p.r-1.6,z=p.z-.6;return [x,L.lake.y+1.7,z,p.x,L.lake.y,p.z]})()'
python3 -c "
from PIL import Image
import os
B=Image.new('RGB',(2200,1366))
for i,f in enumerate(['steh','nah','see','loch']):
  q=f'outh/$2_{f}.png'
  if os.path.exists(q): B.paste(Image.open(q).convert('RGB'),(i%2*1100,i//2*683))
B.save('outh/$2.png')"
