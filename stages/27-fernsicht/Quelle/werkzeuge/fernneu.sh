#!/bin/bash
# fernneu.sh <PFX> <kit> <q|p> <D1> <D2> <Lambda> – auswählen, mischen, in die Spielkopie legen, Bilder nX0/nX1 zur Kontrolle
S=/tmp/claude-0/s/770833075347/scratchpad; export MESHOPT=$S/mopt/node_modules/meshoptimizer; X=$1 k=$2 t=$3; cd $S; A=rw_w/v2/assets; m=""; [ $t = q ] && m=_mobil
python3 tools/fernwahl.py $X $t $4 $5 $6 x; for z in "" _plus; do node tools/fernmisch.mjs $A/$k$m$z.glb fv/$t$X/A$z.bin fv/$t$X "$z" treu/$X.${t}fern fv/neu_$t$X$z.bin; cp fv/neu_$t$X$z.bin $A/$k$m${z}_fern.bin; for st in 0 1; do node tools/fernkit.mjs $A/$k$m$z.glb $A/$k$m${z}_fern.bin $st pcp/fv_$t${X}N$st$z.glb >/dev/null; done; done; for st in 0 1; do bash treu/fvb.sh $t $X N $st & done; wait
