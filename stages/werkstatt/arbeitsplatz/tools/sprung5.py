# sprung5.py <glb …> – sucht Drehsprünge: Winkel zwischen zwei benachbarten Schlüsselbildern eines Knochens, größte zuerst
import json,struct,sys,numpy as np
for p in sys.argv[1:]:
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[20+n+8:]; out=[]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; dt={5126:'<f4',5122:'<i2',5120:'i1',5123:'<u2',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or np.dtype(dt).itemsize*k
        if 'extensions' in v: raise SystemExit('gepackt: '+p)
        x=np.ndarray((a['count'],k),dt,B,o,(st,np.dtype(dt).itemsize)).astype(float); return x/{'<i2':32767,'i1':127}.get(dt,1) if a.get('normalized') else x
    for A in j['animations']:
        for c in A['channels']:
            if c['target']['path']!='rotation': continue
            s=A['samplers'][c['sampler']]; q=acc(s['output']); t=acc(s['input'])[:,0]; q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9; d=2*np.degrees(np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(1)),0,1))); r=d/np.maximum(1,(t[1:]-t[:-1])*30); i=int(r.argmax()); out.append((round(r[i]),A['name'],j['nodes'][c['target']['node']].get('name'),round(float(t[i]),2)))
    out.sort(reverse=True); print(p.split('/')[-1],out[:5])
