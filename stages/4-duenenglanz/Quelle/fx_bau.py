"""Effekte bauen: python3 fx_bau.py [id,id …] [--roh]   Ausgabe nach ../v2/assets/spells/<id>/ (gepackt mit glb_pack.mjs der Spielkopie; RW und MESHOPT aus st.sh).
Schreibt $BAU/fx.json mit Größe, Dreiecken und Gelenken neben den alten Werten."""
import os, sys, json, subprocess, time
from fx_kern import FX, HIER
import fx_gegner, fx_kheret, fx_welt
ZIEL = os.path.join(HIER, '..', 'v2', 'assets', 'spells'); RW, BAU = os.environ['RW'], os.environ['BAU']
ALT = os.environ.get('ALT', RW)   # Ordner mit den alten Effekten; die eigene Spielkopie kann schon die neuen enthalten
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if not a.startswith('--')]; namen = A[0].split(',') if A else list(FX.ALLE); D = []; t0 = time.time()
    for n in namen: D.append((n, *FX.ALLE[n]().schreibe(ZIEL)))
    if '--roh' not in sys.argv: r = subprocess.run(['node', f'{RW}/tools/assets/glb_pack.mjs', *[d[1] for d in D]], capture_output=True, text=True); r.returncode and sys.exit(r.stderr)
    p = f'{BAU}/fx.json'; J = json.load(open(p)) if os.path.exists(p) else {}
    for n, f, roh, info in D:
        a = f'{ALT}/v2/assets/spells/{n}/{n}'; alt = os.path.getsize(a + '.glb'); aj = json.load(open(a + '.json'))['clips']; neu = os.path.getsize(f); J[n] = dict(kb=neu, alt_kb=alt, info=info, alt={k: v['triangles'] for k, v in aj.items()})
        for k, v in aj.items(): assert k in info and abs(info[k]['duration'] - v['duration']) < 1e-6 and info[k]['loop'] == v['loop'], (n, k, v, info.get(k))
        print(f"{n:14s} {neu / 1024:6.0f} KB (alt {alt / 1024:4.0f}, x{neu / alt:.1f})", {k: (v['triangles'], aj[k]['triangles'], v['joints']) for k, v in info.items()})
    json.dump(J, open(p, 'w'), indent=1); print(f'{time.time() - t0:.1f} s')
