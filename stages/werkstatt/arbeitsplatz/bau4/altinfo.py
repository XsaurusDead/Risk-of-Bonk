"""Maße, Teile, Bewegungen der alten Bausteine."""
import json,struct,sys,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/770833075347/scratchpad/tools')
from kreatur import lade, mat
def info(p, nur=None):
    j,B=lade(p); N=j['nodes']; out={}
    for i in j['scenes'][j.get('scene',0)]['nodes']:
        nm=N[i].get('name'); lo=np.full(3,1e9); hi=-lo; tri=0; mats=set(); teile=[]
        def go(k,W,tief):
            nonlocal lo,hi,tri
            n=N[k]; W=W@mat(n); t0=0; l2=np.full(3,1e9); h2=-l2
            if 'mesh' in n:
                for q in j['meshes'][n['mesh']]['primitives']:
                    a=j['accessors'][q['attributes']['POSITION']]; mn,mx=np.array(a['min'],float),np.array(a['max'],float)
                    if a.get('normalized'): 
                        s={5122:32767,5123:65535,5120:127,5121:255}[a['componentType']]; mn/=s; mx/=s
                    C=np.array([[x,y,z,1] for x in (mn[0],mx[0]) for y in (mn[1],mx[1]) for z in (mn[2],mx[2])])@W.T
                    l2=np.minimum(l2,C[:,:3].min(0)); h2=np.maximum(h2,C[:,:3].max(0)); t=(j['accessors'][q['indices']]['count'] if 'indices' in q else a['count'])//3; tri+=t; t0+=t; mats.add(j['materials'][q['material']]['name'] if 'material' in q else '-')
                lo=np.minimum(lo,l2); hi=np.maximum(hi,h2)
            ex=n.get('extras') or {}
            for c in n.get('children',[]): go(c,W,tief+1)
            if ex.get('bewegung'): teile.append((n.get('name'),ex.get('bewegung'),[round(x,2) for x in ex.get('drehpunkt') or []],[round(x,3) for x in ex.get('mov') or []]))
        go(i,np.eye(4),0); out[nm]=dict(lo=lo.round(3).tolist(),hi=hi.round(3).tolist(),tri=tri,mats=sorted(mats),teile=teile,extras=N[i].get('extras'))
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:
        for n,d in info(p).items():
            print(n,d['lo'],d['hi'],d['tri'],'|'.join(m.replace('SG_','') for m in d['mats']), {k:v for k,v in (d['extras'] or {}).items() if k!='name'} or '')
            for t in d['teile']: print('     ',*t)
