#!/bin/bash
# kit5.sh [ohne=natur] – nur die Spielfassungen (ohne voll) bauen, packen, in rw_5 legen
cd /tmp/claude-0/s/770833075347/scratchpad; source tools/st.sh 5; Z=$S/st5_haupt; rm -rf $Z/Quelle; mkdir -p $Z/Quelle; for d in Texturen Modelle; do ln -sfn $M/$d $Z/$d; done
for f in $M/Quelle/*.py; do n=$(basename $f); [ "$1" = "ohne=natur" ] && [ $n = m_natur.py ] && continue; ln -sfn $f $Z/Quelle/$n; done; ln -sfn $M/Quelle/alt $Z/Quelle/alt
cd /home/user/Risk-of-Bonk/stages/werkstatt; python3 bauen.py $Z --stufen --kit --nur=pc,pcm,pcf,q,qm,qf 2>&1 | grep -v "Warning\|  D = " > $BAU/objekte.log; tail -1 $BAU/objekte.log; grep -i "fehler\|error" $BAU/objekte.log
mkdir -p $BAU/pack; cp $BAU/kit/$K*.glb $BAU/pack/ || exit 1; T=$RW/tools/assets
node $T/glb_pack.mjs $BAU/pack/$K.glb & node $T/glb_pack.mjs $BAU/pack/${K}_mobil.glb; wait
node $T/stufen.mjs $BAU/pack/${K}_fern.bin $BAU/pack/$K.glb & node $T/stufen.mjs $BAU/pack/${K}_mobil_fern.bin $BAU/pack/${K}_mobil.glb 0.45 0.015 0.15 0.05; wait
cp $BAU/pack/$K*.glb $BAU/pack/$K*.bin $RW/v2/assets/; mkdir -p $RW/v2/assets/$K; for n in Boden Boden_Relief Fels Lavafeld; do cp $M/Texturen/GT_$n.jpg $RW/v2/assets/$K/; done; ls -la $RW/v2/assets/$K* | awk '{print $5,$9}'; date
