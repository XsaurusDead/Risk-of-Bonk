# offen.py <commit> <nr…>: Karten aller noch nicht eingeplanten Posts dieser Reels (geplant.txt führt Buch, damit nichts doppelt kommt)
import sys, subprocess
from plan import A
G = {tuple(l.split()[1:]) for l in open('geplant.txt') if l.strip()}
for x in A:
    if x['nr'] in sys.argv[2:] and (x['p'], x['nr']) not in G: print('##', x['tag'], x['p'], x['nr'], x['zeit']); print(subprocess.run([sys.executable, 'karte.py', sys.argv[1], x['nr'], x['p'], f"{x['tag']}T{x['zeit']}:00"], capture_output=True, text=True).stdout)
