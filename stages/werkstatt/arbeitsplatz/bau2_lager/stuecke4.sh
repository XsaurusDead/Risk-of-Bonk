# in EINEM bild-Platz: Bogen in Stücken zu 24 Bildern rechnen (sonst läuft dem Browser der Speicher voll), danach zusammensetzen
S=/tmp/claude-0/s/770833075347/scratchpad; L=$S/bau2_lager; cd $S
python3 - <<'P'
import json; L='/tmp/claude-0/s/770833075347/scratchpad/bau2_lager'; I=json.load(open(L+'/bogen.json')); [json.dump(I[i:i+24],open(f'{L}/sw{i//24:02d}.json','w')) for i in range(0,len(I),24)]
P
for f in $L/sw??.json; do timeout 240 node tools/wiese.cjs $f ${f%.json}.png 8 300 280 2>&1 | grep -v "GPU stall" | tail -3; rm $f; done
python3 - <<'P'
import glob; from PIL import Image; L='/tmp/claude-0/s/770833075347/scratchpad/bau2_lager'; B=[Image.open(f).convert('RGB') for f in sorted(glob.glob(L+'/sw??.png'))]; W=max(b.width for b in B); G=Image.new('RGB',(W,sum(b.height for b in B)),'#e8e2d6'); y=0
for b in B: G.paste(b,(0,y)); y+=b.height
G.save('/tmp/claude-0/s/770833075347/scratchpad/outh/rk_lager_bogen4.png'); print('Bogen',G.size,len(B))
P
