// Level toolkit. A chapter loads its map (a .glb built in Blender, see tools/blender/) and adds the
// gameplay pieces on top; the Level keeps colliders, visuals and the shared state in sync.
//
// Shared state comes in two kinds:
//   flags  — 'door:gate1', 'brk:wall2', 'cp:mid', 'col:photo1', 'sock:fuse', 'code:safe', 'en:rat3' …
//            they only ever get set, either player may set one, so both screens always agree;
//   things — items being carried, pushed crates, timed buttons: last change wins, sent as 'lv' messages.
// Everything else (plates, revealed bridges, platforms, enemies on patrol) is computed on each screen
// from the two players' positions and the shared clock.
//
// Map conventions (Blender custom properties, exported as glTF extras → userData):
//   col: 'box' | 'ramp' | 'cyl'   an invisible collider (its world bounding box); extras: axis, up,
//                                  oneWay, conv:[vx,vz], bounce, kill, spin, cam:false (camera ignores it)
//   marker: 1                     a named point (spawns, puzzle spots): L.marker('name')
//   dyn: 1                        a named object the chapter animates or uses: L.dyn('name')
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Box, groundBelow } from './physics.js';

const v3 = (a) => (a instanceof THREE.Vector3 ? a.clone() : new THREE.Vector3(a[0], a[1], a[2]));
const arr = (v) => (Array.isArray(v) ? v : [v.x, v.y, v.z]);

export const PALETTE = {
  ground: 0x5b7a4a,
  stone: 0x8a8399,
  wood: 0x8a5a3c,
  dark: 0x2c2838,
  plate: 0xd8b04a,
  door: 0x6b4fa0,
  crack: 0xa89a8a,
  hidden: 0xb58cff,
  hazard: 0xd24b3c,
};

let dracoLoader = null;
function gltfLoader() {
  const l = new GLTFLoader();
  if (!dracoLoader) {
    dracoLoader = new DRACOLoader();
    dracoLoader.setDecoderPath(new URL('../../vendor/addons/libs/draco/gltf/', import.meta.url).href);
  }
  l.setDRACOLoader(dracoLoader);
  l.setMeshoptDecoder(MeshoptDecoder); // maps are compressed by tools/optimize.mjs
  return l;
}
const glbCache = new Map();
/** Load a .glb once (templates for enemies, props). */
export function loadGLB(url, onProgress) {
  if (!glbCache.has(url)) {
    glbCache.set(
      url,
      new Promise((res, rej) => gltfLoader().load(url, res, (e) => onProgress?.(e.total ? e.loaded / e.total : 0), rej)),
    );
  }
  return glbCache.get(url);
}

export class Level {
  constructor(scene) {
    this.scene = scene;
    this.group = new THREE.Group();
    scene.add(this.group);
    this.boxes = [];
    this.flags = new Set();
    this.flagHandlers = new Map(); // flag -> [fn]
    this.anyFlag = []; // fn(flag, fromNet)
    this.movers = [];
    this.breakables = [];
    this.hiddens = [];
    this.plates = [];
    this.doors = [];
    this.triggers = [];
    this.checkpoints = [];
    this.collectibles = [];
    this.levers = [];
    this.hazards = [];
    this.items = [];
    this.sockets = [];
    this.crates = [];
    this.buttons = [];
    this.fans = [];
    this.pendulums = [];
    this.enemies = [];
    this.rails = [];
    this.locks = [];
    this.anims = [];
    this.fx = [];
    this.markersMap = new Map();
    this.dynMap = new Map();
    this.killY = -25;
    this.spawns = { nico: new THREE.Vector3(), eileen: new THREE.Vector3() };
    this.sendFlag = null; // set by the game: broadcasts a flag we set
    this.send = null; // set by the game: (data) => broadcast a 'lv' message
    this.mats = new Map();
    this.time = 0;
  }

  mat(color, opts) {
    const key = color + JSON.stringify(opts || {});
    if (!this.mats.has(key)) this.mats.set(key, new THREE.MeshToonMaterial({ color, ...opts }));
    return this.mats.get(key);
  }

  // ------------------------------------------------------------------ maps from Blender

  /** Load the chapter's map and turn its colliders / markers / dynamic objects into level pieces. */
  async loadMap(url, onProgress) {
    const gltf = await loadGLB(url, onProgress);
    const root = gltf.scene;
    root.updateMatrixWorld(true);
    const remove = [];
    root.traverse((o) => {
      const u = o.userData || {};
      if (u.col) {
        const bb = new THREE.Box3().setFromObject(o);
        const box = new Box(bb.min.toArray(), bb.max.toArray(), {
          shape: u.col,
          axis: u.axis,
          up: u.up,
          oneWay: !!u.oneWay,
          conv: u.conv,
          bounce: u.bounce,
          kill: !!u.kill,
          spin: u.spin,
          tag: u.tag,
        });
        if (u.cam === 0 || u.cam === false) box.noCam = true;
        box.name = o.name;
        this.boxes.push(box);
        remove.push(o);
        return;
      }
      if (u.marker) {
        this.markersMap.set(o.name, { pos: o.getWorldPosition(new THREE.Vector3()), yaw: new THREE.Euler().setFromQuaternion(o.getWorldQuaternion(new THREE.Quaternion()), 'YXZ').y, data: u });
        remove.push(o);
        return;
      }
      if (u.dyn) this.dynMap.set(o.name, o);
      if (o.isMesh) {
        o.castShadow = u.shadow !== 0 && u.shadow !== false;
        o.receiveShadow = true;
        const ms = Array.isArray(o.material) ? o.material : [o.material];
        for (const m of ms) {
          if (!m) continue;
          if (m.map) m.map.anisotropy = 4;
          // glowing things (lamps, screens) keep their colour in the dark
          if (u.glow) m.emissiveIntensity = u.glow;
        }
      }
    });
    for (const o of remove) o.parent?.remove(o);
    this.group.add(root);
    // dynamic objects live directly in the level group, so the chapter can move them freely
    for (const o of this.dynMap.values()) this.group.attach(o);
    this.map = root;
    return gltf;
  }

