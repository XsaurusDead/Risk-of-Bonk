import json,struct,sys,os
def load(f):
    b=open(f,'rb').read()
    jl=struct.unpack('<I',b[12:16])[0]
    j=json.loads(b[20:20+jl])
    bin_=b[20+jl+8:] if len(b)>20+jl else b''
    return j,bin_
for f in sys.argv[1:]:
    j,bn=load(f)
    print('=====',os.path.basename(f))
    print('materials:',json.dumps(j.get('materials'))[:1500])
    print('textures:',j.get('textures'),'images:',[{k:v for k,v in im.items()} for im in j.get('images',[])])
    print('samplers',j.get('samplers'))
    for m in j.get('meshes',[])[:6]:
        for p in m['primitives']:
            acc=j['accessors'][p['attributes']['POSITION']]
            ic=j['accessors'][p['indices']]['count'] if 'indices' in p else None
            print(' mesh',m.get('name'),'attrs',list(p['attributes']),'verts',acc['count'],'tris',ic//3 if ic else None,'mat',p.get('material'),'min',acc.get('min'),'max',acc.get('max'), 'targets', len(p.get('targets',[])))
    print('nodes',len(j['nodes']), [n.get('name') for n in j['nodes']][:40])
    for a in j.get('animations',[]):
        ins=[j['accessors'][s['input']] for s in a['samplers']]
        print(' anim',a['name'],'channels',len(a['channels']),'dur',max(x['max'][0] for x in ins),'paths',sorted(set(c['target']['path'] for c in a['channels'])), 'keys', ins[0]['count'], 'interp', set(s.get('interpolation') for s in a['samplers']))
    print('extensions',j.get('extensionsUsed'), 'asset',j.get('asset'))
    if j.get('scenes'): print('scene extras', j['scenes'][0].get('extras'))
