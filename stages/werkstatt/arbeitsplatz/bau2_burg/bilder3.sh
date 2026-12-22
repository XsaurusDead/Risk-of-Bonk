#!/bin/bash
# wartet auf den eigenen Bau, dann ein Bogen mit dem Hof und den Quest-Fenstern
S=/tmp/claude-0/s/770833075347/scratchpad; source $S/bau2/skripte/helfer.sh burg
until grep -q "^ENDE" $BAU/log11; do sleep 3; done
hbild hof2 4 560 480 'Hof:pc@dir=[0.2,1,0.4];floor=false' 'Hof:q@dir=[0.2,1,0.4];floor=false' 'Hof:pc@ziel=[4,0.2,8];zoom=3;dir=[0.3,0.35,1];floor=false' 'Hof:q@ziel=[4,0.2,8];zoom=3;dir=[0.3,0.35,1];floor=false' \
 'Tor:q' 'Tor:q@ziel=[-3,9,1];zoom=2;dir=[-0.4,-0.15,1]' 'Turm:q@ziel=[0,9.5,0];zoom=2;dir=[0.4,0,1]' 'Turm:q' \
 'Bergfried:q@ziel=[0,8,4];zoom=1.9;dir=[0.2,0,1]' 'Bergfried:q@dir=[-0.7,0.2,1]' 'Mauer:q' 'Mauerturm:q' \
 'Tor:pcf' 'Bergfried:pcf' 'Turm:pcf' 'Hof:pcf@dir=[0.2,0.6,0.4];floor=false'
echo Bilder fertig
