// Combat core: damage resolution, status effects, projectiles, area zones,
// hitscan/melee/explosion helpers and delayed callbacks.
import * as THREE from 'three';
import { G } from '../core/state.js';
const slowmo = () => (G.run?.powers?.slowmo > 0 ? 0.35 : 1); // Time Warp power-up
import { ITEMS } from '../data/items.js';
import { particles, ring, beam, damageNumber, floatText, fxLayer, layerSet, layerDone } from './fx.js';
import { sfx } from '../core/audio.js';
import { track, trackMax } from '../core/save.js';
import { killEnemy, hitReact, BIG_HIT_R } from './enemies.js';
import { glowMaterial } from './models.js';
import { weaponTemplate, hasWeaponModel, hasWeaponLod, weaponNames, MODEL_SCALE } from './weaponmodels.js';
import { Batcher, modelParts } from './instbatch.js';

const _v = new THREE.Vector3();
const _v2 = new THREE.Vector3();
const _q = new THREE.Quaternion();
const FWD = new THREE.Vector3(0, 0, 1);
const AXES = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) };
const _qs = new THREE.Quaternion();
const tmp = [];
const tmpP = [];

// ------------------------------------------------------------------ queries
export function findTargets(pos, r, max = 99) {
  const out = [];
  if (!G.enemyHash) return out;
  G.enemyHash.query(pos.x, pos.z, r + BIG_HIT_R, tmp);
  // the hash holds everyone, but only enemies up to BIG_HIT_R are guaranteed in range: the big
  // ones come from their own list instead
  let n = 0;
  for (let i = 0; i < tmp.length; i++) if (!(tmp[i].hitR > BIG_HIT_R)) tmp[n++] = tmp[i];
  tmp.length = n;
  if (G.bigEnemies) for (const e of G.bigEnemies) tmp.push(e);
  for (const e of tmp) {
    if (e.dead || e.spawnT > 0) continue;
    const d = Math.hypot(e.pos.x - pos.x, e.pos.z - pos.z) - e.radius * e.scale;
    if (d <= r && Math.abs(e.pos.y - pos.y) < r + e.height * e.scale + 4) out.push({ e, d });
  }
  out.sort((a, b) => a.d - b.d);
  const res = [];
  for (let i = 0; i < out.length && i < max; i++) res.push(out[i].e);
  return res;
}
const tmpN = [];
/** Closest living enemy within r (edge distance), not in `exclude`. No sorting / allocation: homing shots call this a lot. */
export function nearestEnemy(pos, r, exclude) {
  if (!G.enemyHash) return null;
  let best = null, bd = r;
  const test = (e) => {
    if (e.dead || e.spawnT > 0 || (exclude && exclude.has(e))) return;
    const d = Math.hypot(e.pos.x - pos.x, e.pos.z - pos.z) - e.radius * e.scale;
    if (d <= bd && Math.abs(e.pos.y - pos.y) < r + e.height * e.scale + 4) { bd = d; best = e; }
  };
  G.enemyHash.query(pos.x, pos.z, r + BIG_HIT_R, tmpN);
  for (let i = 0; i < tmpN.length; i++) if (!(tmpN[i].hitR > BIG_HIT_R)) test(tmpN[i]);
  if (G.bigEnemies) for (const e of G.bigEnemies) test(e);
  return best;
}
export function strongestEnemy(pos, r) {
  let best = null;
  for (const e of findTargets(pos, r)) if (!best || e.hp > best.hp) best = e;
  return best;
}
/** Enemy closest (by angle) to the camera crosshair ray. */
export function targetNearAim(maxDist = 60, coneDeg = 20) {
  const p = G.player;
  if (!p) return null;
  const o = p.camRayOrigin, d = p.camRayDir;
  let best = null, bestAng = (coneDeg * Math.PI) / 180;
  for (const e of G.enemies) {
    if (e.dead || e.spawnT > 0) continue;
    _v.set(e.pos.x, e.pos.y + e.height * e.scale * 0.5, e.pos.z).sub(o);
    const dist = _v.length();
    if (dist > maxDist + 8 || e.pos.distanceTo(p.pos) > maxDist) continue;
    const ang = _v.angleTo(d);
    if (ang < bestAng) {
      bestAng = ang;
      best = e;
    }
  }
  return best;
}

// ------------------------------------------------------------------ damage attribution
// Which weapon / item / ability dealt the damage (pause menu "impact" tracker). The source is whatever
// code is running: "w:<weapon id>" (inside withWeapon; "w:primary" = the survivor's main weapon),
// "i:<item id>" (item hooks), "a:<ability slot>", "p" (passive). Timers, projectiles, zones and
// burn / poison remember the source they were started from.
export function curSrc() {
  return G.dmgSrc || (G.weaponSlot ? 'w:' + G.weaponSlot : null);
}
export function withSrc(src, fn) {
  if (!src || src === G.dmgSrc) return fn();
  const prev = G.dmgSrc;
  G.dmgSrc = src;
  try {
    return fn();
  } finally {
    G.dmgSrc = prev;
  }
}
const ITEM_SRC = {};
/** "i:<id>" without building a new string every hit. */
export const itemSrc = (id) => ITEM_SRC[id] || (ITEM_SRC[id] = 'i:' + id);
function credit(src, dmg, kill) {
  const run = G.run;
  if (!run) return;
  src = src || 'other';
  const by = (run.dmgBy ||= {}), rec = (run.dmgRecent ||= {}), t0 = (run.srcT0 ||= {});
  if (t0[src] === undefined) t0[src] = run.time;
  by[src] = (by[src] || 0) + dmg;
  rec[src] = (rec[src] || 0) + dmg;
  run.dmgTotal = (run.dmgTotal || 0) + dmg;
  if (kill) {
    (run.killsBy ||= {})[src] = (run.killsBy[src] || 0) + 1;
    // achievement counters: kills by abilities / the Ultimate / items / each weapon
    if (src.startsWith('a:')) track(src === 'a:ultimate' ? 'ultKills' : 'abilityKills');
    else if (src.startsWith('i:')) track('itemKills');
    else if (src.startsWith('w:') && src !== 'w:primary') track('wk_' + src.slice(2));
  }
}
/** Damage per second of a source over roughly the last 10 s. */
export function recentDps(src) {
  return (G.run?.dmgRecent?.[src] || 0) / 10;
}

