# kblatt5.py <prefix> <logdatei> – Bögen der Kampfbilder aus einem Lauf (nur Bilder, die das Protokoll nennt)
import sys,re; from PIL import Image, ImageDraw
D='/tmp/claude-0/s/770833075347/scratchpad/outh/'; pre,log=sys.argv[1:3]; Z=[(m[1],m[2]) for m in re.finditer(r'^('+pre+r'_\S+)\.(?:png|jpg) (.*)$',open(log).read(),re.M)]; E={}
import json,os
for n,r in Z:
    try: z=json.loads(r[:r.rindex('}')+1]); t=f"{z['clip']} {z['t']} st{z['st']}"
    except Exception: t=r[:60]
    E.setdefault(n.split('_')[1],[]).append((n,t))
W,H=480,315
for g,l in E.items():
    o=Image.new('RGB',(W*4,H*((len(l)+3)//4)))
    for i,(n,t) in enumerate(l):
        f=D+n+('.png' if os.path.exists(D+n+'.png') else '.jpg'); b=Image.open(f).convert('RGB').resize((W,H),1); d=ImageDraw.Draw(b); d.rectangle((0,0,300,14),fill='black'); d.text((4,2),n[len(pre)+1:]+'  '+t,fill='white'); o.paste(b,(i%4*W,i//4*H))
    o.save(f'{D}{pre}_b_{g}.png'); print(g,len(l),o.size)
