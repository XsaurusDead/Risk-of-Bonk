#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad; export W=1100 H=700
tools/w1v.sh rwv v7 7 '' > outh/v7.log 2>&1; tools/w1v.sh rwv v2 2 '' > outh/v2.log 2>&1; tools/w2.sh rwv v5 5 '' > outh/v5.log 2>&1; tools/w4.sh rwv v4 6 '' > outh/v4.log 2>&1; tools/w1v.sh rwv vq 7 'leicht' > outh/vq.log 2>&1
grep -h "calls\|Fehler" outh/v[7254q].log
