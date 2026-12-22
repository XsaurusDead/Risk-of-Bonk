#!/bin/bash
# KZ=imp k5.sh Name[,Name] [--schnell] – Stage 5: Kreaturen bauen in den eigenen Bauordner; danach  KZ=imp w5.sh / f5.sh  zum Ansehen
cd /tmp/claude-0/s/770833075347/scratchpad; source tools/st.sh 5; Q=$M; [ -n "$KZ" ] && export BAU=$S/bau5_$KZ B=$S/bau5_$KZ && Q=$(tools/helfer5.sh $KZ); export P M B BAU MESHOPT S
cd /home/user/Risk-of-Bonk/stages/werkstatt && $S/tools/schwer.sh probe python3 wesenbau.py $Q "$@" | cut -c1-400