// ------------------------------------------------------------------ damage
let hookDepth = 0;
// damage dealt is batched into the lifetime stat once per second (cheap)
let dmgAcc = 0, dmgFlushT = 0;
/**
 * Co-op host: damage the other players dealt. It no longer feeds the adaptive enemy toughness (that
 * follows the host's own build, like solo; the co-op HP multiplier covers the team) — scaling both made
 * 2-player runs far too tanky.
 */
export function addTeamDamage(v) {
  void v;
}
export function flushDamageStat(dt) {
  dmgFlushT += dt;
  if (dmgFlushT >= 1 && dmgAcc > 0) {
    dmgFlushT = 0;
    track('damageDealt', Math.round(dmgAcc));
    if (G.run) G.run.dps = dmgAcc;
    dmgAcc = 0;
  }
  // per-source recent damage decays over ~10 s (recentDps)
  const rec = G.run?.dmgRecent;
  if (rec) {
    const k = Math.exp(-dt / 10);
    for (const s in rec) rec[s] *= k;
  }
}
export function dealDamage(e, amount, o = {}) {
  if (!e || e.dead || !(amount > 0)) return 0;
  const p = G.player;
  const procCoef = o.procCoef ?? 1;
  let dmg = amount;
  let crit = o.crit;
  if (crit === undefined) crit = o.canCrit !== false && Math.random() < p.stats.crit;
  if (crit) dmg *= p.stats.critMult;
  const mod = p.char.passive.modifyDamage;
  if (mod) dmg = mod(e, dmg, o, p);
  for (const [it, n] of p.dmgModItems) dmg = it.dmgMod(n, e, dmg, p);
  if (e.status.burnT > 0 && p.stats.burnVuln) dmg *= 1 + p.stats.burnVuln;
  if (e.vulnT > 0) dmg *= 1.25;

  let shown = dmg;
  if (e.shieldHp > 0) {
    const absorbed = Math.min(e.shieldHp, dmg);
    e.shieldHp -= absorbed;
    dmg -= absorbed;
  }
  const hp0 = Math.max(0, e.hp);
  e.hp -= dmg;
  const src = curSrc();
  credit(src, Math.min(dmg, hp0), false);
  // co-op client: the host owns this enemy's HP; report the hit and never kill it here
  if (e.remote) {
    G.coop?.reportHit(e, Math.min(dmg, hp0));
    if (e.hp < 1) e.hp = 1;
  }
  e.flash = 0.1;
  e.lastHitT = 0;
  hitReact(e, shown / e.maxHp, (o.knockback || 0) >= 8);
  damageNumber(_v.set(e.pos.x, e.pos.y + e.height * e.scale * 0.7, e.pos.z), shown, crit, typeof o.color === 'string' && !crit ? o.color : null, e);
  if (G.save && shown > (G.save.stats.maxHit || 0)) trackMax('maxHit', Math.floor(shown));
  if (crit && procCoef > 0) track('crits');
  dmgAcc += shown;

  if (o.knockback && !e.isBoss) {
    const dir = o.dir ? _v2.copy(o.dir) : _v2.copy(e.pos).sub(p.pos);
    dir.y = 0;
    if (dir.lengthSq() > 0) dir.normalize();
    e.knock.addScaledVector(dir, o.knockback / e.mass);
  }
  if (o.knockup && !e.isBoss && !e.flying) e.vy = Math.max(e.vy, o.knockup / e.mass);
  if (o.stun) applyStun(e, o.stun);
  if (o.freeze) applyFreeze(e, o.freeze);
  if (o.slow) applySlow(e, o.slow, 2);

  if (procCoef > 0 && p.stats.lifeOnHit > 0) p.heal(p.stats.lifeOnHit * procCoef);
  if (procCoef > 0 && p.stats.lifesteal > 0) p.heal(Math.min(shown, e.maxHp) * p.stats.lifesteal * procCoef);

  // execute
  if (!e.isBoss && !e.remote && p.stats.execute > 0 && e.hp > 0 && e.hp / e.maxHp < p.stats.execute) {
    e.hp = 0;
    track('executes');
    floatText(e.pos, 'EXECUTE', '#d9a0ff');
  }

  if (procCoef > 0 && !o.noHooks && hookDepth < 3) {
    hookDepth++;
    const hit = { enemy: e, damage: shown, crit, procCoef, pos: _v.set(e.pos.x, e.pos.y + e.height * e.scale * 0.5, e.pos.z).clone(), source: o.source };
    const prevSrc = G.dmgSrc;
    try {
      G.dmgSrc = 'p';
      if (p.char.passive.onHit) p.char.passive.onHit(hit, p);
      for (const id in p.items) {
        const it = ITEMS[id];
        if (!it.onHit) continue;
        G.dmgSrc = itemSrc(id);
        it.onHit(p.items[id], hit);
      }
    } finally {
      G.dmgSrc = prevSrc;
      hookDepth--;
    }
  }
  if (e.hp <= 0 && !e.dead) {
    credit(src, 0, true);
    withSrc(src, () => killEnemy(e, o));
  }
  return shown;
}

export function damagePlayer(amount, attacker = null, o = {}) {
  // co-op host: an enemy hitting another player (its target) hurts that player
  const tgt = attacker?.netTgt;
  if (tgt?.isRemote) tgt.takeDamage(amount, attacker, o);
  else if (G.player) G.player.takeDamage(amount, attacker, o);
}

