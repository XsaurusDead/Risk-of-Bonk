#!/bin/bash
# musik.sh <nr…>: Musik der Reels nacheinander rechnen, mit niedriger Prioritaet
cd /tmp/reelwerkstatt/n51;for n in "$@";do nice -n 15 ../tr/v/bin/python reels/$n.py ton >out/$n.ton 2>&1||echo "FEHLER $n" >>musik.log;tail -2 out/$n.ton|head -1|cut -c1-170|sed "s/^/$n /" >>musik.log;done;echo MUSIKFERTIG >>musik.log
