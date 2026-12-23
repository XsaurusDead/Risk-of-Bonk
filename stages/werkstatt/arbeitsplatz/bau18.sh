#!/bin/bash
# bau18.sh <1|3|4|5> …  Hauptkits mit dem heutigen Baukasten neu bauen, ohne die Stage-Ordner anzufassen: Quelle und Texturen sind Verweise, Modelle landen in bau18
export PYTHONPATH=/home/user/Risk-of-Bonk/mondschloss/Quelle:/home/user/Risk-of-Bonk/azgoroth/Quelle PYTHONDONTWRITEBYTECODE=1
for n in "$@"; do source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh $n; A=$M; export M=$S/bau18/w/$K BAU=$S/bau18/b/$K; export B=$BAU; mkdir -p $M/Modelle $BAU/stufen $BAU/kit $BAU/pack; ln -sfn $A/Quelle $M/Quelle; ln -sfn $A/Texturen $M/Texturen
cd /home/user/Risk-of-Bonk/stages/werkstatt; t0=$(date +%s); python3 bauen.py $M --stufen --kit ${NUR} 2>&1 | grep -v "Warning\|  D = " > $BAU/objekte.log; echo "$K $(( $(date +%s)-t0 ))s"; tail -2 $BAU/objekte.log; grep -i "fehler\|error" $BAU/objekte.log | head -5; done
