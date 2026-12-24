#!/bin/bash
# mo_fern.sh – Himmelsglobus ins Hauptkit, Fernstufen beider Schlosskits
S=/tmp/claude-0/s/770833075347/scratchpad; export MESHOPT=$S/mopt/node_modules/meshoptimizer; cd $S/rw_w; A=v2/assets
f(){ python3 $S/tools/glbn.py $A/$1.glb | grep -q Himmelsglobus || node tools/assets/kit_dazu.mjs $A/$1.glb $S/mo_alt/mondschloss_extra.glb MO_Himmelsglobus | tail -1; k=$1; shift; node tools/assets/fernstufen.mjs $A/${k}_fern.bin $@ $A/$k.glb | tail -1; }
f mondschloss ${PCF:-.10 .015} & f mondschloss_mobil ${QF:-.15 .045} & wait; ls -la $A/mondschloss*
