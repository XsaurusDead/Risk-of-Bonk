"""kbogen.py <Vorsatz_Gegner> [Spalten] [Breite] [Filter] – Bildreihe aus kampf2.cjs als ein Bogen outh/rk_<Name>.png"""
import sys,glob,re,os
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/770833075347/scratchpad/outh/'; n=sys.argv[1]; sp=int((sys.argv[2:] or [6])[0]); w=int((sys.argv[3:] or [420])[0]); fi=(sys.argv[4:] or ['.'])[0]
F=[f for f in sorted(glob.glob(S+f'kk/{n}_*.jpg')) if re.search(fi,f)]; I=[Image.open(f).convert('RGB') for f in F]; h=int(w*I[0].height/I[0].width); B=Image.new('RGB',(w*sp,h*-(-len(I)//sp)))
for i,b in enumerate(I): b=b.resize((w,h),1); ImageDraw.Draw(b).text((6,4),os.path.basename(F[i])[len(n)+1:-4],'yellow'); B.paste(b,(i%sp*w,i//sp*h))
B.save(S+f'rk_{n}.png'); print(len(I),B.size)
