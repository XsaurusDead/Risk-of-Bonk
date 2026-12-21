"""GLB-Export: ein Skin-Mesh, Vertexfarben, Glutverlauf als Leuchttextur (passend zu loadCreature in assets.js)."""
import io
import numpy as np
from PIL import Image
from gltf import GLB, qfix
from skelett import BONES as ALLE, IDX, N_LAVA
from koerper import top4

GLOW = [(0.0, (0, 0, 0)), (0.12, (20, 2, 0)), (0.35, (150, 22, 2)), (0.6, (255, 92, 10)), (0.85, (255, 180, 50)), (1.0, (255, 236, 160))]


def glow_png():
    x = np.linspace(0, 1, 256); im = np.stack([np.interp(x, [g[0] for g in GLOW], [g[1][k] for g in GLOW]) for k in range(3)], 1)
    b = io.BytesIO(); Image.fromarray(np.tile(im.round().astype(np.uint8)[None], (4, 1, 1))).save(b, 'PNG'); return b.getvalue()


def write(path, teil, clips=(), name='Azgoroth'):
    BONES = ALLE if teil.W[:, N_LAVA:].any() else ALLE[:N_LAVA]
    g = GLB('WizardVR / Forge')
    mat = g.material('Runes', rough=0.72, emis_tex=g.png_texture(glow_png(), nearest=False)); g.j['materials'][mat]['emissiveFactor'] = [1.0, 1.0, 1.0]
    J, W = top4(teil.W); lin = np.clip(teil.C, 0, 1) ** 2.2
    uv = np.stack([(np.clip(teil.G, 0, 1) * 255 + 0.5) / 256, np.full(len(teil.G), 0.5)], 1)
    N = teil.N / np.maximum(np.linalg.norm(teil.N, axis=1, keepdims=True), 1e-9); bad = np.linalg.norm(teil.N, axis=1) < 1e-6; N[bad] = [0, 1, 0]
    F = teil.F; a = np.linalg.norm(np.cross(teil.V[F[:, 1]] - teil.V[F[:, 0]], teil.V[F[:, 2]] - teil.V[F[:, 0]]), axis=1); F = F[a > 1e-12]
    mesh = g.mesh(name, [{'pos': teil.V, 'nrm': N, 'col': lin, 'uv': uv, 'joints': J, 'weights': W, 'idx': F, 'mat': mat, 'klein': True}])
    nodes = []
    for n, h, p in BONES: nodes.append(g.node(n, t=h - (BONES[IDX[p]][1] if p else 0)))
    for i, (n, h, p) in enumerate(BONES):
        if p: g.add_child(nodes[IDX[p]], nodes[i])
    g.j['scenes'][0]['nodes'].append(nodes[0])
    ibm = []
    for _, h, _ in BONES: M = np.eye(4); M[:3, 3] = -h; ibm.append(M.T.reshape(-1))
    g.node(name, mesh, skin=g.skin(nodes, ibm, skeleton=nodes[0]), root=True)
    for c in clips:   # c: name, times, rot {Knochen: (n,4)}, pos {Knochen: (n,3)}, scl {Knochen: (n,3)}
        ch = [(nodes[IDX[b]], 'rotation', c['times'] if len(q) == len(c['times']) else c['times'][[0, -1]], qfix(list(q))) for b, q in c['rot'].items() if IDX[b] < len(BONES)]
        ch += [(nodes[IDX[b]], 'translation', c['times'], list(v)) for b, v in c['pos'].items() if IDX[b] < len(BONES)] + [(nodes[IDX[b]], 'scale', c['times'], list(v)) for b, v in c['scl'].items()]
        g.animation(c['name'], ch)
    return g.save(path), len(F)
