#!/bin/bash
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 4; export PYTHONDONTWRITEBYTECODE=1; cd $S; python3 bau4/kitaus.py || exit 1
mkdir -p $BAU/pack; cp $BAU/kit/$K.glb $BAU/kit/${K}_mobil.glb $BAU/pack/ || exit 1; T=$RW/tools/assets
node $T/glb_pack.mjs $BAU/pack/$K.glb && node $T/glb_pack.mjs $BAU/pack/${K}_mobil.glb
node $T/stufen.mjs $BAU/pack/${K}_fern.bin $BAU/pack/$K.glb && node $T/stufen.mjs $BAU/pack/${K}_mobil_fern.bin $BAU/pack/${K}_mobil.glb 0.45 0.015 0.15 0.05
cp $BAU/pack/$K*.glb $BAU/pack/$K*.bin $RW/v2/assets/; ls -la $RW/v2/assets/$K* | awk '{print $5,$9}'
