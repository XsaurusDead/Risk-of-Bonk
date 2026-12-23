"""Lebendige Welten, Höllenschlund: benutzt Vorsatz, Atlas und Stoffe von stages/5-glutthron. Das Zusatzkit w5.glb kommt ohne Bilder ins Spiel."""
import os, sys
__file__ = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', '5-glutthron', 'Quelle', 'stage.py'); __file__ = os.path.abspath(__file__)
sys.path.insert(0, os.path.dirname(__file__)); exec(compile(open(__file__).read(), __file__, 'exec')); NAME = 'w5'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(globals()['HIER'])), '..', '17-lebendige-welten', 'Quelle')))   # tierbau, lwbau
