#!/bin/bash
# treutest.sh <PFX> <pc|q> <Faktor> <maxFehler> <GN> <GF> <Marke> [GU] – Bausteine aus dem Vollen neu verschlanken und abbilden (treu/t_<Marke>_<PFX>)
S=/tmp/claude-0/s/770833075347/scratchpad; X=$1; [ $2 = q ] && SCHUTZ=${SQ:-0} || SCHUTZ=${SP:-0}; export SCHUTZ MESHOPT=$S/mopt/node_modules/meshoptimizer PFX=$X GN=$5 FARBE=$6 GU=${8:-.03}; cd $S/rw_w
python3 $S/tools/treubau.py $X $S/treu/$7_$X.li $2 $3 $4; node --max-old-space-size=3000 tools/assets/ks_t.mjs $S/pcp/V_$X.glb $S/pcp/T_$7_$X.glb $(cat $S/treu/$7_$X.li) > $S/treu/$7_$X.log || exit 1
node $S/tools/treue.cjs $S/rw_w $X $S/treu/t_$7_$X $S/treu/${X}_kisten.json zus/T_$7_$X > /dev/null
