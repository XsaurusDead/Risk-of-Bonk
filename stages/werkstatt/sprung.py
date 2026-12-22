"""Springende Gelenke suchen: größte Drehung eines Knochens zwischen zwei Schlüsselbildern (Grad) und je Sekunde, je Clip. sprung.py datei.glb …"""
import sys,json,struct,numpy as np
CT={5126:'f4',5123:'u2',5121:'u1',5125:'u4',5120:'i1',5122:'i2'}; NK={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
for f in sys.argv[1:]:
    B=open(f,'rb').read(); L=struct.unpack('<I',B[12:16])[0]; j=json.loads(B[20:20+L]); D=B[28+L:]
    if 'EXT_meshopt_compression' in j.get('extensionsRequired',[]): print(f.split('/')[-1],'gepackt'); continue
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; n=NK[a['type']]; dt=np.dtype(CT[a['componentType']]); o=v.get('byteOffset',0)+a.get('byteOffset',0); x=np.frombuffer(D,dt,a['count']*n,o).reshape(a['count'],n).astype(float)
        return x/{5120:127,5121:255,5122:32767,5123:65535}[a['componentType']] if a.get('normalized') else x
    aus=[]
    for A in j.get('animations',[]):
        for c in A['channels']:
            if c['target']['path']!='rotation': continue
            s=A['samplers'][c['sampler']]; t=acc(s['input'])[:,0]; q=acc(s['output'])
            if len(t)<2: continue
            q=q/np.linalg.norm(q,axis=1,keepdims=True); w=np.degrees(2*np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(1)),0,1))); i=int(w.argmax()); dt=max(t[i+1]-t[i],1e-4)
            aus.append((w[i],w[i]/dt,A['name'],j['nodes'][c['target']['node']]['name'],round(float(t[i]),2)))
    aus.sort(reverse=True); print(f.split('/')[-1], ' | '.join(f'{a[2]}.{a[3]} {a[0]:.0f}° bei {a[4]}s' for a in aus[:5]))
