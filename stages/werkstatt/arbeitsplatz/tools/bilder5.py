# bilder5.py <prefix nachher> – Vorher-Nachher-Bilder nach 5-glutthron/Bilder
import sys, os
from PIL import Image
O='/tmp/claude-0/s/770833075347/scratchpad/outh/'; Z='/home/user/Risk-of-Bonk/stages/5-glutthron/Bilder/'; os.makedirs(Z,exist_ok=True)
for n in ('platt','thron','damm','schmiede','gang','becken'):
    for p,e in (('a5','vorher'),(sys.argv[1],'nachher')):
        f=f'{O}{p}_{n}.png'
        if not os.path.exists(f): print('fehlt',f); continue
        q=88; I=Image.open(f).convert('RGB')
        while True:
            I.save(f'{Z}{n}_{e}.jpg',quality=q,optimize=True)
            if os.path.getsize(f'{Z}{n}_{e}.jpg')<390*1024 or q<60: break
            q-=6
        print(n,e,os.path.getsize(f'{Z}{n}_{e}.jpg')//1024,'KB')
