import json,struct,sys,numpy as np
def js(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n])
def q2m(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def loc(n):
    m=np.eye(4)
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    s=np.array(n.get('scale',[1,1,1])); m[:3,:3]=q2m(n.get('rotation',[0,0,0,1]))*s; m[:3,3]=n.get('translation',[0,0,0]); return m
NRM={5120:127,5121:255,5122:32767,5123:65535}
def info(j,i,M,out,tiefe=0):
    n=j['nodes'][i]; m=M@loc(n); t=0; mats=[]
    if 'mesh' in n:
        for p in j['meshes'][n['mesh']]['primitives']:
            a=j['accessors'][p['attributes']['POSITION']]; t+=(j['accessors'][p['indices']]['count'] if 'indices' in p else a['count'])//3
            mats.append(j['materials'][p['material']]['name'] if 'material' in p else '-'); lo,hi=np.array(a['min'],float),np.array(a['max'],float)
            if a.get('normalized'): k=NRM[a['componentType']]; lo/=k; hi/=k
            c=np.array([[x,y,z,1] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])@m.T; out['b'].append(c[:,:3])
    e=n.get('extras') or {}; mov=e.get('mov') or e
    if tiefe: out['t'].append((n.get('name'),t,'/'.join(x.split('_',1)[-1] for x in mats),json.dumps(mov,separators=(',',':'))[:200] if mov else ''))
    out['n']+=t; out['m']|=set(mats)
    for c in n.get('children',[]): info(j,c,m,out,tiefe+1)
for f in sys.argv[1:]:
    j=js(f); print('##',f.split('/')[-1],[m['name'] for m in j.get('materials',[])],'Clips',[(a.get('name'),round(max(j['accessors'][s['input']]['max'][0] for s in a['samplers']),2)) for a in j.get('animations',[])])
    for i in j['scenes'][0]['nodes']:
        o=dict(b=[],t=[],n=0,m=set()); info(j,i,np.eye(4),o); 
        if not o['b']: print(j['nodes'][i].get('name'),'leer'); continue
        B=np.vstack(o['b']); lo,hi=B.min(0),B.max(0)
        print(f"{j['nodes'][i].get('name'):22s}{o['n']:6d} x[{lo[0]:.2f},{hi[0]:.2f}] y[{lo[1]:.2f},{hi[1]:.2f}] z[{lo[2]:.2f},{hi[2]:.2f}] {'|'.join(sorted(x.split('_',1)[-1] for x in o['m']))}", ' '.join(f"<{a[0]}:{a[1]}:{a[2]}:{a[3]}>" for a in o['t'] if a[3] or len(o['t'])<4)[:420])
