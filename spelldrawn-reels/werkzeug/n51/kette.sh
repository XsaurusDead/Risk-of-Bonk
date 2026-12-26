#!/bin/bash
# kette.sh: faehrt die Welten nacheinander, sobald die laufende fertig ist (ENDE im Log)
cd /tmp/reelwerkstatt/n51
w(){ until grep -q '^ENDE' $1;do sleep 3;done; }
w a4.log; ./buehne.sh 7141 1 1337 7140 "w1hoehle.js w1neu.js" q1.txt a1.log
w a1.log; ./buehne.sh 7142 2 4711 7141 "w2neu.js" q2.txt a2.log
w a2.log; ./buehne.sh 7143 3 49 7142 "w3neu.js baum.js" q3.txt a3.log
w a3.log; ./buehne.sh 7145 5 9031 7143 "w5neu.js" q5.txt a5.log
w a5.log; ./buehne.sh 7146 0 77 7145 "../studio/hub.js ../n50/hub50.js ../n50/hub2.js ../n50/hub3.js ../n50/hub4.js hub_neu.js" q0.txt a0.log
