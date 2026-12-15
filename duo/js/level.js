// Level toolkit. A chapter builds itself from these pieces; the Level keeps colliders, visuals and the
// shared "flags" in sync.
//
// Flags are the only shared puzzle state: 'door:gate1', 'brk:wall2', 'cp:mid', 'col:photo1', 'cut:intro'.
// They only ever get set (never cleared), either player may set one, and setting one twice is harmless,
// so both screens always end up in the same state. Everything else (plates, revealed bridges, moving
// platforms) is computed on each screen from the two players' positions and the shared clock.
import * as THREE from 'three';
import { Box } from './physics.js';

const v3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);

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
    this.fx = [];
    this.killY = -25;
    this.spawns = { nico: new THREE.Vector3(), eileen: new THREE.Vector3() };
    this.sendFlag = null; // set by the game: broadcasts a flag we set
    this.mats = new Map();
  }

  mat(color, opts) {
    const key = color + JSON.stringify(opts || {});
    if (!this.mats.has(key)) this.mats.set(key, new THREE.MeshToonMaterial({ color, ...opts }));
    return this.mats.get(key);
  }

  mesh(min, max, color, opts = {}) {
    const size = [max[0] - min[0], max[1] - min[1], max[2] - min[2]];
    const m = new THREE.Mesh(new THREE.BoxGeometry(...size), opts.material || this.mat(color));
    m.position.set((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2);
    m.castShadow = opts.shadow ?? true;
    m.receiveShadow = true;
    this.group.add(m);
    // a darker outline-ish top edge makes platforms readable from above
    if (opts.trim !== false && size[1] > 0.08) {
      const t = new THREE.Mesh(new THREE.BoxGeometry(size[0] + 0.02, 0.06, size[2] + 0.02), this.mat(new THREE.Color(color).offsetHSL(0, 0.05, 0.1).getHex()));
      t.position.y = size[1] / 2 - 0.02;
      t.receiveShadow = true;
      m.add(t);
    }
    return m;
  }

  // ------------------------------------------------------------------ pieces

  /** Static solid block. */
  block(min, max, opts = {}) {
    const box = new Box(min, max, opts);
    this.boxes.push(box);
    const mesh = opts.invisible ? null : this.mesh(min, max, opts.color ?? PALETTE.stone, opts);
    return { box, mesh };
  }

  /** Platform that moves along a path (ping-pong), on the shared clock. */
  moving(min, max, path, period, opts = {}) {
    const p = this.block(min, max, { color: opts.color ?? PALETTE.wood, ...opts });
    this.movers.push({ ...p, path: path.map(v3), period, phase: opts.phase || 0, loop: !!opts.loop });
    return p;
  }

  /** A wall/crate only Nico's Bonk can break. */
  breakable(id, min, max, opts = {}) {
    const p = this.block(min, max, { color: opts.color ?? PALETTE.crack, ...opts });
    // cracks so it reads as breakable
    const crackMat = new THREE.MeshBasicMaterial({ color: 0x3a3030 });
    const size = [max[0] - min[0], max[1] - min[1], max[2] - min[2]];
    for (let i = 0; i < 5; i++) {
      const c = new THREE.Mesh(new THREE.BoxGeometry(0.04, size[1] * (0.25 + Math.random() * 0.4), Math.max(size[0], size[2]) + 0.02), crackMat);
      c.rotation.set(0, size[0] > size[2] ? Math.PI / 2 : 0, (Math.random() - 0.5) * 1.6);
      c.position.set((Math.random() - 0.5) * size[0] * 0.6, (Math.random() - 0.5) * size[1] * 0.5, (Math.random() - 0.5) * size[2] * 0.6);
      p.mesh.add(c);
    }
    const b = { id, ...p, color: opts.color ?? PALETTE.crack };
    this.breakables.push(b);
    this.onFlag('brk:' + id, () => {
      b.box.solid = false;
      b.mesh.visible = false;
      this.burst(b.mesh.position, b.color, 26, 5);
    });
    return b;
  }

  /** Something only visible (and solid) while Eileen is noticing nearby. */
  hidden(id, min, max, opts = {}) {
    const box = new Box(min, max, { ...opts, solid: false });
    this.boxes.push(box);
    const mat = new THREE.MeshToonMaterial({ color: PALETTE.hidden, emissive: 0x4a2a80, transparent: true, opacity: 0 });
    const mesh = this.mesh(min, max, 0, { material: mat, trim: false });
    // a few faint sparkles hint that something is there
    const sp = new THREE.Points(
      new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(Array.from({ length: 18 * 3 }, (_, i) => (Math.random() - 0.5) * [max[0] - min[0], max[1] - min[1] + 0.6, max[2] - min[2]][i % 3]), 3)),
      new THREE.PointsMaterial({ color: 0xd9c2ff, size: 0.07, transparent: true, opacity: 0.55, depthWrite: false }),
    );
    mesh.add(sp);
    const h = { id, box, mesh, mat, sparkles: sp, reveal: 0, range: opts.range ?? 11 };
    this.hiddens.push(h);
    return h;
  }

  /** Pressure plate: pressed while any player stands on it. */
  plate(id, pos, opts = {}) {
    const r = opts.size ?? 0.8;
    const base = this.block([pos[0] - r, pos[1] - 0.12, pos[2] - r], [pos[0] + r, pos[1], pos[2] + r], { color: PALETTE.dark, trim: false });
    const top = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.8, r * 0.85, 0.1, 24), new THREE.MeshToonMaterial({ color: opts.color ?? PALETTE.plate, emissive: 0x000000 }));
    top.position.set(pos[0], pos[1] + 0.05, pos[2]);
    top.receiveShadow = true;
    this.group.add(top);
    const p = { id, pos: v3(pos), r, top, pressed: false, who: opts.who || 'any', label: opts.label };
    this.plates.push(p);
    return p;
  }

  /** Door that opens for good once `when()` is true (or its flag is set from elsewhere). */
  door(id, min, max, when, opts = {}) {
    const p = this.block(min, max, { color: opts.color ?? PALETTE.door, ...opts });
    const d = { id, ...p, when, open: 0, y0: p.mesh.position.y, h: max[1] - min[1] };
    this.doors.push(d);
    this.onFlag('door:' + id, () => {
      d.box.solid = false;
      d.opening = true;
    });
    return d;
  }

  /**
   * Zone trigger. who: 'any' (either player), 'both' (both inside at once), 'nico', 'eileen'.
   * Fires `fn` once per screen when the condition first holds (local check, not a flag).
   */
  trigger(min, max, who, fn, opts = {}) {
    const t = { min: v3(min), max: v3(max), who, fn, once: opts.once ?? true, done: false, inside: false };
    this.triggers.push(t);
    return t;
  }

  checkpoint(id, pos, size = 2.5) {
    const c = { id, pos: v3(pos) };
    this.checkpoints.push(c);
    // a little lantern marks it
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.3, 8), this.mat(PALETTE.dark));
    post.position.set(pos[0] + size * 0.5, pos[1] + 0.65, pos[2]);
    post.castShadow = true;
    this.group.add(post);
    const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 8), new THREE.MeshBasicMaterial({ color: 0x665577 }));
    lamp.position.set(pos[0] + size * 0.5, pos[1] + 1.4, pos[2]);
    this.group.add(lamp);
    c.lamp = lamp;
    this.trigger([pos[0] - size, pos[1] - 1, pos[2] - size], [pos[0] + size, pos[1] + 3, pos[2] + size], 'any', () => this.setFlag('cp:' + id));
    this.onFlag('cp:' + id, () => {
      lamp.material.color.setHex(0xffd36b);
      this.activeCheckpoint = c;
      this.onCheckpoint?.(c);
    });
    return c;
  }

  /** Memory collectible (photo fragment). */
  collectible(id, pos, title, opts = {}) {
    const g = new THREE.Group();
    const frame = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.34, 0.04), new THREE.MeshToonMaterial({ color: 0xf3e6c8, emissive: 0x3a2a10 }));
    const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.26), new THREE.MeshBasicMaterial({ color: 0x9a7fd1 }));
    pic.position.z = 0.025;
    g.add(frame, pic);
    g.position.set(...pos);
    this.group.add(g);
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
    const g = new THREE.Group();
    const base = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.3, 0.3), this.mat(PALETTE.dark));
    base.position.y = 0.15;
    const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.6, 8), this.mat(0xc9ccd6));
    stick.position.y = 0.45;
    stick.rotation.z = 0.5;
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), this.mat(PALETTE.hazard));
    knob.position.y = 0.3;
    stick.add(knob);
    g.add(base, stick);
    g.position.set(...pos);
    g.traverse((o) => (o.castShadow = true));
    this.group.add(g);
    const l = { id, pos: v3(pos), stick, who: opts.who || 'any', label: opts.label || 'Pull', used: false };
    this.levers.push(l);
    this.onFlag('lever:' + id, () => {
      l.used = true;
      l.stick.rotation.z = -0.5;
    });
    return l;
  }

  /** Moving danger: touching it sends you back to the last checkpoint. */
  hazard(mesh, getBox) {
    this.group.add(mesh);
    const h = { mesh, getBox };
    this.hazards.push(h);
    return h;
  }

  deco(obj) {
    this.group.add(obj);
    return obj;
  }

  // ------------------------------------------------------------------ flags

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

  // ------------------------------------------------------------------ runtime

  /** Nico's Bonk landed at `p`: break whatever is there. Returns true if something broke. */
  bonk(p) {
    let hit = false;
    for (const b of this.breakables) {
      if (!b.box.solid) continue;
      const bx = b.box;
      const dx = Math.max(bx.min.x - p.x, 0, p.x - bx.max.x);
      const dy = Math.max(bx.min.y - p.y, 0, p.y - bx.max.y);
      const dz = Math.max(bx.min.z - p.z, 0, p.z - bx.max.z);
      if (Math.hypot(dx, dy, dz) < 0.7) {
        this.setFlag('brk:' + b.id);
        hit = true;
      }
    }
    return hit;
  }

  /** players = { nico, eileen } (either may be missing), local = the Player this screen controls. */
  update(dt, time, players, local) {
    // moving platforms on the shared clock
    for (const m of this.movers) {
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
      const x = a.x + (b.x - a.x) * f, y = a.y + (b.y - a.y) * f, z = a.z + (b.z - a.z) * f;
      m.box.moveTo(x, y, z);
      m.mesh.position.set(x, y, z);
    }

    const list = [players.nico, players.eileen].filter(Boolean);
    const inside = (p, mn, mx) => p.pos.x > mn.x && p.pos.x < mx.x && p.pos.y + 0.2 > mn.y && p.pos.y < mx.y && p.pos.z > mn.z && p.pos.z < mx.z;

    // plates
    for (const p of this.plates) {
      const on = list.some((pl) => (p.who === 'any' || p.who === pl.who) && Math.abs(pl.pos.x - p.pos.x) < p.r && Math.abs(pl.pos.z - p.pos.z) < p.r && Math.abs(pl.pos.y - p.pos.y) < 0.3);
      p.pressed = on;
      p.top.position.y += ((p.pos.y + (on ? -0.02 : 0.05)) - p.top.position.y) * Math.min(1, dt * 12);
      p.top.material.emissive.setHex(on ? 0x6a5010 : 0x000000);
    }
    // doors
    for (const d of this.doors) {
      if (!this.has('door:' + d.id) && d.when?.()) this.setFlag('door:' + d.id);
      if (d.opening && d.open < 1) {
        d.open = Math.min(1, d.open + dt * 0.9);
        d.mesh.position.y = d.y0 - d.h * d.open * 1.02;
      }
    }
    // hidden things: revealed around Eileen while she notices (with a short afterglow)
    const ei = players.eileen;
    for (const h of this.hiddens) {
      const c = h.mesh.position;
      const near = ei && ei.noticing && c.distanceTo(ei.pos) < h.range;
      h.hold = near ? 1.4 : Math.max(0, (h.hold || 0) - dt);
      const target = h.hold > 0 ? 1 : 0;
      h.reveal += (target - h.reveal) * Math.min(1, dt * (target ? 6 : 3));
      h.mat.opacity = h.reveal * 0.9;
      h.mat.emissive.setHex(h.hold > 0 && h.hold < 0.5 && Math.sin(time * 30) > 0 ? 0x9a70ff : 0x4a2a80); // flicker before it vanishes
      h.box.solid = h.reveal > 0.5;
      h.sparkles.material.opacity = 0.55 * (1 - h.reveal) * (0.6 + 0.4 * Math.sin(time * 3 + c.x));
      h.mesh.visible = true;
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
    // hazards
    for (const h of this.hazards) {
      const b = h.getBox(time);
      if (local && local.body.overlaps(b)) local.respawn();
    }
    this.updateFx(dt);
  }

  /** The nearest thing the local player can use right now (for the prompt). */
  interactable(p) {
    let best = null, bd = 1.6;
    for (const l of this.levers) {
      if (l.used || (l.who !== 'any' && l.who !== p.who)) continue;
      const d = l.pos.distanceTo(p.pos);
      if (d < bd) {
        bd = d;
        best = { label: l.label, use: () => this.setFlag('lever:' + l.id) };
      }
    }
    return best;
  }

  // ------------------------------------------------------------------ tiny particle bursts
  burst(pos, color, n = 16, speed = 4) {
    const geo = new THREE.BoxGeometry(0.12, 0.12, 0.12);
    const mat = new THREE.MeshToonMaterial({ color });
    for (let i = 0; i < n; i++) {
      const m = new THREE.Mesh(geo, mat);
      m.position.copy(pos);
      m.castShadow = true;
      const a = Math.random() * Math.PI * 2;
      const v = new THREE.Vector3(Math.cos(a) * speed * Math.random(), 2 + Math.random() * speed, Math.sin(a) * speed * Math.random());
      this.group.add(m);
      this.fx.push({ m, v, life: 0.9 + Math.random() * 0.6, spin: (Math.random() - 0.5) * 12 });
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
      f.m.scale.setScalar(Math.max(0.01, Math.min(1, f.life * 2)));
      if (f.life <= 0) {
        this.group.remove(f.m);
        this.fx.splice(i, 1);
      }
    }
  }

  dispose() {
    this.scene.remove(this.group);
    this.group.traverse((o) => o.geometry?.dispose?.());
  }
}
