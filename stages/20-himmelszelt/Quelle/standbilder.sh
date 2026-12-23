#!/bin/bash
# hfilm.sh <Spielkopie> <Bilder je Szene (1 = Standbild)> <Szene …> : Schwenks durch Himmel und Wetter, zwei Szenen gleichzeitig; Ergebnis outh/hf/<Kopie>_<Szene>.(mp4|jpg)
cd /tmp/claude-0/s/770833075347/scratchpad/tools; mkdir -p ../outh/hf; K=$1; N=$2; shift 2; export MAX=${MAX:-420} W=${W:-1280} HH=${HH:-720}
V='const h=g.rig.headPos().clone(), L=g.G.view?.L, Z=(await import("./js/stimmungen.js").catch(()=>({}))).ZELT||{}; const schwenk=(x,z,dy,y0,y1,p0,p1,fov=75)=>{ seh(x,z,y0,p0,fov,dy); let n=0; const N='$N'; window.KAMERA=()=>{ const k=N>1?Math.min(n++/(N-1),1):0.5, e=k*k*(3-2*k)*0.6+k*0.4, y=y0+(y1-y0)*e, p=p0+(p1-p0)*e, c=g.rig.headPos(); return kam(c.x,c.y+dy,c.z,c.x+Math.sin(y)*Math.cos(p),c.y+dy+Math.sin(p),c.z+Math.cos(y)*Math.cos(p),fov); }; };'
eins(){ local s=$1 e q js vor=30 nach=""; case $s in
 tag) e=1 q=var=tag js='schwenk(0,12,1.6,3.0,4.0,0.30,0.38);' ;;
 herbst) e=1 q=var=herbst js='schwenk(0,12,1.6,3.3,4.3,0.20,0.28);' ;;
 nacht) e=1 q=var=nacht js='schwenk(0,12,1.6,1.9,2.9,0.26,0.36);' ;;
 gewitter) e=1 q=var=gewitter js='schwenk(0,12,1.6,0.15,0.75,0.26,0.32); const B=(g.G.world||g.WORLDS[1].world).mood?.blitze; if(B?.schlag&&'$N'>1){ const b=(x,z,x0,z0)=>{ B.schlag(new T3.Vector3(x0,135,z0),new T3.Vector3(x,0,z)); const c=g.rig.headPos(); B.dir?.[0]?.set?.(x0-c.x,135,z0-c.z).normalize(); }; const k0=KAMERA; let m=0; window.KAMERA=()=>{ m++; if(m===16) b(30,75,20,85); if(m===46) b(70,90,80,105); return k0(); }; }' ;;
 frosttag) e=2 q=var=frosttag js='schwenk(h.x+Math.sin(3.9)*28,h.z+Math.cos(3.9)*28,1.6,-0.1,0.9,0.36,0.46);' ;;
 polarnacht) e=2 q=var=polarnacht js='schwenk(h.x,h.z,1.6,2.9,3.9,0.30,0.38);' ;;
 finsternis) e=2 q=var=finsternis js='schwenk(h.x+Math.sin(3.9)*28,h.z+Math.cos(3.9)*28,1.6,-0.1,0.8,0.36,0.44);' ;;
 schneesturm) e=2 q=var=schneesturm js='schwenk(h.x,h.z,1.6,3.0,3.8,0.10,0.16);' ;;
 nebel) e=3 q=var=nebel js='const n=L.nodes[3]; schwenk(n.x,n.z,0.6,1.3,1.8,-0.14,-0.10,80);' ;;
 sandsturm) e=4 q=var=sandsturm js='schwenk(L.oasis.x+22,L.oasis.z+6,1.6,0.1,0.9,0.12,0.20);' ;;
 sternenhoehle) e=4 q=var=sternenhoehle js='schwenk(h.x,h.z,1.6,2.0,3.0,0.40,0.55);' ;;
 glutsand) e=4 q=var=glutsand js='schwenk(h.x,h.z,1.6,2.0,2.9,0.30,0.40);' ;;
 thron) e=5 q=x=1 js='schwenk(0,40,1.6,2.8,3.4,0.16,0.26);' ;;
 todesnebel) e=1 q=var=tag vor=50 js='Object.defineProperty(g.G.view,"fogR",{get:()=>42,set(){}}); const F=L.fog; schwenk(F.x+6,F.z+14,1.6,0.1,0.9,0.16,0.22);' ;;
 kuppel) e=0 q=x=1 js='const c=h; schwenk(c.x,c.z,0.4,-0.5,0.5,0.75,0.95,80);' ;;
 esac; local art="b@$vor="; local film="*f@$N="; [ $N = 1 ] && film="f@1="; rm -f ../outh/zs/hf_${K}_${s}_*.jpg
 node szene.cjs $K hf_${K}_$s "$q" $e "@$vor=$V $js" "$film" 2>&1 | grep -A5 Fehler | cut -c1-400 | sed "s/^/$s /"
 if [ $N = 1 ]; then cp ../outh/zs/hf_${K}_${s}_0.jpg ../outh/hf/${K}_$s.jpg; else ffmpeg -y -loglevel error -framerate 30 -i ../outh/zs/hf_${K}_${s}_%d.jpg -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p ../outh/hf/${K}_$s.mp4; fi; }
while [ $# -gt 0 ]; do eins $1 & shift; [ $# -gt 0 ] && { eins $1 & shift; }; wait; done
