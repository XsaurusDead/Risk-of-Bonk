#!/bin/bash
# treuvoll.sh <PFX> <kit> <Stage> – Bilder der vollen Einzelmodelle (Bezug), in Häppchen von 12; dazu treu/<PFX>_kisten.json
S=/tmp/claude-0/s/770833075347/scratchpad; X=$1 k=$2; export MESHOPT=$S/mopt/node_modules/meshoptimizer; cd $S/rw_w
python3 - $X $k $3 <<'P' > $S/treu/$X.teile
import sys,os,re,json,struct; X,k,st=sys.argv[1:]; S='/tmp/claude-0/s/770833075347/scratchpad'
def na(p):
    if not os.path.exists(p): return []
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); return [j['nodes'][i]['name'] for i in j['scenes'][0]['nodes']]
N=set(na(f'{S}/rw_w/v2/assets/{k}.glb'))|set(na(f'{S}/rw_w/v2/assets/{k}_mobil_plus.glb')); N={re.sub('_(mittel|fern)$','',n) for n in N}; M=f'/home/user/Risk-of-Bonk/stages/{st}/Modelle/'; L=[n for n in sorted(N) if os.path.exists(M+n+'.glb')]; L.sort(key=lambda n:os.path.getsize(M+n+'.glb')); H=[[] for _ in range((len(L)+7)//8)]
for i,n in enumerate(L): H[i%len(H)].append(n)
for h in H: print(' '.join(h))
P
i=0; while read -r z; do node --max-old-space-size=3000 tools/assets/voll_kit.mjs $S/pcp/vt_$X$i.glb v2/assets/$k.glb ${MOD:-/home/user/Risk-of-Bonk/stages/$3/Modelle} $z > /dev/null; node $S/tools/treue.cjs $S/rw_w $X $S/treu/v_$X$i $S/treu/${X}_kisten.json zus/vt_$X$i $(sed "s/${X}_//g; s/ /,/g" <<<$z); rm -f "${S:?}/pcp/vt_$X$i.glb"; i=$((i+1)); done < $S/treu/$X.teile
python3 - $X $i <<'P'
import sys,json; from PIL import Image; X,n=sys.argv[1],int(sys.argv[2]); T='/tmp/claude-0/s/770833075347/scratchpad/treu/'; K={}; Q=[]
for i in range(n):
    im=Image.open(f'{T}v_{X}{i}.png').convert('RGB')
    for j,(a,t,b) in enumerate(json.load(open(f'{T}v_{X}{i}.json'))): K[a]=b; Q.append((a,t,[im.crop(((2*j+q)%10*300,(2*j+q)//10*300,(2*j+q)%10*300+300,(2*j+q)//10*300+300)) for q in (0,1)]))
import pickle; pickle.dump(Q,open(f'{T}{X}_voll.pkl','wb')); json.dump(K,open(f'{T}{X}_kisten.json','w')); print(X,len(Q))
P
