# ohnekreis.py: schneidet bei den Zauberszenen der Mine unten 6,5 % ab (dort steht ein Rest vom Fähigkeitenbaum im Bild)
import glob, sys
from multiprocessing import Pool
from PIL import Image
def f(p):
    im = Image.open(p).convert('RGB'); W, H = im.size
    h = int(H * .935); w = int(h * W / H); x = (W - w) // 2
    im.crop((x, 0, x + w, h)).resize((W, H), Image.LANCZOS).save(p, quality=95, comment=b'ok'); return 1
if __name__ == '__main__':
    L = sorted(q for n in sys.argv[1:] for q in glob.glob(f'film/{n}_*.jpg'))
    fertig = [q for q in L if Image.open(q).info.get('comment') != b'ok']
    with Pool(3) as P: print(len(L), sum(P.map(f, fertig, 16)))
