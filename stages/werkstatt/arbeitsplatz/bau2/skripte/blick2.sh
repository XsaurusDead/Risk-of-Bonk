#!/bin/bash
# blick2.sh <root> <prefix> <seed> <query> [Blicke…] – feste Blicke im Frostschloss
cd /tmp/claude-0/s/770833075347/scratchpad; R=$1 PR=$2 SD=$3 Q=$4; shift 4
declare -A B
B[start]='(()=>{const x=L.start.x,z=L.start.z,p=L.paths[0][1];return [x,H(x,z)+1.65,z,p[0],H(p[0],p[1])+2.5,p[1]]})()'
B[treppe]='(()=>{const C=L.castle,x=C.x+3.2,z=C.stairs.z1+9;return [x,H(x,z)+1.65,z,C.x,C.h+5,C.z]})()'
B[tor]='(()=>{const C=L.castle,x=C.x+2.5,z=C.gate.z+8.5;return [x,C.h+1.65,z,C.x,C.h+4,C.gate.z]})()'
B[hof]='(()=>{const C=L.castle,x=C.x+3,z=C.z+13;return [x,C.h+1.65,z,C.x,C.h+4.5,C.z-10]})()'
B[thron]='(()=>{const C=L.castle,T=L.throne;return [T.x+4.5,C.h+1.65,T.z+7.5,T.x-1,C.h+2,T.z]})()'
B[siegel]='(()=>{const s=L.seals[0],a=s.rot+2.4;const x=s.x+Math.sin(a)*8.5,z=s.z+Math.cos(a)*8.5;return [x,H(x,z)+1.65,z,s.x,H(s.x,s.z)+2,s.z]})()'
B[spalte]='(()=>{const c=L.crevasse,b=c.bridges[0]*c.len,x0=c.ax+c.ux*b,z0=c.az+c.uz*b,x=x0+c.nx*10+c.ux*6,z=z0+c.nz*10+c.uz*6;return [x,H(x,z)+1.65,z,x0,H(x0,z0),z0]})()'
B[see]='(()=>{const p=L.lake;let b=[0,-1];for(let i=0;i<24;i++){const a=i*.2618,x=p.x+Math.cos(a)*(p.r+2.5),z=p.z+Math.sin(a)*(p.r+2.5);let d=9;for(const t of L.trees)d=Math.min(d,Math.hypot(t.x-x,t.z-z));if(d>b[1]+.01)b=[a,d]}const x=p.x+Math.cos(b[0])*(p.r+2.5),z=p.z+Math.sin(b[0])*(p.r+2.5);return [x,H(x,z)+1.65,z,p.x,p.y+.3,p.z]})()'
B[hoehle]='(()=>{const o=L.pois.find(q=>q.k=="hoehle"),[x,z]=o.toW(2.5,o.len/2+9),[a,b]=o.toW(0,o.len/2);return [x,H(x,z)+1.65,z,a,H(a,b)+1.8,b]})()'
B[tunnel]='(()=>{const o=L.pois.find(q=>q.k=="hoehle"),[x,z]=o.toW(.3,o.len/2-1.5),[a,b]=o.toW(0,-o.len/2);return [x,H(x,z)+1.65,z,a,H(a,b)+1.4,b]})()'
B[ruine]='(()=>{const o=L.pois.find(q=>q.k=="ruine"),[x,z]=o.toW(3.2,10.5);return [x,H(x,z)+1.65,z,o.x,H(o.x,o.z)+1.5,o.z]})()'
B[mine]='(()=>{const o=L.mine,[x,z]=o.toW(2.4,8.5);return [x,H(x,z)+1.65,z,o.x,H(o.x,o.z)+1.9,o.z]})()'
B[poi1]='(()=>{const o=L.pois[2]||L.pois[0],[x,z]=o.toW(3.5,o.r+2.5);return [x,H(x,z)+1.65,z,o.x,H(o.x,o.z)+1.3,o.z]})()'
B[poi2]='(()=>{const o=L.pois[3]||L.pois[0],[x,z]=o.toW(3.5,o.r+2.5);return [x,H(x,z)+1.65,z,o.x,H(o.x,o.z)+1.3,o.z]})()'
B[poi3]='(()=>{const o=L.pois[4]||L.pois[0],[x,z]=o.toW(3.5,o.r+2.5);return [x,H(x,z)+1.65,z,o.x,H(o.x,o.z)+1.3,o.z]})()'
B[poi4]='(()=>{const o=L.pois[5]||L.pois[0],[x,z]=o.toW(3.5,o.r+2.5);return [x,H(x,z)+1.65,z,o.x,H(o.x,o.z)+1.3,o.z]})()'
B[wald]='(()=>{let b=null,m=-1;for(const t of L.trees){if(!t.col)continue;let n=0;for(const u of L.trees)if(Math.hypot(t.x-u.x,t.z-u.z)<12)n++;if(n>m){m=n;b=t}}const x=b.x*.88,z=b.z*.88;return [x,H(x,z)+1.65,z,b.x,H(b.x,b.z)+2,b.z]})()'
B[boden]='(()=>{const x=L.start.x+4,z=L.start.z-6;return [x,H(x,z)+1.5,z,x+1.8,H(x+1.8,z-1.8),z-1.8]})()'
B[laterne]='(()=>{const l=L.lanterns[0],x=l.x+Math.cos(l.rot)*4,z=l.z-Math.sin(l.rot)*4+1.5;return [x,H(x,z)+1.65,z,l.x,H(l.x,l.z)+1.8,l.z]})()'
A=(); for n in ${@:-start treppe tor hof siegel spalte see hoehle tunnel ruine mine poi1 poi2 wald boden}; do A+=("$n=${B[$n]}"); done
SEEDS=$SD MAX=${MAX:-170} ${SCH:-tools/schwer.sh bild} node tools/stage.cjs $R $PR 2 "$Q" "${A[@]}"
