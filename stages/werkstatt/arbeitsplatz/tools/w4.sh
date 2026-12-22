#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 ZEIT=${ZEIT:-24} MAX=280 tools/schwer.sh bild node tools/wst.cjs $1 $2 4 "$4" \
 'ufer=(()=>{const p=L.oasis,x=p.x-p.r-1.5,z=p.z-1;return [x,H(x,z)+1.65,z,p.x,p.y+.1,p.z+1]})()' \
 'nah=(()=>{const p=L.oasis,x=p.x-p.r+2,z=p.z+1;return [x,p.y+1.5,z,x+3,p.y,z-1.6]})()'
