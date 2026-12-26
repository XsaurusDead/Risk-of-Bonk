#!/bin/bash
# pruef3.sh <nr>: alle drei Fassungen gleichzeitig pruefen
cd /tmp/reelwerkstatt/n51;for p in i t y;do ../tr/v/bin/python pruef.py ${1}_$p & done;wait
