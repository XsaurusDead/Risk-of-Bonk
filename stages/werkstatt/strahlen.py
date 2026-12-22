"""Umgebungsschatten je Ecke mit Embree (für Kreaturen: Netz steht in Ruhehaltung)."""
import numpy as np
from bau import TAU


def ao(P, N, F, weit, n=56, eps=1e-3, saat=5, hoch=0.0):
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    sc = rtcs.EmbreeScene(); TriangleMesh(sc, P[F].astype(np.float32)); r = np.random.default_rng(saat); k = np.arange(n) + 0.5; ph = TAU * k * 0.61803398875; z = np.sqrt(1 - k / n * 0.97); st = np.stack([np.cos(ph) * np.sqrt(1 - z * z), np.sin(ph) * np.sqrt(1 - z * z), z], 1)
    a = np.where(np.abs(N[:, :1]) > 0.9, [0, 1.0, 0], [1.0, 0, 0]); X = np.cross(a, N); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9); Y = np.cross(N, X); w = r.uniform(0, TAU, len(N)); c, s = np.cos(w)[:, None], np.sin(w)[:, None]; X, Y = X * c + Y * s, Y * c - X * s; O = (P + N * eps).astype(np.float32); o = np.zeros(len(P))
    for d in st: t = sc.run(O, (X * d[0] + Y * d[1] + N * d[2]).astype(np.float32), query='DISTANCE'); o += np.where(t > weit, 1.0, np.clip(t / weit, 0, 1) ** 0.8)
    o /= n
    for _ in range(2):   # Rauschen glätten
        su, an = o.copy(), np.ones(len(o))
        for i, j in ((0, 1), (1, 2), (2, 0)): np.add.at(su, F[:, i], o[F[:, j]]); np.add.at(an, F[:, i], 1); np.add.at(su, F[:, j], o[F[:, i]]); np.add.at(an, F[:, j], 1)
        o = su / an
    return np.clip(o * 1.1, 0, 1)
