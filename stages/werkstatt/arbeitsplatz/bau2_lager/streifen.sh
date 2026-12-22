S=/tmp/claude-0/s/770833075347/scratchpad; L=$S/bau2_lager; source $S/bau2/skripte/helfer.sh lager
c=""; for t in 0.05 0.15 0.3 0.5 0.8 1.49; do c="$c Minentor:pc@clip=\"Break\";t=$t"; done; for t in 0.05 0.5 0.9 1.3 1.7 2.19; do c="$c Eissperre:pc@clip=\"Open\";t=$t"; done; for t in 0.05 0.25 0.6 0.8 1.0 1.49; do c="$c Truhe:pc@clip=\"Oeffnen\";t=$t"; done; for t in 0.1 1 2 3 5 6; do c="$c Grubenlampe:pc@clip=\"Idle\";t=$t;floor=false"; done
hbild s1 6 320 300 $c > $L/bs1.log 2>&1
