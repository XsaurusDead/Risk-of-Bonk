"""Katalog.jpg aus Bildern im Spiel:  python3 katalog.py <Ordner der Bilder zgp_<Name>_g.png>  (tools/zbgross.cjs)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HIER = os.path.dirname(os.path.abspath(__file__)); B = sys.argv[1]
T = [('Schloss', 'Schloss Mondfels'), ('Muehle', 'Mühle am Klarbach'), ('See', 'Abend am Schwanensee'), ('Mine', 'Die Silberader'), ('Vulkan', 'Zorn des Aschenbergs'), ('Drachenhort', 'Smargar träumt'), ('Magier', 'Erzmagier Alwin'), ('Zauberin', 'Sternhexe Liora'), ('Alchemist', 'Meister Tobin'), ('Sternkarte', 'Karte der Wandelsterne')]
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20); W, H = 500, 400; I = Image.new('RGB', (4 * (W + 14) + 14, 3 * (H + 52) + 14), '#1b2142'); Z = ImageDraw.Draw(I)
for i, (n, t) in enumerate(T):
    r, c = (0, i) if i < 4 else (1, i - 4) if i < 8 else (2, i - 8 + 1); m = Image.open(f'{B}/zk_{n}_g.png').convert('RGB'); m = m.resize((W, H), Image.LANCZOS); x, y = 14 + c * (W + 14), 14 + r * (H + 52); I.paste(m, (x, y)); Z.text((x + W / 2, y + H + 22), t, '#fdf6e4', font=f, anchor='mm')
I.save(HIER + '/../Katalog.jpg', quality=88, optimize=True); print(I.size, os.path.getsize(HIER + '/../Katalog.jpg') // 1024, 'KB')
