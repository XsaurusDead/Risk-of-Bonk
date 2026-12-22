"""Grundlage der Stage-Pakete: nutzt den Baukasten des Mondschlosses (Formen, Umgebungsschatten, Export) mit eigenem Vorsatz,
eigenem Textur-Atlas und zusätzlichen Stoffen für Laub, Gras und Fenster. Vor allen anderen Modulen einmal einrichten() aufrufen."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); WURZEL = os.path.abspath(os.path.join(HIER, '..', '..'))
for p in (HIER, os.path.join(WURZEL, 'mondschloss', 'Quelle'), os.path.join(WURZEL, 'azgoroth', 'Quelle')):
    if p not in sys.path: sys.path.append(p)   # hinten anhängen: gleichnamige Module der Stage gehen vor


ALIAS = {'nuss': 'eiche', 'schnitz': 'eiche', 'gold': 'metall', 'runen': 'metall', 'email': 'weiss', 'seiten': 'papier', 'stick': 'samt'}   # Streifen des Schlosses, die es hier nicht gibt


def einrichten(pfx, streifen, extra=None):
    import textur; textur.STREIFEN.clear(); textur.STREIFEN.update(streifen)
    for a, b in ALIAS.items(): textur.STREIFEN.setdefault(a, streifen[b])
    import bau, asset
    for k in ('laub', 'gras', 'fenster', 'rinde', 'inhalt'):
        if k not in bau.MATS: bau.MATS.append(k)
    asset.PFX = pfx + '_'; S = asset.STOFFE; T = pfx + '_'
    for d in S.values(): d['name'] = T + d['name'].split('_', 1)[1]
    S['laub'] = dict(name=T + 'Leaves_Laub', tex=True, rough=0.9, double=True, glatt=True)      # wiegt sich im Wind, färbt sich im Herbst
    S['gras'] = dict(name=T + 'Grass', tex=True, rough=0.9, double=True, glatt=True)
    S['fenster'] = dict(name=T + 'Fenster', tex=True, rough=0.4, glatt=True)
    S['inhalt'] = dict(name=T + 'Inhalt', tex=True, rough=0.25, glatt=True)      # Trankfüllung: das Spiel färbt sie um
    S['rinde'] = dict(name=T + 'Rinde', tex=True, rough=0.95)
    for k, d in (extra or {}).items():
        if k not in bau.MATS: bau.MATS.append(k)
        S[k] = d
    return bau, asset


def leihen(modul):
    """Ein Modellmodul des Schlosses laden, ohne dessen Modelle anzumelden (nur die Hilfsfunktionen)."""
    import importlib, teile; alt = dict(teile.REG); m = importlib.import_module(modul); teile.REG.clear(); teile.REG.update(alt); return m
