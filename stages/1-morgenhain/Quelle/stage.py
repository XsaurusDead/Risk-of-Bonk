"""Morgenhain (Stage 1, Offenes Grasland): Vorsatz, Atlas und Einstellungen."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', 'werkstatt'))
import grund, muster
PFX = 'MH'; NAME = 'morgenhain'; TITEL = 'Morgenhain'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
# Name, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern
STREIFEN = muster.belegen([('eiche', 256, 1.6, 0.20), ('stein', 256, 1.6, 0.20), ('rinde', 256, 2.4, 0.30), ('birke', 96, 1.6, 0.075), ('putz', 128, 1.6, 0.10), ('moos', 128, 1.2, 0.075), ('samt', 128, 1.0, 0.0625),
    ('metall', 96, 0.8, 0.0375), ('blatt', 128, 1.0, 0.0625), ('halm', 64, 1.0, 0.03125), ('bluete', 64, 1.0, 0.03125), ('pilz', 64, 0.8, 0.025), ('papier', 64, 0.8, 0.025), ('stroh', 64, 0.8, 0.025),
    ('ziegel', 96, 0.8, 0.0375), ('leder', 48, 0.8, 0.01875), ('seil', 32, 0.25, 0.012), ('lamelle', 32, 0.25, 0.0039), ('erde', 32, 0.8, 0.0125), ('weiss', 16, 0.8, 0.00625)])
grund.einrichten(PFX, STREIFEN)


def atlas():
    m = muster; eiche = [(0, '#5c361e'), (0.28, '#96643a'), (0.52, '#c08c54'), (0.75, '#dcae74'), (1, '#f4d6a4')]
    return m.atlas(STREIFEN, {'eiche': m.holz(256, 100, eiche), 'stein': m.fels(256), 'rinde': m.rinde(256), 'birke': m.birke(96), 'putz': m.putz(128), 'moos': m.moos(128), 'samt': m.samt(128), 'metall': m.metall(96), 'blatt': m.blatt(128),
        'halm': m.halm(64), 'bluete': m.bluete(64), 'pilz': m.pilz(64), 'papier': m.papier(64), 'stroh': m.stroh(64), 'ziegel': m.ziegel(96), 'leder': m.leder(48), 'seil': m.seil(32), 'lamelle': m.lamelle(32), 'erde': m.erde(32), 'weiss': m.weiss(16)})


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); Image.fromarray(f).save(f'{d}/{PFX}_Farbe.png'); Image.fromarray(n).save(f'{d}/{PFX}_Relief.png')
    for k in ('Farbe', 'Relief'): Image.open(f'{d}/{PFX}_{k}.png').save(f'{d}/{PFX}_{k}.jpg', quality=90, subsampling=0)
    print('Atlas fertig')
