#!/bin/bash
# natur5.sh: wie b5.sh mit KZ=natur, aber über die Sperre „probe“
cd /tmp/claude-0/s/770833075347/scratchpad; source tools/st.sh 5; export BAU=$S/bau5_natur B=$S/bau5_natur PYTHONDONTWRITEBYTECODE=1; Q=$(tools/helfer5.sh natur); export P M B BAU MESHOPT S
[ "$1" != - ] && ( cd /home/user/Risk-of-Bonk/stages/werkstatt && $S/tools/schwer.sh probe python3 bauen.py $Q "$1" --stufen ) | cut -c1-230; shift
[ $# -gt 3 ] && tools/schwer.sh bild tools/zeig.sh "$@" | tail -1
