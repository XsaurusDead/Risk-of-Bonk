"""bau.json (Dreiecke je Stufe, Maße, Bewegungen) aus den fertigen Dateien lesen statt aus einem Baulauf."""
import sys, os, glob, json, struct, importlib
import numpy as np
exec(open('/tmp/claude-0/s/770833075347/scratchpad/bau4/kitaus.py').read().split('os.makedirs')[0])
aus = {}
def mess(p):
    j, acc = lies(p); lo, hi, tri, art = np.full(3, 1e9), np.full(3, -1e9), 0, set()
    for q in j['nodes']:
        x = (q.get('extras') or {}).get('bewegung');  x and art.add(x)
        if 'mesh' not in q: continue
        if '_Wind' in q.get('name', ''): art.add('wind')
        for a in j['meshes'][q['mesh']]['primitives']:
            z = j['accessors'][a['attributes']['POSITION']]; t = np.array(q.get('translation', (0, 0, 0))); lo = np.minimum(lo, t + z['min']); hi = np.maximum(hi, t + z['max']); n = j['accessors'][a['indices']]['count'] // 3; tri += n // 2 if j['materials'][a['material']]['name'].split('_')[-1] in ('Laub', 'Gras', 'Leaves', 'Grass') else n
    return tri, lo, hi, sorted(art), [a['name'] for a in j.get('animations', [])]
for n, e in teile.REG.items():
    pv = f'{ST}/Modelle/{PFX}_{n}.glb'; d = dict(tri={})
    if os.path.exists(pv): t, lo, hi, art, cl = mess(pv); d['tri']['voll'] = t; d.update(min=[round(float(x), 3) for x in lo], max=[round(float(x), 3) for x in hi], arten=art, clips=cl, kb=round(os.path.getsize(pv) / 1024))
    elif e['kit'] != 'kit': print('ohne Vollfassung:', n)
    for s in ('pc', 'pcm', 'pcf', 'q', 'qm', 'qf'):
        p = neuste(n, s)
        if p: d['tri'][s] = mess(p)[0]
    if 'voll' not in d['tri'] and 'pc' in d['tri']: t, lo, hi, art, cl = mess(neuste(n, 'pc')); d['tri']['voll'] = t; d.update(min=[round(float(x), 3) for x in lo], max=[round(float(x), 3) for x in hi], arten=art, clips=cl, kb=0)
    aus[n] = d
json.dump(aus, open(f'{BAU}/bau.json', 'w')); print(len(aus), 'Modelle', sum(d['tri'].get('voll', 0) for d in aus.values()), 'Dreiecke voll')
for n, d in aus.items(): print(n.ljust(18), ' '.join(f'{k}:{v}' for k, v in d['tri'].items()), d.get('kb'))
