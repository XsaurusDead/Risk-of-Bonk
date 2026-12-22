"""Erzherz (Stage 3, Die Kohlemine): Vorsatz, Atlas, Stoffe und Einstellungen."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', 'werkstatt'))
import grund, muster
PFX = 'EH'; NAME = 'erzherz'; TITEL = 'Erzherz'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
# Name, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern
STREIFEN = muster.belegen([('eiche', 256, 1.6, 0.20), ('altholz', 192, 1.6, 0.15), ('stein', 256, 1.6, 0.20), ('kohle', 160, 1.2, 0.09375), ('eisen', 160, 1.0, 0.078), ('metall', 96, 0.8, 0.0375), ('lack', 96, 1.0, 0.047), ('knochen', 96, 0.8, 0.0375), ('erz', 128, 1.2, 0.075),
    ('kristall', 96, 1.0, 0.047), ('samt', 96, 1.0, 0.047), ('chitin', 64, 0.8, 0.025), ('pilz', 64, 0.8, 0.025), ('leder', 64, 0.8, 0.025), ('papier', 64, 0.8, 0.025), ('erde', 64, 0.8, 0.025), ('seil', 32, 0.25, 0.012), ('lamelle', 32, 0.25, 0.0039), ('weiss', 16, 0.8, 0.00625)])
grund.ALIAS.update(rinde='altholz', moos='erde', halm='pilz', blatt='pilz', birke='eiche', putz='stein', bluete='pilz', stroh='altholz', ziegel='stein')
# Leuchtende Kristalle tragen die Kristalltextur; hart = blanke Steine ohne Eigenlicht
grund.einrichten(PFX, STREIFEN, extra=dict(aqua=dict(name='EH_Aqua', tex=True, emissive=(0.02, 0.17, 0.20), rough=0.22), lila=dict(name='EH_Lila', tex=True, emissive=(0.17, 0.045, 0.27), rough=0.22), gruen=dict(name='EH_Gruen', tex=True, emissive=(0.03, 0.24, 0.10), rough=0.3),
    glanz=dict(name='EH_Glanz', tex=True, rough=0.30, metal=0.0), licht=dict(name='EH_Licht', emissive=(1.0, 0.62, 0.24), rough=1.0)))

EICHE = [(0, '#3e2414'), (0.28, '#7a4c28'), (0.52, '#ab7844'), (0.75, '#cfa068'), (1, '#efcf9a')]
ALT = [(0, '#241a16'), (0.28, '#5a463a'), (0.52, '#8c7464'), (0.75, '#b8a08c'), (1, '#e2d0ba')]


def atlas():
    import grubenmuster as k; m = muster
    return m.atlas(STREIFEN, {'eiche': k.grubenholz(256, 100, EICHE), 'altholz': k.grubenholz(192, 140, ALT, 4.0, 1.0, 0.35, 0.45, 5), 'stein': k.grubenfels(256), 'kohle': k.kohle(160), 'eisen': k.eisen(160), 'metall': m.metall(96), 'lack': k.lack(96), 'knochen': k.knochen(96), 'erz': k.erz(128),
        'kristall': k.kristall(96), 'samt': m.samt(96), 'chitin': k.chitin(64), 'pilz': m.pilz(64), 'leder': m.leder(64), 'papier': m.papier(64), 'erde': k.grus(64), 'seil': m.seil(32), 'lamelle': m.lamelle(32), 'weiss': m.weiss(16)})


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); os.makedirs(d, exist_ok=True); Image.fromarray(f).save(f'{d}/{PFX}_Farbe.png'); Image.fromarray(n).save(f'{d}/{PFX}_Relief.png')
    for k in ('Farbe', 'Relief'): Image.open(f'{d}/{PFX}_{k}.png').save(f'{d}/{PFX}_{k}.jpg', quality=90, subsampling=0)
    print('Atlas fertig')
