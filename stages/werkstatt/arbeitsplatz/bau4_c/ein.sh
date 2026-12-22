#!/bin/bash
# prüft die Dateien in neu/ und legt sie dann in Quelle ab
Q=/home/user/Risk-of-Bonk/stages/4-duenenglanz/Quelle; N=/tmp/claude-0/s/770833075347/scratchpad/bau4_c/neu; export PYTHONDONTWRITEBYTECODE=1
L=/tmp/claude-0/s/770833075347/scratchpad/bau4_c/letzter
for f in "$@"; do cmp -s $Q/$f.py $L/$f.py || { echo "NICHT übernommen: $f wurde in Quelle von anderer Hand geändert, erst zusammenführen"; continue; }; (cd $N && python3 -c "
import sys; sys.path[:0]=['$N','/home/user/Risk-of-Bonk/stages/werkstatt','$Q']
import stage, bau, asset, teile, ding, $f; print('$f ok', len(teile.REG))") && cp $N/$f.py $Q/.$f.tmp && mv $Q/.$f.tmp $Q/$f.py && cp $N/$f.py $L/$f.py || echo "NICHT übernommen: $f"; done
