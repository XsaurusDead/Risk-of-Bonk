import sys, os, json, importlib, subprocess, time
sys.path.insert(0, os.path.dirname(__file__))
from reg import REG
OUT = '/tmp/claude-0/s/770833075347/scratchpad/out'
os.makedirs(OUT, exist_ok=True)
mods = sys.argv[1].split(',')
for mm in mods: importlib.import_module(mm)
only = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else None
items = []
for fn in REG:
    if only and fn.__name__ not in only: continue
    t0 = time.time(); a = fn(); size = a.write(f'{OUT}/{a.name}.glb')
    print(f'{a.name:22s} {a.tris():6d} tris {size/1024:7.1f} KB anim={a.animated} {time.time()-t0:.2f}s')
    items.append({'url': f'/out/{a.name}.glb', 'label': f'{a.name} ({a.tris()})', 'clip': 'Idle' if a.animated else None, 't': 1.3})
for it in items:
    if it['clip'] is None: del it['clip']
json.dump(items, open(f'{OUT}/items.json', 'w'))
