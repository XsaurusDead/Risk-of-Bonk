#!/bin/bash
# treubild.sh <PFX> <Bildname> <variante> – ein Raster abbilden
S=/tmp/claude-0/s/770833075347/scratchpad; node $S/tools/treue.cjs $S/rw_w $1 $S/treu/$2 $S/treu/$1_kisten.json "$3" > /dev/null
