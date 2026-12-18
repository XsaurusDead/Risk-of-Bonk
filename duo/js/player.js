// A player character: movement (run, jump, double jump, dash), the two signature abilities and, for the
// partner on the other device, smooth interpolation of the states they send.
//   Nico   — "Bonk": a clumsy swing that breaks things in front of him.
//   Eileen — "Notice" (hold): she spots what others overlook; hidden things appear around her.
// Standing on the partner's head works both ways; Eileen jumping off Nico's head gets a big boost.
import * as THREE from 'three';
import { Body, moveBody } from './physics.js';
import { buildCharacter, animate, LOOKS } from './models.js';

const GRAV = 25;
const RUN = 5.4;
const JUMP = 8.2; // ~1.35 m
const JUMP2 = 7.2; // double jump
const BOOST = 12.6; // off Nico's head: ~3.2 m
const DASH_V = 13, DASH_T = 0.17, DASH_CD = 0.55;
const COYOTE = 0.12, BUFFER = 0.13;
const INTERP = 0.13; // remote players are shown this far in the past (s), so we always have two snapshots

export class Player {
  constructor(who, scene, local) {
    this.who = who;
    this.local = local;
    this.height = LOOKS[who].height;
    this.body = new Body(0.27, this.height);
    this.model = buildCharacter(who);
    scene.add(this.model);
    scene.add(this.model.userData.blob);
    this.yaw = 0; // facing
    this.action = null; // 'bonk' | 'notice' | 'dash' | 'wave'
    this.actionT = 0;
    this.noticing = false;
    this.jumps = 0;
    this.coyote = 0;
    this.buffer = 0;
    this.dashT = 0;
    this.dashCd = 0;
    this.airDash = true;
    this.frozen = false; // cutscenes, QTEs
    this.snaps = []; // remote: [{t, p, y, a, n, g, vy, s}]
    this.speed = 0;
    this.checkpoint = new THREE.Vector3();
    this.events = []; // things that happened this frame: 'jump','land','boost','bonk','fell'...
  }

  get pos() {
    return this.body.pos;
  }

  spawn(p, yaw = 0) {
    this.body.pos.copy(p);
    this.body.vel.set(0, 0, 0);
    this.checkpoint.copy(p);
    this.yaw = yaw;
    this.snaps.length = 0;
    this.syncModel(0);
  }

  respawn() {
    this.ride = null;
    this.carrying = null;
    this.spawn(this.checkpoint, this.yaw);
    this.events.push('respawn');
  }

