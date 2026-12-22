#!/bin/bash
# s1.sh <root> <prefix> <seed> <query> – sechs feste Blicke im Grasland
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 MAX=${MAX:-115} node tools/stage.cjs $1 $2 1 "$4" \
 'start=(()=>{const x=L.start.x,z=L.start.z,h=L.hamlet;return [x,H(x,z)+1.65,z,h.x,H(h.x,h.z)+2,h.z]})()' \
 'dorf=(()=>{const h=L.houses[0],[x,z]=h.toW(3,h.l/2+9);return [x,H(x,z)+1.65,z,h.x,h.y+2.2,h.z]})()' \
 'wald=(()=>{const c=L.camp,a=Math.atan2(c.z,c.x),x=c.x*.55,z=c.z*.55;return [x,H(x,z)+1.65,z,c.x,H(c.x,c.z)+2,c.z]})()' \
 'tor=(()=>{const [x,z]=L.gate.toW(1.5,13);return [x,H(x,z)+1.65,z,L.gate.x,H(L.gate.x,L.gate.z)+3,L.gate.z]})()' \
 'boden=(()=>{const x=L.start.x+3,z=L.start.z+2;return [x,H(x,z)+1.5,z,x+1.6,H(x+1.6,z+1.6),z+1.6]})()' \
 'teich=(()=>{const p=L.pond,x=p.x-p.r-5,z=p.z-3;return [x,H(x,z)+1.65,z,p.x,H(p.x,p.z)+1.3,p.z]})()'
