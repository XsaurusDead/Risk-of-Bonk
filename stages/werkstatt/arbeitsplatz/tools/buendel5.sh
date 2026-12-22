#!/bin/bash
# buendel5.sh pc|quest|kampf|kampfq – alle Spielprüfungen der Stage 5 in je einem Browserstart (nur über schwer.sh bild aufrufen)
cd /tmp/claude-0/s/770833075347/scratchpad
B=(); while read -r z; do [ -n "$z" ] && B+=("$z"); done < <(sed -n "s/^\[[a-z0-9]*\]='\(.*\)'$/\1/p" tools/s5.sh)
B+=('portal=(W.onObj({k:"l3portal"}),(()=>{const l=Math.hypot(L.exit.x,L.exit.z),k=(l-7)/l;return [L.exit.x*k+1.2,1.75,L.exit.z*k,L.exit.x,2.3,L.exit.z]})())' 'hitze=(W.onObj({k:"l3phase",p:2}),[-15,3.4,14,7,1.5,-6])')
# Garten zweimal zu verschiedenen Zeiten (Bewegung), Truhe zu und offen mit Beute
BM='[7.0,2.9,55.6,10.4,2.0,52.2,46]'; B+=("garten1=$BM" "garten2=$BM" 'drusen=[3.4,L.ledge.y+1.6,58.2,6.7,L.ledge.y+0.5,61.6,46]')
B+=('truhe=(async()=>{const A=await import("/v2/js/assets.js"),T=await import("three"),g=new T.Group(),y=L.island.y;[0,-1.95].forEach((w,i)=>{const t=new T.Group(),b=A.instantiate("Truhe_Korpus"),d=A.instantiate("Truhe_Deckel");d.position.set(0,.4,-.28);d.rotation.x=w;t.add(b,d);t.scale.setScalar(1.08);t.position.set(i*1.5-1.5,y,40);g.add(t)});["Trank","Zauberrolle","KeyGold","Muenze"].forEach((n,i)=>{const o=A.instantiate(n);if(n==="Muenze")o.scale.setScalar(.3);o.position.set(.95+i*.42,y+.3,40.3);g.add(o)});__g.scene.add(g);return [.3,y+1.35,42.6,.25,y+.35,40,50]})()')
# Wechsel der Ebenen: 5 -> 1 -> 4 -> 5; Dreiecke der zweiten 5 müssen denen der ersten entsprechen
W5='(async()=>{const g=__g,T=await import("three"),o={};const mess=(n,p)=>{const c=new T.PerspectiveCamera(70,1.6,.05,600);c.position.set(...p.slice(0,3));c.lookAt(...p.slice(3));c.updateMatrixWorld();for(let k=0;k<3;k++)WW.world.update(.05,20+k*.05,c.position,null,[]);g.renderer.setRenderTarget(null);g.renderer.render(g.scene,c);o[n]=[g.renderer.info.render.triangles,g.renderer.info.render.calls,g.renderer.info.memory.geometries,g.renderer.info.memory.textures]};const b5=[0,1.65,23,0,4,-6];WW.world.reset();mess("5a",b5);let nr=0,nz=0;for(const e of [1,4,5,5,5]){WW.world.dispose?.();g.scene.remove(WW.world.group);await g.loadLevel(e);globalThis.WW=g.buildLevel(e,7+(++nz));WW.world.group.visible=true;const H=WW.layout.heightAt,s=WW.layout.start||{x:0,z:0};mess(e+(e===5?"bcd"[nr++]:""),e===5?b5:[s.x,H(s.x,s.z)+1.65,s.z,0,H(0,0)+1.5,0])}return o})()'
case $1 in
 pc) MAX=900 ZEIT=30 SEEDS=7 ZAEHL=z5.json JS="$W5" node tools/stage5.cjs rw_5 e5 5 "x=1" "${B[@]}";;
 quest) MAX=900 ZEIT=30 SEEDS=7 JS="$W5" node tools/stage5.cjs rw_5 q5 5 "leicht=1" "${B[@]}";;
 kurz) MAX=900 ZEIT=30 SEEDS=7 node tools/stage5.cjs rw_5 ${3:-k5} 5 "$2" "${B[0]}" "${B[1]}" "${B[3]}" "${B[4]}" "${B[8]}" "${B[13]}" "${B[16]}" "${B[21]}";;
 fern) MAX=900 ZEIT=30 SEEDS=7 FERN="$4" JS='(async()=>{const {lib}=await import("/v2/js/assets.js"),o=[];let z=0,neu=0;for(const n in lib){const e=lib[n];if(!n.startsWith("GT_")||/_(mittel|fern)$/.test(n))continue;for(const k of ["_mittel","_fern"])for(const p of lib[n+k]?.parts||[]){z++;const q=e.parts.find(x=>x.mat===p.mat);if(!q||!q.stufen?.[k==="_fern"?1:0])o.push(n+k+" "+p.mat.name)}for(const p of e.parts)if(p.geo.index?.count===3)neu++}return {fernteile:z,platzhalter:neu,fehlt:o}})()' node tools/stage5.cjs rw_5 ${3:-n5} 5 "$2" "${B[5]}" "${B[6]}" "${B[7]}" "${B[9]}" "${B[11]}" "${B[13]}" "${B[19]}" "${B[21]}" 'dach=[0,3.2,31,-19,12,-29,40]' 'turm=[8,3.4,41,17,9,34,60]' 'kette=[14,2.4,-12,26,17,-29,50]' 'ei=[6.2,L.ledge.y+1.7,62.6,9.6,L.ledge.y+1.1,58.6,55]';;
 kampf) SKIP=60 MAX=1200 ZEIT=15000 N=11 node tools/kampf5.cjs rw_5 kf "x=1" 5 imp:1.2,hound:1.3,brute:1.7,spitter:5,watcher:5;;
 kampfq) SKIP=60 MAX=1200 ZEIT=12000 N=9 node tools/kampf5.cjs rw_5 kq "leicht=1" 5 imp:1.2,hound:1.3,brute:1.7,spitter:5,watcher:5;;
 sieg) SKIP=60 MAX=1500 node tools/sieg5.cjs rw_5 ${3:-sg} "${2:-x=1}" 5 x;;
 probe) printf '%s\n' "${B[@]}" | cut -c1-90;;
esac
