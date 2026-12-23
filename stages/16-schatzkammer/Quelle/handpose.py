"""Handskelett (rechte Hand: Finger +y, Handfläche +z, Daumen +x; Einheit = 1/8 m) und Griffhaltungen, per Ausgleichsrechnung an Gegenstände angelegt."""
import numpy as np
from scipy.optimize import least_squares
FINGER = {   # Grundgelenk, Glieder, Halbmesser an den vier Stellen, Spreizung in Ruhe (Grad, + = zum Daumen)
    'Zeige': ((.236, .800, .000), (.315, .205, .155), (.093, .080, .071, .056), 11), 'Mittel': ((.080, .842, -.018), (.345, .230, .165), (.095, .082, .073, .058), 3),
    'Ring': ((-.078, .808, -.012), (.315, .215, .160), (.091, .078, .070, .056), -5), 'Klein': ((-.224, .730, .010), (.245, .160, .135), (.081, .068, .061, .048), -15)}
DAUMEN = np.array([(.175, .170, .060), (.385, .440, .125), (.505, .660, .165), (.590, .850, .185)]); DR = (.140, .104, .089, .068)
def rx(w): c, s = np.cos(w), np.sin(w); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(w): c, s = np.cos(w), np.sin(w); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def ra(ax, w): ax = np.asarray(ax, float) / np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(w) * K + (1 - np.cos(w)) * K @ K
def punkte(n):   # Ruhelage: Gelenke eines Fingers
    if n == 'Daumen': return DAUMEN.copy()
    p, l, _, sp = FINGER[n]; d = rz(-np.radians(sp)) @ np.array([0, 1, 0]); return np.array([np.array(p) + d * q for q in np.cumsum([0, *l])])
def achsen(n):
    """Beugeachse und Spreizachse in Ruhelage."""
    P = punkte(n)
    if n != 'Daumen': d = (P[1] - P[0]) / np.linalg.norm(P[1] - P[0]); b = np.array([1, 0, 0]) - d * d[0]; return [b / np.linalg.norm(b)] * 3, np.array([0, 0, 1.])
    m = np.array([-.62, .10, .78]); B = [];
    for i in range(3): d = P[i + 1] - P[i]; b = np.cross(d, m); B.append(b / np.linalg.norm(b))
    return B, m
def drehungen(n, w):
    """w = (spreizen, beugen1, beugen2, beugen3[, rollen]) in Bogenmaß → Drehung je Knochen im Raum des Elternknochens (Ruhelage ohne Drehung)."""
    B, s = achsen(n); R0 = ra(s, w[0]) @ ra(B[0], w[1])
    if n == 'Daumen': P = punkte(n); R0 = R0 @ ra(P[1] - P[0], w[4])
    return [R0, ra(B[1], w[2]), ra(B[2], w[3])]
def lage(n, w):
    P = punkte(n); R = np.eye(3); X = [P[0]]
    for i, r in enumerate(drehungen(n, w)): R = R @ r; X.append(X[-1] + R @ (P[i + 1] - P[i]))
    return np.array(X)
def proben(n, w, k=5):
    X = lage(n, w); r = DR if n == 'Daumen' else FINGER[n][2]; t = np.linspace(0, 1, k); return np.concatenate([X[i] + (X[i + 1] - X[i]) * t[:, None] for i in range(3)]), np.concatenate([r[i] + (r[i + 1] - r[i]) * t for i in range(3)]), np.repeat(np.arange(3), k)
RUHE = dict(Zeige=(-6, 12, 18, 10), Mittel=(-2, 18, 24, 14), Ring=(1, 24, 28, 16), Klein=(4, 26, 28, 16), Daumen=(0, 8, 8, 8, 0))
ZU = dict(Zeige=-10, Mittel=-3, Ring=4, Klein=12)   # Finger geschlossen
GRENZE = dict(finger=((-19, -12, 0, 0), (19, 92, 112, 78)), daumen=((-38, -30, -12, -8, -50), (38, 42, 58, 78, 50)))
def feld_stab(p, d, r):
    p, d = np.asarray(p, float), np.asarray(d, float) / np.linalg.norm(d)
    return lambda X: np.linalg.norm((X - p) - ((X - p) @ d)[:, None] * d, axis=1) - r
