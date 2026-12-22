#!/bin/bash
# kurze Wasserfilme: Teich (Steg entlang), Oase
cd /tmp/claude-0/s/770833075347/scratchpad; export W=960 HH=540 MAX=1500
SEEDS=7 BILDER=120 tools/schwer.sh bild node tools/wfilm.cjs rw3 teich 1 '' \
 '(()=>{const p=L.pond,s=L.steg;return (k)=>{const a=s.a+.95-.35*k,d=s.ufer(s.a+.75)+.2,x=p.x+Math.cos(a)*d,z=p.z+Math.sin(a)*d;return [x,s.y+1.25,z,s.x*.45+p.x*.55,s.y-.2,s.z*.45+p.z*.55,62]}})()' > outh/film1.log 2>&1
ffmpeg -y -loglevel error -framerate 24 -i film/teich/%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 zwischen/Teich_bewegt.mp4; tail -n 2 outh/film1.log; ls -la zwischen/Teich_bewegt.mp4
