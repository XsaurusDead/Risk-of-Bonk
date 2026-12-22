#!/bin/bash
# fxkopie.sh – Effekte packen und in die Spielkopie legen
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 3
for d in $M/v2/assets/spells/eh*/; do n=$(basename $d); mkdir -p $RW/v2/assets/spells/$n; cp $d/$n.* $RW/v2/assets/spells/$n/; done
cp $M/v2/assets/spells/erzherz.json $RW/v2/assets/spells/ 2>/dev/null
node $RW/tools/assets/glb_pack.mjs $RW/v2/assets/spells/eh*/*.glb | tail -1; du -ch $RW/v2/assets/spells/eh* | tail -1
