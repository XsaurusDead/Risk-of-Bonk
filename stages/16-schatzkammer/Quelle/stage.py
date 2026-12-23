"""Schatzkammer: Beute, Handschuhe und Restliches. Benutzt Atlas, Stoffe und Baukasten der Zauberstäbe (Paket 15)."""
import os, sys, importlib.util
HIER = os.path.dirname(os.path.abspath(__file__)); Q15 = os.path.join(HIER, '..', '..', '15-zauberstaebe', 'Quelle')
_s = importlib.util.spec_from_file_location('stage15', os.path.join(Q15, 'stage.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
STREIFEN, MASS, muster, grund = _m.STREIFEN, _m.MASS, _m.muster, _m.grund
QF = .74   # Quest: gröber als die Stäbe, weil Hände, Robe und Beute dauernd zu sehen sind
PFX = 'SK'; TEX = 'ZS'; NAME = 'schatzkammer'; TITEL = 'Schatzkammer'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
