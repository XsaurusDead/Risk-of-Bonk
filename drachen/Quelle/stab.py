"""Schnelle Strichfigur zum Prüfen der Bewegungen (ohne Netz): python3 stab.py lava <aus.jpg> Clip [Bilder] [seite|vorn|schraeg]"""
import sys, importlib
import numpy as np
from PIL import Image, ImageDraw
import bewegung as B


def zeichne(rig, bild, b=420, h=300, weit=13.0, blick='seite', mitte=(0, 3.4, -1), text=''):
    W, X, L, T, M, hh = bild; S = rig.S; im = Image.new('RGB', (b * 2, h * 2), (26, 20, 24)); d = ImageDraw.Draw(im); az = dict(seite=90, vorn=8, schraeg=42, hinten=170)[blick]; a = np.radians(az); re = np.array([np.cos(a), 0, -np.sin(a)]); ob = np.array([0, 1.0, 0]); tief = np.array([np.sin(a), 0, np.cos(a)])
    if blick == 'schraeg': ob = np.array([-.35 * np.sin(a), .937, -.35 * np.cos(a)])
    m = np.array(mitte, float); s = b * 2 / weit; P = lambda p: (b + (p - m) @ re * s, h - (p - m) @ ob * s)
    0 if hh.frei > 5 else d.line([P(np.array([0, -hh.frei, -9.0])), P(np.array([0, -hh.frei, 7.0]))], fill=(90, 70, 60), width=2); li = []
    for i, p in enumerate(S.P):
        n = S.N[i]; q = X[i]
        if p > 0 and not (n.startswith(('Clav', 'Thigh', 'Wing')) and S.N[p] in ('Chest', 'Hips')) and not n.startswith('Lid'): li.append((X[p], q, n))
    I = S.I
    for k, sg in (('L', 1), ('R', -1)):
        for j in range(rig.nf): e = X[I[f'Finger{j + 1}b{k}']] + W[I[f'Finger{j + 1}b{k}']] @ ((S.finger[j][2] - S.finger[j][1]) * [sg, 1, 1]); li.append((X[I[f'Finger{j + 1}b{k}']], e, 'Finger' + k))
        ec = [X[I[f'Finger{j + 1}b{k}']] + W[I[f'Finger{j + 1}b{k}']] @ ((S.finger[j][2] - S.finger[j][1]) * [sg, 1, 1]) for j in range(rig.nf)]; hf = X[I['Tail1']]; po = [P(x) for x in [X[I['Wing' + k]], X[I['WingFore' + k]], X[I['WingHand' + k]]] + ec + [hf]]; d.polygon(po, fill=(96, 34, 28) if k == 'L' else (60, 30, 40))
        for q, z in (('Fingers', .3), ('Toes', .3)): i = I[q + k]; li.append((X[i], X[i] + W[i] @ np.array([0, -.1, z]), q))
    i = I['Head']; li += [(X[i], X[i] + W[i] @ np.array([0, .05, 1.35]), 'Kopf'), (X[i], X[i] + W[i] @ np.array([.3, .55, -.7]), 'Horn'), (X[i], X[i] + W[i] @ np.array([-.3, .55, -.7]), 'Horn')]; j = I['Jaw']; li.append((X[j], X[j] + W[j] @ np.array([0, -.35, 1.1]), 'Kiefer')); t = I[f'Tail{rig.nt}']; li.append((X[t], X[t] + W[t] @ (S.schwanz[-1] - S.H[t]), 'Tail'))
    for a_, e, n in sorted(li, key=lambda x: (x[0] + x[1]) @ tief): c = (255, 190, 90) if n[-1] == 'L' else (120, 170, 255) if n[-1] == 'R' else (240, 235, 225); d.line([P(a_), P(e)], fill=c, width=5 if n[0] in 'NTSCHK' else 3)
    d.text((8, 6), text, fill=(255, 255, 255)); return im.resize((b, h), Image.LANCZOS)


def blatt(rig, name, fn, dauer, schleife, n=8, blick=('seite', 'schraeg'), sp=4, **kw):
    aus = B.clip(rig, fn, dauer, schleife); idx = np.linspace(0, len(aus) - 1, n + (1 if schleife else 0)).round().astype(int)[:n]; bl = [zeichne(rig, aus[i], blick=v, text=f'{name} {i / B.FPS:.2f} {v}', **kw) for v in blick for i in idx]; w, h = bl[0].size; o = Image.new('RGB', (w * sp, h * -(-len(bl) // sp))); [o.paste(b, (i % sp * w, i // sp * h)) for i, b in enumerate(bl)]; return o, aus
