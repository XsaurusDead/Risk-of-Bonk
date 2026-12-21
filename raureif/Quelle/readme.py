"""Schreibt README.md aus manifest.json (python3 Quelle/readme.py)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(ROOT, 'manifest.json')))
groups = {}
for x in m['modelle']: groups.setdefault(x['gruppe'], []).append(x)
modtab = '\n'.join(f"| {g} ({len(xs)}) | " + ', '.join(x['titel'] + (' ∿' if x['clip'] else '') for x in xs) + ' |' for g, xs in groups.items())
desc = {'FrostWolf': ('frostwolf', 'Frostwolf', 'Rudeljäger mit Eiskamm, springt an'), 'FrostKnight': ('frostritter', 'Frostritter', 'Eisritter mit Schwert und Schild'),
        'SnowWraith': ('schneegeist', 'Schneegeist', 'Schwebender Geist mit Eisklauen und Frosthauch'), 'FrostLantern': ('frostlaterne', 'Frostlaterne', 'Schwebende Laterne, schießt Frostfunken'),
        'IceScorpion': ('eisskorpion', 'Eisskorpion', 'Spuckt Eisdornen, sticht und kneift'), 'PolarFox': ('polarfuchs', 'Polarfuchs', 'Tier (Critter), läuft, frisst'),
        'FrostGiant': ('frostriese', 'Frostriese', 'Mini-Boss mit Eiskeule, stampft und wirft Brocken'), 'FrostColossus': ('koloss', 'Frostkoloss', 'Endgegner aus Gletscherblöcken mit Herzkristall')}
ct = []
for c in m['kreaturen']:
    k, n, d = desc[c['name']]
    ct.append(f"| `{k}` | {n} | `{c['name']}.glb` | {c['hoehe']} m | {c['dreiecke']} | {', '.join(c['clips'])} | {d} |")
ft = []
for f in m['angriffe']:
    phases = ', '.join(f"{k} {v['duration']} s" for k, v in f['clips'].items())
    ft.append(f"| `{f['id']}` | {f['name']} | {f['nutzer']} | {phases} | {f['beschreibung']} |")
nphase = sum(len(f['clips']) for f in m['angriffe']); nanim = sum(1 for x in m['modelle'] if x['clip'])
tmpl = open(os.path.join(ROOT, 'Quelle', 'README.vorlage.md')).read()
out = (tmpl.replace('{MODTAB}', modtab).replace('{CT}', '\n'.join(ct)).replace('{FT}', '\n'.join(ft)).replace('{KITTRIS}', f"{m['kit']['dreiecke']:,}".replace(',', '.'))
       .replace('{NPHASE}', str(nphase)).replace('{NANIM}', str(nanim)))
open(os.path.join(ROOT, 'README.md'), 'w').write(out)
print('README.md', len(out))
