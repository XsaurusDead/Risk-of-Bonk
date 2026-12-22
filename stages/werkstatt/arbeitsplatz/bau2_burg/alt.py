import json,struct,sys,numpy as np
def lade(p):
    b=open(p,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+l]), b[20+l+8:]
W=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4); T={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
def acc(j,b,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; d=np.dtype(T[a['componentType']]); k=W[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or d.itemsize*k
    r=np.lib.stride_tricks.as_strided(np.frombuffer(b,np.uint8,offset=o),(a['count'],d.itemsize*k),(st,1)) if a['count']*st+o<=len(b)+st else None
    q=np.ascontiguousarray(r).view(d).reshape(a['count'],k).astype(float); return q/{5120:127,5121:255,5122:32767,5123:65535}[a['componentType']] if a.get('normalized') else q
def netz(n,j,b,off=0):
    out=[]
    def geh(i,o,sk=1.0):
        x=j['nodes'][i]; o=o+np.array(x.get('translation',[0,0,0]))*sk; sk=sk*np.array(x.get('scale',[1,1,1]))
        if 'mesh' in x:
            for p in j['meshes'][x['mesh']]['primitives']:
                P=acc(j,b,p['attributes']['POSITION'])*sk+o; out.append((x.get('name'),j['materials'][p['material']].get('name') if 'material' in p else '',P,x.get('extras')))
        for c in x.get('children',[]): geh(c,o,sk)
    i=[k for k,x in enumerate(j['nodes']) if x.get('name')==n][0]; geh(i,np.zeros(3)); return out
