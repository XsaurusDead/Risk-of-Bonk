#!/bin/bash
# Bogen der neuen Fernstufen neben der nahen Fassung, dazu Thron von hinten
S=/tmp/claude-0/s/770833075347/scratchpad; source $S/bau2/skripte/helfer.sh burg
until grep -q "^ENDE" $BAU/log16; do sleep 3; done
A=(); for n in Turm Mauerturm Tuermchen Mauer Pfosten Gelaender Saeule SaeuleBruch Bogen Statue Brunnen Tor Bergfried; do A+=("$n:q" "$n:qf" "$n:pcf"); done
hbild fern2 6 340 340 "${A[@]}" 'Thron:q@dir=[-0.4,0.2,-1]' 'Thron:qf' 'Hof:qf@dir=[0.2,0.6,0.4];floor=false' 'Turm:qf@dir=[-0.5,0.2,-1]' 'Tor:qf@dir=[-0.5,0.3,-1]' 'Bergfried:qf@dir=[-0.5,0.3,-1]'
hbild nah2 3 560 480 'Bergfried:q' 'Tor:pc' 'Turm:pc@ziel=[0,9.5,0];zoom=2;dir=[0.4,0,1]'
echo Bilder fertig
