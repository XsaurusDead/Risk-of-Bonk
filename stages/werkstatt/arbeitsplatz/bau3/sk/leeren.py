import sys, os, glob; mods = sys.argv[2].split(','); sys.argv = ['x', sys.argv[1]]; exec(open(os.path.dirname(os.path.abspath(__file__)) + '/vorrat.py').read().split("if __name__")[0])
k = 0
for n, e in teile.REG.items():
    if e['fn'].__module__ in mods:
        for f in glob.glob(f'{C}/{n}_*.pkl'):
            if os.path.basename(f)[:-4].rsplit('_', 2)[0] == n: os.remove(f); k += 1
print(k, 'gelöscht')