  /** Local control. ctx = { input, camYaw, boxes, killY, wind(pos) -> upward accel } */
  update(dt, ctx) {
    const { input } = ctx;
    const b = this.body;
    this.events.length = 0;
    const wasGrounded = b.grounded;

    // riding a zipline / rail: the path drives us until its end (jump lets go)
    if (this.ride) {
      const r = this.ride;
      r.s = Math.min(r.len, r.s + r.speed * dt);
      const pt = r.at(r.s);
      const prev = b.pos.clone();
      b.pos.copy(pt);
      b.vel.copy(pt).sub(prev).divideScalar(Math.max(dt, 1e-4));
      if (b.vel.x || b.vel.z) this.yaw = Math.atan2(b.vel.x, b.vel.z);
      this.speed = 0;
      this.action = 'ride';
      if (r.s >= r.len || (input.pressed('jump') && r.s > 0.5)) {
        this.ride = null;
        this.action = null;
        // let go gently: keep a little of the slide's speed, hop off
        b.vel.x *= 0.3;
        b.vel.z *= 0.3;
        b.vel.y = Math.max(Math.min(b.vel.y, 4), JUMP * 0.7);
        this.jumps = 1;
        this.events.push('rideEnd');
      }
      this.syncModel(dt);
      return;
    }

    // ---- intent
    let mx = 0, mz = 0;
    if (!this.frozen) {
      const f = input.move.y, s = input.move.x;
      const sin = Math.sin(ctx.camYaw), cos = Math.cos(ctx.camYaw);
      // camera looks along -z when yaw = 0
      mx = s * cos - f * sin;
      mz = -s * sin - f * cos;
    }
    const want = Math.hypot(mx, mz);
    let speed = RUN * (this.speedMul ?? 1);
    if (this.noticing) speed *= 0.55;
    if (this.action === 'bonk') speed *= 0.35;

    // ---- timers
    this.coyote = b.grounded ? COYOTE : Math.max(0, this.coyote - dt);
    this.buffer = Math.max(0, this.buffer - dt);
    this.dashCd = Math.max(0, this.dashCd - dt);
    if (b.grounded) {
      this.jumps = 0;
      this.boosting = false;
      this.airDash = true;
    }
    if (this.action) {
      this.actionT += dt;
      if (this.action === 'bonk' && this.actionT >= 0.15 && !this.bonkHit) {
        this.bonkHit = true;
        this.events.push('bonk');
      }
      if ((this.action === 'bonk' && this.actionT > 0.42) || (this.action === 'wave' && this.actionT > 1.6)) this.action = null;
    }

    if (!this.frozen) {
      // ---- jump (buffered, coyote time, double jump, boost off Nico)
      if (ctx.input.pressed('jump')) this.buffer = BUFFER;
      if (this.buffer > 0) {
        const onPartner = b.ground?.tag === 'partner';
        if (this.coyote > 0 || b.grounded) {
          const boost = onPartner && b.ground.data === 'nico';
          b.vel.y = boost ? BOOST : JUMP * (this.jumpMul ?? 1);
          this.boosting = boost;
          this.events.push(boost ? 'boost' : 'jump');
          this.coyote = 0;
          this.buffer = 0;
          this.jumps = 1;
          b.grounded = false;
          b.ground = null;
        } else if (this.jumps < 2) {
          b.vel.y = JUMP2 * (this.jumpMul ?? 1);
          this.jumps = 2;
          this.buffer = 0;
          this.events.push('jump2');
        }
      }
      // ---- dash
      if (ctx.input.pressed('dash') && this.dashCd <= 0 && (b.grounded || this.airDash)) {
        if (!b.grounded) this.airDash = false;
        this.dashT = DASH_T;
        this.dashCd = DASH_CD;
        this.action = 'dash';
        this.actionT = 0;
        const dir = want > 0.1 ? Math.atan2(mx, mz) : this.yaw;
        this.dashDir = dir;
        this.yaw = dir;
        this.events.push('dash');
      }
      // ---- abilities
      if (this.who === 'nico' && ctx.input.pressed('ability') && this.action !== 'bonk') {
        this.action = 'bonk';
        this.actionT = 0;
        this.bonkHit = false;
      }
      this.noticing = this.who === 'eileen' && ctx.input.down('ability');
    } else this.noticing = false;
    if (this.who === 'eileen') {
      if (this.noticing && !this.action) this.action = 'notice';
      if (!this.noticing && this.action === 'notice') this.action = null;
    }

    // ---- velocity
    if (this.dashT > 0) {
      this.dashT -= dt;
      b.vel.x = Math.sin(this.dashDir) * DASH_V;
      b.vel.z = Math.cos(this.dashDir) * DASH_V;
      b.vel.y = Math.max(b.vel.y, 0); // a short hover: dashes cross gaps
      if (this.dashT <= 0 && this.action === 'dash') this.action = null;
    } else {
      const accel = b.grounded ? 48 : 20;
      const tx = mx * speed, tz = mz * speed;
      const dx = tx - b.vel.x, dz = tz - b.vel.z;
      const dl = Math.hypot(dx, dz), step = accel * dt;
      if (dl <= step) {
        b.vel.x = tx;
        b.vel.z = tz;
      } else {
        b.vel.x += (dx / dl) * step;
        b.vel.z += (dz / dl) * step;
      }
      b.vel.y -= GRAV * dt * (b.vel.y < 0 ? 1.25 : 1); // falls a bit faster than it rises: snappier
      if (!ctx.input.down('jump') && b.vel.y > 0 && !this.boosting && !this.inWind) b.vel.y -= GRAV * dt * 0.9; // short hops
      b.vel.y = Math.max(b.vel.y, -30);
    }
    if (want > 0.1 && this.dashT <= 0 && this.action !== 'bonk') {
      const target = Math.atan2(mx, mz);
      let d = target - this.yaw;
      d = Math.atan2(Math.sin(d), Math.cos(d));
      this.yaw += d * Math.min(1, dt * 14);
    }

    // updrafts (fans, wind, steam): push up while inside, falling slows to a glide
    const wind = ctx.wind ? ctx.wind(b.pos) : 0;
    this.inWind = wind > 0;
    if (wind) {
      b.vel.y = Math.min(b.vel.y + wind * dt, 9);
      if (b.vel.y < -2) b.vel.y = -2;
    }
    moveBody(b, dt, ctx.boxes);
    this.yaw += b.yawDelta;
    if (b.bounced) {
      this.jumps = 1;
      this.airDash = true;
      this.boosting = true; // a full bounce, even with the button released
      this.events.push('bounce');
    }
    if (b.touchedKill) {
      this.events.push('fell');
      this.respawn();
      this.syncModel(dt);
      return;
    }
    if (b.grounded && !wasGrounded) this.events.push('land');
    if (b.grounded && b.ground?.tag === 'partner' && !wasGrounded) this.events.push('landOnPartner');
    this.speed = Math.hypot(b.vel.x, b.vel.z);
    if (b.pos.y < ctx.killY) {
      this.events.push('fell');
      this.respawn();
    }
    this.syncModel(dt);
  }

