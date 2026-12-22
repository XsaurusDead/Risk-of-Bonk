import sys, os, glob; sys.argv = ['x', sys.argv[1]] ; exec(open(os.path.dirname(os.path.abspath(__file__)) + '/vorrat.py').read().split("if __name__")[0])
OK = {n for n, e in teile.REG.items() if e['fn'].__module__ == 'm_tore' or n in ('Kristall', 'Kristall_2', 'Amethyst', 'Leuchtpilz', 'Leuchtpilz_2', 'Knochen', 'Skull', 'Kohlehaufen')}
da = {}
for f in glob.glob(C + '/*.pkl'): da.setdefault(tuple(os.path.basename(f)[:-4].rsplit('_', 2)[:2]), []).append(f)
k = 0
for (n, s), L in da.items():
    if n in OK: os.replace(max(L, key=os.path.getmtime), pfad(n, s)); k += 1; L = [f for f in L if os.path.exists(f) and f != pfad(n, s)]
    for f in L: os.remove(f)
print(k, 'behalten')