// ------------------------------------------------------------------ status effects
export function applyBurn(e, dps, dur) {
  if (!e || e.dead) return;
  const s = e.status;
  const cap = G.player.stats.damage * 4 + dps;
  s.burnDps = Math.min(cap, (s.burnT > 0 ? s.burnDps : 0) + dps);
  s.burnT = Math.max(s.burnT, dur);
  s.burnSrc = curSrc() || s.burnSrc;
}
export function applyPoison(e, stacks = 1) {
  if (!e || e.dead) return;
  const s = e.status;
  const capN = G.player?.stats.poisonCap || 10;
  s.poison = Math.min(capN, (s.poisonT > 0 ? s.poison : 0) + stacks);
  s.poisonT = 4;
  s.poisonSrc = curSrc() || s.poisonSrc;
}
export function applySlow(e, amt, dur) {
  if (!e || e.dead) return;
  e.status.slow = Math.max(e.status.slowT > 0 ? e.status.slow : 0, amt);
  e.status.slowT = Math.max(e.status.slowT, dur);
}
export function applyChill(e, stacks = 1) {
  if (!e || e.dead) return;
  e.status.chill += stacks;
  applySlow(e, 0.3, 3);
  if (e.status.chill >= 4) {
    e.status.chill = 0;
    applyFreeze(e, 1.5);
  }
}
export function applyFreeze(e, dur) {
  if (!e || e.dead) return;
  if (e.isBoss) dur *= 0.3;
  if (e.status.freeze <= 0) {
    track('freezes');
    particles(e.pos, 0xbff3ff, 8, 4, 0.5);
    sfx('freeze', 0.1);
  }
  e.status.freeze = Math.max(e.status.freeze, dur);
}
export function applyStun(e, dur) {
  if (!e || e.dead) return;
  if (e.isBoss) dur *= 0.3;
  e.status.stun = Math.max(e.status.stun, dur);
}
export function pullEnemies(pos, r, strength) {
  for (const e of findTargets(pos, r, 60)) {
    if (e.isBoss) continue;
    _v.copy(pos).sub(e.pos).setY(0);
    const d = _v.length();
    if (d > 0.5) e.pos.addScaledVector(_v.normalize(), Math.min(d, strength));
  }
}

// ------------------------------------------------------------------ attack shapes
function areaMult() {
  return G.player?.stats.area || 1;
}

/**
 * o: color, big, small, quiet (no ring, a few sparks: for things that rain down by the dozen),
 *    areaCap (max area multiplier), noArea, procCoef, … (passed on to dealDamage)
 */
export function explode(pos, radius, damage, o = {}) {
  const r = radius * (o.noArea ? 1 : Math.min(o.areaCap ?? Infinity, areaMult()));
  const hits = findTargets(pos, r, o.maxHit || 200);
  for (const e of hits) {
    if (o.exclude && o.exclude === e) continue;
    _v2.copy(e.pos).sub(pos).setY(0);
    if (_v2.lengthSq() < 0.01) _v2.set(Math.random() - 0.5, 0, Math.random() - 0.5);
    dealDamage(e, damage, { ...o, dir: _v2.normalize().clone(), procCoef: o.procCoef ?? 1 });
  }
  const col = o.color ?? 0xffaa33;
  if (o.quiet) {
    particles(pos, col, 5, 4, 0.35, 0.3);
  } else if (o.small) {
    if (Math.random() < 0.4) particles(pos, col, 4, 4, 0.3, 0.25);
  } else {
    ring(pos, r, col, o.big ? 0.5 : 0.3);
    particles(pos, col, o.big ? 26 : 12, o.big ? 10 : 6, 0.6, o.big ? 0.5 : 0.35);
    if (o.spikes) for (let i = 0; i < 3; i++) particles(pos, 0xf0ead6, 2, 10, 0.4, 0.4, 30);
  }
  return hits.length;
}

const _ray = new THREE.Ray();
const _sph = new THREE.Sphere();
const _hitP = new THREE.Vector3();
/** Instant ray attack. Returns number of enemies hit. */
export function hitscan(from, to, range, damage, o = {}) {
  const dir = _v.copy(to).sub(from);
  if (dir.lengthSq() < 0.0001) dir.set(0, 0, -1);
  dir.normalize();
  const dirC = dir.clone();
  _ray.set(from, dirC);
  // terrain occlusion
  let maxT = range;
  const w = G.world;
  if (w) {
    for (let t = 1; t < range; t += 1.5) {
      _v2.copy(from).addScaledVector(dirC, t);
      if (_v2.y < w.heightAt(_v2.x, _v2.z)) {
        maxT = t;
        break;
      }
    }
  }
  const hits = [];
  for (const e of G.enemies) {
    if (e.dead || e.spawnT > 0) continue;
    const r = Math.max(e.radius, e.height * 0.45) * e.scale + (o.thick || 0.15);
    _sph.center.set(e.pos.x, e.pos.y + e.height * e.scale * 0.5, e.pos.z);
    _sph.radius = r;
    if (_ray.intersectSphere(_sph, _hitP)) {
      const t = _hitP.distanceTo(from);
      if (t <= maxT) hits.push({ e, t });
    }
  }
  hits.sort((a, b) => a.t - b.t);
  let endT = maxT;
  const list = o.pierce ? hits : hits.slice(0, 1);
  if (!o.pierce && list.length) endT = list[0].t;
  for (const h of list) {
    dealDamage(h.e, damage, { ...o, dir: dirC, procCoef: o.procCoef ?? 1 });
  }
  const end = from.clone().addScaledVector(dirC, endT);
  const col = o.color ?? 0xffffaa;
  // a visible 3D round (bolt / tracer / crossbow bolt) flies to the target, with a muzzle
  // flash; the beam is only a faint streak behind it. Lightning-style shots keep the beam.
  const tracer = o.tracer === false ? null : o.tracer || 'bullet';
  if (tracer && hasWeaponModel(tracer)) {
    spawnTracer(from, end, tracer, o.tracerScale ?? 1);
    beam(from, end, col, (o.width ?? 0.06) * 0.35, (o.life ?? 0.08) * 0.6);
    particles(from, col, 4, 3, 0.18, 0.14);
  } else beam(from, end, col, o.width ?? 0.06, o.life ?? 0.08);
  if (list.length) particles(end, col, 3, 3, 0.25, 0.2);
  return list.length;
}

