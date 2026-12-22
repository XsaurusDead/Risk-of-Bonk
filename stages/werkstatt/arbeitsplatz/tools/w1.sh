#!/bin/bash
# w1.sh <root> <prefix> <seed> <query> – Teich in Ebene 1: vom Ufer, tief über dem Wasser, von oben, Moorloch
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 MAX=${MAX:-200} tools/schwer.sh bild node tools/wst.cjs $1 $2 1 "$4" \
 'ufer=(()=>{const p=L.pond,x=p.x-p.r-2.5,z=p.z-1;return [x,H(x,z)+1.65,z,p.x,H(p.x,p.z)+0.9,p.z+1]})()' \
 'nah=(()=>{const p=L.pond,x=p.x-p.r+1.5,z=p.z+1;return [x,H(p.x,p.z)+2.2,z,x+3,H(p.x,p.z)+1.0,z-1.6]})()' \
 'oben=(()=>{const p=L.pond;return [p.x+p.r+5,H(p.x,p.z)+7,p.z+3,p.x,H(p.x,p.z)+1,p.z]})()' \
 'moor=(()=>{const b=L.bogs[0]||L.pond;return [b.x+(b.x-L.pond.x)*.32,H(b.x,b.z)+1.9,b.z+(b.z-L.pond.z)*.32,b.x,H(b.x,b.z),b.z]})()'
