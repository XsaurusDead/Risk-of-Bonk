"""PNG aus bilder.cjs -> kleine WebP für sternensiegel/werk.  python3 bilder_packen.py <png-Ordner> <Ziel>"""
import sys, os, glob
from PIL import Image, ImageChops
A, Z = sys.argv[1:3]; os.makedirs(Z, exist_ok=True); lade = lambda n: Image.open(f'{A}/{n}.png').convert('RGBA')
def ab(a, n, q=86): a.save(f'{Z}/{n}.webp', quality=q, alpha_quality=90, method=6)
for n in ('knopf', 'knopf_wahl', 'knopf_haupt', 'knopf_aus', 'knopf_rot', 'ring'):
    a = lade(n); a = a.crop(a.getchannel('A').getbbox()); ab(a, n, 90); print(n, a.size)
# Zeile: blasser Knopf für Kästen mit Text
a = Image.open(f'{Z}/knopf_aus.webp').convert('RGBA'); ab(a, 'zeile', 88)
for n in ('rahmen', 'krone', 'fuss'): ab(lade(n), n, 84)
# Leisten: Ranke der Krone, links und rechts am Himmelsschild vorbei
def weich(a, links):   # Schnittkante läuft aus
    b = max(1, int(a.width * .42)); m = Image.new('L', a.size, 255); [m.paste(int(255 * (i / b) ** 1.5), (i if links else a.width - 1 - i, 0, (i if links else a.width - 1 - i) + 1, a.height)) for i in range(b)]; a.putalpha(ImageChops.multiply(a.getchannel('A'), m)); return a
k = lade('krone'); w, h = k.size; r = weich(k.crop((int(w * .705), int(h * .55), w, int(h * .95))), True); ab(r, 'leiste'); l = weich(k.crop((0, int(h * .55), int(w * .295), int(h * .95))), False); d = Image.new('RGBA', (l.width + r.width, l.height)); d.paste(l, (0, 0)); d.paste(r, (l.width, 0)); ab(d, 'leiste2')
F = [Image.open(p).convert('RGBA') for p in sorted(glob.glob(f'{A}/emblem_*.png'))]; F[0].save(f'{Z}/emblem.webp', save_all=True, append_images=F[1:], duration=int(4000 / len(F)), loop=0, quality=48, alpha_quality=55, method=6, minimize_size=True)
for f in sorted(os.listdir(Z)): print(f, os.path.getsize(f'{Z}/{f}') // 1024, 'KB', end='  ')
