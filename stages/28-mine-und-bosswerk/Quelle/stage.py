"""Mine und Bosswerk: Vorsatz, Atlas und Stoffe sind die des Bosswerks (8-bosskampf), denn im Spiel liegt alles in einem Bausatz (bosswerk.glb)."""
import os, sys
_8 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '8-bosskampf', 'Quelle'); sys.path.append(_8)
exec(compile(open(os.path.join(_8, 'stage.py'), encoding='utf8').read().replace("TITEL = 'Bosswerk'", "TITEL = 'Mine und Bosswerk'").replace("if __name__ == '__main__':", "if False:"), 'stage.py', 'exec'))