def feld_ebene(z): return lambda X: z - X[:, 2]
def handteller(X, r): t = np.clip(np.minimum((.86 - X[:, 1]) / .08, (X[:, 1] + .1) / .1), 0, 1); return X[:, 2] - (.125 + r * .92) * t - (1 - t) * -9
def greife(feld, anker=None, ruhe=RUHE, an=(1, 1, 1), nur=None, frei=None, eng=1.0, daumen=None):
    """Finger legen sich an ein Abstandsfeld. frei: Finger mit festen Winkeln (Grad)."""
    W = {}; ndx = []
    for n in ('Zeige', 'Mittel', 'Ring', 'Klein', 'Daumen'):
        if frei and n in frei: W[n] = np.radians(frei[n]); ndx.append(n); continue
        d = n == 'Daumen'; lo, hi = [np.radians(q) for q in GRENZE['daumen' if d else 'finger']]; w0 = np.array((anker or {}).get(n, ruhe[n]), float); w0[0] += 0 if d or not anker or n not in anker else ZU[n]; w0 = np.radians(w0)
        def f(w):
            X, r, g = proben(n, w); e = feld(X) - r; z = []; z.append(np.minimum(e + .004, 0) * 30)
            for i in range(3):
                q = np.abs(e[g == i]); z.append([an[i] * eng * (q.min() if i else q[-2:].min()) * 5])
            if not d: z.append(np.minimum(handteller(X[5:], r[5:]), 0) * 14)
            else: z.append(np.minimum(handteller(X[6:], r[6:]), 0) * 10)
            for m in ndx: A, ra_, _ = proben(m, W[m]); D = np.linalg.norm(X[4:, None] - A[None, 4:], axis=-1) - (r[4:, None] + ra_[None, 4:]) * .94; z.append([np.minimum(D, 0).min() * 14 if not d else np.minimum(D, 0).min() * 20])
            if d and daumen: Q = lage(n, w); z = [q for i, q in enumerate(z) if i not in (1, 2, 3)]; o = daumen(W); z.append((Q[3] - o[0]) * 6); z.append((Q[2] - o[1]) * 3)
            z.append((w - w0) * np.r_[.45, [.10] * (len(w) - 1)]); return np.concatenate([np.ravel(q) for q in z])
        best = None
        for s in ((0, 0, 0, 0, 0), (0, 45, 50, 30, 0), (0, 75, 80, 40, 0), (10, 20, 60, 50, 20), (-12, 0, 30, 20, -20)):
            st = np.clip(w0 + np.radians(s)[:len(w0)], lo + 1e-3, hi - 1e-3); q = least_squares(f, st, bounds=(lo, hi), max_nfev=120)
            if best is None or q.cost < best.cost: best = q
        W[n] = best.x; ndx.append(n)
    return {n: tuple(np.degrees(w).round(1)) for n, w in W.items()}
STAB_D = np.array([np.cos(np.radians(52)), np.sin(np.radians(52)), 0]); STAB_P = np.array([-.02, .50, .262])   # Stabachse in der Hand
FLASCHE_D = np.array([np.cos(np.radians(-21)), np.sin(np.radians(-21)), 0]); FLASCHE_P = np.array([.02, .56, .125 + .345])
def alle():
    P = dict(Ruhe=RUHE, Offen=dict(Zeige=(1, 4, 8, 4), Mittel=(0, 6, 9, 5), Ring=(-1, 8, 11, 6), Klein=(-3, 10, 12, 7), Daumen=(-16, -8, 0, 0, 0)))
    P['Stab'] = greife(feld_stab(STAB_P, STAB_D, .125), dict(Zeige=(0, 30, 45, 25), Mittel=(0, 70, 80, 40), Ring=(0, 78, 88, 40), Klein=(0, 80, 85, 40), Daumen=(0, 5, 15, 15, 0)))
    P['Flasche'] = greife(feld_stab(FLASCHE_P, FLASCHE_D, .345), dict(Zeige=(0, 25, 45, 25), Mittel=(0, 28, 48, 28), Ring=(0, 30, 50, 30), Klein=(0, 34, 50, 30), Daumen=(0, 0, 10, 10, 0)))
    P['Faust'] = greife(feld_stab((-.02, .56, .215), (1, 0, 0), .070), dict(Zeige=(0, 80, 95, 50), Mittel=(0, 82, 95, 50), Ring=(0, 84, 95, 50), Klein=(0, 84, 95, 50), Daumen=(0, 25, 30, 30, 0)), daumen=lambda W: (lambda a, b: ((a[1] * .5 + a[2] * .5) + (.0, .02, .150), (b[1] * .6 + b[2] * .4) + (.10, .0, .135)))(lage('Mittel', W['Mittel']), lage('Zeige', W['Zeige'])))
    P['Zeigen'] = {**P['Faust'], 'Zeige': (-9, 3, 6, 3)}; P['Buch'] = {**dict(Zeige=(2, 1, 5, 4), Mittel=(0, 1, 5, 4), Ring=(-2, 1, 6, 4), Klein=(-4, 2, 7, 5)), 'Daumen': greife(lambda X: np.full(len(X), 1.0), dict(Daumen=(0, 20, 20, 10, 0)), frei=dict(Zeige=(2, 1, 5, 4), Mittel=(0, 1, 5, 4), Ring=(-2, 1, 6, 4), Klein=(-4, 2, 7, 5)), daumen=lambda W: (np.array([.20, .74, .47]), np.array([.36, .62, .44])))['Daumen']}
    P['Zwicken'] = {**dict(Mittel=(-3, 48, 52, 28), Ring=(3, 58, 58, 32), Klein=(10, 62, 58, 32)), **{k: v for k, v in greife(feld_stab((.36, 1.02, .42), (0, .3, 1), .05), dict(Zeige=(0, 40, 50, 30), Daumen=(0, 15, 25, 20, 0)), frei=dict(Mittel=(-3, 48, 52, 28), Ring=(3, 58, 58, 32), Klein=(10, 62, 58, 32))).items() if k in ('Zeige', 'Daumen')}}
    return P
if __name__ == '__main__':
    import json, os
    P = alle(); json.dump(P, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'handposen.json'), 'w'), indent=1); [print(k, v) for k, v in P.items()]
    for k, f in (('Stab', feld_stab(STAB_P, STAB_D, .125)), ('Flasche', feld_stab(FLASCHE_P, FLASCHE_D, .345))): print(k, {n: [round(float(q), 3) for q in (lambda X, r, g: [(f(X) - r)[g == i].min() for i in range(3)])(*proben(n, np.radians(w)))] for n, w in P[k].items()})
