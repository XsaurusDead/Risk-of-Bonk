#!/bin/bash
export S=/tmp/claude-0/s/770833075347/scratchpad; source $S/tools/st.sh 4; export BAU=$S/bau4_c B=$S/bau4_c PYTHONDONTWRITEBYTECODE=1; cd /home/user/Risk-of-Bonk/stages/werkstatt; $S/tools/schwer.sh probe python3 bauen.py $M "$1" --stufen 2>&1 | grep -v "Warning\|  D = "