  /** What the partner needs to draw us. Compact on purpose (sent ~12x per second). */
  netState(time) {
    const p = this.body.pos;
    const r = (v) => Math.round(v * 100) / 100;
    return {
      t: Math.round(time * 1000) / 1000,
      p: [r(p.x), r(p.y), r(p.z)],
      y: r(this.yaw),
      a: this.action || 0,
      at: r(this.actionT),
      n: this.noticing ? 1 : 0,
      g: this.body.grounded ? 1 : 0,
      vy: r(this.body.vel.y),
      s: r(this.speed),
    };
  }

  pushSnap(s) {
    // drop out-of-order packets
    const last = this.snaps[this.snaps.length - 1];
    if (last && s.t <= last.t) return;
    this.snaps.push(s);
    if (this.snaps.length > 30) this.snaps.shift();
  }

  /** Remote: place the character where it was INTERP seconds ago on the shared clock. */
  updateRemote(dt, time) {
    const snaps = this.snaps;
    if (!snaps.length) return;
    const rt = time - INTERP;
    let a = snaps[0], c = snaps[snaps.length - 1];
    for (let i = 0; i < snaps.length - 1; i++) {
      if (snaps[i].t <= rt && snaps[i + 1].t >= rt) {
        a = snaps[i];
        c = snaps[i + 1];
        break;
      }
    }
    let k = c.t > a.t ? (rt - a.t) / (c.t - a.t) : 1;
    k = Math.max(0, Math.min(1, k));
    if (rt > c.t) a = c; // no newer data: hold the last state
    const p = this.body.pos;
    const prev = p.clone();
    if (a === c) p.set(...c.p);
    else p.set(a.p[0] + (c.p[0] - a.p[0]) * k, a.p[1] + (c.p[1] - a.p[1]) * k, a.p[2] + (c.p[2] - a.p[2]) * k);
    // a teleport (respawn) should not glide across the level
    if (prev.distanceTo(p) > 6) this.events.push('respawn');
    let d = c.y - a.y;
    d = Math.atan2(Math.sin(d), Math.cos(d));
    this.yaw = a.y + d * k;
    const latest = snaps[snaps.length - 1];
    this.noticing = !!c.n;
    this.body.grounded = !!c.g;
    this.body.vel.y = c.vy;
    this.speed = c.s;
    const act = c.a || null;
    if (act !== this.action) {
      this.action = act;
      this.actionT = c.at || 0;
    } else this.actionT += dt;
    this.stale = time - latest.t > 3;
    this.syncModel(dt);
  }

  syncModel(dt) {
    const m = this.model;
    if (this.cine) {
      // a cutscene moves the model itself; walk while it does, otherwise just keep the limbs alive
      animate(m, dt, { speed: m.userData.cutsceneMoving ? 1.3 : 0, grounded: true, vy: 0, action: null, t: 0 });
      return;
    }
    m.position.copy(this.body.pos);
    m.rotation.y = this.yaw;
    animate(m, dt, { speed: this.speed, grounded: this.body.grounded || this.action === 'ride', vy: this.body.vel.y, action: this.action, t: this.actionT, carry: !!this.carrying });
    const blob = m.userData.blob;
    blob.position.set(this.body.pos.x, (this.groundY ?? this.body.pos.y) + 0.02, this.body.pos.z);
    const hgt = this.body.pos.y - (this.groundY ?? this.body.pos.y);
    blob.scale.setScalar(Math.max(0.4, 1 - hgt * 0.12));
  }

  /** Point in front of the character (for Bonk hits, prompts). */
  front(dist = 0.9) {
    return new THREE.Vector3(this.body.pos.x + Math.sin(this.yaw) * dist, this.body.pos.y + this.height * 0.5, this.body.pos.z + Math.cos(this.yaw) * dist);
  }

  head() {
    return new THREE.Vector3(this.body.pos.x, this.body.pos.y + this.height + 0.15, this.body.pos.z);
  }
}
