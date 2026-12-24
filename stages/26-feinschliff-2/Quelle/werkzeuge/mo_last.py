"""mo_last.py <Kit> <fern> <Kitalt> <fernalt> – je Baustein: Anzahl im Schloss × Dreiecke je Stufe, neu gegen alt"""
import sys,json,struct,re,collections
S='/tmp/claude-0/s/770833075347/scratchpad/'
def kit(fs):
    T={}
    for f in fs:
        b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n])
        for r in J['scenes'][0]['nodes']:
            z=0; st=[r]
            while st:
                q=J['nodes'][st.pop()]; st+=q.get('children',[])
                if 'mesh' in q:
                    for p in J['meshes'][q['mesh']]['primitives']: z+=J['accessors'][p['indices']]['count']//3
            T[J['nodes'][r]['name']]=z
    return T
def fern(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[:4])[0]; D=collections.defaultdict(lambda:[0,0,0])
    for e in json.loads(b[4:4+n]):
        d=D[e[0]]; d[0]+=e[3]//3; d[1]+=e[5]//3; d[2]+=e[7]//3
    return D
A=json.load(open(S+'treu/MO_zahl.json')) if len(sys.argv)<2 else None
neu=kit([S+'rw_w/v2/assets/mondschloss_mobil.glb']); alt=kit([S+'mo_alt/mondschloss_mobil.glb',S+'mo_alt/mondschloss_mobil_plus.glb']); import glob
fn=fern(S+'rw_w/v2/assets/mondschloss_mobil_fern.bin'); fa=collections.defaultdict(lambda:[0,0,0])
for g in glob.glob(S+'mo_alt/mondschloss_mobil*fern.bin'): fa.update(fern(g))
def st(T,F,n): z=T.get(n,0); d=F.get(n); return (z,z-d[0]+d[1],z-d[0]+d[2]) if d else (z,z,z)
R=[]; ges=[[0,0,0],[0,0,0]]
for n in neu:
    a=A.get(n,0); x=st(neu,fn,n); y=st(alt,fa,n)
    for i in range(3): ges[0][i]+=a*y[i]; ges[1][i]+=a*x[i]
    R.append((a*(x[2]-y[2]),n,a,y,x))
print('gesamt alt',ges[0],'neu',ges[1])
for r in sorted(R,reverse=True)[:28]: print(r)
