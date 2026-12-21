import sys, os, json, importlib, time
sys.path.insert(0, os.path.dirname(__file__))
from reg import REG
OUT = '/tmp/claude-0/s/770833075347/scratchpad/out2'
os.makedirs(OUT, exist_ok=True)
for mm in sys.argv[1].split(','): importlib.import_module(mm)
only = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else None
items = []
for fn in REG:
    if only and fn.__name__ not in only: continue
    a = fn(); size = a.write(f'{OUT}/{a.name}.glb')
    flag = '' if a.animated else '  <-- STATISCH'
    print(f'{a.name:22s} {a.tris():6d} tris {size/1024:7.1f} KB {",".join(a.moves())}{flag}')
    items.append({'url': f'/out2/{a.name}.glb', 'label': f'{a.de} ({a.tris()})', 'clip': 'Idle', 't': 2.0})
json.dump(items, open(f'{OUT}/items.json', 'w'))
