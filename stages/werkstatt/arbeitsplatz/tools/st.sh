# source tools/st.sh <Nr>  – stellt die Werkzeuge auf eine Stage ein
S=/tmp/claude-0/s/770833075347/scratchpad; case $1 in 1) D=1-morgenhain P=MH K=morgenhain;; 2) D=2-reifkrone P=RK K=reifkrone;; 3) D=3-erzherz P=EH K=erzherz;; 4) D=4-duenenglanz P=DG K=duenenglanz;; 5) D=5-glutthron P=GT K=glutthron;; 6) D=0-zauberbilder P=ZB K=zauberbilder;; 7) D=0-wasser P=WA K=wasser;; esac
export S P K M=/home/user/Risk-of-Bonk/stages/$D BAU=$S/bau$1 B=$S/bau$1 RW=$S/rw_$1 MESHOPT=$S/mopt/node_modules/meshoptimizer; [ $1 = 1 ] && export RW=$S/rw3; mkdir -p $BAU
