cd /tmp/reelwerkstatt/n51; until [ $(grep -c '^"m1_vor 80' a1.log) -gt 2 ] && [ $(grep -c '^"o1_aqua 44' a1.log) -gt 2 ];do sleep 2;done; sed -i '1i s17' bau.txt
