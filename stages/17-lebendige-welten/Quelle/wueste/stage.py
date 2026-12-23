"""Lebendige Welten, Versunkene Wüste: benutzt Vorsatz, Atlas und Stoffe von stages/4-duenenglanz. Das Zusatzkit w4.glb kommt ohne Bilder ins Spiel."""
import os, sys
__file__ = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', '4-duenenglanz', 'Quelle', 'stage.py'); __file__ = os.path.abspath(__file__)
exec(compile(open(__file__).read(), __file__, 'exec')); sys.path.insert(0, os.path.dirname(__file__)); NAME = 'w4'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(globals()['HIER'])), '..', '17-lebendige-welten', 'Quelle')))   # tierbau, lwbau
