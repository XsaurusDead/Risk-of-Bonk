// Tiny physics for a platformer: the level is made of axis-aligned boxes (static, moving, breakable,
// hidden...), characters are upright boxes (feet position + radius + height). Movement is resolved one
// axis at a time, which is robust and plenty for walls, floors, ledges and moving platforms.
import * as THREE from 'three';

export class Box {
  /**
   * @param {number[]} min  [x,y,z]
   * @param {number[]} max  [x,y,z]
   * @param {object} opts   { oneWay, solid, tag, data }
   */
  constructor(min, max, opts = {}) {
    this.min = new THREE.Vector3(...min);
    this.max = new THREE.Vector3(...max);
    this.delta = new THREE.Vector3(); // how far it moved this frame (carries riders)
    this.solid = opts.solid ?? true;
    this.oneWay = !!opts.oneWay; // can only be landed on from above
    this.tag = opts.tag || null;
    this.data = opts.data || null;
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
  }
  overlaps(b, px = this.pos.x, py = this.pos.y, pz = this.pos.z) {
    return px + this.r > b.min.x + EPS && px - this.r < b.max.x - EPS && py + this.h > b.min.y + EPS && py < b.max.y - EPS && pz + this.r > b.min.z + EPS && pz - this.r < b.max.z - EPS;
  }
}

/** Move a body through the world for one step. `boxes` is every collider currently in play. */
export function moveBody(body, dt, boxes) {
  const p = body.pos;
  // ride the platform we stood on last frame
  if (body.grounded && body.ground) p.add(body.ground.delta);

  const wasGrounded = body.grounded;
  body.hitWall = body.hitHead = false;

  // horizontal, one axis at a time
  for (const ax of ['x', 'z']) {
    const d = body.vel[ax] * dt;
    if (!d) continue;
    p[ax] += d;
    for (const b of boxes) {
      if (!b.solid || b.oneWay || !body.overlaps(b)) continue;
      // walk up small steps instead of stopping
      const rise = b.max.y - p.y;
      if (wasGrounded && rise > 0 && rise <= STEP && !blockedAt(body, boxes, p.x, b.max.y + EPS, p.z)) {
        p.y = b.max.y + EPS;
        continue;
      }
      if (d > 0) p[ax] = b.min[ax] - body.r - EPS;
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
    if (!b.solid || !body.overlaps(b)) continue;
    const top = b.max.y;
    if (body.vel.y <= 0 && oldY >= top - 0.05 - Math.max(0, -b.delta.y)) {
      p.y = top;
      body.vel.y = 0;
      body.grounded = true;
      body.ground = b;
    } else if (!b.oneWay && body.vel.y > 0 && oldY + body.h <= b.min.y + 0.05) {
      p.y = b.min.y - body.h - EPS;
      body.vel.y = 0;
      body.hitHead = true;
    } else if (!b.oneWay) {
      // still stuck inside (something moved into us): push out the shortest way
      pushOut(body, b);
    }
  }
  // stay glued to the ground when walking down gentle steps / riding platforms down
  if (!body.grounded && wasGrounded && body.vel.y <= 0) {
    const probe = 0.12;
    for (const b of boxes) {
      if (!b.solid) continue;
      if (body.overlaps(b, p.x, p.y - probe, p.z) && b.max.y <= p.y + EPS) {
        p.y = b.max.y;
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
  const opts = [
    [b.max.x + body.r - p.x, 'x', 1],
    [p.x + body.r - b.min.x, 'x', -1],
    [b.max.z + body.r - p.z, 'z', 1],
    [p.z + body.r - b.min.z, 'z', -1],
    [b.max.y - p.y, 'y', 1],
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
    if (!b.solid || b.oneWay || (skip && skip(b))) continue;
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
