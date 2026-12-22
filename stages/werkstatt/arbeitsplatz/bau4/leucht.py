"""Neue Leuchtfarben in schon gebaute GLB-Dateien eintragen (Stoffe DG_Sonne, DG_Flamme), ohne neu zu bauen."""
import sys,json,struct,glob
E={'DG_Sonne':((.55,.14,.01),[.60,.46,.32,1]),'DG_Flamme':((.80,.22,.015),[.55,.42,.30,1])}; n=0
for p in [q for m in sys.argv[1:] for q in glob.glob(m)]:
    b=open(p,'rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); neu=False
    for m in j.get('materials',[]):
        if m.get('name') in E: e,c=E[m['name']]; neu|=m.get('emissiveFactor')!=list(e); m['emissiveFactor']=list(e); m.setdefault('pbrMetallicRoughness',{})['baseColorFactor']=c
    if neu:
        s=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode(); s+=b' '*(-len(s)%4); r=b[20+k:]; open(p,'wb').write(b[:8]+struct.pack('<I',20+len(s)+len(r))+struct.pack('<I',len(s))+b'JSON'+s+r); n+=1
print(n,'Dateien angepasst')
