"""Lebendige Welten, Mondschloss: benutzt Vorsatz, Atlas und Stoffe von mondschloss/. Das Zusatzkit w0.glb kommt ohne Bilder ins Spiel."""
import os, sys
HIER = os.path.dirname(os.path.realpath(__file__)); W_ = os.path.abspath(os.path.join(HIER, '..', '..', '..')); sys.path.insert(0, HIER); sys.path.insert(1, os.path.join(W_, 'werkstatt')); sys.path += [os.path.join(W_, '..', 'mondschloss', 'Quelle'), os.path.join(W_, '17-lebendige-welten', 'Quelle')]
import grund, textur, asset
PFX = 'MO'; NAME = 'w0'; TITEL = 'Lebendige Welten, Mondschloss'; ZIEL = os.path.abspath(os.path.join(W_, '..', 'mondschloss'))
STREIFEN = dict(textur.STREIFEN)
for a, b in dict(rinde='nuss', halm='blatt', bluete='samt', weiss='papier', knochen='papier', fell='samt', holz='eiche', moos='blatt', stroh='seil', ziegel='stein', altholz='eiche', kohle='erde', lamelle='seiten', pilz='samt', birke='papier', schuppe='leder', eisen='metall').items(): STREIFEN.setdefault(a, STREIFEN[b])
grund.einrichten(PFX, STREIFEN)
for k in ('laub', 'gras', 'fenster', 'rinde', 'inhalt'): asset.STOFFE[k] = dict(asset.STOFFE['atlas'], double=False)   # das Schloss kennt nur den Atlas und die Leuchtstoffe
