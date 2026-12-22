#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad; export W=1100 H=700 VOR=1
(tools/w1v.sh rw3 n7 7 '' > outh/n7.log 2>&1; tools/w4.sh rw3 n4 6 '' > outh/n4.log 2>&1; tools/w4.sh rw3 q4 6 'leicht' > outh/q4.log 2>&1) &
(tools/w2.sh rw3 n5 5 '' > outh/n5.log 2>&1; tools/w2.sh rw3 q5 5 'leicht' > outh/q5.log 2>&1; tools/w1v.sh rw3 q2 2 'leicht' > outh/q2.log 2>&1; tools/w1v.sh rw3 n2 2 '' > outh/n2.log 2>&1) & wait
grep "Fehler\|rror\|calls" outh/{n7,n4,q4,n5,q5,q2,n2}.log
