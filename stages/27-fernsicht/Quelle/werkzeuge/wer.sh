#!/bin/bash
# wer.sh <Kopie> <Ebene> <query> "x,z,w" – welche Bausteine in diesem Blick wie viele Dreiecke bringen (gesamt/nah/Stufe1/2/3/Stück)
S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; IFS=, read -r x z w <<< "$4"
WER=1 MAX=250 W=480 HH=300 timeout 280 node tools/szene.cjs $1 wer_$2 "$3" $2 "P@8=$(sed "s/X0/($x)/g;s/Z0/($z)/g;s/W0/($w)/g" tools/wer.js)" 2>&1 | grep "gesamt\|Fehler\|rror"
