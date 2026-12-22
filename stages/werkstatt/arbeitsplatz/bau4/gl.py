import sys; sys.path.insert(0,'/home/user/Risk-of-Bonk/stages/4-duenenglanz/Quelle'); sys.dont_write_bytecode=True
from glyphen import *; from PIL import Image, ImageDraw
n=len(Z); s=130; I=Image.new('L',(s*8,s*((n+7)//8)),230); D=ImageDraw.Draw(I)
for i,(k,v) in enumerate(Z.items()):
    x=(i%8)*s+s/2; y=(i//8+1)*s-16
    for p,h in v:
        D.polygon([(x+a*90,y-b*95) for a,b in p],fill=40)
        if h is not None: D.polygon([(x+a*90,y-b*95) for a,b in h],fill=230)
    D.text((x-50,y+3),k,fill=0)
I.save('/tmp/claude-0/s/770833075347/scratchpad/outh/gl.png')
