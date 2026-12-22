#!/bin/bash
# kit3.sh – Kit aus dem Vorrat (vorrat.py), ohne die vollen Fassungen, packen und in die Spielkopie legen
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 3; cd $M/../werkstatt
python3 $B/sk/vorrat.py $M --kit 2>&1 | grep -v "Warning\|  D = " > $B/objekte.log; tail -4 $B/objekte.log; grep -i "fehler\|error" $B/objekte.log
mkdir -p $B/pack; cp $B/kit/$K*.glb $B/pack/ || exit 1; T=$RW/tools/assets
node $T/glb_pack.mjs $B/pack/$K.glb & node $T/glb_pack.mjs $B/pack/${K}_mobil.glb; wait
node $T/stufen.mjs $B/pack/${K}_fern.bin $B/pack/$K.glb & node $T/stufen.mjs $B/pack/${K}_mobil_fern.bin $B/pack/${K}_mobil.glb 0.45 0.015 0.15 0.05; wait
cp $B/pack/$K*.glb $B/pack/$K*.bin $RW/v2/assets/; ls -la $RW/v2/assets/$K* | awk '{print $5,$9}'; date