  /** A named point from the map: { pos, yaw, data } (pos is a copy). */
  marker(name) {
    const m = this.markersMap.get(name);
    if (!m) {
      console.warn('Missing marker', name);
      return { pos: new THREE.Vector3(), yaw: 0, data: {} };
    }
    return { pos: m.pos.clone(), yaw: m.yaw, data: m.data };
  }
  /** Markers whose name starts with `prefix`, sorted by name. */
  markers(prefix) {
    return [...this.markersMap.entries()].filter(([n]) => n.startsWith(prefix)).sort(([a], [b]) => a.localeCompare(b, undefined, { numeric: true })).map(([name, m]) => ({ name, pos: m.pos.clone(), yaw: m.yaw, data: m.data }));
  }
  /** A named dynamic object from the map. */
  dyn(name) {
    const o = this.dynMap.get(name);
    if (!o) console.warn('Missing dyn object', name);
    return o;
  }
  dyns(prefix) {
    return [...this.dynMap.entries()].filter(([n]) => n.startsWith(prefix)).sort(([a], [b]) => a.localeCompare(b, undefined, { numeric: true })).map(([, o]) => o);
  }
  /** World bounding box of an object as [min, max] arrays. */
  boxOf(obj, pad = 0) {
    obj.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(obj);
    return [[bb.min.x - pad, bb.min.y - pad, bb.min.z - pad], [bb.max.x + pad, bb.max.y + pad, bb.max.z + pad]];
  }

  // ------------------------------------------------------------------ simple geometry (tests, fillers)

