import sys, json, os, time; from multiprocessing import Pool; sys.path.insert(0, os.path.dirname(__file__)); import miniatur as mi, numpy as np
D = '/tmp/claude-0/s/770833075347/scratchpad/mini'
def f(a): t = time.time(); r = mi.einer(a[0], D, a[1]); return a[0], {k: (len(v['F']), len(v['P'])) for k, v in r.items()}, round(time.time() - t, 1), r
if __name__ == '__main__':
    Z = {z['n']: z for e in sys.argv[1] for z in json.load(open(f'{D}/ebene{e}.json'))}; J = [(n, Z[n]) for n in sys.argv[2].split(',')]
    aus = []
    with Pool(3) as p:
        for n, k, t, r in p.imap(f, J): print(n, k, t); aus.append((n, r))
    x = 0; S = []; off = 0   # Vorführung: je Baustein pc hinten, q vorn, als eine Datei
    import pickle; pickle.dump(aus, open('/tmp/claude-0/s/770833075347/scratchpad/mini/probe.pk', 'wb'))
    json.dump([dict(n=n + '/' + k, **{q: np.round(np.asarray(v[q], float).ravel(), 4).tolist() if q != 'F' else v[q].ravel().tolist() for q in 'PNCF'}) for n, r in aus for k in ('pc', 'q') for v in [r[k]]], open(D + '/probe.json', 'w'))
