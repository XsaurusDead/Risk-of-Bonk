// Instanced batches: draw thousands of copies of the same model with one draw call per model part.
//
// Projectiles, shot tracers and short-lived weapon props used to be separate meshes (a cloned
// glTF model each, 2-4 draw calls per projectile). In the endgame there are thousands of them at
// once, which brought the frame rate down to a crawl. Now every frame:
//   batcher.begin();  batcher.add(key, makeParts, matrix) for each copy;  batcher.end();
// and each kind of model is one InstancedMesh per part that grows as needed.
import * as THREE from 'three';

const _m = new THREE.Matrix4();

export class Batcher {
  constructor(scene) {
    this.scene = scene;
    this.batches = new Map(); // key -> { parts: [{ inst, geometry, material, local }], n, cap }
  }

  /** parts: [{ geometry, material, local: Matrix4 }] — the model's meshes relative to its root. */
  _create(key, parts, cap = 64) {
    const b = { parts: parts.map((p) => ({ ...p, inst: null })), n: 0, cap: 0 };
    this._grow(b, cap);
    this.batches.set(key, b);
    return b;
  }

  _grow(b, cap) {
    for (const p of b.parts) {
      const inst = new THREE.InstancedMesh(p.geometry, p.material, cap);
      inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      inst.frustumCulled = false; // instances are all over the map; the GPU clips them cheaply
      inst.castShadow = false;
      inst.receiveShadow = false;
      inst.count = 0;
      inst.renderOrder = p.renderOrder || 0;
      if (p.inst) {
        // keep this frame's matrices written so far
        inst.instanceMatrix.array.set(p.inst.instanceMatrix.array.subarray(0, b.n * 16));
        this.scene.remove(p.inst);
        p.inst.dispose();
      }
      p.inst = inst;
      this.scene.add(inst);
    }
    b.cap = cap;
  }

  begin() {
    for (const b of this.batches.values()) b.n = 0;
  }

  /** Add one copy. `makeParts()` is only called the first time a key is seen. */
  add(key, makeParts, matrix) {
    let b = this.batches.get(key);
    if (!b) {
      const parts = makeParts();
      if (!parts || !parts.length) return;
      b = this._create(key, parts);
    }
    if (b.n >= b.cap) this._grow(b, b.cap * 2);
    for (const p of b.parts) {
      if (p.local) p.inst.setMatrixAt(b.n, _m.multiplyMatrices(matrix, p.local));
      else p.inst.setMatrixAt(b.n, matrix);
    }
    b.n++;
  }

  end() {
    for (const b of this.batches.values()) {
      for (const p of b.parts) {
        if (p.inst.parent !== this.scene) this.scene.add(p.inst); // the scene may have been rebuilt
        if (p.inst.count !== b.n) p.inst.count = b.n;
        if (b.n) p.inst.instanceMatrix.needsUpdate = true;
        p.inst.visible = b.n > 0;
      }
    }
  }

  /** Re-attach to a (new) scene, e.g. after the scene was cleared between stages. */
  attach(scene) {
    this.scene = scene;
    for (const b of this.batches.values()) for (const p of b.parts) if (p.inst.parent !== scene) scene.add(p.inst);
  }
}

/** Parts of a model (Object3D tree) relative to its root, for a Batcher. */
export function modelParts(root) {
  root.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const parts = [];
  root.traverse((o) => {
    if (!o.isMesh) return;
    const local = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld);
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    if (mats.length === 1) parts.push({ geometry: o.geometry, material: mats[0], local });
    else {
      // multi-material mesh: one part per material group
      for (const g of o.geometry.groups) {
        const geo = o.geometry.clone();
        geo.clearGroups();
        geo.setDrawRange(g.start, g.count);
        parts.push({ geometry: geo, material: mats[g.materialIndex], local });
      }
    }
  });
  return parts;
}
