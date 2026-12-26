cd /tmp/reelwerkstatt/n51; until [ $(grep -c '^"w1k_kampf 150' a1.log) -gt 4 ];do sleep 2;done; sed -i '1i s14' bau.txt
