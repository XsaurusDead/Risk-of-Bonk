#!/bin/bash
# pruefalle.sh <wurzel> <prefix> – Ansichten der Ebenen 2–5 auf PC und Quest
cd /tmp/claude-0/s/770833075347/scratchpad; R=$1 P=$2; L=tools/schwer.sh
for q in p:x=1 q:leicht=1; do k=${q%%:*} v=${q#*:}
 SCH="env VOR=1 MAX=170 $L bild" MAX=170 bau2/skripte/blick2.sh $R ${P}2$k 7 $v start tor hof lager hoehle see mine > outh/${P}2$k.log 2>&1 &
 VOR=1 $L bild env MAX=170 NUR=start,winde,geode,bohrer,halle,moebel1,bruecke bau3/sk/s3.sh $R ${P}3$k 7 $v > outh/${P}3$k.log 2>&1 &
 VOR=1 $L bild env MAX=170 NUR=start,pyramide,tor,halle,oase,gruft,lager bau4/s4.sh $R ${P}4$k 7 $v > outh/${P}4$k.log 2>&1 &
 VOR=1 $L bild env MAX=170 BL="start gang muendung schmiede insel platt thron" tools/s5.sh $R ${P}5$k 7 $v > outh/${P}5$k.log 2>&1 &
done; wait
