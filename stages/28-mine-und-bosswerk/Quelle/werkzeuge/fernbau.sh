#!/bin/bash
# fernbau.sh <kit> <a1 f1 a2 f2> <zwischen Anteil Fehler> [weit: Anteil Fehler Rest] – Fernstufen eines Zusatzkits (KLUMPEN aus der Umgebung)
S=/tmp/claude-0/s/770833075347/scratchpad; export MESHOPT=$S/mopt/node_modules/meshoptimizer; cd $S/rw_w; A=v2/assets; k=$1; shift
a=$(node tools/assets/stufen.mjs $A/${k}_fern.bin $A/$k.glb $1 $2 $3 $4 | tail -1); b=$(node tools/assets/zwischenstufe.mjs $A/${k}_fern.bin $A/$k.glb $5 $6 | tail -1); [ -n "$7" ] && c=$(node tools/assets/weitstufe.mjs $A/${k}_fern.bin $A/$k.glb $7 $8 $9 | tail -1); echo "$k | $a | $b | $c" | cut -c1-420
