#!/bin/bash
# eins.sh – Ebene 1 vorher und nach dem Einbau (vorher Ebene 3 geladen), dazu Ebene 3 ohne die neuen Dateien
cd /tmp/claude-0/s/770833075347/scratchpad; B=$PWD/bau3
V=( "a=(()=>{const s=L.start||{x:0,z:0},h=H(s.x,s.z)+1.7;return [s.x,h,s.z,s.x+10,h-.4,s.z-10]})()" "b=(()=>{const s=L.start||{x:0,z:0},h=H(s.x,s.z)+1.7;return [s.x,h,s.z,s.x-10,h-.4,s.z-10]})()" "c=(()=>{const s=L.start||{x:0,z:0},h=H(s.x,s.z)+1.7;return [s.x,h,s.z,s.x,h-.4,s.z+10]})()" )
MAX=400 SEEDS=7 node $B/sk/blick3.cjs bau3/basis l1alt 1 'x=1;leicht=1' "${V[@]}" > $B/l1alt.log 2>&1

NUR=start,winde,geode,halle MAX=400 $B/sk/b3.sh bau3/ohne ohne 7 'x=1;leicht=1' > $B/ohne.log 2>&1
cat $B/l1alt.log $B/l1neu.log $B/ohne.log
