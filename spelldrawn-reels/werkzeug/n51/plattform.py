# plattform.py: macht aus einem Reel die drei Fassungen. i = wie entworfen; t = TikTok (Schild-Untertitel, Frage zum Schluss); y = YouTube Shorts (grosse Schrift mit Umriss, Aufruf zum Abonnieren, nahtlose Schleife)
import re
from schnitt import Text, _schrift
def passt(txt, f, g, sp, breit):   # Schriftgroesse auf die erlaubte Breite bringen
    b = lambda q: max(sum(_schrift(f, q).getlength(c) for c in z) + sp * len(z) for z in txt.split('\n')); return g if b(g) <= breit else int(g * breit / b(g))
def mach(s, pf):
    dun = getattr(s, 'dun', None)
    if pf == 'i':
        for x in s.texte:   # nichts darf an den Rand stossen
            if not x.k.get('fest') and 'g' in x.k: x.k['g'] = passt(x.text, x.k.get('f', 'inter-tight-800'), x.k['g'], x.k.get('sp', 0), 930)
        return dict(texte=s.texte, dun=dun)
    O = getattr(s, 'pf', {}).get(pf, {}); W = O.get('wort', {}); n = getattr(s, 'n_vor', len(s.texte)); L = []; st = O.get('stil', {})
    for x in s.texte[:n]:
        if x.k.get('fest'): L.append(x); continue
        txt = W.get(x.text, x.text)
        if txt is None: continue
        f0 = x.k.get('f', 'inter-tight-800'); g0 = x.k.get('g', 88); b0 = _schrift(f0, g0).getlength(x.text)
        if pf == 't': f = st.get('f', 'inter-tight-700'); g = passt(txt, f, st.get('g', 66 if g0 >= 84 else 56), 0, 820); k = dict(f=f, g=g, sp=0, schatten=0, farb=(18, 18, 20), kasten=((255, 255, 255), int(g * .34), int(g * .38), int(g * .02)))
        else: f = st.get('f', 'archivo-black-400'); txt = txt.upper(); g = passt(txt, f, st.get('g', min(118, max(76, int(g0 * .95)))), 0, 900); k = dict(f=f, g=g, sp=0, schatten=.3, farb=(255, 255, 255), umriss=max(7, int(g * .11)))
        if pf == 'y':
            for w in st.get('betont', ()):
                if re.search(r'(?<![A-Z0-9])' + re.escape(w.upper()) + r'(?![A-Z0-9])', txt): k['betont'] = w.upper()
        if '★' in txt: k['f'] = 'sterne-400'; k['g'] = 84
        L.append(Text(txt, x.t0, x.t1, min(x.y, 1180), x.x, art='cut' if x.art == 'cut' else 'pop', ein=min(x.ein, .22), aus=min(x.aus, .1), **k))
    # Zeilenabstand der Schilder angleichen: gleichzeitig sichtbare Zeilen duerfen sich nicht ueberdecken
    if pf == 't':
        for a in L:
            for b in L:
                if a is not b and a.t0 < b.t1 and b.t0 < a.t1 and a.y < b.y and b.y - a.y < 140: b.y = a.y + int((a.k['g'] + b.k['g']) * .5 * 1.24 + 18)
    for q in O.get('plus', ()): L.append(schild(pf, **q))
    e = getattr(s, 'et', None); E = O.get('ende') or {}
    if e is not None:
        if pf == 't':
            L.append(Text('Spelldrawn', e, s.d + 1, 860, art='pop', ein=.3, aus=0, f='inter-tight-900', g=124, sp=-3, farb=(255, 255, 255), umriss=8)); L.append(Text('coming soon to Meta Quest', e + .1, s.d + 1, 968, art='fade', ein=.25, aus=0, f='inter-tight-700', g=50, umriss=5))
            if E.get('frage'): L.append(schild('t', E['frage'], e + .25, s.d + 1, 1110))
            dun = (dun[0], dun[1] * .75) if dun else None
        else:
            L.append(Text('SPELLDRAWN', e, s.d - .12, 820, art='pop', ein=.25, aus=0, f='archivo-black-400', g=118, umriss=12)); L.append(Text('COMING SOON TO META QUEST', e + .08, s.d - .12, 924, art='pop', ein=.25, aus=0, f='archivo-black-400', g=48, umriss=7))
            if E.get('abo', True): L.append(knopf(E.get('knopf', 'SUBSCRIBE FOR MORE'), e + .3, s.d - .12, 1060))
            dun = (dun[0], dun[1] * .35) if dun else None
    return dict(texte=L, dun=dun)
def schild(pf, text, t0, t1, y=1110, g=54):
    if pf == 'y': g = passt(text.upper(), 'archivo-black-400', 64, 0, 860); return Text(text.upper(), t0, t1, y, art='pop', ein=.2, aus=.12, f='archivo-black-400', g=g, umriss=9, farb=(255, 222, 40))
    g = passt(text, 'inter-tight-700', g, 0, 820); return Text(text, t0, t1, y, art='pop', ein=.2, aus=.12, f='inter-tight-700', g=g, schatten=0, farb=(18, 18, 20), kasten=((255, 255, 255), int(g * .34), int(g * .38), 2))
def knopf(text, t0, t1, y): g = passt(text, 'inter-tight-900', 52, 0, 760); return Text(text, t0, t1, y, art='pop', ein=.25, aus=0, f='inter-tight-900', g=g, schatten=0, farb=(255, 255, 255), kasten=((222, 28, 48), 22, 34, 12))
