#!/bin/bash
# mo_fertig.sh <pc|q> <Lambda> [Deckel] – Schlosskit neu: je Baustein die Fassung nach Bildvergleich (aus dem Vollen verschlankt, aus dem Baukasten, aus dem alten Kit), alles in EIN Kit
S=/tmp/claude-0/s/770833075347/scratchpad; a=$1; export MESHOPT=$S/mopt/node_modules/meshoptimizer PFX=MO; cd $S/rw_w; A=v2/assets; T=$S/pcp/mo_$a; if [ $a = q ]; then z=mondschloss_mobil s=q; export SCHUTZ=.035; else z=mondschloss s=p; export SCHUTZ=.008; fi
python3 $S/tools/treuwahl.py MO $a $2 ${3:-$([ $a = q ] && echo 5200 || echo 30000)} x > $S/treu/wahl_${a}MO.txt || exit 9; head -1 $S/treu/wahl_${a}MO.txt
for f in auf pc gen; do python3 - $S/treu/MO.$a$f "$ZW" "$ALT" <<'P'
import sys; p,zw=sys.argv[1:3]; ALT=(sys.argv[3] if len(sys.argv)>3 else '').split(); L=[q for q in open(p).read().split() if 'Kaminfeuer' not in q and q.split(':')[0].replace('MO_','') not in ALT]; Z={q.split(':')[0]:q for q in zw.split()}
if p.endswith('auf'): L=[q for q in L if q.split(':')[0] not in Z]+list(Z.values())
else: L=[q for q in L if q[3:] not in Z]
open(p,'w').write(' '.join(L))
P
done; G=$(cat $S/treu/MO.${a}gen); NF=
node --max-old-space-size=5000 tools/assets/kit_schonend.mjs $S/pcp/V_MO.glb ${T}_F.glb $(cat $S/treu/MO.${a}auf) > ${T}_F.log || exit 1
node tools/assets/voll_kit.mjs ${T}_S0.glb $S/mo_alt/$z.glb $S/mo_gen/$s $G | tail -1; SCHUTZ=.0001 node tools/assets/kit_schonend.mjs ${T}_S0.glb ${T}_S.glb '.*:999999:.00001' > ${T}_S.log
P=$( [ $a = q ] && cat $S/treu/MO.qpc ); rm -f ${T}_P.glb; [ -n "$P" ] && node tools/assets/kit_schonend.mjs $S/mo_alt/mondschloss.glb ${T}_P.glb $(for n in $P; do echo ${n#MO_}:99999:.0001; done) > ${T}_P.log
for x in F S P; do [ -f ${T}_$x.glb ] && node tools/assets/glb_pack.mjs ${T}_$x.glb | tail -1 | cut -c1-120; [ -f ${T}_$x.glb ] && NF="$NF $(python3 $S/tools/glbn.py ${T}_$x.glb)"; done
R=$(python3 - "$NF" "$(python3 $S/tools/glbn.py $S/mo_alt/$z.glb)" <<'P'
import sys; N=set(sys.argv[1].split()); print(' '.join(n for n in sys.argv[2].split() if n not in N))
P
); PL=; [ $a = q ] && PL=$(python3 $S/tools/glbn.py $S/mo_alt/mondschloss_mobil_plus.glb); H= Q=; for n in $R; do if [[ " $PL " == *" $n "* ]]; then Q="$Q $n"; else H="$H $n"; fi; done
echo "bleiben aus Hauptkit:$H | aus Zusatz:$Q"; node $S/tools/teilkit.mjs $S/mo_alt/$z.glb $A/$z.glb $H | tail -2
for x in F S P; do [ -f ${T}_$x.glb ] && node tools/assets/kit_dazu.mjs $A/$z.glb ${T}_$x.glb $(python3 $S/tools/glbn.py ${T}_$x.glb) | tail -1; done; [ -n "$Q" ] && node tools/assets/kit_dazu.mjs $A/$z.glb $S/mo_alt/mondschloss_mobil_plus.glb $Q | tail -1
[ $a = pc ] && node tools/assets/kaminplatte.mjs $A/$z.glb; ls -la $A/$z.glb