// ------------------------------------------------------------------ 3D shot tracers & props
const tracers = [];
const tracerPool = {};
function spawnTracer(from, to, model, scale = 1) {
  if (!hasWeaponModel(model)) return;
  const m = tracerPool[model]?.pop() || new THREE.Object3D(); // transform only: drawn instanced
  const dist = from.distanceTo(to);
  m.scale.setScalar((MODEL_SCALE[model] ?? 4) * 0.12 * scale * (model === 'bullet' ? 2.2 : 1));
  m.position.copy(from);
  m.quaternion.setFromUnitVectors(FWD, _v2.copy(to).sub(from).normalize());
  tracers.push({ m, model, from: from.clone(), to: to.clone(), t: 0, dur: Math.min(0.16, Math.max(0.035, dist / 260)) });
}

/** A short-lived 3D prop: earth spikes bursting up, a void orb hovering, a falling hammer… */
export function propFx(model, pos, o = {}) {
  if (!hasWeaponModel(model)) return null;
  const m = new THREE.Object3D(); // transform only: drawn instanced
  const s = o.scale ?? 1;
  m.scale.setScalar(s);
  m.position.copy(pos);
  if (o.yaw !== undefined) m.rotation.y = o.yaw;
  if (o.tilt) m.rotation.x = o.tilt;
  tracers.push({ m, prop: true, model, pos: pos.clone(), t: 0, life: o.life ?? 0.8, rise: o.rise ?? 0, drop: o.drop ?? 0, spin: o.spin ?? 0, s });
  return m;
}

function updateTracers(dt) {
  for (let i = tracers.length - 1; i >= 0; i--) {
    const tr = tracers[i];
    tr.t += dt;
    if (tr.prop) {
      const k = tr.t / tr.life;
      // rise out of the ground / drop from the sky at the start, sink away at the end
      const inK = Math.min(1, tr.t / 0.12);
      const outK = Math.max(0, (k - 0.75) / 0.25);
      tr.m.position.copy(tr.pos);
      tr.m.position.y += -tr.rise * (1 - inK) + tr.drop * Math.pow(1 - Math.min(1, tr.t / 0.18), 2) - tr.rise * outK;
      if (tr.spin) tr.m.rotation.y += dt * tr.spin;
      if (k >= 1) {
        tracers[i] = tracers[tracers.length - 1];
        tracers.pop();
      }
      continue;
    }
    const k = Math.min(1, tr.t / tr.dur);
    tr.m.position.lerpVectors(tr.from, tr.to, k);
    if (k >= 1) {
      (tracerPool[tr.model] ||= []).push(tr.m);
      tracers[i] = tracers[tracers.length - 1];
      tracers.pop();
    }
  }
}

/** Melee cone in front of `pos` facing `yaw`. Returns hit count. */
export function meleeArc(pos, yaw, range, arcDeg, damage, o = {}) {
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
  const rr = range * (1 + (areaMult() - 1) * 0.5);
  const half = ((arcDeg / 2) * Math.PI) / 180;
  let n = 0;
  for (const e of findTargets(pos, rr, 100)) {
    const dx = e.pos.x - pos.x, dz = e.pos.z - pos.z;
    const d = Math.hypot(dx, dz);
    if (e.pos.y - pos.y > 3.5 + e.height * e.scale || pos.y - e.pos.y > 3.5) continue;
    const ang = Math.acos(Math.max(-1, Math.min(1, (dx * fx + dz * fz) / (d || 1))));
    if (ang > half && d > e.radius * e.scale + 1) continue;
    dealDamage(e, damage, { ...o, dir: _v2.set(dx, 0, dz).normalize().clone(), procCoef: o.procCoef ?? 1 });
    n++;
  }
  // swoosh visual: a glowing crescent that sweeps across the arc, plus a few sparks
  const col = o.color ?? 0xffffff;
  slashArc(pos, yaw, rr, half, col);
  for (let i = 0; i < 4; i++) {
    const a = yaw + (Math.random() - 0.5) * half * 2;
    const r = rr * (0.6 + Math.random() * 0.4);
    _v.set(pos.x - Math.sin(a) * r, pos.y + 0.9, pos.z - Math.cos(a) * r);
    particles(_v, col, 1, 2, 0.25, 0.3, 0);
  }
  if (n) sfx('hit');
  return n;
}

export function chainLightning(from, count, range, damage, o = {}) {
  const hit = new Set([from]);
  let cur = from;
  for (let i = 0; i < count; i++) {
    const next = nearestEnemy(cur.pos, range, hit);
    if (!next) break;
    hit.add(next);
    beam(cur.pos.clone().setY(cur.pos.y + cur.height * 0.5), next.pos.clone().setY(next.pos.y + next.height * 0.5), 0x88ccff, 0.12, 0.18);
    dealDamage(next, damage, { ...o, color: '#9fd8ff' });
    cur = next;
  }
  sfx('zap', 0.08);
}

// ------------------------------------------------------------------ projectiles
const projectiles = [];
const projPool = {};
const geoms = {
  sphere: new THREE.IcosahedronGeometry(1, 1),
  arrow: new THREE.BoxGeometry(0.25, 0.25, 4),
  blade: new THREE.ConeGeometry(0.6, 2.6, 4).rotateX(Math.PI / 2),
  shard: new THREE.OctahedronGeometry(1).scale(0.6, 0.6, 2.2),
};
const projMats = new Map();
function projMat(color) {
  if (!projMats.has(color)) projMats.set(color, glowMaterial({ color }));
  return projMats.get(color);
}

/**
 * o: pos, dir|vel, speed, damage, size, color, shape, life, pierce, homing, target,
 *    gravity, explodeRadius, procCoef, crit, owner('player'|'enemy'), onGround(pos),
 *    hitsEnemies(true), trail(color), status:{burn,slow,freeze}, attacker
 */
