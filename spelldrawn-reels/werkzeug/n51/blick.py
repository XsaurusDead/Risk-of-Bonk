# blick.py <aus.jpg> <szene:bild> ...  Einzelbilder nebeneinander
import sys
from PIL import Image
q=sys.argv[2:];w=min(500,2000//len(q));h=int(w*16/9);b=Image.new('RGB',(w*len(q),h))
for k,s in enumerate(q):
    n,i=s.split(':')
    try:b.paste(Image.open(f'film/{n}_{int(i):04d}.jpg').convert('RGB').resize((w,h)),(w*k,0))
    except Exception as e:print(s,e)
b.save('t/'+sys.argv[1],quality=88)
