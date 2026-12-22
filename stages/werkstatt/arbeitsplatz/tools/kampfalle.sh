#!/bin/bash
# kampfalle.sh <wurzel> <prefix> – Kämpfe der Ebenen 2–5, PC und Quest
cd /tmp/claude-0/s/770833075347/scratchpad; R=$1 P=$2; L=tools/schwer.sh
for q in q:leicht=1 p:x=1; do k=${q%%:*} v=${q#*:}
 VOR=1 SKIP=4 MAX=170 ZEIT=6000 N=3 $L bild node tools/kampf1.cjs $R ${P}2$k $v 2 frostwolf:3.2,frostritter:3,eisskorpion:3,schneegeist:5,frostriese:5,koloss:6 > outh/${P}2$k.log 2>&1 &
 VOR=1 SKIP=4 MAX=170 ZEIT=6000 N=3 $L bild node tools/kampf1.cjs $R ${P}3$k $v 3 kumpel:3,geist:6,fledermaus:3,skorpion:3,mimic:3,waechter:5 > outh/${P}3$k.log 2>&1 &
 VOR=1 SKIP=4 MAX=170 ZEIT=6000 N=3 $L bild node tools/kampf1.cjs $R ${P}4$k $v 4 mumie:3,sandskorpion:3,wuestenkobra:4,schakal:3,grabgeist:4.5,grabwaechter:4 > outh/${P}4$k.log 2>&1 &
 VOR=1 SKIP=60 MAX=170 ZEIT=6000 N=3 $L bild node tools/kampf5.cjs $R ${P}5$k $v 5 imp:1.2,hound:1.3,brute:1.7,spitter:5,watcher:5 > outh/${P}5$k.log 2>&1 &
done; wait
