// Tiny physics for a platformer. The level is made of colliders, characters are upright boxes (feet
// position + radius + height). Movement is resolved one axis at a time, which is robust and plenty for
// walls, floors, ledges, ramps and moving platforms.
//
// Collider shapes:
//   box  — axis-aligned box (walls, floors, crates, shelves)
//   ramp — a box whose top rises linearly along x or z (slopes, tilted boards)
//   cyl  — vertical cylinder (cans, pillars, plates, turntables); may spin and carry riders
// Surface extras: oneWay (land from above only), conv [vx, vz] (conveyor), bounce (jump pad),
// kill (touching it sends you back to the checkpoint), spin (rad/s, cylinders), tag/data.
import * as THREE from 'three';

export class Box {
  /**
   * @param {number[]} min  [x,y,z]
   * @param {number[]} max  [x,y,z]
   * @param {object} opts   { shape, axis, up, oneWay, solid, conv, bounce, kill, spin, tag, data }
   */
  constructor(min, max, opts = {}) {
    this.min = new THREE.Vector3(...min);
    this.max = new THREE.Vector3(...max);
    this.delta = new THREE.Vector3(); // how far it moved this frame (carries riders)
    this.solid = opts.solid ?? true;
    this.oneWay = !!opts.oneWay; // can only be landed on from above
    this.shape = opts.shape || 'box';
    this.axis = opts.axis || 'z'; // ramps: the axis the slope runs along
    this.up = opts.up ?? 1; // ramps: +1 = rises towards +axis
    this.conv = opts.conv || null;
    this.bounce = opts.bounce || 0;
    this.kill = !!opts.kill;
    this.spin = opts.spin || 0;
    this.tag = opts.tag || null;
    this.data = opts.data || null;
  }
  get cx() {
    return (this.min.x + this.max.x) / 2;
  }
  get cz() {
    return (this.min.z + this.max.z) / 2;
  }
  get radius() {
    return Math.min(this.max.x - this.min.x, this.max.z - this.min.z) / 2;
  }
  /** Top surface height at (x, z) — differs from max.y only for ramps. */
  topAt(x, z) {
    if (this.shape !== 'ramp') return this.max.y;
    const a = this.axis;
    const v = a === 'x' ? x : z;
    let t = (v - this.min[a]) / (this.max[a] - this.min[a]);
    t = Math.max(0, Math.min(1, t));
    if (this.up < 0) t = 1 - t;
    return this.min.y + t * (this.max.y - this.min.y);
  }
  /** Move the box to a new centre, remembering the delta for riders. */
  moveTo(cx, cy, cz) {
    const hx = (this.max.x - this.min.x) / 2, hy = (this.max.y - this.min.y) / 2, hz = (this.max.z - this.min.z) / 2;
    const ox = (this.min.x + this.max.x) / 2, oy = (this.min.y + this.max.y) / 2, oz = (this.min.z + this.max.z) / 2;
    this.delta.set(cx - ox, cy - oy, cz - oz);
    this.min.set(cx - hx, cy - hy, cz - hz);
    this.max.set(cx + hx, cy + hy, cz + hz);
  }
}

const EPS = 1e-4;
const STEP = 0.36; // ledges this low are walked up automatically

export class Body {
  constructor(radius, height) {
    this.pos = new THREE.Vector3();
    this.vel = new THREE.Vector3();
    this.r = radius;
    this.h = height;
    this.grounded = false;
    this.ground = null; // the Box we stand on
    this.hitWall = false;
    this.hitHead = false;
    this.yawDelta = 0; // turned by a spinning platform this step
    this.touchedKill = false;
    this.bounced = 0;
  }
  /** Horizontal footprint overlap (box or cylinder). */
  overlapsXZ(b, px = this.pos.x, pz = this.pos.z) {
    if (b.shape === 'cyl') {
      const dx = px - b.cx, dz = pz - b.cz, rr = b.radius + this.r - EPS;
      return dx * dx + dz * dz < rr * rr;
    }
    return px + this.r > b.min.x + EPS && px - this.r < b.max.x - EPS && pz + this.r > b.min.z + EPS && pz - this.r < b.max.z - EPS;
  }
  overlaps(b, px = this.pos.x, py = this.pos.y, pz = this.pos.z) {
    const top = b.shape === 'ramp' ? b.topAt(px, pz) : b.max.y;
    return py + this.h > b.min.y + EPS && py < top - EPS && this.overlapsXZ(b, px, pz);
  }
}

