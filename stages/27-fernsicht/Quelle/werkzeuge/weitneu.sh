#!/bin/bash
# weitneu.sh <PFX> <kit> <D> <Lambda> – dritte Stufe wählen und in die Spielkopie legen
S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; python3 tools/weitwahl.py $1 $3 $4 x; for z in "" _plus; do node tools/weitmisch.mjs fv/w$T$1 "$z" treu/$1.${T:-q}weit rw_w/v2/assets/$2${M-_mobil}${z}_fern.bin; done
