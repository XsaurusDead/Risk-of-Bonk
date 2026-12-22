#!/bin/bash
# s1nah.sh <root> <prefix> <seed> <query> – Nahaufnahmen im Grasland
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 MAX=${MAX:-100} node tools/stage.cjs $1 $2 1 "$4" \
 'feuer=(()=>{const f=L.fire,y=H(f.x,f.z);return [f.x+2.6,y+1.5,f.z+2.2,f.x,y+.6,f.z]})()' \
 'falle=(()=>{const f=L.traps[0],y=H(f.x,f.z);return [f.x+1.3,y+1.3,f.z+1.1,f.x,y+.1,f.z]})()' \
 'nest=(()=>{const f=(L.nests||[])[0]||L.fire,y=f.y??H(f.x,f.z)+2;return [f.x+2.2,Math.max(H(f.x+2.2,f.z+1.6)+1.2,y-.6),f.z+1.6,f.x,y,f.z]})()' \
 'pfeil=(()=>{const f=L.arrows[0],y=H(f.x,f.z);return [f.x+1.5,y+1.5,f.z+1.2,f.x,y+.1,f.z]})()' \
 'turm=(()=>{const T=L.towers[0],[x,z]=T.toW(-1.6,1.9),[a,b]=T.toW(.9,-1.2);return [x,T.y+1.6,z,a,T.y+1.2,b,85]})()' \
 'truhe=(()=>{const c=L.chests.find(c=>c.house)||L.chests[0],y=c.y??H(c.x,c.z);const s=Math.sin(c.rot),k=Math.cos(c.rot);return [c.x+s*1.5+k*.5,y+1.2,c.z+k*1.5-s*.5,c.x,y+.3,c.z]})()' \
 'schrein=(()=>{const Z=L.shrine,[x,z]=Z.toW(3,7);return [x,H(x,z)+1.65,z,Z.x,H(Z.x,Z.z)+1.6,Z.z]})()' \
 'altar=(()=>{const f=L.altar,y=H(f.x,f.z);return [f.x+3.2,y+1.65,f.z+4,f.x,y+1,f.z]})()'
