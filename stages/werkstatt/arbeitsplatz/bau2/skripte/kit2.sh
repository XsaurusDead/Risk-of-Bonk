#!/bin/bash
# Kit aus dem Zwischenlager setzen, packen, Fernlisten rechnen, in die Spielkopie legen
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 2; S=/tmp/claude-0/s/770833075347/scratchpad; B=$S/bau2; RW=$S/rw_2; K=reifkrone
python3 $B/skripte/lager.py kit || exit 1
mkdir -p $B/pack; cp $B/kit/$K*.glb $B/pack/; T=$RW/tools/assets
node $T/glb_pack.mjs $B/pack/$K.glb; node $T/glb_pack.mjs $B/pack/${K}_mobil.glb
node $T/stufen.mjs $B/pack/${K}_fern.bin $B/pack/$K.glb; node $T/stufen.mjs $B/pack/${K}_mobil_fern.bin $B/pack/${K}_mobil.glb 0.45 0.015 0.15 0.05
cp $B/pack/$K*.glb $B/pack/$K*.bin $RW/v2/assets/
for n in Eissperre Minentor Grubenlampe; do for a in pc: q:_mobil; do f=$B/stufen/RK_${n}_${a%%:*}.glb; z=$RW/v2/assets/reifkrone/$n${a#*:}.glb; [ -f $f ] && python3 $B/skripte/ohnebilder.py $f $z && node $T/glb_pack.mjs $z | cut -c1-110; done; done
ls -la $RW/v2/assets/$K* | awk '{print $5,$9}'; echo kitfertig
