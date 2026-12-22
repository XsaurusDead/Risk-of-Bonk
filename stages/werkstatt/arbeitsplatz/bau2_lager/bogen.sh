# ein großer Bogen, sobald der Neubau fertig ist
S=/tmp/claude-0/s/770833075347/scratchpad; L=$S/bau2_lager; source $S/bau2/skripte/helfer.sh lager; cd $S
tools/schwer.sh bild node tools/wiese.cjs $L/bogen.json outh/rk_lager_bogen.png 8 300 280 2>&1 | grep -v "GPU stall" > $L/bogen.log
