import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
OUT = '/tmp/claude-0/s/770833075347/scratchpad/out/fx'
os.makedirs(OUT, exist_ok=True)
import m_angriffe
names = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] else None
items = []
for fn in m_angriffe.ALL:
    if names and fn.__name__ not in names: continue
    f = fn(); size, info = f.write(f'{OUT}/{f.id}.glb', f'{OUT}/{f.id}.json')
    print(f'{f.id:14s} {size/1024:6.1f} KB', {k: (v["duration"], v["triangles"]) for k, v in info.items()})
    for ph in info:
        items.append({'url': f'/out/fx/{f.id}.glb', 'clip': ph, 't': info[ph]['duration'] * 0.35, 'label': f'{f.id} {ph}', 'node': ph})
json.dump(items, open('/tmp/claude-0/s/770833075347/scratchpad/out/items.json', 'w'))
