#!/bin/bash
cd /tmp/claude-0/s/770833075347/scratchpad
V='start=(()=>{const s=L.start;return [s.x,H(s.x,s.z)+1.65,s.z,0,H(0,0)+3,0]})()'; W='mitte=[6,H(6,14)+1.65,14,0,H(0,0)+2,0]'
for r in rw_4 rw_3; do SEEDS=7 MAX=150 node tools/stage.cjs $r e1$r 1 'x=1' "$V" "$W"; done
