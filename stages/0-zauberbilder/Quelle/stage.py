"""Zauberbilder: Angaben für doku.py. Gebaut wird mit bauen.py in diesem Ordner."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HIER, '..', '..', 'werkstatt'), os.path.join(HIER, '..', '..', '..', 'mondschloss', 'Quelle')]
PFX = 'ZB'; NAME = 'zauberbilder'; TITEL = 'Zauberbilder'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
