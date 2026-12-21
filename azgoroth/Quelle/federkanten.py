"""Sucht die Punkte der Phönixflügel, die in irgendeiner Faltung am weitesten außen liegen (für die Bodenkorrektur in anim.py).
Aufruf nach Änderungen an den Flügeln: python3 federkanten.py  ->  federkanten.json"""
import json, numpy as np
import phoenix, drache
from anim import WING, HD, aa
from skelett import IDX

NAMEN = ['Wing', 'WingFore', 'WingHand', 'Finger1', 'Finger2', 'Finger3', 'Finger4']


def main():
    t = drache.join(list(phoenix.build(1).values())); ids = [IDX[n + 'L'] for n in NAMEN]; W = t.W[:, ids]; ok = W.sum(1) > 0.98; V, W = t.V[ok], W[ok]; W = W / W.sum(1, keepdims=True)
    rng = np.random.default_rng(1); D = rng.normal(size=(500, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; best = set(); n, ang = WING['L']
    for f in np.linspace(0, 1, 9):
        R = [aa(n, np.sign(ang[0]) * 34 * f)]; R.append(R[0] @ aa(n, -np.sign(ang[0]) * 78 * f)); R.append(R[1] @ aa(n, np.sign(ang[0]) * 62 * f)); P = [HD[ids[0]]]
        P.append(P[0] + R[0] @ (HD[ids[1]] - HD[ids[0]])); P.append(P[1] + R[1] @ (HD[ids[2]] - HD[ids[1]]))
        for k in range(4): R.append(R[2] @ aa(n, 0.8 * f * ang[k])); P.append(P[2] + R[2] @ (HD[ids[3 + k]] - HD[ids[2]]))
        X = sum(W[:, i:i + 1] * (P[i] + (V - HD[ids[i]]) @ R[i].T) for i in range(7)); best |= set((X @ D.T).argmax(0).tolist())
    best = sorted(best); keep = [best[0]]   # dicht beieinander liegende Punkte weglassen
    for b in best:
        if min(np.linalg.norm(V[b] - V[k]) for k in keep) > 0.12: keep.append(b)
    json.dump(dict(knochen=NAMEN, punkte=[[*np.round(V[k], 3).tolist(), *np.round(W[k], 3).tolist()] for k in keep]), open(__file__.replace('.py', '.json'), 'w')); print(len(best), len(keep), 'Punkte')


if __name__ == '__main__': main()
