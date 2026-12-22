# baut Vorher/nachher-Bilder und die Leistungstabelle für 0-wasser
from PIL import Image, ImageDraw, ImageFont
import json, os, re
S='/tmp/claude-0/s/770833075347/scratchpad/outh/'; Z='/home/user/Risk-of-Bonk/stages/0-wasser/'
P=[('teich','v7_oben','n7_oben'),('nacht','v2_oben','wn_oben'),('eis','v5_see','n5_see'),('oase','v4_ufer','n4_ufer')]
os.makedirs(Z+'Bilder',exist_ok=True)
for n,a,b in P:
    for f,z in ((a,'vorher'),(b,'nachher')):
        if os.path.exists(S+f+'.png'): Image.open(S+f+'.png').convert('RGB').save(Z+f'Bilder/{n}_{z}.jpg',quality=88)
        else: print('fehlt',f)
w,h=960,596; B=Image.new('RGB',(w*2+12,(h+12)*4-12),'white'); d=ImageDraw.Draw(B); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
for i,(n,a,b) in enumerate(P):
    for j,z in enumerate(('vorher','nachher')):
        p=Z+f'Bilder/{n}_{z}.jpg'
        if not os.path.exists(p): continue
        im=Image.open(p); im=im.resize((w,round(w*im.height/im.width))).crop((0,0,w,h)); x,y=j*(w+12),i*(h+12); B.paste(im,(x,y)); t=z.capitalize(); q=d.textlength(t,F); d.rectangle((x+14,y+14,x+34+q,y+54),fill=(12,26,36)); d.text((x+24,y+18),t,font=F,fill='white')
B.save(Z+'Bilder/vorher_nachher.jpg',quality=88)
def L(f,k):
    if not os.path.exists(S+f+'.log'): return None
    m=re.search(r'^'+k+r' \d+s (\{.*\})',open(S+f+'.log').read(),re.M); return json.loads(m[1]) if m else None
T=[]
for name,k,a,b,q in (('Teich am Tag, Ufer','ufer','v7','n7','wq'),('Teich am Tag, von oben','oben','v7','n7','wq'),('Teich bei Nacht, Ufer','ufer','v2','wn','q2'),('Teich bei Nacht, von oben','oben','v2','wn','q2'),('Eissee, offenes Loch','loch','v5','n5','q5'),('Eissee, Überblick','see','v5','n5','q5'),('Oase, Ufer','ufer','v4','n4','q4'),('Oase, nah','nah','v4','n4','q4')):
    r=[L(x,k) for x in (a,b,q)]
    if None in r: print('fehlt',name,[x is not None for x in r]); continue
    T.append([name]+[v for x in r for v in (x['tri'],x['calls'])])
D=json.load(open(Z+'Quelle/doku.json')); D['sicht']=T; json.dump(D,open(Z+'Quelle/doku.json','w'),ensure_ascii=False,indent=1); [print(t) for t in T]
