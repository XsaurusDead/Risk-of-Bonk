#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad
SEEDS=$3 ZEIT=${ZEIT:-24} MAX=280 tools/schwer.sh bild node tools/wst.cjs $1 $2 3 "$4" \
 'a=(()=>{const D=L.decals.filter(d=>d.k==="pfuetze"&&L.walkAt(d.x,d.z)).sort((a,b)=>b.s-a.s),p=D[0];let v=[1.6,0];for(let k=0;k<12;k++){const a=k*.52,q=[Math.cos(a)*1.9,Math.sin(a)*1.9];if(L.walkAt(p.x+q[0],p.z+q[1])){v=q;break;}}return [p.x+v[0],1.6,p.z+v[1],p.x-v[0]*.6,.1,p.z-v[1]*.6]})()' \
 'b=(()=>{const D=L.decals.filter(d=>d.k==="pfuetze"&&L.walkAt(d.x,d.z)).sort((a,b)=>b.s-a.s),p=D[3];let v=[1.6,0];for(let k=0;k<12;k++){const a=k*.52,q=[Math.cos(a)*2.4,Math.sin(a)*2.4];if(L.walkAt(p.x+q[0],p.z+q[1])){v=q;break;}}return [p.x+v[0],1.6,p.z+v[1],p.x-v[0]*.6,.4,p.z-v[1]*.6]})()'
