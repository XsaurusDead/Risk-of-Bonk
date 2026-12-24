#!/bin/bash
# fernprobe.sh <Marke> <q|p> <Anteil> <Fehler> – Fernstufen bauen, beide Stufen abbilden (ENV GU GF SCHUTZ)
S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; export MESHOPT=$S/mopt/node_modules/meshoptimizer; k=rw_w/v2/assets/mondschloss$([ $2 = q ] && echo _mobil).glb
echo "$1 $(node rw_w/tools/assets/fernstufen.mjs treu/fp_$1.bin $3 $4 $k | tail -1)"; for i in 0 1; do node tools/fernkit.mjs $k treu/fp_$1.bin $i pcp/P$1_$i.glb > /dev/null; bash tools/treubild.sh MO fp$1_$i zus/P$1_$i; done
