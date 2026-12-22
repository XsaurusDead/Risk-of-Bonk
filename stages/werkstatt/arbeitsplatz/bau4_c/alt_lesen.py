import json,struct,sys,numpy as np
def lies(p):
    b=open(p,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); B=b[28+l:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5120:'i1',5122:'<i2'}[a['componentType']]; s=np.dtype(t).itemsize*n; st=v.get('byteStride',s); q=np.frombuffer(B,np.uint8,offset=o,count=st*(a['count']-1)+s); return np.stack([np.frombuffer(q[k*st:k*st+s].tobytes(),t) for k in range(a['count'])]) if st!=s else np.frombuffer(q.tobytes(),t).reshape(a['count'],n)
    out=[]
    def geh(i,o):
        n=j['nodes'][i]; o=o+np.array(n.get('translation',[0,0,0]))
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']: out.append((n.get('name'),j['materials'][p['material']]['name'],acc(p['attributes']['POSITION'])*np.array(n.get('scale',[1,1,1]))+o,acc(p['indices']).reshape(-1,3).astype(int)))
        for c in n.get('children',[]): geh(c,o)
    for i in j['scenes'][0]['nodes']: geh(i,np.zeros(3))
    return out
D='/home/user/Risk-of-Bonk/sonnengrab/Modelle/SG_'
if __name__=='__main__':
    for n,ach,hh in (('Felssaeule',1,np.linspace(0,32,9)),('Hoehlenwand',1,np.linspace(0,8,5)),('Felsbogen',0,np.linspace(-5.5,5.5,12)),('Felsnadel',1,np.linspace(0,5.5,7)),('Sandhaufen',1,np.linspace(0,2.4,7)),('Tunnel',1,np.linspace(0,5,6)),('Tunnel',2,np.linspace(-4,1.5,6))):
        T=[t for t in lies(D+n+'.glb')]; print(n,sorted({(t[0],t[1]) for t in T})[:6])
        for h in hh:
            lo,hi=np.full(3,9e9),np.full(3,-9e9)
            for _,_,P,F in T:
                V=P[F]; d=V[:,:,ach]-h; q=(d.min(1)<0)&(d.max(1)>0)
                for v,e in zip(V[q],d[q]):
                    for a,b in ((0,1),(1,2),(2,0)):
                        if e[a]*e[b]<0: x=v[a]+(v[b]-v[a])*e[a]/(e[a]-e[b]); lo=np.minimum(lo,x); hi=np.maximum(hi,x)
            print('  %.1f'%h,np.round(lo,2) if lo[0]<1e9 else '-',np.round(hi,2) if hi[0]>-1e9 else '-')
    for n in ('Oase','Brunnen','Marktstand','Zelt','Laterne','Handkarren','Kisten','Teppich','Amphoren','Lagerfeuer'):
        print(n)
        for a,b,P,F in lies(D+n+'.glb'): print('   ',a,b,len(F),np.round(P.min(0),2),np.round(P.max(0),2))
