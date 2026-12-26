cd /tmp/reelwerkstatt/n51
until grep -q '"d_crew' a4.log; do sleep 1; done; sleep 1; kill -KILL 18373
exec ./schlange.sh 7140 q4.txt a4.log
