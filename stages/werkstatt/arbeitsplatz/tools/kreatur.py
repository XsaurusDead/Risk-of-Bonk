"""Aufbau einer Kreatur ausgeben: Knochen (Name, Eltern, Weltposition in Ruhe), Clips, Netze."""
import json,struct,sys,numpy as np
def lade(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]), b[20+n+8:]
def mat(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    t,q,s=n.get('translation',[0,0,0]),n.get('rotation',[0,0,0,1]),n.get('scale',[1,1,1]); x,y,z,w=q
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); M=np.eye(4); M[:3,:3]=R*np.array(s); M[:3,3]=t; return M
if __name__=='__main__':
    for p in sys.argv[1:]:
        j,B=lade(p); N=j['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; W={}
        def w(i):
            if i not in W: W[i]=(w(par[i]) if i in par else np.eye(4))@mat(N[i])
            return W[i]
        print('==',p.split('/')[-1],'ext',j.get('extensionsUsed'),'mats',[m.get('name') for m in j.get('materials',[])],'tex',len(j.get('images',[])))
        for m in j['meshes']: print('  mesh',m.get('name'),[(j['accessors'][q['indices']]['count']//3 if 'indices' in q else 0, sorted(q['attributes']), q.get('mode',4)) for q in m['primitives']][:3], len(m['primitives']))
        for s in j.get('skins',[]): print('  skin',len(s['joints'])); print('   ',' | '.join(f"{N[i].get('name')}<{N[par[i]].get('name') if i in par else '-'} {np.round(w(i)[:3,3],3).tolist()}" for i in s['joints']))
        for a in j.get('animations',[]): t=max(j['accessors'][s['input']]['max'][0] for s in a['samplers']); print('  clip',a['name'],round(t,3),'s',len(a['channels']),'kan', sorted({c['target']['path'] for c in a['channels']}))