export function spawnProjectile(o) {
  const shape = o.shape || 'sphere';
  let size = o.size ?? 0.3;
  // endgame bundling: past PROJ_BUNDLE shots in the air, several shots of the same kind become one
  // bigger shot that carries their summed damage (see bundleShot)
  let bundled = 1, damage = o.damage ?? 0;
  if (o.owner !== 'enemy' && !o.onGround && projectiles.length > PROJ_BUNDLE) {
    const b = bundleShot(o, damage);
    if (!b) return null;
    bundled = b.n;
    damage = b.dmg;
    if (bundled > 1) size *= 1 + 0.22 * Math.log2(bundled);
  }
  // drawn instanced (js/game/instbatch.js): a Blender-made 3D model (arrow, knife, fireball, flask…)
  // or a glowing shape, one batch per model / shape + colour
  let key, scl, model = null;
  if (o.model && hasWeaponModel(o.model)) {
    key = 'm:' + o.model;
    model = o.model;
    scl = size * (o.modelScale ?? MODEL_SCALE[o.model] ?? 3);
  } else {
    key = shape + '|' + (o.color ?? 0xffffff);
    scl = size;
  }
  const vel = new THREE.Vector3();
  if (o.vel) vel.copy(o.vel);
  else {
    vel.set(o.dir.x, o.dir.y, o.dir.z).normalize().multiplyScalar(o.speed ?? 40);
  }
  const pr = {
    pos: new THREE.Vector3().copy(o.pos), vel, speed: vel.length(), size, damage, bundled,
    life: o.life ?? 3, pierce: o.pierce ?? 0, homing: o.homing ?? 0, target: o.target || null, homingPoint: o.homingPoint || null,
    gravity: o.gravity ?? 0, explodeRadius: (o.explodeRadius ?? 0) * (bundled > 1 ? 1 + 0.12 * Math.log2(bundled) : 1),
    procCoef: (o.procCoef ?? 1) * Math.sqrt(bundled), crit: o.crit,
    owner: o.owner || 'player', onGround: o.onGround, hitsEnemies: o.hitsEnemies !== false, trail: o.trail,
    status: o.status, attacker: o.attacker || null, color: o.color ?? 0xffffff, key, geo: shape, modelName: model, scl, quat: new THREE.Quaternion(),
    rotY: 0, round: shape === 'sphere' && !model, hit: null, age: 0, source: o.source, quiet: o.quiet, areaCap: o.areaCap, src: curSrc(),
    model: !!model, spin: o.spin || 0, spinAxis: AXES[o.spinAxis || 'x'], spinA: Math.random() * 6,
  };
  pr.visual = !!o.visual; // co-op client: an enemy shot drawn for show (the host decides what it hits)
  // hard cap: past it a new shot replaces an arbitrary older one (only reached by absurd builds)
  if (projectiles.length >= PROJ_HARD) projectiles[(projOv++) % PROJ_HARD] = pr;
  else projectiles.push(pr);
  if (pr.owner === 'enemy' && !pr.visual && G.coop?.active) G.coop.onEnemyShot(pr);
  return pr;
}
const PROJ_SOFT = 3000, PROJ_HARD = 7000;
/** From this many shots in the air on, shots get bundled (more shots -> bigger bundles, up to 8). */
const PROJ_BUNDLE = 700;
const bundles = new Map(); // shot kind -> { n, dmg }
/**
 * Collects a shot into its bundle. Returns null while the bundle is still filling (the shot is not
 * spawned, its damage is kept for the next one), or { n, dmg } for the shot that carries the bundle.
 */
function bundleShot(o, damage) {
  const f = Math.min(8, 1 + (projectiles.length - PROJ_BUNDLE) / 350);
  const k = (o.model || o.shape || 'sphere') + '|' + (o.color ?? 0) + '|' + (o.source || '') + '|' + (o.explodeRadius ? 1 : 0);
  let b = bundles.get(k);
  if (!b) bundles.set(k, (b = { n: 0, dmg: 0 }));
  b.n++;
  b.dmg += damage;
  if (b.n < f) return null;
  const out = { n: b.n, dmg: b.dmg };
  b.n = 0;
  b.dmg = 0;
  return out;
}
let projOv = 0;

function killProjectile(i) {
  projectiles[i] = projectiles[projectiles.length - 1];
  projectiles.pop();
}

function projectileImpact(pr, enemy) {
  if (pr.explodeRadius > 0) {
    explode(pr.pos, pr.explodeRadius, pr.damage, { procCoef: pr.procCoef, crit: pr.crit, color: pr.color, source: pr.source, quiet: pr.quiet, areaCap: pr.areaCap });
    sfx('boom', 0.08);
    return true;
  }
  if (enemy) {
    dealDamage(enemy, pr.damage, { procCoef: pr.procCoef, crit: pr.crit, dir: pr.vel.clone().normalize(), color: null, source: pr.source, ...(pr.status || {}) });
    particles(pr.pos, pr.color, 3, 3, 0.25, 0.2);
  }
  return false;
}

