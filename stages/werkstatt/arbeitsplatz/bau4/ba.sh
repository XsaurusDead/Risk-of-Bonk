#!/bin/bash
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 4; export PYTHONDONTWRITEBYTECODE=1; cd /home/user/Risk-of-Bonk/stages/werkstatt; $S/tools/schwer.sh probe python3 bauen.py $S/bau4/mein_a "$@" 2>&1 | grep -v "Warning\|  D = "
