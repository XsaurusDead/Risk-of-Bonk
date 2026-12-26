"""Neue Bauten des Frostschlosses (Ebene 2): Vorsatz, Atlas und Stoffe von stages/2-reifkrone. Das Zusatzkit stage2_neu.glb kommt ohne Bilder ins Spiel."""
import os, sys
_HIER = os.path.dirname(os.path.realpath(__file__)); __file__ = os.path.abspath(os.path.join(_HIER, '..', '..', '2-reifkrone', 'Quelle', 'stage.py'))
sys.path.insert(0, os.path.dirname(__file__)); exec(compile(open(__file__).read(), __file__, 'exec')); NAME = 'stage2_neu'; sys.path.insert(0, _HIER)