const UPAX = new THREE.Vector3(0, 1, 0);
let trailChance = 0.5;
function updateProjectiles(dt0) {
  trailChance = 0.5 * Math.min(1, 160 / Math.max(1, projectiles.length));
  // soft cap: with thousands of shots in the air, the ones that have flown a while without hitting
  // anything (misses heading off into the distance) burn out faster
  const overflow = projectiles.length > PROJ_SOFT ? (projectiles.length - PROJ_SOFT) / PROJ_SOFT : 0;
  const enemyScale = slowmo();
  const w = G.world;
  const p = G.player;
  for (let i = projectiles.length - 1; i >= 0; i--) {
    const pr = projectiles[i];
    const dt = pr.owner === 'enemy' ? dt0 * enemyScale : dt0;
    pr.life -= dt;
    pr.age += dt;
    if (overflow > 0 && pr.owner === 'player' && pr.age > 0.6) pr.life -= dt * (1 + overflow * 6);
    // homing
    if (pr.homing > 0 && pr.owner === 'player') {
      if (pr.target && (pr.target.dead || pr.target.spawnT > 0)) pr.target = null;
      // looking for a new target is a wide search: at most ~6 times a second per shot
      if (!pr.target && pr.age > 0.1 && (pr.seekT = (pr.seekT || 0) - dt) <= 0) {
        pr.target = nearestEnemy(pr.pos, 30, pr.hit);
        pr.seekT = 0.15 + Math.random() * 0.1;
      }
      let tx = null;
      if (pr.target) tx = _v.set(pr.target.pos.x, pr.target.pos.y + pr.target.height * pr.target.scale * 0.5, pr.target.pos.z);
      else if (pr.homingPoint) tx = _v.copy(pr.homingPoint);
      if (tx) {
        tx.sub(pr.pos).normalize().multiplyScalar(pr.speed);
        const k = Math.min(1, pr.homing * dt * (pr.age < 0.25 ? 0.5 : 1));
        pr.vel.lerp(tx, k).setLength(pr.speed);
      }
    } else if (pr.homing > 0 && pr.owner === 'enemy' && p) {
      _v.copy(p.pos).setY(p.pos.y + 1).sub(pr.pos).normalize().multiplyScalar(pr.speed);
      pr.vel.lerp(_v, Math.min(1, pr.homing * dt)).setLength(pr.speed);
    }
    pr.vel.y -= pr.gravity * dt;
    pr.pos.addScaledVector(pr.vel, dt);
    if (!pr.round) {
      _v2.copy(pr.vel).normalize();
      pr.quat.setFromUnitVectors(FWD, _v2);
      // tumbling knives / axes / coins / flasks, spinning gears
      if (pr.spin) {
        pr.spinA += dt * pr.spin;
        pr.quat.multiply(_qs.setFromAxisAngle(pr.spinAxis, pr.spinA));
      }
    } else {
      pr.rotY += dt * 8;
      pr.quat.setFromAxisAngle(UPAX, pr.rotY);
    }
    // trails: fewer per projectile the more projectiles there are (thousands in the endgame)
    if (pr.trail && Math.random() < trailChance) particles(pr.pos, pr.trail, 1, 1, 0.3, pr.size * 0.8, 0);

    let dead = pr.life <= 0;
    // collisions
    if (!dead && pr.owner === 'player' && pr.hitsEnemies) {
      // small radius: normal enemies from the hash, the few big ones from their own list
      // (own array: hits can trigger item procs that run findTargets, which uses `tmp`)
      G.enemyHash.query(pr.pos.x, pr.pos.z, pr.size + BIG_HIT_R, tmpP);
      const nh = tmpP.length, big = G.bigEnemies, nb = big ? big.length : 0;
      for (let j = 0; j < nh + nb; j++) {
        const e = j < nh ? tmpP[j] : big[j - nh];
        if (j < nh && e.hitR > BIG_HIT_R) continue; // checked from the big list
        if (e.dead || e.spawnT > 0 || (pr.hit && pr.hit.has(e))) continue;
        const r = (e.hitR ?? Math.max(e.radius, e.height * 0.45) * e.scale) + pr.size;
        const dx = e.pos.x - pr.pos.x, dz = e.pos.z - pr.pos.z;
        if (dx * dx + dz * dz >= r * r) continue;
        const cy = e.pos.y + e.height * e.scale * 0.5;
        if (Math.abs(cy - pr.pos.y) >= e.height * e.scale * 0.5 + pr.size + 0.4) continue;
        if (withSrc(pr.src, () => projectileImpact(pr, e))) { dead = true; break; }
        (pr.hit ||= new Set()).add(e);
        if (pr.pierce-- <= 0) { dead = true; break; }
      }
    } else if (!dead && pr.owner === 'enemy' && !pr.visual) {
      // (co-op host: enemy shots hit any player)
      const targets = G.coop?.active ? G.coop.alivePlayers() : p && !p.dead ? [p] : [];
      const r = 0.7 + pr.size;
      for (const t of targets) {
        const dx = t.pos.x - pr.pos.x, dy = t.pos.y + 1 - pr.pos.y, dz = t.pos.z - pr.pos.z;
        if (dx * dx + dy * dy + dz * dz < r * r) {
          if (t.isRemote) t.takeDamage(pr.damage, pr.attacker, { status: pr.status });
          else damagePlayer(pr.damage, null, { status: pr.status });
          particles(pr.pos, pr.color, 5, 4, 0.3, 0.25);
          dead = true;
          break;
        }
      }
    } else if (!dead && pr.visual && p && !p.dead) {
      const dx = p.pos.x - pr.pos.x, dy = p.pos.y + 1 - pr.pos.y, dz = p.pos.z - pr.pos.z;
      const r = 0.7 + pr.size;
      if (dx * dx + dy * dy + dz * dz < r * r) {
        particles(pr.pos, pr.color, 5, 4, 0.3, 0.25);
        dead = true;
      }
    }
    // terrain
    if (!dead && w) {
      const h = w.heightAt(pr.pos.x, pr.pos.z);
      if (pr.pos.y < h) {
        pr.pos.y = h;
        if (pr.onGround) withSrc(pr.src, () => pr.onGround(pr.pos.clone()));
        if (pr.owner === 'player') withSrc(pr.src, () => projectileImpact(pr, null));
        else particles(pr.pos, pr.color, 4, 3, 0.3, 0.2);
        dead = true;
      }
      if (Math.abs(pr.pos.x) > w.half + 20 || Math.abs(pr.pos.z) > w.half + 20 || pr.pos.y > 150) dead = true;
    }
    if (dead) killProjectile(i);
  }
}

// ------------------------------------------------------------------ zones
const zones = [];
const zoneDisc = new THREE.CircleGeometry(1, 40);
const zoneCol = new THREE.CylinderGeometry(1, 1, 1, 20, 1, true);
/** o: pos, radius, duration, tick, onTick(zone), color, kind, hostile */
// zones are drawn instanced: one layer for the ground discs, one for orbital-strike columns (colour + opacity per instance; js/game/fx.js fxLayer)
const MAX_ZONE_DRAW = 600;
let zDisc = null, zCol = null;
const zColColor = new THREE.Color(0xaaf0ff);
const _zq = new THREE.Quaternion(), _zflat = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);
const _zm = new THREE.Matrix4(), _zv = new THREE.Vector3(), _zs = new THREE.Vector3();
function zoneLayers() {
  if (zDisc && zDisc.parent === G.scene) return;
  if (!zDisc) {
    zDisc = fxLayer(zoneDisc, MAX_ZONE_DRAW, { depthTest: false }, 4);
    zCol = fxLayer(zoneCol, MAX_ZONE_DRAW, { blending: THREE.AdditiveBlending });
  }
  G.scene.add(zDisc, zCol);
}

