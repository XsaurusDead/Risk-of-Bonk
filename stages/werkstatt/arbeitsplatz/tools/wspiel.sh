#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad; export W=900 HH=560 MAX=400
for e in 1 4 2 3; do s=7; [ $e != 1 ] && s=5; SEED=$s tools/schwer.sh bild node tools/wspiel.cjs rw3 ws$e '' $e > outh/ws$e.log 2>&1; done
tail -n 8 outh/ws[1234].log
