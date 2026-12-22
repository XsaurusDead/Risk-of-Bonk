import sys
from PIL import Image
P='/tmp/claude-0/s/770833075347/scratchpad/outh/'; pre=sys.argv[1]; n=(sys.argv[2] if len(sys.argv)>2 else 'start,pyramide,tor,halle,gang,oase,gruft,lager,sphinx,pylon,boden,ankunft,decke,kammer').split(',')
W,H=660,408; sp=3 if len(n)>4 else 2; I=Image.new('RGB',(W*sp,H*-(-len(n)//sp)))
import os
for i,k in enumerate(n):
    if os.path.exists(P+f'{pre}_{k}.png'): I.paste(Image.open(P+f'{pre}_{k}.png').convert('RGB').resize((W,H)),(i%sp*W,i//sp*H))
I.save(P+pre+'_b.jpg',quality=86)
