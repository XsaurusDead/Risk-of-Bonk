#!/bin/bash
source /tmp/claude-0/s/770833075347/scratchpad/bau2/skripte/helfer.sh boss; export B=$BAU/klein; cd $S
o=$1; shift; tools/schwer.sh bild "$@" 2>&1 | grep -v "GPU stall" > $BAU/$o.txt; date >> $BAU/$o.txt
