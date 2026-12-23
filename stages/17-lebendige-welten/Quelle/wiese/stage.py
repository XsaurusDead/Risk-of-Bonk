"""Lebendige Welten, Offenes Grasland: benutzt Vorsatz, Atlas und Stoffe von stages/1-morgenhain. Das Zusatzkit w1.glb kommt ohne Bilder ins Spiel."""
import os, sys
__file__ = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', '1-morgenhain', 'Quelle', 'stage.py'); __file__ = os.path.abspath(__file__)
sys.path.insert(0, os.path.dirname(__file__)); exec(compile(open(__file__).read(), __file__, 'exec')); NAME = 'w1'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(globals()['HIER'])), '..', '17-lebendige-welten', 'Quelle')))   # tierbau, lwbau
