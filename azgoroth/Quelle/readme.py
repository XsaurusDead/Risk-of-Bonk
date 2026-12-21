"""Schreibt README.md aus manifest.json und README.vorlage.md."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); m = json.load(open(os.path.join(R, 'manifest.json'))); T = open(os.path.join(R, 'Quelle', 'README.vorlage.md')).read()
z = lambda n: f'{n:,}'.replace(',', '.')
kt = '\n'.join(f"| `{k['name']}.glb` | {z(k['dreiecke'])} | {k['knochen']} | {k['kb'] / 1024:.1f} MB | {len(k['clips'])} |".replace('.', '.') for k in m['kreaturen'])
ft = '\n'.join(f"| `{a['id']}` | {', '.join(f'{p} {v['duration']} s' for p, v in a['clips'].items())} | {a['beschreibung']} |" for a in m['angriffe'])
open(os.path.join(R, 'README.md'), 'w').write(T.replace('{KT}', kt).replace('{FT}', ft).replace('{NFX}', str(len(m['angriffe']))).replace('{NPH}', str(sum(len(a['clips']) for a in m['angriffe']))).replace('{FXMB}', f"{sum(a['kb'] for a in m['angriffe']) / 1024:.0f}"))
