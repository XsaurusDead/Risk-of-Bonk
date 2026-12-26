# ein2.py: LISTE (eigene Dateien) und ORTE (Abschnitte) in feinbild.js schreiben
import json,re,base64,io,os,sys
from PIL import Image
S='ARBEIT/'; L=json.load(open(S+'fein/liste.json')); T=json.load(open(S+'fein/wo.json')); q=open(S+'fein/kopf.js').read()
OHNE=set(json.load(open(S+'fein/ohne.json'))) if os.path.exists(S+'fein/ohne.json') else set()
o=io.BytesIO(); Image.new('RGB',(2,2),(90,120,200)).save(o,'AVIF',quality=40); q=q.replace('PROBE',base64.b64encode(o.getvalue()).decode())
teil={(t[0],t[1]) for t in T if not t[3] and t[4]==t[6]}; namen=[]
A={}; O={}
for k,v in sorted(L.items()):
    for n,z in v.items():
        if (k,n) in teil: O.setdefault(k,{})[n]='0,0'
        else:
            d=z[:-5]+'.avif'
            if d in OHNE: continue
            A.setdefault(k,{})[n]=d; namen.append(d)
w=lambda M: '{ '+', '.join("%s: { %s }"%(k if re.match(r'^[A-Za-z_]\w*$',k) else "'%s'"%k, ', '.join("'%s': '%s'"%x for x in v.items())) for k,v in M.items())+' }'
q=q.replace('const LISTE = {};','const LISTE = '+w(A)+';').replace('const ORTE = {};','const ORTE = '+w(O)+';')
open(S+'rw_d/v2/js/feinbild.js','w').write(q); json.dump(namen,open(S+'fein/namen.json','w')); print(len(namen),'eigene Dateien,',len(teil),'Abschnitte')
