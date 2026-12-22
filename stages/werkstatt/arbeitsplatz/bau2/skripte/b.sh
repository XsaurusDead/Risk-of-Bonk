#!/bin/bash
# b.sh 'Name,Glob*' – Objekte der Reifkrone bauen (volle Dateien und Stufen)
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 2; export PYTHONDONTWRITEBYTECODE=1; cd /home/user/Risk-of-Bonk/stages/werkstatt && $S/tools/schwer.sh bau python3 bauen.py $M "$1" --stufen ${@:2}
