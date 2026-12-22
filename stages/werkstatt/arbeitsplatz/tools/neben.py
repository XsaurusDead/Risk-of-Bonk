"""neben.py ziel breite name… -- prefixe : Bilder nebeneinander (Spalten = Prefixe, Zeilen = Blicke)"""
import sys; from PIL import Image
i=sys.argv.index('--'); z,w,N,P=sys.argv[1],int(sys.argv[2]),sys.argv[3:i],sys.argv[i+1:]
R=[[Image.open(f'outh/{p}_{n}.png').convert('RGB') for p in P] for n in N]; h=int(w*R[0][0].height/R[0][0].width); B=Image.new('RGB',(w*len(P),h*len(N)))
for j,r in enumerate(R):
    for k,b in enumerate(r): B.paste(b.resize((w,h),1),(k*w,j*h))
B.save(z)
