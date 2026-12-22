#!/bin/bash
# s3.sh <root> <prefix> <seed> <query> – zehn feste Blicke in der Mine
cd /tmp/claude-0/s/770833075347/scratchpad
H='const near=(n,d,h=1.6,off=0)=>{const p=typeof n==="string"?L.props.find(q=>q.n===n&&(q.y||0)>-1):n; if(!p) return null; let b=null; for(let i=0;i<32;i++){ const a=i*Math.PI/16+off; for(let e=d;e>1;e-=.4){ let ok=true; for(let t=.3;t<=e;t+=.3) if(!L.walkAt(p.x+Math.cos(a)*t,p.z+Math.sin(a)*t)){ok=false;break;} if(ok){ if(!b||e>b[0]) b=[e,a]; break; } } } const [e,a]=b||[1,0]; return [p.x+Math.cos(a)*(e-.5),h,p.z+Math.sin(a)*(e-.5),p.x,1.25,p.z]; };'
f(){ echo "(()=>{$H return $1})()"; }
V=( "start=(()=>{const s=L.start; $H const f=L.frames.filter(q=>Math.hypot(q.x-s.x,q.z-s.z)<30).sort((a,b)=>Math.hypot(a.x-s.x,a.z-s.z)-Math.hypot(b.x-s.x,b.z-s.z)); return [s.x,1.65,s.z,s.x,1.4,s.z-8]})()"
 "winde=$(f 'near("Dampfwinde",6.5)')" "geode=$(f 'near("Geode",5.5)')" "saeule=$(f 'near("Felssaeule",8)')" "lore=$(f 'near("Lore",5.5)')" "bohrer=$(f 'near("Bohrer",5)')"
 "moebel1=(()=>{const q=L.moebel[0];return [q[0]-q[3]*3+q[4]*.9,1.6,q[1]-q[4]*3+q[3]*.9,q[0],.8,q[1]]})()" "moebel2=(()=>{const q=L.moebel[Math.min(3,L.moebel.length-1)];return [q[0]-q[3]*3+q[4]*.9,1.6,q[1]-q[4]*3+q[3]*.9,q[0],.8,q[1]]})()"
 "bruecke=(()=>{const p=L.pits.find(q=>q.kind==='bruecke'),o=p.horiz?[p.a0-3.2,1.65,p.lat+.4,p.a1,.0,p.lat]:[p.lat+.4,1.65,p.a0-3.2,p.lat,.0,p.a1]; return o})()"
 "halle=[L.arena.x,1.65,L.arena.z+7.5,L.portal.x,1.8,L.portal.z]" "strecke=(()=>{const q=L.rails[Math.floor(L.rails.length/2)];$H return near(q,9)})()"
 "boden=(()=>{const x=L.start.x,z=L.start.z-2;return [x,1.5,z,x+.6,0,z-1.5]})()" "korb=$(f 'near("Foerderkorb",7)')" "stapel=$(f 'near("Holzstapel",4.5)')" "floez=(()=>{const s=L.seams[0];const o=s.horiz?[s.x-2.5,1.6,s.z-s.side*.9,s.x+.8,1,s.z+s.side*s.w/2]:[s.x-s.side*.9,1.6,s.z-2.5,s.x+s.side*s.w/2,1,s.z+.8];return o})()" )
[ -n "$NUR" ] && { W=(); for v in "${V[@]}"; do case ",$NUR," in *",${v%%=*},"*) W+=("$v");; esac; done; V=("${W[@]}"); }
SEEDS=$3 MAX=${MAX:-420} node $PWD/bau3/sk/blick3.cjs $1 $2 3 "$4" "${V[@]}"