/** The zones currently on the map (read only). */
export const activeZones = () => zones;

export function spawnZone(o) {
  // your zones: area bonus capped at x2 (late runs used to cover the whole screen)
  const r = o.radius * (o.hostile ? 1 : Math.min(o.areaCap ?? 2, areaMult()));
  // zones always sit on the ground, even if triggered by a hit in mid-air
  o.pos = o.pos.clone();
  if (G.world) o.pos.y = G.world.heightAt(o.pos.x, o.pos.z);
  const z = { ...o, radius: r, t: 0, acc: 0, spin: 0, dcol: new THREE.Color(o.color ?? 0xffffff), colAlpha: 0.5, wslot: o.hostile ? null : G.weaponSlot, src: o.hostile ? null : curSrc() };
  zones.push(z);
  return z;
}

function drawZones() {
  zoneLayers();
  let nd = 0, nc = 0;
  // the discs are additive and drawn on top: with dozens overlapping they used to turn the whole screen
  // yellow, so the more zones there are, the fainter each one gets
  const crowd = Math.min(1, 12 / Math.max(12, zones.length));
  for (const z of zones) {
    if (nd >= MAX_ZONE_DRAW) break;
    const fade = Math.max(0, Math.min(1, (z.duration - z.t) * 2));
    _zv.set(z.pos.x, z.pos.y + 0.2, z.pos.z);
    _zm.compose(_zv, _zflat, _zs.set(z.radius, z.radius, 1));
    // big discs are fainter (one huge disc must not hide what's under it)
    const big = Math.min(1, 9 / Math.max(9, z.radius));
    layerSet(zDisc, nd++, _zm, z.dcol, (z.faint ? 0.07 : 0.22) * fade * (z.faint ? 1 : 0.35 + 0.65 * crowd) * big);
    if (z.kind === 'orbital') {
      _zm.compose(_zv.set(z.pos.x, z.pos.y + 0.2 + 60, z.pos.z), _zq.identity(), _zs.set(0.9 * z.radius, 120, 0.9 * z.radius));
      layerSet(zCol, nc++, _zm, zColColor, z.colAlpha);
    }
  }
  layerDone(zDisc, nd);
  layerDone(zCol, nc);
}

function updateZones(dt0) {
  const enemyScale = slowmo();
  for (let i = zones.length - 1; i >= 0; i--) {
    const z = zones[i];
    const dt = z.hostile ? dt0 * enemyScale : dt0;
    z.t += dt;
    z.acc += dt;
    while (z.acc >= z.tick && z.t <= z.duration) {
      z.acc -= z.tick;
      try {
        if (z.onTick) withSrc(z.src, () => (z.wslot && G.player ? G.player.withWeapon(z.wslot, () => z.onTick(z)) : z.onTick(z)));
      } catch (err) { console.error(err); }
    }
    // ambient visuals
    const r = z.radius;
    if (z.kind === 'blizzard' && Math.random() < 0.8) {
      const a = Math.random() * 6.28, d = Math.random() * r;
      particles(_v.set(z.pos.x + Math.cos(a) * d, z.pos.y + 6, z.pos.z + Math.sin(a) * d), 0xffffff, 2, 2, 0.8, 0.2, 10);
    } else if (z.kind === 'arrows') {
      for (let k = 0; k < 2; k++) {
        const a = Math.random() * 6.28, d = Math.random() * r;
        const x = z.pos.x + Math.cos(a) * d, zz = z.pos.z + Math.sin(a) * d, y = G.world.heightAt(x, zz);
        beam(_v.set(x, y + 10, zz), _v2.set(x, y, zz), 0xd8ffb0, 0.08, 0.12);
      }
    } else if (z.kind === 'fire' && Math.random() < 0.3) {
      particles(_v.set(z.pos.x + (Math.random() - 0.5) * r, z.pos.y, z.pos.z + (Math.random() - 0.5) * r), 0xff6622, 1, 2, 0.5, 0.3, -2);
    } else if (z.kind === 'holy' && Math.random() < 0.5) {
      const a = Math.random() * 6.28, d = Math.random() * r;
      particles(_v.set(z.pos.x + Math.cos(a) * d, z.pos.y, z.pos.z + Math.sin(a) * d), 0xffe9a0, 1, 1.5, 0.8, 0.2, -3);
    } else if (z.kind === 'storm' && Math.random() < 0.4) {
      const a = Math.random() * 6.28, d = Math.random() * r;
      particles(_v.set(z.pos.x + Math.cos(a) * d, z.pos.y + 1 + Math.random() * 3, z.pos.z + Math.sin(a) * d), 0xfff08a, 1, 4, 0.2, 0.18, 0);
    } else if (z.kind === 'orbital') {
      z.colAlpha = 0.35 + Math.random() * 0.3;
      if (Math.random() < 0.6) particles(_v.set(z.pos.x + (Math.random() - 0.5) * r, z.pos.y, z.pos.z + (Math.random() - 0.5) * r), 0x88ddff, 2, 8, 0.4, 0.3);
    }
    if (z.t >= z.duration) {
      zones[i] = zones[zones.length - 1];
      zones.pop();
    }
  }
  drawZones();
}

// ------------------------------------------------------------------ timers
const timers = [];
export function after(delay, fn) {
  const slot = G.weaponSlot; // keep the weapon's bonuses for delayed hits
  const src = G.dmgSrc; // … and who started it (damage attribution)
  const run = slot ? () => (G.player ? G.player.withWeapon(slot, fn) : fn()) : fn;
  timers.push({ t: delay, fn: src ? () => withSrc(src, run) : run });
}
function updateTimers(dt) {
  for (let i = timers.length - 1; i >= 0; i--) {
    const t = timers[i];
    t.t -= dt;
    if (t.t <= 0) {
      timers.splice(i, 1);
      try { t.fn(); } catch (err) { console.error(err); }
    }
  }
}

