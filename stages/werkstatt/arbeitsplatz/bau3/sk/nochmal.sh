#!/bin/bash
# nochmal.sh <log> <Befehl …> – Browserlauf unter der Sperre, bis zu vier Versuche, falls der Rechner den Browser abbricht
L=$1; shift; for i in 1 2 3 4; do tools/schwer.sh bild "$@" > $L 2>&1; grep -q "crashed\|Timeout\|closed" $L || exit 0; done
