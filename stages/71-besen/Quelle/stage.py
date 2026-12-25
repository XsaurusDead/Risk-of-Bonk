"""Besen: benutzt Atlas, Stoffe und Baukasten der Zauberstäbe (Paket 15). Maßstab 4:1, Flugrichtung +y, oben +z, rechts +x, Sitz im Ursprung."""
import os, sys, importlib.util
HIER = os.path.dirname(os.path.abspath(__file__)); Q15 = os.path.join(HIER, '..', '..', '15-zauberstaebe', 'Quelle')
_s = importlib.util.spec_from_file_location('stage15', os.path.join(Q15, 'stage.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
STREIFEN, muster, grund = _m.STREIFEN, _m.muster, _m.grund; MASS = 1 / 4
PFX = 'BE'; TEX = 'ZS'; NAME = 'besen'; TITEL = 'Besen'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
