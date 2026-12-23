"""Weltenkarte und Runenkodex: Angaben für doku.py. Gebaut wird mit bauen.py, bilder.py und fertig.py in diesem Ordner."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HIER, "..", "..", "werkstatt"), os.path.join(HIER, "..", "..", "..", "mondschloss", "Quelle")]
PFX = "SW"; NAME = "weltenkarte"; TITEL = "Weltenkarte und Runenkodex"; ZIEL = os.path.abspath(os.path.join(HIER, ".."))
