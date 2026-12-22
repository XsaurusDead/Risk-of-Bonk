"""Wasser (für alle Ebenen): Seerosen, Fische, Ente, Libelle, Ufer, Steg und Boot. Vorsatz, Atlas und Einstellungen."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HIER, '..', '..', 'werkstatt')]; sys.path.append(os.path.join(HIER, '..', '..', '1-morgenhain', 'Quelle'))
import grund, muster
PFX = 'WA'; NAME = 'wasser'; TITEL = 'Wasser'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
# Name, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern
STREIFEN = muster.belegen([('eiche', 256, 1.6, 0.20), ('stein', 192, 1.6, 0.15), ('rinde', 160, 2.4, 0.1875), ('moos', 96, 1.2, 0.05625), ('samt', 64, 1.0, 0.03125), ('metall', 64, 0.8, 0.025), ('blatt', 96, 1.0, 0.046875), ('halm', 48, 1.0, 0.0234),
    ('bluete', 96, 1.0, 0.046875), ('pilz', 48, 0.8, 0.01875), ('papier', 32, 0.8, 0.0125), ('weiss', 16, 0.8, 0.00625), ('seil', 32, 0.25, 0.012), ('leder', 32, 0.8, 0.0125), ('erde', 32, 0.8, 0.0125),
    ('pad', 192, 1.0, 0.09375), ('fisch1', 224, 1.0, 0.109375), ('fisch2', 160, 1.0, 0.078125), ('gefieder', 112, 1.1, 0.06), ('flosse', 48, 1.0, 0.0234), ('fluegel', 48, 1.0, 0.0234)])
T = PFX + '_'
grund.einrichten(PFX, STREIFEN, {'bluet': dict(name=T + 'Bluete', tex=True, rough=0.55, glatt=True), 'nacht': dict(name=T + 'Nachtbluete', tex=True, emissive=(0.03, 0.11, 0.36), rough=0.4, glatt=True),
    'schiller': dict(name=T + 'Schiller', tex=True, emissive=(0.03, 0.10, 0.12), rough=0.2, glatt=True), 'leucht': dict(name=T + 'Leucht', emissive=(0.10, 0.62, 0.66), rough=0.4)})


def atlas():
    import haut; m = muster; eiche = [(0, '#4e3524'), (0.28, '#86664a'), (0.52, '#ae8c68'), (0.75, '#d0b08c'), (1, '#f0dabc')]
    return m.atlas(STREIFEN, {'eiche': m.holz(256, 700, eiche), 'stein': m.fels(192), 'rinde': m.rinde(160), 'moos': m.moos(96), 'samt': m.samt(64), 'metall': m.metall(64), 'blatt': m.blatt(96), 'halm': m.halm(48), 'bluete': haut.bluete(96), 'pilz': m.pilz(48),
        'papier': m.papier(32), 'weiss': m.weiss(16), 'seil': m.seil(32), 'leder': m.leder(32), 'erde': m.erde(32), 'pad': haut.pad(192), 'fisch1': haut.fische(224, ('koi_rot', 'koi_gold', 'koi_weiss', 'fischlein')), 'fisch2': haut.fische(160, ('eisfisch', 'hoehle', 'koi_rot', 'fischlein')),
        'gefieder': haut.gefieder(112), 'flosse': haut.flosse(48), 'fluegel': haut.fluegel(48)})


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); Image.fromarray(f).save(f'{d}/{PFX}_Farbe.png'); Image.fromarray(n).save(f'{d}/{PFX}_Relief.png')
    for k in ('Farbe', 'Relief'): Image.open(f'{d}/{PFX}_{k}.png').save(f'{d}/{PFX}_{k}.jpg', quality=90, subsampling=0)
