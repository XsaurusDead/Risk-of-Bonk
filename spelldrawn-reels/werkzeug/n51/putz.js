// putz.js: vor jeder Szene Reste der vorigen Zauber auslaufen lassen (als letztes laden)
if(!F._bau){F._bau=F.bau;F.bau=async o=>{if(!o.hub){F.kp=null;F.aufraeumen();F.ruhe();F.takt(130);F.ruhe()}return F._bau(o)}}return 1
