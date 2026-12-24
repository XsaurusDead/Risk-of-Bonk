#!/bin/bash
# treurund.sh "<PFX> …" "<Marke …>" – Fassungen mit verschiedenen Einstellungen bauen und abbilden
S=/tmp/claude-0/s/770833075347/scratchpad; cd $S; J=()
M="$2"; for X in $1; do for a in "q1e q 1 .06 .1 .4" "q1f q 1 .06 .05 .3" "q4e q 1.4 .06 .1 .4" "q4f q 1.4 .02 .05 .3" "q2e q 2 .03 .1 .4" "q2f q 2 .01 .05 .3" "q6f q 4 .008 .05 .3" "q7f q 6 .006 .05 .3" "p1e pc 1 .03 .1 .4" "p1f pc 1 .03 .05 .3" "p3e pc 1.3 .02 .1 .4" "p3f pc 1.3 .008 .05 .3" "p5f pc 1.6 .005 .05 .3" "p9f pc 2.6 .004 .05 .3"; do set -- $a; [[ -z "$M" || " $M " == *" $1 "* ]] && J+=("$X $2 $3 $4 $5 $6 $1"); done; done
printf '%s\n' "${J[@]}" | xargs -P 3 -L 1 bash tools/treutest.sh
