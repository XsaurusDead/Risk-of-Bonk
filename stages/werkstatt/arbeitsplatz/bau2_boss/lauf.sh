#!/bin/bash
# lauf.sh Name [Optionen] : ein Modell bauen, Protokoll nach $BAU/lauf_<Name>.log
source /tmp/claude-0/s/770833075347/scratchpad/bau2/skripte/helfer.sh boss
date > $BAU/lauf_$1.log; hwesen "$@" >> $BAU/lauf_$1.log 2>&1; date >> $BAU/lauf_$1.log
