#!/bin/bash
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 2; cd $S; bash bau2/skripte/zeig2.sh "$@" 2>&1 | grep -v "GPU stall" | tail -6
