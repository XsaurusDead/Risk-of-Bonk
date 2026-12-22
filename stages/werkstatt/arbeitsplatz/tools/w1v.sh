#!/bin/bash
# w1v.sh <root> <prefix> <seed> <query> – zwei Blicke
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 MAX=${MAX:-280} tools/schwer.sh bild node tools/wst.cjs $1 $2 1 "$4" \
 'ufer=(()=>{const p=L.pond,x=p.x-p.r-2.5,z=p.z-1;return [x,H(x,z)+1.65,z,p.x,H(p.x,p.z)+0.9,p.z+1]})()' \
 'oben=(()=>{const p=L.pond;return [p.x+p.r+4,H(p.x,p.z)+4.5,p.z+3,p.x,H(p.x,p.z)+1,p.z]})()'