/** Move a body through the world for one step. `boxes` is every collider currently in play. */
export function moveBody(body, dt, boxes) {
  const p = body.pos;
  body.yawDelta = 0;
  body.touchedKill = false;
  body.bounced = 0;
  // ride whatever we stood on last frame: moving platforms, turntables, conveyors
  const g = body.grounded ? body.ground : null;
  if (g) {
    p.add(g.delta);
    if (g.spin) {
      const a = g.spin * dt, dx = p.x - g.cx, dz = p.z - g.cz;
      const c = Math.cos(a), s = Math.sin(a);
      p.x = g.cx + dx * c + dz * s;
      p.z = g.cz - dx * s + dz * c;
      body.yawDelta = a;
    }
    if (g.conv) {
      p.x += g.conv[0] * dt;
      p.z += g.conv[1] * dt;
    }
  }

  const wasGrounded = body.grounded;
  body.hitWall = body.hitHead = false;

  // horizontal, one axis at a time
  for (const ax of ['x', 'z']) {
    const d = body.vel[ax] * dt;
    if (!d) continue;
    p[ax] += d;
    for (const b of boxes) {
      if (!b.solid || b.oneWay || !body.overlaps(b)) continue;
      const top = b.topAt(p.x, p.z);
      const rise = top - p.y;
      // ramps are walked up by the vertical pass; small steps are climbed automatically
      if (b.shape === 'ramp' && rise <= STEP + 0.25) continue;
      if (wasGrounded && rise > 0 && rise <= STEP && !blockedAt(body, boxes, p.x, top + EPS, p.z)) {
        p.y = top + EPS;
        continue;
      }
      if (b.kill) body.touchedKill = true;
      if (b.shape === 'cyl') {
        // push out radially
        const dx = p.x - b.cx, dz = p.z - b.cz;
        const l = Math.hypot(dx, dz) || 1;
        const rr = b.radius + body.r + EPS;
        p.x = b.cx + (dx / l) * rr;
        p.z = b.cz + (dz / l) * rr;
      } else if (d > 0) p[ax] = b.min[ax] - body.r - EPS;
      else p[ax] = b.max[ax] + body.r + EPS;
      body.vel[ax] = 0;
      body.hitWall = true;
    }
  }

  // vertical
  const oldY = p.y;
  p.y += body.vel.y * dt;
  body.grounded = false;
  body.ground = null;
  for (const b of boxes) {
    if (!b.solid || !body.overlapsXZ(b)) continue;
    const top = b.topAt(p.x, p.z);
    if (p.y + body.h <= b.min.y + EPS || p.y >= top - EPS) {
      // not overlapping vertically; ramps still catch you when walking down them
      if (b.shape === 'ramp' && wasGrounded && body.vel.y <= 0 && p.y > top && p.y - top < 0.45) {
        p.y = top;
        body.vel.y = 0;
        body.grounded = true;
        body.ground = b;
      }
      continue;
    }
    const slack = b.shape === 'ramp' ? 0.45 : 0.05;
    if (body.vel.y <= 0 && oldY >= top - slack - Math.max(0, -b.delta.y)) {
      if (b.kill) {
        body.touchedKill = true;
        continue;
      }
      p.y = top;
      body.vel.y = 0;
      body.grounded = true;
      body.ground = b;
      if (b.bounce) {
        body.vel.y = b.bounce;
        body.grounded = false;
        body.ground = null;
        body.bounced = b.bounce;
      }
    } else if (!b.oneWay && body.vel.y > 0 && oldY + body.h <= b.min.y + 0.05) {
      p.y = b.min.y - body.h - EPS;
      body.vel.y = 0;
      body.hitHead = true;
    } else if (!b.oneWay) {
      if (b.kill) body.touchedKill = true;
      // still stuck inside (something moved into us): push out the shortest way
      pushOut(body, b);
    }
  }
  // stay glued to the ground when walking down gentle steps / riding platforms down
  if (!body.grounded && wasGrounded && body.vel.y <= 0 && !body.bounced) {
    const probe = 0.14;
    for (const b of boxes) {
      if (!b.solid || b.kill || !body.overlapsXZ(b)) continue;
      const top = b.topAt(p.x, p.z);
      if (top <= p.y + EPS && top > p.y - probe) {
        p.y = top;
        body.vel.y = 0;
        body.grounded = true;
        body.ground = b;
        break;
      }
    }
  }
}