export function updateCombat(dt) {
  flushDamageStat(dt);
  updateTimers(dt);
  updateProjectiles(dt);
  updateZones(dt);
  updateTracers(dt);
  updateSlashes(dt);
  drawBatched();
}

// ---- instanced drawing of projectiles, tracers and weapon props
let batcher = null;
const _bm = new THREE.Matrix4(), _bs = new THREE.Vector3();
const modelPartsFor = (name) => () => modelParts(weaponTemplate(name));
const lodPartsFor = (name) => () => modelParts(weaponTemplate(name, true));
// past this distance (shorter when the screen is crowded) projectiles use the low-detail models
const LOD_NEAR = 16;
const shapePartsFor = (geo, color) => () => [{ geometry: geoms[geo], material: projMat(color), local: null }];
const _frustum = new THREE.Frustum(), _pv = new THREE.Matrix4(), _bsph = new THREE.Sphere();
/**
 * Compile every projectile / effect / zone shader up front (called while a stage loads): otherwise
 * the first shot of each kind compiles its instanced shader mid-fight and the game hitches.
 */
export function prewarmCombatVisuals() {
  if (!G.scene || !G.renderer || !G.camera) return;
  if (!batcher) batcher = new Batcher(G.scene);
  zoneLayers();
  batcher.begin();
  _bm.makeTranslation(0, -5000, 0);
  for (const name of weaponNames()) {
    batcher.add('m:' + name, modelPartsFor(name), _bm);
    if (hasWeaponLod(name)) batcher.add('l:' + name, lodPartsFor(name), _bm);
  }
  for (const g of Object.keys(geoms)) batcher.add(g + '|16777215', shapePartsFor(g, 0xffffff), _bm);
  batcher.end();
  for (const L of [zDisc, zCol]) { layerSet(L, 0, _bm, zColColor, 1); layerDone(L, 1); }
  try { G.renderer.compile(G.scene, G.camera); } catch (_) {}
  batcher.begin();
  batcher.end();
  for (const L of [zDisc, zCol]) layerDone(L, 0);
}

function drawBatched() {
  if (!G.scene) return;
  if (!batcher) batcher = new Batcher(G.scene);
  else if (batcher.scene !== G.scene) batcher.attach(G.scene);
  batcher.begin();
  // only what the camera can see (instanced meshes skip three's own per-object culling)
  const cam = G.camera;
  cam.updateMatrixWorld();
  _frustum.setFromProjectionMatrix(_pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
  const far = (G.scene.fog?.far || 170) + 10, far2 = far * far, cp = cam.position;
  const lodD = projectiles.length > 1500 ? LOD_NEAR * 0.5 : LOD_NEAR, lod2 = lodD * lodD;
  for (const pr of projectiles) {
    const dx = pr.pos.x - cp.x, dy = pr.pos.y - cp.y, dz = pr.pos.z - cp.z;
    if (dx * dx + dy * dy + dz * dz > far2) continue;
    _bsph.center.copy(pr.pos);
    _bsph.radius = pr.scl * 2.5 + 0.5;
    if (!_frustum.intersectsSphere(_bsph)) continue;
    _bm.compose(pr.pos, pr.quat, _bs.setScalar(pr.scl));
    if (pr.model && dx * dx + dy * dy + dz * dz > lod2 && hasWeaponLod(pr.modelName)) batcher.add('l:' + pr.modelName, lodPartsFor(pr.modelName), _bm);
    else batcher.add(pr.key, pr.model ? modelPartsFor(pr.modelName) : shapePartsFor(pr.geo, pr.color), _bm);
  }
  for (const tr of tracers) {
    tr.m.updateMatrix();
    batcher.add('m:' + tr.model, modelPartsFor(tr.model), tr.m.matrix);
  }
  batcher.end();
}

// ------------------------------------------------------------------ melee slash arcs
const slashes = [];
const slashMat = (color) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending });
function slashArc(pos, yaw, radius, half, color) {
  const face = yaw + Math.PI / 2; // facing direction as an angle in the ring's plane
  const g = new THREE.Group();
  // a soft wide crescent with a bright cutting edge on the outside
  const parts = [[0.45, 0.92, 0.5], [0.9, 1.0, 1.0]].map(([r0, r1, op]) => {
    const geo = new THREE.RingGeometry(radius * r0, radius * r1, 28, 1, face - half, half * 2);
    geo.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(geo, slashMat(color));
    m.renderOrder = 4;
    m.userData.op = op;
    g.add(m);
    return m;
  });
  g.position.set(pos.x, pos.y + 0.95, pos.z);
  // tilted like a diagonal swing (around the facing direction)
  g.rotateOnWorldAxis(_v.set(-Math.sin(yaw), 0, -Math.cos(yaw)), 0.28);
  G.scene.add(g);
  slashes.push({ g, parts, t: 0, life: 0.24 });
}
function updateSlashes(dt) {
  for (let i = slashes.length - 1; i >= 0; i--) {
    const s = slashes[i];
    s.t += dt;
    const k = s.t / s.life;
    for (const m of s.parts) m.material.opacity = 0.9 * m.userData.op * (1 - k);
    s.g.scale.setScalar(0.85 + 0.25 * Math.min(1, k * 2));
    if (k >= 1) {
      G.scene.remove(s.g);
      for (const m of s.parts) {
        m.geometry.dispose();
        m.material.dispose();
      }
      slashes[i] = slashes[slashes.length - 1];
      slashes.pop();
    }
  }
}

export function clearCombat() {
  projectiles.length = 0;
  bundles.clear();
  tracers.length = 0;
  if (batcher) { batcher.begin(); batcher.end(); }
  for (const s of slashes) G.scene.remove(s.g);
  slashes.length = 0;
  zones.length = 0;
  if (zDisc) drawZones();
  timers.length = 0;
}

export function projectileCount() {
  return projectiles.length;
}