  mesh(min, max, color, opts = {}) {
    if (opts.mesh) {
      // an existing (Blender) mesh: keep it where it is, remember its offset to the collider centre
      const m = opts.mesh;
      if (m.parent !== this.group) this.group.attach(m);
      return m;
    }
    const size = [max[0] - min[0], max[1] - min[1], max[2] - min[2]];
    const m = new THREE.Mesh(new THREE.BoxGeometry(...size), opts.material || this.mat(color));
    m.position.set((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2);
    m.castShadow = opts.shadow ?? true;
    m.receiveShadow = true;
    this.group.add(m);
    if (opts.trim !== false && size[1] > 0.08) {
      const t = new THREE.Mesh(new THREE.BoxGeometry(size[0] + 0.02, 0.06, size[2] + 0.02), this.mat(new THREE.Color(color).offsetHSL(0, 0.05, 0.1).getHex()));
      t.position.y = size[1] / 2 - 0.02;
      t.receiveShadow = true;
      m.add(t);
    }
    return m;
  }

  /** min/max from explicit arrays, or from opts.mesh's bounding box when min is null. */
  _bounds(min, max, opts) {
    if (min) return [min, max];
    if (opts.mesh) {
      const b = this.boxOf(opts.mesh);
      // an empty object has infinite bounds: fall back to a tiny box at its position
      if (!b[0].every(Number.isFinite) || !b[1].every(Number.isFinite)) {
        const p = opts.mesh.getWorldPosition(new THREE.Vector3());
        console.warn('piece with an empty mesh', opts.mesh.name);
        return [[p.x - 0.05, p.y - 0.05, p.z - 0.05], [p.x + 0.05, p.y + 0.05, p.z + 0.05]];
      }
      return b;
    }
    throw new Error('piece needs min/max or a mesh');
  }

  // ------------------------------------------------------------------ pieces

  /** Static solid block. */
  block(min, max, opts = {}) {
    [min, max] = this._bounds(min, max, opts);
    const box = new Box(min, max, opts);
    this.boxes.push(box);
    const mesh = opts.invisible ? null : this.mesh(min, max, opts.color ?? PALETTE.stone, opts);
    if (mesh) box.meshOff = mesh.position.clone().sub(new THREE.Vector3((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2));
    return { box, mesh };
  }

  /** Platform moving along a path (ping-pong, or loop), on the shared clock. */
  moving(min, max, path, period, opts = {}) {
    [min, max] = this._bounds(min, max, opts);
    const p = this.block(min, max, { color: opts.color ?? PALETTE.wood, ...opts });
    const pts = path ? path.map(v3) : [new THREE.Vector3((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2)];
    this.movers.push({ ...p, path: pts, period, phase: opts.phase || 0, loop: !!opts.loop, active: opts.active || null, rest: pts[0].clone() });
    return p;
  }

  /** A wall/crate only Nico's Bonk can break. */
  breakable(id, min, max, opts = {}) {
    [min, max] = this._bounds(min, max, opts);
    const p = this.block(min, max, { color: opts.color ?? PALETTE.crack, ...opts });
    if (!opts.mesh) {
      const crackMat = new THREE.MeshBasicMaterial({ color: 0x3a3030 });
      const size = [max[0] - min[0], max[1] - min[1], max[2] - min[2]];
      for (let i = 0; i < 5; i++) {
        const c = new THREE.Mesh(new THREE.BoxGeometry(0.04, size[1] * (0.25 + Math.random() * 0.4), Math.max(size[0], size[2]) + 0.02), crackMat);
        c.rotation.set(0, size[0] > size[2] ? Math.PI / 2 : 0, (Math.random() - 0.5) * 1.6);
        c.position.set((Math.random() - 0.5) * size[0] * 0.6, (Math.random() - 0.5) * size[1] * 0.5, (Math.random() - 0.5) * size[2] * 0.6);
        p.mesh.add(c);
      }
    }
    const b = { id, ...p, color: opts.color ?? colorOf(p.mesh) ?? PALETTE.crack, center: new THREE.Vector3((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2), size: Math.max(max[0] - min[0], max[1] - min[1], max[2] - min[2]) };
    this.breakables.push(b);
    this.onFlag('brk:' + id, () => {
      b.box.solid = false;
      b.mesh.visible = false;
      this.burst(b.center, b.color, Math.round(18 + b.size * 6), 4 + b.size);
      opts.onBreak?.();
    });
    return b;
  }

  /**
   * Something only visible (and solid) while Eileen is noticing nearby. opts.solid = false makes it a
   * pure clue (a number on a wall, footprints, a hidden arrow). opts.mesh: use a map object.
   */
  hidden(id, min, max, opts = {}) {
    [min, max] = this._bounds(min, max, opts);
    const solid = opts.solid ?? true;
    const box = new Box(min, max, { ...opts, solid: false });
    if (solid) this.boxes.push(box);
    let mesh, mats;
    if (opts.mesh) {
      mesh = this.mesh(min, max, 0, opts);
      mats = [];
      mesh.traverse((o) => {
        if (!o.isMesh) return;
        o.material = (Array.isArray(o.material) ? o.material : [o.material]).map((m) => {
          const c = m.clone();
          c.transparent = true;
          c.opacity = 0;
          c.userData.baseEmissive = c.emissive ? c.emissive.clone() : null;
          mats.push(c);
          return c;
        });
        if (o.material.length === 1) o.material = o.material[0];
      });
    } else {
      const mat = new THREE.MeshToonMaterial({ color: opts.color ?? PALETTE.hidden, emissive: 0x4a2a80, transparent: true, opacity: 0 });
      mesh = this.mesh(min, max, 0, { material: mat, trim: false });
      mats = [mat];
    }
    // a few faint sparkles hint that something is there
    const c = new THREE.Vector3((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2);
    const ext = [max[0] - min[0], max[1] - min[1] + 0.6, max[2] - min[2]];
    const sp = new THREE.Points(
      new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(Array.from({ length: 24 * 3 }, (_, i) => c.getComponent(i % 3) + (Math.random() - 0.5) * ext[i % 3]), 3)),
      new THREE.PointsMaterial({ color: 0xd9c2ff, size: 0.08, transparent: true, opacity: 0.55, depthWrite: false }),
    );
    this.group.add(sp);
    const h = { id, box, mesh, mats, sparkles: sp, reveal: 0, range: opts.range ?? 12, solid, center: c, always: false };
    this.hiddens.push(h);
    if (opts.permanentFlag) this.onFlag(opts.permanentFlag, () => (h.always = true));
    return h;
  }

  /** Pressure plate: pressed while any player (or a crate) is on it. opts.who: 'any'|'nico'|'eileen'. */
  plate(id, pos, opts = {}) {
    const r = opts.size ?? 0.8;
    pos = arr(pos);
    let top;
    if (opts.mesh) {
      top = this.mesh(null, null, 0, opts);
    } else {
      this.block([pos[0] - r, pos[1] - 0.12, pos[2] - r], [pos[0] + r, pos[1], pos[2] + r], { color: PALETTE.dark, trim: false });
      top = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.8, r * 0.85, 0.1, 24), new THREE.MeshToonMaterial({ color: opts.color ?? PALETTE.plate, emissive: 0x000000 }));
      top.position.set(pos[0], pos[1] + 0.05, pos[2]);
      top.receiveShadow = true;
      this.group.add(top);
    }
    const p = { id, pos: v3(pos), r, top, y0: top.position.y, pressed: false, who: opts.who || 'any', label: opts.label, glowMats: emissiveMats(top) };
    this.plates.push(p);
    return p;
  }

  /** Door that opens for good once `when()` is true (or its flag is set). opts.slide: [dx,dy,dz] how it moves away. */
  door(id, min, max, when, opts = {}) {
    [min, max] = this._bounds(min, max, opts);
    const p = this.block(min, max, { color: opts.color ?? PALETTE.door, ...opts });
    const h = max[1] - min[1];
    const d = { id, ...p, when, open: 0, from: p.mesh.position.clone(), slide: v3(opts.slide || [0, -h * 1.02, 0]), speed: opts.speed ?? 0.9 };
    this.doors.push(d);
    this.onFlag('door:' + id, () => {
      d.box.solid = false;
      d.opening = true;
      opts.onOpen?.();
    });
    return d;
  }

  /**
   * Zone trigger. who: 'any' (either player), 'both' (both inside at once), 'nico', 'eileen'.
   * Fires `fn` when the condition first holds (local check, each screen on its own).
   */
  trigger(min, max, who, fn, opts = {}) {
    const t = { min: v3(min), max: v3(max), who, fn, once: opts.once ?? true, done: false, inside: false };
    this.triggers.push(t);
    return t;
  }

  /** Zone around a point (radius, height) — handy with markers. */
  zone(pos, r, h, who, fn, opts) {
    pos = arr(pos);
    return this.trigger([pos[0] - r, pos[1] - 0.5, pos[2] - r], [pos[0] + r, pos[1] + h, pos[2] + r], who, fn, opts);
  }

  checkpoint(id, pos, size = 2.5, opts = {}) {
    pos = arr(pos);
    const c = { id, pos: v3(pos) };
    this.checkpoints.push(c);
    let lamp;
    if (opts.mesh) {
      lamp = opts.mesh;
    } else if (!opts.noLamp) {
      // a little film-reel lantern marks it
      // off to the back-left, so it never ends up inside someone's head when they respawn here
      const lx = pos[0] - size * 0.85, lz = pos[2] - size * 0.85;
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.06, 1.3, 8), this.mat(PALETTE.dark));
      post.position.set(lx, pos[1] + 0.65, lz);
      post.castShadow = true;
      this.group.add(post);
      lamp = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 10), new THREE.MeshStandardMaterial({ color: 0x554466, emissive: 0x000000, roughness: 0.3 }));
      lamp.position.set(lx, pos[1] + 1.4, lz);
      this.group.add(lamp);
    }
    c.lamp = lamp;
    this.trigger([pos[0] - size, pos[1] - 1, pos[2] - size], [pos[0] + size, pos[1] + 3, pos[2] + size], 'any', () => this.setFlag('cp:' + id));
    this.onFlag('cp:' + id, () => {
      if (lamp?.material?.emissive) {
        lamp.material = lamp.material.clone();
        lamp.material.emissive.setHex(0xffc65a);
        lamp.material.emissiveIntensity = 1.6;
      }
      this.activeCheckpoint = c;
      this.onCheckpoint?.(c);
    });
    return c;
  }

  /** Memory collectible (photo fragment). */
  collectible(id, pos, title, opts = {}) {
    let g;
    if (opts.mesh) g = this.mesh(null, null, 0, opts);
    else {
      g = new THREE.Group();
      const frame = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.34, 0.04), new THREE.MeshStandardMaterial({ color: 0xf3e6c8, emissive: 0x3a2a10, roughness: 0.6 }));
      const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.26), new THREE.MeshBasicMaterial({ color: 0x9a7fd1 }));
      pic.position.z = 0.025;
      const back = pic.clone();
      back.rotation.y = Math.PI;
      back.position.z = -0.025;
      g.add(frame, pic, back);
      const glow = new THREE.Mesh(new THREE.SphereGeometry(0.4, 16, 10), new THREE.MeshBasicMaterial({ color: 0xffe9a8, transparent: true, opacity: 0.12, depthWrite: false }));
      g.add(glow);
      g.position.set(...arr(pos));
      this.group.add(g);
    }
    const c = { id, pos: v3(pos), mesh: g, title, requires: opts.requires };
    this.collectibles.push(c);
    this.onFlag('col:' + id, () => {
      g.visible = false;
      c.taken = true;
      this.burst(c.pos, 0xffe08a, 20, 3);
    });
    return c;
  }

  /** Lever / button used with Interact. who: 'any' | 'nico' | 'eileen'. Sets flag 'lever:<id>'. */
  lever(id, pos, opts = {}) {
    let stick, g;
    if (opts.mesh) {
      g = this.mesh(null, null, 0, opts);
      stick = opts.handle || g;
    } else {
      g = new THREE.Group();
      const base = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.3, 0.3), this.mat(PALETTE.dark));
      base.position.y = 0.15;
      stick = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.6, 8), this.mat(0xc9ccd6));
      stick.position.y = 0.45;
      stick.rotation.z = 0.5;
      const knob = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), this.mat(PALETTE.hazard));
      knob.position.y = 0.3;
      stick.add(knob);
      g.add(base, stick);
      g.position.set(...arr(pos));
      g.traverse((o) => (o.castShadow = true));
      this.group.add(g);
    }
    const l = { id, pos: v3(pos), stick, who: opts.who || 'any', label: opts.label || 'Pull', used: false, rot0: stick.rotation.z, range: opts.range ?? 1.6 };
    this.levers.push(l);
    this.onFlag('lever:' + id, () => {
      l.used = true;
      if (opts.mesh) l.turn = 1;
      else l.stick.rotation.z = -0.5;
      opts.onUse?.();
    });
    return l;
  }

  /** Moving danger: touching it sends you back to the last checkpoint. getBox(t) returns {min, max}. */
  hazard(mesh, getBox) {
    if (mesh && mesh.parent !== this.group) this.group.add(mesh);
    const h = { mesh, getBox };
    this.hazards.push(h);
    return h;
  }

  /** Invisible zone that resets you (water, lava, the floor far below). */
  killZone(min, max) {
    const box = new Box(min, max, { kill: true });
    box.noCam = true;
    this.boxes.push(box);
    return box;
  }

  /**
   * Something you can carry (above your head) and put into a socket that accepts its `kind`.
   * opts: { mesh, kind, label, who } — who limits who can lift it ('nico' for heavy things).
   */
  item(id, pos, opts = {}) {
    let mesh = opts.mesh ? this.mesh(null, null, 0, opts) : null;
    if (!mesh) {
      mesh = new THREE.Mesh(new THREE.IcosahedronGeometry(0.22, 1), new THREE.MeshStandardMaterial({ color: opts.color ?? 0xffcf5a, emissive: 0x332200, roughness: 0.4 }));
      mesh.castShadow = true;
      this.group.add(mesh);
    }
    const bb = new THREE.Box3().setFromObject(mesh);
    const it = { id, kind: opts.kind || id, mesh, home: v3(pos), pos: v3(pos), holder: null, placed: null, label: opts.label || 'Pick up', who: opts.who || 'any', lift: bb.max.y - bb.min.y, bottom: mesh.position.y - bb.min.y };
    mesh.position.copy(it.pos).add(new THREE.Vector3(0, it.bottom, 0));
    this.items.push(it);
    return it;
  }

  /** A slot an item goes into. Sets flag 'sock:<id>' once filled. */
  socket(id, pos, accepts, opts = {}) {
    const s = { id, pos: v3(pos), accepts, label: opts.label || 'Place', filled: null, snap: v3(opts.snap || pos) };
    this.sockets.push(s);
    if (opts.mesh) this.mesh(null, null, 0, opts);
    this.onFlag('sock:' + id, () => opts.onFill?.());
    return s;
  }

  /** A crate Nico pushes one step with Bonk (Sokoban style). Can be stood on; slides off ledges. */
  crate(id, min, max, opts = {}) {
    [min, max] = this._bounds(min, max, opts);
    const p = this.block(min, max, { color: opts.color ?? PALETTE.wood, ...opts });
    const c = { id, ...p, step: opts.step ?? Math.max(max[0] - min[0], max[2] - min[2]), from: null, to: null, t: 1, center: new THREE.Vector3((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2) };
    this.crates.push(c);
    return c;
  }

  /** A button that stays active for `secs` after being stepped on (both screens agree on the end time). */
  button(id, pos, secs, opts = {}) {
    const b = { id, pos: v3(pos), secs, until: -1, r: opts.size ?? 0.7, who: opts.who || 'any', mesh: null };
    if (opts.mesh) b.mesh = this.mesh(null, null, 0, opts);
    else {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(b.r * 0.8, b.r, 0.14, 24), new THREE.MeshStandardMaterial({ color: opts.color ?? 0xe0505a, emissive: 0x000000, roughness: 0.4 }));
      m.position.copy(b.pos).add(new THREE.Vector3(0, 0.07, 0));
      m.castShadow = true;
      this.group.add(m);
      b.mesh = m;
    }
    b.y0 = b.mesh.position.y;
    b.glowMats = emissiveMats(b.mesh);
    this.buttons.push(b);
    return b;
  }
  /** Is a timed button running right now? */
  active(id) {
    const b = this.buttons.find((x) => x.id === id);
    return !!b && this.time < b.until;
  }

  /** Updraft volume (fan, steam, wind): strength in m/s² upwards. */
  fan(min, max, strength = 34, opts = {}) {
    const f = { min: v3(min), max: v3(max), strength, active: opts.active || null };
    this.fans.push(f);
    if (opts.mesh) {
      this.mesh(null, null, 0, opts);
      this.animate(opts.mesh, 'spin', { axis: opts.axis || 'y', speed: opts.spinSpeed ?? 14, when: f.active });
    }
    // drifting particles show the air
    const n = 40;
    const pos = new Float32Array(n * 3);
    const g = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: opts.particles ?? 0xffffff, size: 0.09, transparent: true, opacity: 0.5, depthWrite: false }));
    pts.frustumCulled = false;
    this.group.add(pts);
    f.pts = pts;
    f.seeds = Array.from({ length: n }, () => [Math.random(), Math.random(), Math.random()]);
    return f;
  }
  /** Sum of updrafts at a position. */
  wind(p) {
    let w = 0;
    for (const f of this.fans) {
      if (f.active && !f.active()) continue;
      if (p.x > f.min.x && p.x < f.max.x && p.z > f.min.z && p.z < f.max.z && p.y >= f.min.y - 0.05 && p.y < f.max.y) w += f.strength;
    }
    return w;
  }

  /** Swinging danger. pivot, length, amplitude (rad), period, axis 'x'|'z'. opts.mesh swings with it. */
  pendulum(pivot, length, amp, period, opts = {}) {
    const p = { pivot: v3(pivot), length, amp, period, axis: opts.axis || 'z', phase: opts.phase || 0, radius: opts.radius ?? 0.6, mesh: null };
    if (opts.mesh) p.mesh = this.mesh(null, null, 0, opts);
    else {
      const g = new THREE.Group();
      const rope = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, length, 6), this.mat(0x777777));
      rope.position.y = -length / 2;
      const ball = new THREE.Mesh(new THREE.SphereGeometry(p.radius, 20, 14), new THREE.MeshStandardMaterial({ color: opts.color ?? 0x553344, metalness: 0.6, roughness: 0.3 }));
      ball.position.y = -length;
      ball.castShadow = true;
      g.add(rope, ball);
      g.position.copy(p.pivot);
      this.group.add(g);
      p.mesh = g;
    }
    this.pendulums.push(p);
    return p;
  }

  /**
   * Enemy on a patrol path (on the shared clock, so both screens agree). Touching it sends you to the
   * checkpoint; Nico's Bonk or a jump on its head defeats it (flag 'en:<id>').
   * opts: { mesh (template, cloned), path: [[x,y,z]…], period, loop, radius, height, stomp=true,
   *         bonk=true, face=true, hop=0 (bounce height), spin=0, wobble=1 }
   */
  enemy(id, opts) {
    const mesh = opts.mesh ? opts.mesh.clone(true) : defaultEnemy(opts.color);
    mesh.traverse((o) => {
      if (o.isMesh) o.castShadow = true;
    });
    this.group.add(mesh);
    const path = (opts.path || [[0, 0, 0]]).map(v3);
    const e = { id, mesh, path, period: opts.period ?? 6, loop: !!opts.loop, phase: opts.phase || 0, r: opts.radius ?? 0.6, h: opts.height ?? 1, stomp: opts.stomp ?? true, bonk: opts.bonk ?? true, face: opts.face ?? true, hop: opts.hop || 0, spin: opts.spin || 0, wobble: opts.wobble ?? 1, dead: false, deadT: 0, pos: path[0].clone(), yaw: 0, scale: mesh.scale.clone() };
    this.enemies.push(e);
    this.onFlag('en:' + id, () => {
      e.dead = true;
      this.burst(e.pos.clone().add(new THREE.Vector3(0, e.h / 2, 0)), opts.color ?? colorOf(mesh) ?? 0x88cc66, 16, 4);
      opts.onDefeat?.();
    });
    return e;
  }

  /** Zipline / rail: Interact at its start and you slide along it. points in world space (the rail itself). */
  rail(id, points, opts = {}) {
    const curve = new THREE.CatmullRomCurve3(points.map(v3), false, 'centripetal');
    const len = curve.getLength();
    const r = { id, curve, len, speed: opts.speed ?? 9, hang: opts.hang ?? 0.2, label: opts.label || 'Grab', start: curve.getPointAt(0) };
    if (opts.visible !== false && !opts.mesh) {
      const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(16, Math.round(len * 3)), 0.04, 6), new THREE.MeshStandardMaterial({ color: opts.color ?? 0xb0b4c0, metalness: 0.8, roughness: 0.35 }));
      tube.castShadow = true;
      this.group.add(tube);
    }
    this.rails.push(r);
    return r;
  }

  /**
   * Combination lock (escape-room style): Interact opens a dial UI; the right code sets 'code:<id>'.
   * opts: { symbols: ['0'…'9'] or any list, title, hint, label }
   */
  codeLock(id, pos, code, opts = {}) {
    const l = { id, pos: v3(pos), code: String(code), symbols: opts.symbols || '0123456789'.split(''), title: opts.title || 'Lock', hint: opts.hint || '', label: opts.label || 'Try the lock', range: opts.range ?? 1.8 };
    this.locks.push(l);
    if (opts.mesh) this.mesh(null, null, 0, opts);
    this.onFlag('code:' + id, () => opts.onOpen?.());
    return l;
  }

  /** Decorative motion: 'spin' {axis, speed}, 'bob' {amp, speed}, 'sway' {axis, amp, speed}, 'pulse' {amp, speed}. */
  animate(obj, kind, o = {}) {
    if (!obj) return;
    this.anims.push({ obj, kind, o, base: { pos: obj.position.clone(), rot: obj.rotation.clone(), scale: obj.scale.clone() } });
  }

  deco(obj) {
    this.group.add(obj);
    return obj;
  }

  // ------------------------------------------------------------------ flags & shared things

  has(f) {
    return this.flags.has(f);
  }
  onFlag(f, fn) {
    if (!this.flagHandlers.has(f)) this.flagHandlers.set(f, []);
    this.flagHandlers.get(f).push(fn);
    if (this.flags.has(f)) fn(false);
  }
  /** Set a flag (ours, or `fromNet` = the partner set it). */
  setFlag(f, fromNet = false) {
    if (this.flags.has(f)) return false;
    this.flags.add(f);
    if (!fromNet) this.sendFlag?.(f);
    for (const fn of this.flagHandlers.get(f) || []) fn(fromNet);
    for (const fn of this.anyFlag) fn(f, fromNet);
    return true;
  }

  /** A shared-thing message from the partner. */
  receive(d) {
    if (d.k === 'item') {
      const it = this.items.find((x) => x.id === d.id);
      if (!it) return;
      it.holder = d.h;
      if (d.p) it.pos.set(...d.p);
      if (d.s) this.placeItem(it, this.sockets.find((s) => s.id === d.s), true);
    } else if (d.k === 'crate') {
      const c = this.crates.find((x) => x.id === d.id);
      if (c) this.slideCrate(c, new THREE.Vector3(...d.p), true);
    } else if (d.k === 'btn') {
      const b = this.buttons.find((x) => x.id === d.id);
      if (b) b.until = Math.max(b.until, d.until);
    }
  }
  /** Everything the partner needs after (re)joining. */
  snapshot() {
    return {
      items: this.items.map((it) => ({ k: 'item', id: it.id, h: it.holder, p: it.pos.toArray(), s: it.placed?.id })),
      crates: this.crates.map((c) => ({ k: 'crate', id: c.id, p: c.center.toArray() })),
    };
  }

  placeItem(it, s, fromNet = false) {
    if (!s) return;
    it.holder = null;
    it.placed = s;
    s.filled = it;
    it.pos.copy(s.snap);
    if (!fromNet) this.send?.({ k: 'item', id: it.id, h: null, p: it.pos.toArray(), s: s.id });
    this.burst(s.snap.clone().add(new THREE.Vector3(0, 0.3, 0)), 0xffe08a, 12, 2.5);
    this.setFlag('sock:' + s.id, fromNet);
  }

  slideCrate(c, to, fromNet = false) {
    c.from = c.center.clone();
    c.to = to.clone();
    this.onSound?.('push', { vol: 0.8 });
    c.t = 0;
    c.center.copy(to);
    if (!fromNet) this.send?.({ k: 'crate', id: c.id, p: to.toArray() });
  }

  /** Nico's Bonk landed at `p` facing `dir` (unit vector): break things, push crates, hit enemies. */
  bonk(p, dir) {
    let hit = false;
    for (const b of this.breakables) {
      if (!b.box.solid) continue;
      if (distToBox(p, b.box) < 0.75) {
        this.setFlag('brk:' + b.id);
        hit = true;
      }
    }
    for (const e of this.enemies) {
      if (e.dead || !e.bonk) continue;
      const d = Math.hypot(e.pos.x - p.x, e.pos.z - p.z);
      if (d < e.r + 0.9 && p.y > e.pos.y - 0.5 && p.y < e.pos.y + e.h + 0.8) {
        this.setFlag('en:' + e.id);
        hit = true;
      }
    }
    if (dir) {
      for (const c of this.crates) {
        if (c.t < 1 || distToBox(p, c.box) > 0.6) continue;
        // push along the dominant facing axis, one step, if the way is clear
        const ax = Math.abs(dir.x) > Math.abs(dir.z) ? 'x' : 'z';
        const s = Math.sign(dir[ax]);
        const to = c.center.clone();
        to[ax] += s * c.step;
        const half = new THREE.Vector3().subVectors(c.box.max, c.box.min).multiplyScalar(0.5);
        const blocked = this.boxes.some((b) => b !== c.box && b.solid && !b.kill && b.shape !== 'ramp' && to.x + half.x - 0.02 > b.min.x && to.x - half.x + 0.02 < b.max.x && to.z + half.z - 0.02 > b.min.z && to.z - half.z + 0.02 < b.max.z && to.y + half.y - 0.02 > b.min.y && to.y - half.y + 0.02 < b.max.y);
        if (blocked) continue;
        // falls down to whatever is below
        const g = groundBelow(to.x, to.y - half.y + 0.01, to.z, this.boxes.filter((b) => b !== c.box), Math.min(half.x, half.z) * 0.8);
        if (g > -Infinity) to.y = g + half.y;
        else to.y -= 30;
        this.slideCrate(c, to);
        hit = true;
      }
    }
    return hit;
  }

  // ------------------------------------------------------------------ runtime

  /** players = { nico, eileen }, local = the Player this screen controls. */
  update(dt, time, players, local) {
    this.time = time;
    // moving platforms on the shared clock
    for (const m of this.movers) {
      let x, y, z;
      if (m.active && !m.active()) {
        ({ x, y, z } = m.rest);
      } else {
        const n = m.path.length;
        let u = ((time + m.phase) / m.period) % 1;
        if (u < 0) u += 1;
        let seg;
        if (m.loop) seg = u * n;
        else {
          const pp = u < 0.5 ? u * 2 : 2 - u * 2; // ping-pong
          seg = pp * (n - 1);
        }
        const i = Math.min(Math.floor(seg), n - 1);
        const a = m.path[i], b = m.path[(i + 1) % n];
        let f = seg - i;
        f = f * f * (3 - 2 * f); // ease at the stops
        x = a.x + (b.x - a.x) * f;
        y = a.y + (b.y - a.y) * f;
        z = a.z + (b.z - a.z) * f;
      }
      m.box.moveTo(x, y, z);
      m.mesh.position.set(x, y, z);
      if (m.box.meshOff) m.mesh.position.add(m.box.meshOff);
    }

    const list = [players.nico, players.eileen].filter(Boolean);
    const inside = (p, mn, mx) => p.pos.x > mn.x && p.pos.x < mx.x && p.pos.y + 0.2 > mn.y && p.pos.y < mx.y && p.pos.z > mn.z && p.pos.z < mx.z;

    // plates (players or crates on top)
    for (const p of this.plates) {
      const on =
        list.some((pl) => (p.who === 'any' || p.who === pl.who) && Math.abs(pl.pos.x - p.pos.x) < p.r && Math.abs(pl.pos.z - p.pos.z) < p.r && Math.abs(pl.pos.y - p.pos.y) < 0.35) ||
        (p.who === 'any' && this.crates.some((c) => Math.abs(c.center.x - p.pos.x) < p.r + 0.3 && Math.abs(c.center.z - p.pos.z) < p.r + 0.3 && Math.abs(c.box.min.y - p.pos.y) < 0.4));
      p.pressed = on;
      p.top.position.y += (p.y0 + (on ? -0.07 : 0) - p.top.position.y) * Math.min(1, dt * 12);
      for (const m of p.glowMats) m.emissive.setHex(on ? 0x7a5a10 : 0x000000);
    }
    // timed buttons
    for (const b of this.buttons) {
      const on = list.some((pl) => (b.who === 'any' || b.who === pl.who) && Math.hypot(pl.pos.x - b.pos.x, pl.pos.z - b.pos.z) < b.r && Math.abs(pl.pos.y - b.pos.y) < 0.4);
      if (on && local && list.includes(local) && Math.hypot(local.pos.x - b.pos.x, local.pos.z - b.pos.z) < b.r && time + b.secs - b.until > 0.5) {
        if (time > b.until) this.onSound?.('pop', { vol: 0.8 });
        b.until = time + b.secs;
        this.send?.({ k: 'btn', id: b.id, until: b.until });
      }
      const act = time < b.until;
      const left = b.until - time;
      b.mesh.position.y += (b.y0 + (act ? -0.06 : 0) - b.mesh.position.y) * Math.min(1, dt * 12);
      const blink = act && (left > 3 || Math.sin(time * (left < 1.5 ? 40 : 18)) > 0);
      for (const m of b.glowMats) m.emissive.setHex(blink ? 0x993322 : 0x000000);
    }
    // doors
    for (const d of this.doors) {
      if (!this.has('door:' + d.id) && d.when?.()) this.setFlag('door:' + d.id);
      if (d.opening && d.open < 1) {
        d.open = Math.min(1, d.open + dt * d.speed);
        const k = 1 - Math.pow(1 - d.open, 3);
        d.mesh.position.copy(d.from).addScaledVector(d.slide, k);
      }
    }
    // levers built from map meshes flip smoothly
    for (const l of this.levers) {
      if (l.turn && l.turn > 0) {
        l.turn = Math.max(0, l.turn - dt * 3);
        l.stick.rotation.z = l.rot0 - (1 - l.turn) * 1.2;
      }
    }
    // hidden things: revealed around Eileen while she notices (with a short afterglow)
    const ei = players.eileen;
    for (const h of this.hiddens) {
      const near = h.always || (ei && ei.noticing && h.center.distanceTo(ei.pos) < h.range);
      h.hold = near ? 1.4 : Math.max(0, (h.hold || 0) - dt);
      const target = h.hold > 0 ? 1 : 0;
      h.reveal += (target - h.reveal) * Math.min(1, dt * (target ? 6 : 3));
      const flick = h.hold > 0 && h.hold < 0.5 && !h.always && Math.sin(time * 30) > 0;
      for (const m of h.mats) {
        m.opacity = h.reveal * 0.92;
        m.depthWrite = h.reveal > 0.6;
        if (m.emissive) m.emissive.setHex(flick ? 0x9a70ff : 0x4a2a80);
      }
      if (h.solid) h.box.solid = h.reveal > 0.5;
      h.mesh.visible = h.reveal > 0.01;
      h.sparkles.material.opacity = 0.55 * (1 - h.reveal) * (0.6 + 0.4 * Math.sin(time * 3 + h.center.x));
    }
    // triggers (each screen checks them itself)
    for (const t of this.triggers) {
      if (t.done) continue;
      let ok;
      if (t.who === 'both') ok = list.length === 2 && list.every((p) => inside(p, t.min, t.max));
      else if (t.who === 'any') ok = list.some((p) => inside(p, t.min, t.max));
      else ok = players[t.who] && inside(players[t.who], t.min, t.max);
      if (ok && !t.inside) {
        t.fn(list.filter((p) => inside(p, t.min, t.max)));
        if (t.once) t.done = true;
      }
      t.inside = ok;
    }
    // collectibles: the local player picks them up
    for (const c of this.collectibles) {
      if (c.taken) continue;
      c.mesh.rotation.y += dt * 1.6;
      c.mesh.position.y = c.pos.y + Math.sin(time * 2 + c.pos.x) * 0.1;
      if (c.requires && !this.has(c.requires)) continue;
      const dy = c.pos.y - (local?.pos.y ?? 0);
      if (local && Math.hypot(local.pos.x - c.pos.x, local.pos.z - c.pos.z) < 0.9 && dy > -0.5 && dy < local.height + 0.3) this.setFlag('col:' + c.id);
    }
    // items follow whoever carries them
    for (const it of this.items) {
      if (it.holder && players[it.holder]) {
        const h = players[it.holder];
        it.pos.copy(h.pos).add(new THREE.Vector3(0, h.height + 0.15, 0));
        h.carrying = it;
      }
      it.mesh.position.lerp(it.pos.clone().add(new THREE.Vector3(0, it.bottom, 0)), Math.min(1, dt * (it.holder ? 25 : 10)));
      if (!it.holder && !it.placed) it.mesh.rotation.y += dt * 0.6;
    }
    for (const p of list) if (p.carrying && p.carrying.holder !== p.who) p.carrying = null;
    // crates slide
    for (const c of this.crates) {
      if (c.t < 1) {
        c.t = Math.min(1, c.t + dt * 4);
        const k = c.t * c.t * (3 - 2 * c.t);
        const pos = c.from.clone().lerp(c.to, k);
        // drop happens in the second half of the slide
        if (c.to.y < c.from.y) pos.y = c.t < 0.5 ? c.from.y : c.from.y + (c.to.y - c.from.y) * ((c.t - 0.5) * 2) ** 2;
        c.box.moveTo(pos.x, pos.y, pos.z);
        c.mesh.position.copy(pos);
        if (c.box.meshOff) c.mesh.position.add(c.box.meshOff);
      } else c.box.delta.set(0, 0, 0);
    }
    // fan particles
    for (const f of this.fans) {
      const on = !f.active || f.active();
      f.pts.visible = on;
      if (!on) continue;
      const a = f.pts.geometry.attributes.position;
      const sx = f.max.x - f.min.x, sy = f.max.y - f.min.y, sz = f.max.z - f.min.z;
      for (let i = 0; i < f.seeds.length; i++) {
        const s = f.seeds[i];
        a.setXYZ(i, f.min.x + s[0] * sx, f.min.y + ((s[1] + time * 0.35) % 1) * sy, f.min.z + s[2] * sz);
      }
      a.needsUpdate = true;
    }
    // pendulums
    for (const p of this.pendulums) {
      const ang = Math.sin(((time + p.phase) / p.period) * Math.PI * 2) * p.amp;
      if (p.axis === 'z') p.mesh.rotation.z = ang;
      else p.mesh.rotation.x = ang;
      const tip = p.axis === 'z' ? new THREE.Vector3(Math.sin(ang) * p.length, -Math.cos(ang) * p.length, 0) : new THREE.Vector3(0, -Math.cos(ang) * p.length, -Math.sin(ang) * p.length);
      tip.add(p.pivot);
      p.tip = tip;
      if (local && !local.frozen) {
        const c = local.pos.clone().add(new THREE.Vector3(0, local.height / 2, 0));
        const dx = c.x - tip.x, dz = c.z - tip.z, dy = Math.max(0, Math.abs(c.y - tip.y) - local.height / 2);
        if (Math.hypot(dx, dz, dy) < p.radius + local.body.r) this.onHit?.(local, tip);
      }
    }
    // enemies on patrol
    for (const e of this.enemies) {
      if (e.dead) {
        if (e.deadT < 1) {
          e.deadT = Math.min(1, e.deadT + dt * 3);
          e.mesh.scale.set(e.scale.x * (1 + e.deadT * 0.6), e.scale.y * (1 - e.deadT), e.scale.z * (1 + e.deadT * 0.6));
          if (e.deadT >= 1) e.mesh.visible = false;
        }
        continue;
      }
      const n = e.path.length;
      let u = ((time + e.phase) / e.period) % 1;
      if (u < 0) u += 1;
      let seg;
      if (e.loop) seg = u * n;
      else seg = (u < 0.5 ? u * 2 : 2 - u * 2) * (n - 1);
      const i = Math.min(Math.floor(seg), n - 1);
      const a = e.path[i], b = e.path[(i + 1) % n];
      const f = seg - i;
      const prev = e.pos.clone();
      e.pos.lerpVectors(a, b, f);
      if (e.hop) e.pos.y += Math.abs(Math.sin(time * 6 + e.phase)) * e.hop;
      const mv = e.pos.clone().sub(prev);
      if (e.face && (mv.x || mv.z)) {
        const target = Math.atan2(mv.x, mv.z);
        let d = target - e.yaw;
        d = Math.atan2(Math.sin(d), Math.cos(d));
        e.yaw += d * Math.min(1, dt * 8);
      }
      if (e.spin) e.yaw += e.spin * dt;
      e.mesh.position.copy(e.pos);
      e.mesh.rotation.y = e.yaw;
      // a little life: squash & stretch while moving
      const w = 1 + Math.sin(time * 9 + e.phase * 3) * 0.06 * e.wobble;
      e.mesh.scale.set(e.scale.x / Math.sqrt(w), e.scale.y * w, e.scale.z / Math.sqrt(w));
      if (local && !local.frozen) {
        const dx = local.pos.x - e.pos.x, dz = local.pos.z - e.pos.z;
        const dh = Math.hypot(dx, dz);
        if (dh < e.r + local.body.r && local.pos.y < e.pos.y + e.h && local.pos.y + local.height > e.pos.y) {
          // landing on it from above defeats it (and bounces you); anything else hurts
          if (e.stomp && local.body.vel.y < -1 && local.pos.y > e.pos.y + e.h * 0.55) {
            this.setFlag('en:' + e.id);
            local.body.vel.y = 9;
            local.events.push('stomp');
          } else this.onHit?.(local, e.pos);
        }
      }
    }
    // hazards
    for (const h of this.hazards) {
      const b = h.getBox(time);
      if (local && !local.frozen && local.body.overlaps(b)) this.onHit?.(local, local.pos);
    }
    // decorative motion
    for (const a of this.anims) {
      const o = a.o;
      if (o.when && !o.when()) continue;
      const sp = o.speed ?? 1;
      if (a.kind === 'spin') a.obj.rotation[o.axis || 'y'] += sp * dt;
      else if (a.kind === 'bob') a.obj.position.y = a.base.pos.y + Math.sin(time * sp + (o.phase || 0)) * (o.amp ?? 0.2);
      else if (a.kind === 'sway') a.obj.rotation[o.axis || 'z'] = a.base.rot[o.axis || 'z'] + Math.sin(time * sp + (o.phase || 0)) * (o.amp ?? 0.1);
      else if (a.kind === 'pulse') a.obj.scale.copy(a.base.scale).multiplyScalar(1 + Math.sin(time * sp + (o.phase || 0)) * (o.amp ?? 0.05));
    }
    this.updateFx(dt);
  }

  /** The nearest thing the local player can use right now (for the prompt). */
  interactable(p) {
    let best = null, bd = Infinity;
    const consider = (d, range, opt) => {
      if (d < range && d < bd) {
        bd = d;
        best = opt;
      }
    };
    const dist = (q) => Math.hypot(q.x - p.pos.x, q.z - p.pos.z) + Math.max(0, Math.abs(q.y - p.pos.y) - 1.2);
    // carrying something: place it, or drop it
    if (p.carrying) {
      const it = p.carrying;
      for (const s of this.sockets) {
        if (s.filled || (Array.isArray(s.accepts) ? !s.accepts.includes(it.kind) : s.accepts !== it.kind)) continue;
        consider(dist(s.pos), 2.2, { label: s.label, use: () => this.placeItem(it, s) });
      }
      if (best) return best;
      return {
        label: 'Drop',
        use: () => {
          const f = p.front(0.8);
          const g = groundBelow(f.x, p.pos.y + 0.5, f.z, this.boxes);
          it.holder = null;
          this.onSound?.('place', { vol: 0.5, rate: 0.8 });
          it.pos.set(f.x, g > -Infinity ? g : p.pos.y, f.z);
          p.carrying = null;
          this.send?.({ k: 'item', id: it.id, h: null, p: it.pos.toArray() });
        },
      };
    }
    for (const l of this.levers) {
      if (l.used || (l.who !== 'any' && l.who !== p.who)) continue;
      consider(dist(l.pos), l.range, { label: l.label, use: () => this.setFlag('lever:' + l.id) });
    }
    for (const it of this.items) {
      if (it.holder || it.placed || (it.who !== 'any' && it.who !== p.who)) continue;
      consider(dist(it.pos), 1.7, {
        label: it.label,
        use: () => {
          it.holder = p.who;
          p.carrying = it;
          this.onSound?.('pickup', { vol: 0.8 });
          this.send?.({ k: 'item', id: it.id, h: p.who, p: it.pos.toArray() });
        },
      });
    }
    for (const r of this.rails) consider(dist(r.start.clone().add(new THREE.Vector3(0, -p.height - r.hang, 0))), 2, { label: r.label, use: () => this.startRide(p, r) });
    for (const l of this.locks) {
      if (this.has('code:' + l.id)) continue;
      consider(dist(l.pos), l.range, { label: l.label, use: () => this.onLock?.(l) });
    }
    return best;
  }

  startRide(p, r) {
    p.ride = {
      s: 0,
      len: r.len,
      speed: r.speed,
      at: (s) => r.curve.getPointAt(Math.min(1, s / r.len)).add(new THREE.Vector3(0, -p.height - r.hang, 0)),
    };
    p.events.push('ride');
  }

  // ------------------------------------------------------------------ tiny particle bursts
  burst(pos, color, n = 16, speed = 4) {
    const geo = new THREE.IcosahedronGeometry(0.08, 0);
    const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.6 });
    for (let i = 0; i < n; i++) {
      const m = new THREE.Mesh(geo, mat);
      m.position.copy(pos);
      m.castShadow = true;
      const a = Math.random() * Math.PI * 2;
      const v = new THREE.Vector3(Math.cos(a) * speed * Math.random(), 2 + Math.random() * speed, Math.sin(a) * speed * Math.random());
      m.scale.setScalar(0.6 + Math.random() * 1.2);
      this.group.add(m);
      this.fx.push({ m, v, life: 0.9 + Math.random() * 0.6, spin: (Math.random() - 0.5) * 12, s: m.scale.x });
    }
  }
  updateFx(dt) {
    for (let i = this.fx.length - 1; i >= 0; i--) {
      const f = this.fx[i];
      f.life -= dt;
      f.v.y -= 18 * dt;
      f.m.position.addScaledVector(f.v, dt);
      f.m.rotation.x += f.spin * dt;
      f.m.rotation.z += f.spin * dt;
      f.m.scale.setScalar(f.s * Math.max(0.01, Math.min(1, f.life * 2)));
      if (f.life <= 0) {
        this.group.remove(f.m);
        this.fx.splice(i, 1);
      }
    }
  }

  dispose() {
    this.scene.remove(this.group);
    this.group.traverse((o) => {
      o.geometry?.dispose?.();
    });
  }
}

