#!/bin/bash
# [KZ=natur] b5.sh 'Name,Name*' [bild spalten b h teile…] – Stage 5: Modelle bauen (alle Stufen), danach Kontaktbogen outh/<bild>.png
cd /tmp/claude-0/s/770833075347/scratchpad; source tools/st.sh 5; Q=$M; [ -n "$KZ" ] && export BAU=$S/bau5_$KZ B=$S/bau5_$KZ && Q=$(tools/helfer5.sh $KZ); export P M B BAU MESHOPT S
( cd /home/user/Risk-of-Bonk/stages/werkstatt && $S/tools/schwer.sh probe python3 bauen.py $Q "$1" --stufen ) | cut -c1-230; shift
[ $# -gt 3 ] && tools/schwer.sh bild tools/zeig.sh "$@" | tail -1
