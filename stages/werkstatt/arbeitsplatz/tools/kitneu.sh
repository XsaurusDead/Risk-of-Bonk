#!/bin/bash
# kitneu.sh <Nr> – Kit bauen, packen, Fernstufen rechnen, in die Spielkopie legen (läuft unter der Bausperre)
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh $1; cd /home/user/Risk-of-Bonk/stages/werkstatt
python3 bauen.py $M --stufen --kit 2>&1 | grep -v "Warning\|  D = " > $BAU/objekte.log; tail -1 $BAU/objekte.log; grep -i "fehler\|error" $BAU/objekte.log
mkdir -p $BAU/pack; cp $BAU/kit/$K*.glb $BAU/pack/ || exit 1; T=$RW/tools/assets
node $T/glb_pack.mjs $BAU/pack/$K.glb & node $T/glb_pack.mjs $BAU/pack/${K}_mobil.glb; wait
node $T/stufen.mjs $BAU/pack/${K}_fern.bin $BAU/pack/$K.glb & node $T/stufen.mjs $BAU/pack/${K}_mobil_fern.bin $BAU/pack/${K}_mobil.glb 0.45 0.015 0.15 0.05; wait
cp $BAU/pack/$K*.glb $BAU/pack/$K*.bin $RW/v2/assets/; ls -la $RW/v2/assets/$K* | awk '{print $5,$9}'
