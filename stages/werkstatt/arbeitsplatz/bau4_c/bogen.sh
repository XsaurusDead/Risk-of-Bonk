#!/bin/bash
# läuft mit einem Bildplatz: beide großen Bögen (pc, q) nacheinander, nur vorhandene Stufen
cd /tmp/claude-0/s/770833075347/scratchpad
for s in pc q; do a=""; for n in $(tr , ' ' < bau4_c/namen.txt); do [ -f bau4_c/stufen/DG_${n}_$s.glb ] && a="$a $n:$s"; done; bash bau4/zeig.sh c_alle_$s 9 320 290 $a; done
