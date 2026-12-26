#!/bin/bash
# schlange.sh <port> <liste> <log>: dreht Szenen aus der Datei der Reihe nach; neue Zeilen koennen jederzeit dazu, "stopp" beendet
P=$1;S=/tmp/reelwerkstatt;Q=$S/n51/$2;L=$S/n51/$3;cd $S/studio;curl -s "localhost:$P/size?w=810&h=1440" >/dev/null
while true;do n=$(sed -n 1p $Q 2>/dev/null);[ -z "$n" ]&&{ sleep 2;continue; };sed -i 1d $Q;[ "$n" = stopp ]&&break
case "$n" in !*) bash -c "${n#!}" >>$L 2>&1;echo "FERTIG ${n#!}" | cut -c1-90 >>$L;curl -s "localhost:$P/size?w=810&h=1440" >/dev/null;continue;; esac
rm -f $S/n51/film/${n}_[0-9]*.jpg;echo "try{return await F.drehe('$n')}catch(e){F.kp=null;return '$n FEHLER '+e.stack.slice(0,300)}"|timeout 900 ./r.sh $P -|cut -c1-420 >>$L;done;echo ENDE >>$L
