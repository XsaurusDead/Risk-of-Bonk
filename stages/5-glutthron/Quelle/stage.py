"""Glutthron (Stage 5, Der Höllenschlund): Vorsatz, Atlas, Stoffe und Einstellungen."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', 'werkstatt'))
import grund, muster
PFX = 'GT'; NAME = 'glutthron'; TITEL = 'Glutthron'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
# Name, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern
STREIFEN = muster.belegen([('basalt', 256, 1.6, 0.20), ('stein', 192, 1.6, 0.15), ('obsidian', 128, 1.6, 0.10), ('lava', 256, 1.6, 0.20), ('kruste', 160, 1.6, 0.125), ('ader', 64, 1.6, 0.05), ('eisen', 128, 0.8, 0.05), ('metall', 96, 0.8, 0.0375),
    ('knochen', 96, 0.8, 0.0375), ('horn', 64, 0.8, 0.025), ('samt', 128, 1.0, 0.0625), ('eiche', 128, 1.6, 0.10), ('leder', 48, 0.8, 0.01875), ('papier', 48, 0.8, 0.01875), ('blatt', 64, 1.0, 0.03125), ('seil', 32, 0.25, 0.012), ('erde', 48, 0.8, 0.01875),
    ('schuppe', 96, 0.8, 0.0375), ('weiss', 16, 0.8, 0.00625)])
for a in ('rinde', 'moos', 'halm'): grund.ALIAS.setdefault(a, {'rinde': 'eiche', 'moos': 'kruste', 'halm': 'blatt'}[a])
# lava: Farbe = Leuchtbild · obsidian, glanz: glatte Stoffe, denen das Spiel eine Spiegelung der Lava gibt
grund.einrichten(PFX, STREIFEN, extra=dict(lava=dict(name='GT_Lava', tex=True, rough=0.9, leucht=True), obsidian=dict(name='GT_Obsidian', tex=True, rough=0.12), glanz=dict(name='GT_Glanz', tex=True, rough=0.34, metal=0.55)))


def _stoffe():
    """Stoffe der Werkstatt um das Leuchtbild (emissiveTexture) und den Metallwert erweitert; ersetzt ding.stoffe, die Werkstatt bleibt unverändert."""
    import ding; alt = ding.stoffe
    def stoffe(g, farbe, relief=None):
        f0 = alt(g, farbe, relief); c = {}
        def f(k):
            d = ding.STOFFE[k]
            if not (d.get('leucht') or d.get('metal')): return f0(k)
            if k not in c: c[k] = g.material(d['name'], rough=d['rough'], metal=d.get('metal', 0.0), base_tex=farbe(), normal_tex=relief() if relief else None, emis_tex=farbe() if d.get('leucht') else None)
            return c[k]
        return f
    ding.stoffe = stoffe
_stoffe()


def atlas():
    import glutmuster as k; m = muster; kohle = [(0, '#1c1412'), (0.28, '#4a3a32'), (0.52, '#7c675a'), (0.75, '#ab9484'), (1, '#dcc8b6')]
    return m.atlas(STREIFEN, {'basalt': k.basalt(256), 'stein': m.fels(192), 'obsidian': k.obsidian(128), 'lava': k.lava(256), 'kruste': k.kruste(160), 'ader': k.ader(64), 'eisen': k.eisen(128), 'metall': m.metall(96), 'knochen': k.knochen(96), 'horn': k.horn(64), 'samt': m.samt(128),
        'eiche': m.holz(128, 100, kohle), 'leder': m.leder(48), 'papier': m.papier(48), 'blatt': m.blatt(64), 'seil': m.seil(32), 'erde': k.asche(48), 'schuppe': k.schuppe(96), 'weiss': m.weiss(16)})


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); os.makedirs(d, exist_ok=True); Image.fromarray(f).save(f'{d}/{PFX}_Farbe.png'); Image.fromarray(n).save(f'{d}/{PFX}_Relief.png')
    for k in ('Farbe', 'Relief'): Image.open(f'{d}/{PFX}_{k}.png').save(f'{d}/{PFX}_{k}.jpg', quality=90, subsampling=0)
    print('Atlas fertig')
