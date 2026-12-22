#!/bin/bash
# wartet AUSSERHALB der Sperre auf die Effekte und stellt sich dann erst an
cd /tmp/claude-0/s/770833075347/scratchpad; B=$PWD/bau3
while ! grep -q total $B/fx11.log; do sleep 3; done
exec $B/sk/nochmal.sh $B/k6.log node $B/sk/kampf3.cjs rw_3 k6 x=1 3 auf:kumpel,auf:geist,lauer:mimic,ort:Dampfwinde:5@180,kumpel:3,geist:6,fledermaus:3,skorpion:3,waechter:5:1+2+4+5
