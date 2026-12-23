"""Kreaturen einer Stage bauen: python3 wesenbau.py <Stage-Ordner> [Name,Name] [--schnell]
Ergebnis: Modelle/Kreaturen/<Name>.glb (volle Fassung), $BAU/kreaturen/<Name>.glb und <Name>Quest.glb (Fassungen fürs Spiel)."""
import sys, os, glob, importlib, json, time
os.environ.setdefault('NUMBA_NUM_THREADS', '2')
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.abspath(sys.argv[1]); sys.path[:0] = [HIER, os.path.join(ST, 'Quelle')]
import stage, wteile
for f in sorted(glob.glob(os.path.join(ST, 'Quelle', 'k_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
BAU = os.environ.get('BAU', os.path.join(ST, 'Bau'))


MEHR = tuple(float(x) for x in os.environ.get('MEHR', '1.6,1.25').split(','))   # Gegner-Feinschliff: mehr Dreiecke für die PC- und Quest-Fassung
def eins(n):
    try: t = time.time(); w = wteile.REG[n]['fn'](); w.tri = tuple(int(a * b) for a, b in zip(w.tri, MEHR)); z = w.bauen(os.environ.get('VOLL') or f'{ST}/Modelle/Kreaturen', f'{BAU}/kreaturen', tex_voll=1024 if '--schnell' in sys.argv else min(3072, w.tex * 2)); return n, z, w.kasten, {k: round(v, 1) if not isinstance(v, list) else v for k, v in w.zeit.items()}, time.time() - t, sorted(w.clips), w.alt['box']
    except Exception as e: import traceback; return n, None, ' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}' for q in traceback.extract_tb(e.__traceback__)[::-1][:5]) + ' ' + repr(e)[:200]


if __name__ == '__main__':
    import multiprocessing as mp; arg = [a for a in sys.argv[2:] if not a.startswith('--')]; namen = arg[0].split(',') if arg else list(wteile.REG); tab = f'{BAU}/kreaturen.json'; os.makedirs(BAU, exist_ok=True); T = json.load(open(tab)) if os.path.exists(tab) else {}
    with mp.get_context('fork').Pool(min(int(os.environ.get('PROZ', 3)), len(namen))) as p:
        for r in p.imap_unordered(eins, namen):
            if r[1] is None: print('FEHLER', r[0], r[2], flush=True); continue
            n, z, box, zeit, t, clips, alt = r; T[n] = dict(de=wteile.REG[n]['de'], art=wteile.REG[n]['art'], fassungen=z, kasten=box, clips=clips); print(f"{n}: {z['voll']['tri']}/{z['pc']['tri']}/{z['q']['tri']} Dreiecke, {z['voll']['kb']}/{z['pc']['kb']}/{z['q']['kb']} kB, {t:.0f}s {zeit}\n   Kasten neu {box} alt {[[round(x, 2) for x in q] for q in alt]}", flush=True)
    json.dump(T, open(tab, 'w'), ensure_ascii=False, indent=1)
