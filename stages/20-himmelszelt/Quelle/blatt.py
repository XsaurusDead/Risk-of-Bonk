import sys; from PIL import Image; Z='/tmp/claude-0/s/770833075347/scratchpad/himmel/probe/'
aus,sp,br=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); B=[Image.open(Z+n if '.' in n else Z+n+'.jpg').convert('RGB') for n in sys.argv[4:]]; B=[b.resize((br,int(br*b.height/b.width)),Image.LANCZOS) for b in B]; Y=0; R=[]
for i in range(0,len(B),sp): z=B[i:i+sp]; R.append((Y,z)); Y+=max(b.height for b in z)
I=Image.new('RGB',(br*sp,Y)); [I.paste(b,(k*br,y)) for y,z in R for k,b in enumerate(z)]; I.save(Z+aus+'.jpg',quality=90); print(I.size)