// ------------------------------------------------------------------ helpers
function distToBox(p, bx) {
  const dx = Math.max(bx.min.x - p.x, 0, p.x - bx.max.x);
  const dy = Math.max(bx.min.y - p.y, 0, p.y - bx.max.y);
  const dz = Math.max(bx.min.z - p.z, 0, p.z - bx.max.z);
  return Math.hypot(dx, dy, dz);
}
function colorOf(obj) {
  let c = null;
  obj?.traverse?.((o) => {
    if (!c && o.isMesh && o.material?.color) c = o.material.color.getHex();
  });
  return c;
}
/** Clone the materials of an object (so its glow is its own) and return those with an emissive slot. */
function emissiveMats(obj) {
  const out = [];
  obj.traverse((o) => {
    if (!o.isMesh) return;
    const ms = (Array.isArray(o.material) ? o.material : [o.material]).map((m) => m.clone());
    o.material = ms.length === 1 ? ms[0] : ms;
    for (const m of ms) if (m.emissive) out.push(m);
  });
  return out;
}
function defaultEnemy(color = 0x6fbf5a) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 14), new THREE.MeshStandardMaterial({ color, roughness: 0.5 }));
  body.position.y = 0.5;
  g.add(body);
  for (const s of [-1, 1]) {
    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    eye.position.set(s * 0.18, 0.7, 0.42);
    const pupil = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshBasicMaterial({ color: 0x111111 }));
    pupil.position.set(0, 0, 0.07);
    eye.add(pupil);
    g.add(eye);
  }
  return g;
}
