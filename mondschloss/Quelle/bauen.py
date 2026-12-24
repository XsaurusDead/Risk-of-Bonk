"""Alle Modelle bauen: python3 bauen.py [Name,Name] [--nur-einzeln]. Volle und leichte Fassung, Einzeldateien, Kits, manifest.json."""
import sys, os, json, zlib, time, pickle, importlib
import multiprocessing as mp
import numpy as np
import bau, asset, teile
for m in ('m_moebel', 'm_licht', 'm_haus', 'm_stoff', 'm_pflanzen', 'm_klein', 'm_sterne', 'm_figur'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + '.py')): importlib.import_module(m)
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..'); BAU = os.environ.get('BAU', os.path.join(HIER, '..', 'Bau')); LEICHT = 0.3; SPIEL = 0.62   # Feinheit: Einzeldateien 1.0, PC-Kit 0.62, Quest-Kit 0.3
KNAPP = {'Vorhang', 'TableLarge', 'Chair_1', 'Banner1Cloth', 'Banner2Cloth', 'Tisch_Rund', 'ArchGothic', 'Bench', 'BedTwin1', 'Fensterrahmen', 'CandleStickStand', 'MD_CandelabrumTall', 'Pflanze_8', 'Pflanze_6', 'Teppich_Laeufer', 'Teppich_Gross', 'Teppich_Rund', 'Kuppelrippe', 'Kuppelringe', 'Gelaenderpfosten', 'Gelaenderstab', 'Kaminfeuer', 'Lichterkranz', 'Barrel'}   # große oder oft gesetzte Modelle: auf der Quest noch gröber


def eins(job):
    name, q = job; e = teile.REG[name]; bau.S.q = 0.2 if q < 0.5 and name in KNAPP else q; bau.S.spar = False; bau.S.offen = True; bau.S.rng = np.random.default_rng(zlib.crc32(name.encode())); t = time.time()
    a = asset.Asset(name, e['de'], e['gruppe'], e['ersetzt'], e['note'], **e['k']); e['fn'](a); a.heilen(); a.falten(0.05 if q > 0.5 else 0.25); a.backen(48 if q > 0.5 else 32); a.weg = a.ausmisten() if q < 0.9 else 0
    if q < 0.9:   # rfmove.js dreht die Normalen nicht mit: Die Unterseite der Buchseite bekommt gleich das Licht von oben
        for p in a.teile:
            if p['mo'] and p['mo'].kind == 'blaettern': m = p['m']; m.N = np.where(m.N[:, 1:2] < 0, -m.N, m.N)
    return name, q, a, time.time() - t


def bauen(namen, stufen=('voll', 'spiel', 'leicht')):
    Q = {'voll': 1.0, 'spiel': SPIEL, 'leicht': LEICHT}; jobs = [(n, Q[s]) for s in stufen for n in namen]; out = {}
    with mp.get_context('fork').Pool(4) as p:
        for name, q, a, dt in p.imap_unordered(eins, jobs): out[(name, 'voll' if q > 0.9 else 'spiel' if q > 0.5 else 'leicht')] = a
    return {(n, s): out[(n, s)] for s in stufen for n in namen}   # feste Reihenfolge, damit gleiche Quellen gleiche Kits ergeben


def bilder(px, qual, relief=True):
    from PIL import Image; import io; out = {}
    for n in ['MO_Farbe'] + (['MO_Relief'] if relief else []):
        b = io.BytesIO(); Image.open(f'{ZIEL}/Texturen/{n}.png').convert('RGB').resize((px, px), Image.LANCZOS).save(b, 'WEBP', quality=qual, method=6); out[n] = b.getvalue()
    return out


def kit(A, art, pfad, px, qual, relief):
    from gltf import GLB; g = GLB(); B = bilder(px, qual, relief); T = {}
    def tex(n):
        if n not in T: T[n] = g.textur(B[n], 'image/webp', name=n)
        return T[n]
    c = asset.stoffe(g, lambda: tex('MO_Farbe'), (lambda: tex('MO_Relief')) if relief else None)
    for (n, q), a in A.items():
        if q == art and teile.REG[n]['kit'] != 'einzeln': a.knoten(g, c)
    return g.save(pfad)


if __name__ == '__main__':
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]; namen = arg[0].split(',') if arg else list(teile.REG); t0 = time.time(); os.makedirs(f'{ZIEL}/Modelle', exist_ok=True)
    A = bauen(namen); os.makedirs(f'{BAU}/mo', exist_ok=True)
    for (n, art), a in A.items():
        if art == 'voll': a.einzeln(f'{ZIEL}/Modelle/MO_{n}.glb')
        elif '--leicht' in sys.argv: a.einzeln(f'{BAU}/mo/MO_{n}.glb')
    for n in namen: v, l = A[(n, 'voll')], A[(n, 'leicht')]; lo, hi = v.ganz().box(); print(n.ljust(24), str(v.tris()).rjust(7), str(A[(n, 'spiel')].tris()).rjust(6), str(l.tris()).rjust(6), lo.round(3), hi.round(3), ' '.join(v.arten()))
    if '--kit' in sys.argv:
        os.makedirs(f'{BAU}/kit', exist_ok=True)
        for art, d, px, ql, rl in (('spiel', 'mondschloss.glb', 2048, 86, True), ('leicht', 'mondschloss_mobil.glb', 1024, 84, False)): print(d, kit(A, art, f'{BAU}/kit/{d}', px, ql, rl))
    print('unsichtbar, in den Spielfassungen gestrichen: PC', sum(a.weg for (n, q), a in A.items() if q == 'spiel'), 'Quest', sum(a.weg for (n, q), a in A.items() if q == 'leicht')); print('fertig', round(time.time() - t0, 1), 's')
