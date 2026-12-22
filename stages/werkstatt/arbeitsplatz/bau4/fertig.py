"""Vorher/Nachher-Bilder und Messwerte (sicht) aus den Schlussbildern."""
import json,re
from PIL import Image
S='/tmp/claude-0/s/770833075347/scratchpad/'; M='/home/user/Risk-of-Bonk/stages/4-duenenglanz/'
ALT=dict(start=(544489,53),pyramide=(192471,44),tor=(167061,41),halle=(126850,31),gang=(141616,32),oase=(343495,49),gruft=(137234,22),lager=(239127,49),sphinx=(489567,50),pylon=(203017,24),boden=(298731,46),ankunft=(22920,16),decke=(414284,48),kammer=(44720,17))
NAME=dict(start='Ankunft, weiter Blick',pyramide='Große Pyramide',tor='Tor mit Sonnenzeichen',halle='Thronhalle',gang='Säulengang',oase='Oase',gruft='Gruft',lager='Lager',sphinx='Sphinx und Widder',pylon='Pylon',boden='Sandboden nah',ankunft='Ankunftsportal',decke='Höhlendecke',kammer='Schatzkammer')
def lies(f): return {m[1]:(int(m[2]),int(m[3])) for m in re.finditer(r'^(\w+) \d+s \{"tri":(\d+),"calls":(\d+)',open(S+f'bau4/{f}.log').read(),re.M)}
p,q=lies('dgf7'),lies('dgfq7'); d=json.load(open(M+'Quelle/doku.json')); d['sicht']=[[NAME[k],*ALT[k],*p[k],*q[k]] for k in ALT if k in p and k in q]
json.dump(d,open(M+'Quelle/doku.json','w'),ensure_ascii=False,indent=1)
for z in d['sicht']: print(z)
for k in d['raeume']:
    for a,b in (('vorher','dga7'),('nachher','dgf7')):
        I=Image.open(S+f'outh/{b}_{k}.png').convert('RGB'); g=92
        while True:
            I.save(M+f'Bilder/{k}_{a}.jpg',quality=g,optimize=True)
            import os
            if os.path.getsize(M+f'Bilder/{k}_{a}.jpg')<400000: break
            g-=4
