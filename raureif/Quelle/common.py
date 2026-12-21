"""Farben und wiederkehrende Bauteile für Raureif."""
import numpy as np
from geo import *

# Palette (sRGB)
P = dict(
    stein='#c2d7ee', stein2='#a8c2e2', stein3='#8ba8d0', fuge='#8aa3bf', weiss='#e9f2fc',
    dach='#5b98e6', dach2='#a2d2ff', dach3='#2f62b0', gold='#e8b84c', gold2='#b7862e',
    eis='#a9dcf5', eis2='#cdeefc', eis3='#7fc3ea', eistief='#4f97c9', glas='#8fd6ff',
    rune='#86ecff', runeh='#d8fbff', schnee='#f3f8fd', schnee2='#e2ecf6',
    fels='#7f90a6', fels2='#66778e', fels3='#95a6ba', holz='#7d5a3c', holz2='#5f432c', holz3='#9b7550',
    fell='#cdb99c', fell2='#8f7457', leder='#7a4b33', stoff='#2f4f9a', stoff2='#5a7fd0', rot='#9e3341',
    tanne='#2f6d60', tanne2='#4c9179', tanne3='#22544c', rinde='#5c4a42', birke='#e8e4dc',
    knochen='#e6dcc8', knochen2='#c9bca2', metall='#9aa6b4', metall2='#6d7887', dunkel='#26324a',
    flamme='#ffd27a', flamme2='#ff9a3c', frostflamme='#bff4ff', violett='#b88cff', beere='#4fd0ff')


def pointed_arch(w=2.0, h=3.0, spring=0.55, n=6):
    """Umriss eines Spitzbogens (Fenster/Tor), unten offen, als Polygon gegen den Uhrzeigersinn."""
    r = w * 0.9; ys = h * spring; pts = [(w / 2, 0)]
    # rechter Bogen: Kreis mit Mittelpunkt (w/2 - r, ys)
    cx = w / 2 - r; top = np.sqrt(max(r * r - cx * cx, 0))
    for i in range(n + 1):
        a = i / n
        y = ys + (h - ys) * a; ang = np.arcsin(min(1, (y - ys) / r * (top / (h - ys)) if h > ys else 0))
        x = cx + r * np.cos(ang)
        pts.append((x, y))
    pts[-1] = (0, h)
    left = [(-x, y) for x, y in pts[::-1][1:]]
    return pts + left


def arch_frame(w=2.0, h=3.0, thick=0.35, depth=0.4, col='#eef5fb', mat='solid', n=7):
    """Bogenrahmen aus Steinen (Spitzbogen), Öffnung bleibt frei."""
    out = M()
    ys = h * 0.55; r = w * 0.9; cx = w / 2 - r
    pts = []
    for i in range(n + 1):
        y = ys + (h - ys) * i / n
        x = cx + np.sqrt(max(r * r - (y - ys) ** 2 * (r * r - cx * cx) / ((h - ys) ** 2), 0))
        pts.append((x if i < n else 0, y))
    full = [(w / 2, 0), (w / 2, ys * 0.5)] + pts
    full = full + [(-x, y) for x, y in full[::-1][1:]]
    for (x0, y0), (x1, y1) in zip(full[:-1], full[1:]):
        L = np.hypot(x1 - x0, y1 - y0); ang = np.degrees(np.arctan2(y1 - y0, x1 - x0))
        stone = box(L + thick * 0.15, thick, depth, col, mat, center_y=True).r(0, 0, ang).t((x0 + x1) / 2, (y0 + y1) / 2, 0)
        # Steine radial nach außen schieben
        dx, dy = (y1 - y0) / (L or 1), -(x1 - x0) / (L or 1)
        out = out + stone.t(dx * thick * 0.5 * -1, dy * thick * 0.5 * -1, 0)
    return out


def window(w=0.7, h=1.4, depth=0.12, glow=True, frame='#eef5fb'):
    poly = pointed_arch(w, h, 0.6, 4)
    pane = extrude(poly, depth, P['glas'] if glow else P['dunkel'], 'rune' if glow else 'solid')
    pane.V[:, 2] *= 0.5
    fr = arch_frame(w + 0.12, h + 0.08, 0.1, depth * 1.6, frame, 'solid', 4)
    return pane + fr


def crenel_ring(R=2.0, n=12, y=0.0, w=0.45, h=0.5, d=0.35, col='#d3e1ee'):
    out = M()
    for i in range(n):
        a = i / n * 360
        out = out + box(w, h, d, col).t(0, y, R).r(0, a, 0)
    return out


def spire_roof(R=1.2, h=3.0, n=8, flare=0.18, col='#4e7cc2', col2='#6b98d8', finial=True, ball=True):
    prof = [(R * (1 + flare), 0), (R * 0.98, h * 0.08), (R * 0.55, h * 0.45), (R * 0.2, h * 0.82), (0, h)]
    m = lathe(prof, n, col).grad(col, col2, lo=0, hi=h).vary(0.05)
    out = m
    if finial:
        out = out + cyl(0.05, h * 0.25, 5, col=P['gold'], mat='gold').t(0, h * 0.95, 0)
        if ball: out = out + ico(0.09, 0, P['gold'], 'gold').t(0, h * 1.1, 0)
    return out


def tower(R=1.4, H=8.0, roof=4.0, n=8, crenels=True, windows=3, seed=1, roof_col=None, body_col=None, gold_band=True):
    """Schlanker Schlossturm mit Spitzdach wie im Referenzbild."""
    bc = body_col or P['stein']
    body = lathe([(R * 1.06, 0), (R, 0.6), (R * 0.96, H)], n, bc).grad(P['stein3'], bc, lo=0, hi=H * 0.6).vary(0.04, seed)
    band1 = lathe([(R * 1.12, 0), (R * 1.12, 0.35)], n, P['weiss'])
    band2 = lathe([(R * 1.02, H - 0.05), (R * 1.18, H + 0.18), (R * 1.18, H + 0.42), (R * 1.0, H + 0.5)], n, P['weiss'])
    out = body + band1 + band2.t(0, 0, 0)
    if gold_band: out = out + lathe([(R * 1.19, H + 0.42), (R * 1.19, H + 0.5)], n, P['gold'], 'gold', cap0=False, cap1=False)
    top = H + 0.5
    if crenels:
        out = out + crenel_ring(R * 1.06, n * 2 if n < 10 else n, top, R * 0.32, 0.38, 0.28, P['weiss'])
        roofy = top + 0.1
    else:
        roofy = top
    rc = roof_col or P['dach']
    out = out + spire_roof(R * 0.98 if crenels else R * 1.1, roof, n, 0.16, rc, P['dach2'] if rc == P['dach'] else rc).t(0, roofy, 0)
    for k in range(windows):
        y = H * (0.3 + 0.55 * k / max(1, windows - 1)) if windows > 1 else H * 0.6
        a = (k * 137 + seed * 31) % 360
        win = window(0.38 * R / 1.4 + 0.12, 0.85 * R / 1.4 + 0.25, 0.1).t(0, y, R * 0.97).r(0, a, 0)
        out = out + win
    return out


def snow_on(m, thresh=0.55, jit=0.25, seed=5):
    return m.snow(thresh, P['schnee'], 'snow', jit, seed)
