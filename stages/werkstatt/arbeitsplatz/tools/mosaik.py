import sys; from PIL import Image
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]; ims=[Image.open(x).convert('RGB') for x in f]; h=int(ims[0].height*w/ims[0].width); n=len(ims); im=Image.new('RGB',(cols*w,-(-n//cols)*h))
for i,q in enumerate(ims): im.paste(q.resize((w,h),Image.LANCZOS),(i%cols*w,i//cols*h))
im.save(out)
