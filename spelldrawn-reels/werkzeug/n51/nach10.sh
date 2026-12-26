cd /tmp/reelwerkstatt/n51; until [ $(grep -c '^"w4_kampf' a4.log) -gt 3 ];do sleep 2;done; sed -i '1i s10' bau.txt