function blockedAt(body, boxes, x, y, z) {
  for (const b of boxes) if (b.solid && !b.oneWay && body.overlaps(b, x, y, z)) return true;
  return false;
}

function pushOut(body, b) {
  const p = body.pos;
  if (b.shape === 'cyl') {
    const dx = p.x - b.cx, dz = p.z - b.cz;
    const l = Math.hypot(dx, dz) || 1;
    const side = b.radius + body.r - l;
    const upd = b.max.y - p.y;
    if (upd < side) {
      p.y = b.max.y;
      body.grounded = true;
      body.ground = b;
      body.vel.y = Math.max(0, body.vel.y);
    } else {
      p.x += (dx / l) * (side + EPS);
      p.z += (dz / l) * (side + EPS);
    }
    return;
  }
  const opts = [
    [b.max.x + body.r - p.x, 'x', 1],
    [p.x + body.r - b.min.x, 'x', -1],
    [b.max.z + body.r - p.z, 'z', 1],
    [p.z + body.r - b.min.z, 'z', -1],
    [b.topAt(p.x, p.z) - p.y, 'y', 1],
  ];
  opts.sort((a, c) => a[0] - c[0]);
  const [d, ax, s] = opts[0];
  p[ax] += (d + EPS) * s;
  if (ax === 'y') {
    body.grounded = true;
    body.ground = b;
    body.vel.y = Math.max(0, body.vel.y);
  }
}

/** Distance along a ray to the first solid box (for the camera), or `max`. */
export function rayBoxes(origin, dir, max, boxes, skip) {
  let best = max;
  for (const b of boxes) {
    if (!b.solid || b.oneWay || b.noCam || (skip && skip(b))) continue;
    let t0 = 0, t1 = best;
    let hit = true;
    for (const ax of ['x', 'y', 'z']) {
      const o = origin[ax], d = dir[ax];
      if (Math.abs(d) < 1e-8) {
        if (o < b.min[ax] || o > b.max[ax]) {
          hit = false;
          break;
        }
        continue;
      }
      let ta = (b.min[ax] - o) / d, tb = (b.max[ax] - o) / d;
      if (ta > tb) [ta, tb] = [tb, ta];
      t0 = Math.max(t0, ta);
      t1 = Math.min(t1, tb);
      if (t0 > t1) {
        hit = false;
        break;
      }
    }
    if (hit && t0 < best) best = t0;
  }
  return best;
}

/** Height of the highest walkable surface below (x, y, z), or -Infinity. */
export function groundBelow(x, y, z, boxes, r = 0.05) {
  let best = -Infinity;
  for (const b of boxes) {
    if (!b.solid) continue;
    if (b.shape === 'cyl') {
      const dx = x - b.cx, dz = z - b.cz;
      if (dx * dx + dz * dz > (b.radius + r) ** 2) continue;
    } else if (x < b.min.x - r || x > b.max.x + r || z < b.min.z - r || z > b.max.z + r) continue;
    const t = b.topAt(x, z);
    if (t <= y + 0.01 && t > best) best = t;
  }
  return best;
}
