cd /tmp/reelwerkstatt/n51; until grep -q '^ENDE' a4.log;do sleep 2;done; sed -i '1i s11' bau.txt
