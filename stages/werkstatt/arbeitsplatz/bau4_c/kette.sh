#!/bin/bash
# wartet auf den eigenen Bau (PID $1), danach die beiden großen Browserbögen nacheinander
cd /tmp/claude-0/s/770833075347/scratchpad/bau4_c
while kill -0 $1 2>/dev/null; do sleep 3; done
grep -c "KB" bau45.log
N=$(tr , ' ' < namen.txt); a=""; b=""; for n in $N; do a="$a $n:pc"; b="$b $n:q"; done
./bild.sh c_alle_pc 9 300 270 $a; ./bild.sh c_alle_q 9 300 270 $b
