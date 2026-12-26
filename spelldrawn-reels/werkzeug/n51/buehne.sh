#!/bin/bash
# buehne.sh <port> <ebene> <seed> <alter port|-> "<js…>" <liste> <log>: alte Buehne beenden, neue starten, Skripte laden, Warteschlange fahren
P=$1;E=$2;SD=$3;A=$4;J=$5;S=/tmp/reelwerkstatt;cd $S/studio
[ "$A" != - ]&&curl -s -m 5 localhost:$A/quit >/dev/null;sleep 2
NOAA=1 SWIFTSHADER_THREADS=4 SWIFTSHADER_SUSTAINED_THREADS=4 nohup node studio.cjs $P $E $SD - 540 960 >$S/n51/st$P.log 2>&1 &
for i in $(seq 200);do grep -q "Bühne bereit" $S/n51/st$P.log&&break;sleep 1;done
cd $S/n51;for j in ../n30/szw0.js buehne.js ../studio/ego.js ichsicht.js welt.js luft.js stumm.js putz.js flug.js wechsel.js welten.js $J;do echo "$j: $(timeout 100 ../studio/r.sh $P - <$j|head -c 300)" >>$S/n51/$7;done
echo "BEREIT $P" >>$S/n51/$7;cd $S/n51;exec ./schlange.sh $P $6 $7
