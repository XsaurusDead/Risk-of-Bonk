"""Schnelle Vorschau mit Strahlen (Embree): Netz mit Eckfarben oder einer Farbe, drei Lichter, Schatten. Nur zum Modellieren."""
import numpy as np
from PIL import Image
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def bild(V, T, von, auf, w=700, h=480, weit=35, C=None, N=None, glanz=0.35, grund=(0.09, 0.07, 0.08), licht=((0.5, 0.8, 0.6, 1.0, .95, .9), (-0.8, 0.3, 0.2, .35, .4, .6), (0.1, -0.7, 0.3, .5, .2, .08), (-0.3, 0.5, -0.9, .5, .45, .4))):
    sc = rs.EmbreeScene(); TriangleMesh(sc, V[T].astype(np.float32)); von, auf = np.array(von, float), np.array(auf, float); f = unit(auf - von); r = unit(np.cross(f, [0, 1, 0])); u = np.cross(r, f); k = np.tan(np.radians(weit / 2))
    y, x = np.mgrid[0:h, 0:w]; px = ((x + .5) / w * 2 - 1) * k * w / h; py = (1 - (y + .5) / h * 2) * k; D = unit(f + px[..., None] * r + py[..., None] * u).reshape(-1, 3).astype(np.float32); O = np.tile(von.astype(np.float32), (len(D), 1))
    q = sc.run(O, D, output=1); g = q['primID']; m = g >= 0; g = g[m]; a = np.stack([1 - q['u'][m] - q['v'][m], q['u'][m], q['v'][m]], 1)
    fn = unit(np.cross(V[T[g, 1]] - V[T[g, 0]], V[T[g, 2]] - V[T[g, 0]])); n = unit((N[T[g]] * a[..., None]).sum(1)) if N is not None else fn; n = np.where((n * D[m]).sum(1, keepdims=True) > 0, -n, n)
    c = (C[T[g]] * a[..., None]).sum(1) if C is not None else np.full((len(g), 3), 0.55); c = c ** 2.2; P = O[m] + D[m] * q['tfar'][m][:, None]; out = np.tile(np.array(grund) ** 2.2, (len(D), 1)); L = np.zeros((len(g), 3)) + 0.10
    for i, l in enumerate(licht):
        d = unit(np.array(l[:3])); e = np.maximum(0, n @ d); hf = unit(d - D[m]); sp = np.maximum(0, (n * hf).sum(1)) ** 28 * glanz
        if i == 0: s = sc.run((P + fn * np.sign((fn * n).sum(1, keepdims=True)) * 0.01).astype(np.float32), np.tile(d.astype(np.float32), (len(P), 1)), query='OCCLUDED'); e = e * np.where(s >= 0, 0.15, 1); sp = sp * np.where(s >= 0, 0, 1)
        L += e[:, None] * np.array(l[3:]); c = c + sp[:, None] * np.array(l[3:]) * 0.3
    out[m] = c * L; return Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).reshape(h, w, 3).astype(np.uint8))


def blatt(bilder, spalten, pfad):
    w, h = bilder[0].size; z = -(-len(bilder) // spalten); im = Image.new('RGB', (w * spalten, h * z))
    for i, b in enumerate(bilder): im.paste(b, (i % spalten * w, i // spalten * h))
    im.save(pfad, quality=90)
