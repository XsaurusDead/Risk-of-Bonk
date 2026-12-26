#!/bin/bash
# dreh.sh <port> <log> <szenen...>: dreht nacheinander in 810x1440
P=$1;S=/tmp/reelwerkstatt;L=$S/n51/$2;shift 2;cd $S/studio;curl -s "localhost:$P/size?w=810&h=1440" >/dev/null
for n in "$@";do rm -f $S/n51/film/${n}_[0-9]*.jpg;echo "try{return await F.drehe('$n')}catch(e){F.kp=null;return '$n FEHLER '+e.stack.slice(0,300)}"|timeout 900 ./r.sh $P -|cut -c1-420 >>$L;done;echo ENDE >>$L
