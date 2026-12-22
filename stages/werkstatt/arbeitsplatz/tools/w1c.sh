#!/bin/bash
# w1c.sh <root> <prefix> <seed> <query> – Steg, Enten, Ufer, von oben
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 ZEIT=${ZEIT:-24} MAX=${MAX:-400} tools/schwer.sh bild node tools/wst.cjs $1 $2 1 "$4" \
 'steg=(()=>{const p=L.pond,s=L.steg,a=s.a+.75,d=s.ufer(a)+.6,x=p.x+Math.cos(a)*d,z=p.z+Math.sin(a)*d;return [x,s.y+1.55,z,s.x*.7+p.x*.3,s.y+.2,s.z*.7+p.z*.3]})()' \
 'gegen=(()=>{const p=L.pond,s=L.steg,a=s.a+2.6,d=s.ufer(a)+1.2,x=p.x+Math.cos(a)*d,z=p.z+Math.sin(a)*d;return [x,s.y+1.7,z,p.x,s.y-.1,p.z]})()' \
 'oben=(()=>{const p=L.pond,s=L.steg,a=s.a-1.9;return [p.x+Math.cos(a)*(p.r+5),s.y+6.5,p.z+Math.sin(a)*(p.r+5),p.x,s.y,p.z]})()' \
 'tiere=(()=>{const p=L.pond,e=globalThis.__ente||{x:p.x,z:p.z};return [e.x+1.6,L.steg.y+1.1,e.z+1.2,e.x-.3,L.steg.y,e.z-.2]})()'
