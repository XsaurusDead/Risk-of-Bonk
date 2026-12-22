#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 ZEIT=${ZEIT:-24} MAX=280 tools/schwer.sh bild node tools/wst.cjs $1 $2 2 "$4" \
 'loch=(()=>{L.thin.forEach((q,i)=>W.onObj({k:"eisbruch",i}));const p=L.thin[0],x=p.x-p.r-1.6,z=p.z-.6;return [x,L.lake.y+1.7,z,p.x,L.lake.y,p.z]})()' \
 'see=(()=>{const p=L.lake;return [p.x-p.r*.7,p.y+4,p.z+p.r*.8,p.x,p.y,p.z]})()'
