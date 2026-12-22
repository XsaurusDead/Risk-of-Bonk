#!/bin/bash
# wesenkopie.sh – fertige Kreaturen aus den Bauordnern in die Spielkopie und in das Paket legen
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 3; Z=$RW/v2/assets/erzherz; P=$RW/tools/assets/glb_pack.mjs
for f in $S/bau3_a1/kreaturen/*.glb $S/bau3_a2/kreaturen/*.glb; do n=$(basename $f .glb); case $n in *Quest) z=${n%Quest}_mobil;; *) z=$n;; esac; [ $f -nt $Z/$z.glb ] && cp $f $Z/$z.glb && node $P $Z/$z.glb | cut -c1-90; done
ls $Z/*.glb | wc -l; du -ch $Z/*_mobil.glb | tail -1; du -ch $Z/*.glb | tail -1
