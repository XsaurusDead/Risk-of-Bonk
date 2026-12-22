# source bau2/skripte/helfer.sh <Kürzel> – eigener Arbeitsplatz für einen Helfer der Reifkrone: ST = Spiegel der Stage mit nur den eigenen m_<kz>*.py / k_<kz>*.py (echte Dateien liegen in der Stage), BAU = bau2_<kz>
source /tmp/claude-0/s/770833075347/scratchpad/tools/st.sh 2; export KZ=$1 BAU=$S/bau2_$1 B=$S/bau2_$1 ST=$S/bau2_$1/stage PYTHONDONTWRITEBYTECODE=1; mkdir -p $ST/Quelle $M/Modelle/Kreaturen $M/Quelle/alt
for d in Texturen Modelle; do ln -sfn $M/$d $ST/$d; done
for f in stage.py streifen.py frost.py alt; do ln -sfn $M/Quelle/$f $ST/Quelle/$f; done
for f in $M/Quelle/[mk]_$1*.py; do [ -e "$f" ] && ln -sfn $f $ST/Quelle/$(basename $f); done
hbau() { (source $S/bau2/skripte/helfer.sh $KZ; cd /home/user/Risk-of-Bonk/stages/werkstatt && $S/tools/schwer.sh probe python3 bauen.py $ST "$1" --stufen "${@:2}"); }      # hbau 'Turm,Mauer*' [--nur=voll,pc]
hbild() { (cd $S; ohne=1 bash bau2/skripte/zeig3.sh "$@" 2>&1 | grep -v "GPU stall" | tail -6); }   # hbild name spalten b h Turm Turm:pc Turm:q alt/RF_Turm  -> outh/rk_<kz>_name.png
hwesen() { (source $S/bau2/skripte/helfer.sh $KZ; cd /home/user/Risk-of-Bonk/stages/werkstatt && $S/tools/schwer.sh probe python3 wesenbau.py $ST "$1" "${@:2}"); }   # hwesen FrostWolf --schnell
