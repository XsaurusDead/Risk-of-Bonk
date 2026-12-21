import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
OUT = '/tmp/claude-0/s/770833075347/scratchpad/out2'
import m_gegner
names = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] else None
frames = sys.argv[2] if len(sys.argv) > 2 else 'Idle:0'
items = []
for fn in m_gegner.CREATURES:
    if names and fn.__name__ not in names: continue
    R = fn(); size, ncol, tris = R.write(f'{OUT}/{R.name}.glb')
    clips = [c['name'] for c in R.clips]
    print(f'{R.name:16s} {tris:6d} tris {size/1024:7.1f} KB colors={ncol} bones={len(R.bones)} clips={clips}')
    for fr in frames.split(','):
        clip, t = fr.split(':'); az = 35
        if '@' in t: t, az = t.split('@')
        if clip not in clips: continue
        dur = next(c['dur'] for c in R.clips if c['name'] == clip)
        items.append({'url': f'/out2/{R.name}.glb', 'clip': clip, 't': float(t) * dur, 'az': float(az), 'label': f'{R.name} {clip} {t}'})
json.dump(items, open(f'{OUT}/items.json', 'w'))
