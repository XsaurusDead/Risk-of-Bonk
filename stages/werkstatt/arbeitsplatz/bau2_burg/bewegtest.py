"""Bewegungen der gebauten Einzeldateien: Knoten, Spuren, Dauer, schließt die Schleife?"""
import json,struct,sys,numpy as np
for n in sys.argv[2:]:
    p=f'{sys.argv[1]}/RK_{n}.glb'
    try: b=open(p,'rb').read()
    except Exception: print(n,'FEHLT'); continue
    l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); B=b[28+l:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; t={5126:'<f4',5122:'<i2',5120:'i1',5123:'<u2',5121:'u1'}[a['componentType']]; return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k).astype(float)
    z=[]
    if 'EXT_meshopt_compression' in j.get('extensionsUsed',[]): z.append('meshopt')
    for A in j.get('animations',[]):
        pf={}; mx=0; d=0; off=0
        for c in A['channels']:
            s=A['samplers'][c['sampler']]; pf[c['target']['path']]=pf.get(c['target']['path'],0)+1
            try: t=acc(s['input']); v=acc(s['output']); v=v.reshape(len(t),-1); d=max(d,t.max()); mx=max(mx,np.ptp(v/np.abs(v).max(),0).max()); q=np.abs(v[0]-v[-1]).max(); q=min(q,np.abs(v[0]+v[-1]).max()) if v.shape[1]==4 else q; off=max(off,q/np.abs(v).max())
            except Exception as e: z.append(repr(e)[:60])
        z.append(f"{A.get('name')}: {pf} Dauer {d:.1f}s Hub {mx:.2f} Naht {off:.4f}")
    print(n,f'{len(b)//1024} KB',' | '.join(z) or 'ohne Bewegung')
