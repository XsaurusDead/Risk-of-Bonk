"""Reifkrone (Stage 2, Das Frostschloss): Vorsatz, Atlas und Einstellungen."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', 'werkstatt'))
import grund, muster
PFX = 'RK'; NAME = 'reifkrone'; TITEL = 'Reifkrone'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
# Name, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern
STREIFEN = muster.belegen([('eisstein', 256, 2.0, 0.25), ('stein', 160, 1.6, 0.125), ('eis', 192, 1.6, 0.15), ('schnee', 128, 1.4, 0.0875), ('eiche', 208, 1.6, 0.1625), ('rinde', 160, 2.4, 0.1875), ('birke', 64, 1.6, 0.05), ('samt', 96, 1.0, 0.047),
    ('fell', 96, 0.9, 0.042), ('metall', 96, 0.8, 0.0375), ('ziegel', 96, 0.8, 0.0375), ('knochen', 96, 1.2, 0.056), ('halm', 64, 1.0, 0.03125), ('blatt', 64, 1.0, 0.03125), ('pilz', 48, 0.8, 0.01875), ('lamelle', 32, 0.25, 0.0039),
    ('papier', 64, 0.8, 0.025), ('leder', 48, 0.8, 0.01875), ('seil', 32, 0.25, 0.012), ('erde', 32, 0.8, 0.0125), ('weiss', 16, 0.8, 0.00625)])
# klares Eis: eigener Stoff, damit das Spiel ihm Randlicht und inneres Leuchten geben kann (v2/js/reifkrone.js)
grund.einrichten(PFX, STREIFEN, {'eis': dict(name='RK_Eis', tex=True, rough=0.16, emissive=(0.010, 0.050, 0.075))})
import textur
textur.STREIFEN.update({'moos': STREIFEN['schnee'], 'putz': STREIFEN['stein'], 'bluete': STREIFEN['blatt'], 'stroh': STREIFEN['seil']})   # Schnee übernimmt die Rolle des Mooses: gestein.klotz legt ihn als Polster auf
HOLZ = [(0, '#3e2c26'), (0.28, '#75523f'), (0.52, '#a37a5a'), (0.75, '#cda785'), (1, '#f2dcc0')]


def atlas():
    import streifen as s; m = muster
    return m.atlas(STREIFEN, {'eisstein': s.eisstein(256), 'stein': m.fels(160), 'eis': s.eis(192), 'schnee': s.schnee(128), 'eiche': m.holz(208, 100, HOLZ), 'rinde': m.rinde(160), 'birke': m.birke(64), 'samt': m.samt(96), 'fell': s.fell(96), 'metall': m.metall(96), 'ziegel': m.ziegel(96),
        'knochen': s.knochen(96), 'halm': m.halm(64), 'blatt': m.blatt(64), 'pilz': m.pilz(48), 'lamelle': m.lamelle(32), 'papier': m.papier(64), 'leder': m.leder(48), 'seil': m.seil(32), 'erde': m.erde(32), 'weiss': m.weiss(16)})


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); Image.fromarray(f).save(f'{d}/{PFX}_Farbe.png'); Image.fromarray(n).save(f'{d}/{PFX}_Relief.png')
    for k in ('Farbe', 'Relief'): Image.open(f'{d}/{PFX}_{k}.png').save(f'{d}/{PFX}_{k}.jpg', quality=90, subsampling=0)
    print('Atlas fertig')
