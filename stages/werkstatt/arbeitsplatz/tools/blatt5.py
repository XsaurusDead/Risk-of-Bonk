# blatt5.py <prefix> <namen…> – Spielbilder zu einem Blatt (zwei Spalten)
import sys, os
from PIL import Image, ImageDraw
O='/tmp/claude-0/s/770833075347/scratchpad/outh/'; p=sys.argv[1]; n=[x for x in sys.argv[2:] if os.path.exists(f'{O}{p}_{x}.png')]; o=Image.new('RGB',(1600,(len(n)+1)//2*494)); d=ImageDraw.Draw(o)
for i,x in enumerate(n): o.paste(Image.open(f'{O}{p}_{x}.png').convert('RGB').resize((800,494)),(i%2*800,i//2*494)); d.text((i%2*800+8,i//2*494+6),x,(255,255,255))
o.save(O+p+'_blatt.png'); print(n)
