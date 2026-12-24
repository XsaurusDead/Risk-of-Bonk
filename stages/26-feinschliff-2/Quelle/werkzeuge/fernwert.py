"""fernwert.py <Bezug> <Name>… – Mittel und Schlimmste des größten Flecks je Fernfassung gegen die nahe"""
import sys,json,numpy as np; from PIL import Image,ImageFilter
T='/tmp/claude-0/s/770833075347/scratchpad/treu/'; G=300
def teile(v):
    im=Image.open(T+v+'.png').convert('RGB'); return {a:(t,[im.crop(((2*j+q)%10*G,(2*j+q)//10*G,(2*j+q)%10*G+G,(2*j+q)//10*G+G)) for q in (0,1)]) for j,(a,t,b) in enumerate(json.load(open(T+v+'.json')))}
f=lambda im: np.asarray(im.filter(ImageFilter.GaussianBlur(3)),float); B=teile(sys.argv[1]); Z=json.load(open(T+'MO_zahl.json'))
for n in sys.argv[2:]:
    P=teile(n); W=sorted(((max(np.abs(f(B[a][1][q])-f(P[a][1][q])).mean(2).reshape(15,20,15,20).mean((1,3)).max() for q in (0,1)),a[3:],P[a][0]) for a in B if a in P and 'feuer' not in a),reverse=True); print(n,'im Spiel',sum(Z.get('MO_'+a,0)*t for w,a,t in W)//1000,'k Mittel %.1f'%np.mean([w for w,_,_ in W]),[f'{a}:{w:.0f}' for w,a,t in W[:14]])
