#!/bin/bash
# s4.sh <root> <prefix> <seed> <query> – zwölf feste Blicke in der Wüste (NUR=name,name)
cd /tmp/claude-0/s/770833075347/scratchpad
F='const f=(n,d,side=.35,h=1.65,ty=1.4,k=0)=>{const p=L.statics.filter(q=>q.n===n)[k]; if(!p) return null; const a=(p.rot||0)+side,x=p.x+Math.sin(a)*d,z=p.z+Math.cos(a)*d,y0=p.y??H(p.x,p.z); return [x,(p.y!=null?p.y:H(x,z))+h,z,p.x,y0+ty,p.z]}; const G4=L.great, W2=(x,z,h,X,Z,Y,fov)=>{const a=G4.toW(x,z),b=G4.toW(X,Z);return [a[0],G4.y+h,a[1],b[0],G4.y+Y,b[1],fov]};'
e(){ echo "(()=>{$F $1})()"; }
V=( "start=$(e 'const s=L.start;return [s.x,H(s.x,s.z)+1.65,s.z,G4.x,G4.y+14,G4.z]')"
 "pyramide=$(e 'const a=G4.toW(9,66);return [a[0],H(a[0],a[1])+1.65,a[1],G4.x,G4.y+13,G4.z,78]')"
 "tor=$(e 'return W2(2.5,42,1.65,0,30,3.2)')" "halle=$(e 'return W2(3,13,1.65,-1,-20,3.6,78)')" "gang=$(e 'return W2(.4,27.5,1.65,0,12,1.6)')"
 "oase=$(e 'const o=L.oasis,s=L.start,a=Math.atan2(s.x-o.x,s.z-o.z),d=o.r+4,x=o.x+Math.sin(a)*d,z=o.z+Math.cos(a)*d;return [x,H(x,z)+1.65,z,o.x,o.y+.6,o.z]')"
 "gruft=$(e 'const r=L.relics[0],p=L.pyramids.find(q=>q.id===r.pyr),a=p.toW(1.2,p.hi-1.2);return [a[0],p.y+1.65,a[1],r.x,p.y+1.7,r.z,78]')"
 "lager=$(e 'const c=L.fires[0];let B=null;for(let i=0;i<24;i++){const a=i*Math.PI/12,x=c.x+Math.sin(a)*7,z=c.z+Math.cos(a)*7;let m=9;for(const q of L.statics){if(/Teppich|Sand|Geroell|Kiesel|Duene/.test(q.n))continue;for(const t of [0,.25,.5]){m=Math.min(m,Math.hypot(q.x-x-(c.x-x)*t,q.z-z-(c.z-z)*t));}}if(!B||m>B[0])B=[m,x,z]}const [,x,z]=B;return [x,H(x,z)+1.65,z,c.x,H(c.x,c.z)+1.2,c.z,78]')"
 "sphinx=$(e 'return f("SG_Sphinx",13,.5,1.65,3)')" "pylon=$(e 'return f("SG_Pylon",15,.3,1.65,4)')"
 "boden=$(e 'const s=L.start,x=s.x-4,z=s.z-6;return [x,H(x,z)+1.5,z,x+1.6,H(x+1.6,z-2),z-2]')"
 "ankunft=$(e 'const A=L.arrival,x=A.x+Math.sin(A.rot)*8+2,z=A.z+Math.cos(A.rot)*8;return [x,H(x,z)+1.65,z,A.x,H(A.x,A.z)+2.4,A.z]')"
 "decke=$(e 'const x=L.start.x*.5,z=60;return [x,H(x,z)+1.65,z,x+10,H(x,z)+22,z-30,80]')" "kammer=$(e 'const p=L.statics.find(q=>q.n==="SG_Schatzhaufen"&&q.room)||L.statics.find(q=>q.n==="SG_Schatzhaufen"),P=L.pyramids.find(q=>q.id===p.room);const a=P?P.toW(0,0):[p.x+3,p.z+3];return [a[0],(p.y??H(p.x,p.z))+1.65,a[1],p.x,(p.y??H(p.x,p.z))+.6,p.z,80]')" )
[ -n "$NUR" ] && { W=(); for v in "${V[@]}"; do case ",$NUR," in *",${v%%=*},"*) W+=("$v");; esac; done; V=("${W[@]}"); }
SEEDS=$3 MAX=${MAX:-280} node tools/stage.cjs $1 $2 4 "$4" "${V[@]}"
