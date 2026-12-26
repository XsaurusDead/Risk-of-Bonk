# hol.py: Bilder aus den vollen glb-Dateien holen, verkleinern, als WebP nach v2/assets/fein/ schreiben
import json,struct,io,sys,os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
A='ARBEIT/rw_d/v2/assets/'
def bilder(f):
    b=open(A+f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); o=20+n+8; r={}
    for i in J.get('images',[]):
        if 'bufferView' not in i: continue
        v=J['bufferViews'][i['bufferView']]; s=o+v.get('byteOffset',0); r[i.get('name','?')]=b[s:s+v['byteLength']]
    return r
def schreib(d,ziel,gr,q):
    im=Image.open(io.BytesIO(d)).convert('RGB'); w=max(im.size)
    if w!=gr: im=im.resize((im.width*gr//w,im.height*gr//w),Image.LANCZOS)
    os.makedirs(os.path.dirname(ziel),exist_ok=True); im.save(ziel,'WEBP',quality=q,method=6,use_sharp_yuv=True); return os.path.getsize(ziel)
