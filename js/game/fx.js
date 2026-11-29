// Visual effects: particles, shockwave rings, ground telegraphs, beams,
// floating damage numbers, enemy health bars and screen shake.
import * as THREE from 'three';
import { G } from '../core/state.js';
import { MAT, GLOW_BOOST } from './models.js';

const MAX_PARTICLES = 900;
let pMesh, particlesArr = [], pOv = 0;
// particle colours are shared (no new Color per spark), and a full pool reuses a slot instead of
// shifting the whole array
const pColors = new Map();
const pColor = (c) => {
  if (typeof c !== 'number') return c instanceof THREE.Color ? c : new THREE.Color(c);
  let v = pColors.get(c);
  if (!v) { v = new THREE.Color(c); if (pColors.size < 512) pColors.set(c, v); }
  return v;
};
function pushParticle(o) {
  if (particlesArr.length < MAX_PARTICLES) particlesArr.push(o);
  else particlesArr[pOv++ % MAX_PARTICLES] = o;
}
// damage numbers are DOM elements: only so many new ones per frame (the biggest hits win)
const DMG_PER_FRAME = 10;
let dmgBudget = DMG_PER_FRAME;
// rings, ground telegraphs and beams are drawn instanced (one draw call per layer), with a
// colour and an opacity per instance; each kind has a cap (the oldest is replaced when it's full)
const MAX_RINGS = 400, MAX_TELES = 240, MAX_BEAMS = 700;
const rings = [], teles = [], beams = [];
let ringLayer, teleDisc, teleFill, teleEdge, beamLayer;
let ringOv = 0, teleOv = 0, beamOv = 0;
let dmgLayer, dmgPool = [], dmgActive = [];
let hpBg, hpFill, blobs;
const MAX_BLOBS = 160;
const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _v = new THREE.Vector3();
const _s = new THREE.Vector3();
const _c = new THREE.Color();
const UPV = new THREE.Vector3(0, 1, 0);
const flatQ = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);

const ringGeo = new THREE.RingGeometry(0.86, 1, 48);
const discGeo = new THREE.CircleGeometry(1, 48);
const beamGeo = new THREE.CylinderGeometry(1, 1, 1, 6, 1, true);

/** An instanced effect layer: per-instance colour (instanceColor) and opacity (aAlpha). */
export function fxLayer(geo, cap, opts = {}, renderOrder = 0) {
  const mat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, ...opts });
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float aAlpha;\nvarying float vAlpha;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvAlpha = aAlpha;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying float vAlpha;')
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.a *= vAlpha;');
  };
  mat.customProgramCacheKey = () => 'fxlayer';
  const g = geo.clone();
  const alpha = new THREE.InstancedBufferAttribute(new Float32Array(cap), 1);
  alpha.setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aAlpha', alpha);
  const m = new THREE.InstancedMesh(g, mat, cap);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  m.setColorAt(0, new THREE.Color(1, 1, 1));
  m.instanceColor.setUsage(THREE.DynamicDrawUsage);
  m.count = 0;
  m.frustumCulled = false;
  m.renderOrder = renderOrder;
  m.userData.alpha = alpha;
  return m;
}
export function layerSet(m, i, matrix, color, alpha) {
  m.setMatrixAt(i, matrix);
  m.setColorAt(i, color);
  m.userData.alpha.array[i] = alpha;
}
export function layerDone(m, n) {
  m.count = n;
  if (n) {
    m.instanceMatrix.needsUpdate = true;
    m.instanceColor.needsUpdate = true;
    m.userData.alpha.needsUpdate = true;
  }
}
/** Push into a capped list: when it's full, the oldest-ish slot is reused. */
function capPush(arr, max, o, ov) {
  if (arr.length < max) { arr.push(o); return ov; }
  arr[ov % max] = o;
  return ov + 1;
}

export function initFx(scene) {
  ringLayer = fxLayer(ringGeo, MAX_RINGS);
  teleDisc = fxLayer(discGeo, MAX_TELES, { depthTest: false }, 5);
  teleFill = fxLayer(discGeo, MAX_TELES, { depthTest: false }, 5);
  teleEdge = fxLayer(ringGeo, MAX_TELES, { depthTest: false }, 5);
  beamLayer = fxLayer(beamGeo, MAX_BEAMS, { blending: THREE.AdditiveBlending, side: THREE.FrontSide });
  scene.add(ringLayer, teleDisc, teleFill, teleEdge, beamLayer);

  const pMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  if (MAT.high) pMat.color.setScalar(1.5); // sparks get a touch of bloom
  pMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), pMat, MAX_PARTICLES);
  pMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  pMesh.setColorAt(0, new THREE.Color(1, 1, 1));
  pMesh.count = 0;
  pMesh.frustumCulled = false;
  scene.add(pMesh);

  const bgMat = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.6, depthTest: false });
  const fillMat = new THREE.MeshBasicMaterial({ color: 0xffffff, depthTest: false });
  hpBg = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), bgMat, 100);
  hpFill = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).translate(0.5, 0, 0), fillMat, 100);
  hpFill.setColorAt(0, new THREE.Color(1, 0, 0));
  for (const m of [hpBg, hpFill]) {
    m.count = 0;
    m.frustumCulled = false;
    m.renderOrder = 10;
    scene.add(m);
  }
  hpFill.renderOrder = 11;

  // soft round contact shadows under enemies, pickups and allies
  const cv = document.createElement('canvas');
  cv.width = cv.height = 64;
  const ctx = cv.getContext('2d');
  const grd = ctx.createRadialGradient(32, 32, 2, 32, 32, 32);
  grd.addColorStop(0, 'rgba(0,0,0,0.55)');
  grd.addColorStop(0.6, 'rgba(0,0,0,0.25)');
  grd.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(cv);
  blobs = new THREE.InstancedMesh(
    new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }),
    MAX_BLOBS
  );
  blobs.count = 0;
  blobs.frustumCulled = false;
  blobs.renderOrder = 1;
  scene.add(blobs);

  dmgLayer = document.getElementById('dmg-layer');
  for (let i = 0; i < 70; i++) {
    const d = document.createElement('div');
    d.className = 'dmg';
    d.style.display = 'none';
    dmgLayer.appendChild(d);
    dmgPool.push(d);
  }
}

/** Re-add pooled scene objects after a scene was rebuilt. */
export function attachFx(scene) {
  scene.add(pMesh, hpBg, hpFill, blobs, ringLayer, teleDisc, teleFill, teleEdge, beamLayer);
}

export function clearFx() {
  particlesArr.length = 0;
  if (blobs) blobs.count = 0;
  rings.length = teles.length = beams.length = 0;
  for (const m of [ringLayer, teleDisc, teleFill, teleEdge, beamLayer]) if (m) m.count = 0;
  for (const d of dmgActive) {
    d.el.style.display = 'none';
    dmgPool.push(d.el);
  }
  dmgActive.length = 0;
  dmgStack.clear();
}

export function particles(pos, color, count = 10, speed = 5, life = 0.6, size = 0.3, gravity = 12) {
  if (G.quality === 'low') count = Math.ceil(count * 0.5);
  for (let i = 0; i < count; i++) {
    const a = Math.random() * Math.PI * 2, u = Math.random() * 2 - 1;
    const r = Math.sqrt(1 - u * u);
    const sp = speed * (0.4 + Math.random() * 0.6);
    pushParticle({
      x: pos.x, y: pos.y + 0.5, z: pos.z,
      vx: Math.cos(a) * r * sp, vy: Math.abs(u) * sp + speed * 0.3, vz: Math.sin(a) * r * sp,
      life: life * (0.6 + Math.random() * 0.4), max: life, size: size * (0.6 + Math.random() * 0.6), g: gravity,
      c: pColor(color), rot: Math.random() * 6, spin: Math.random() * 8, rest: false,
    });
  }
}


export function ring(pos, radius, color = 0xffffff, life = 0.4) {
  ringOv = capPush(rings, MAX_RINGS, { x: pos.x, y: pos.y + 0.3, z: pos.z, radius, c: new THREE.Color(color), t: 0, life }, ringOv);
}

/** Ground warning circle that fills up over `dur` seconds. */
export function telegraph(pos, radius, color = 0xff3333, dur = 1) {
  const o = { x: pos.x, y: pos.y + 0.25, z: pos.z, radius, c: new THREE.Color(color), t: 0, life: dur };
  teleOv = capPush(teles, MAX_TELES, o, teleOv);
  return o;
}

export function beam(from, to, color = 0xffffff, width = 0.1, life = 0.1) {
  _v.subVectors(to, from);
  const len = _v.length();
  const q = new THREE.Quaternion();
  if (len > 0.0001) q.setFromUnitVectors(UPV, _v.normalize());
  const c = new THREE.Color(color);
  if (MAT.high) c.multiplyScalar(GLOW_BOOST);
  beamOv = capPush(beams, MAX_BEAMS, {
    x: (from.x + to.x) / 2, y: (from.y + to.y) / 2, z: (from.z + to.z) / 2, q, len, width, c, t: 0, life,
  }, beamOv);
}

// Stacking: hits on the same enemy within STACK_WINDOW add up in one number (it grows, pops and
// follows the enemy) instead of a new number each — far less clutter with fast weapons and procs.
const STACK_WINDOW = 0.5;
const dmgStack = new Map(); // key (enemy) -> active number
const fmtDmg = (v) => (v >= 1e6 ? (v / 1e6).toFixed(v >= 1e7 ? 0 : 1) + 'M' : v >= 1e4 ? (v / 1e3).toFixed(v >= 1e5 ? 0 : 1) + 'k' : v >= 10 ? Math.round(v).toLocaleString() : v.toFixed(1).replace('.0', ''));
export function damageNumber(pos, amount, crit = false, color = null, key = null) {
  if (!G.save?.settings.damageNumbers) return;
  const st = key && dmgStack.get(key);
  if (st && st.t < STACK_WINDOW) {
    st.sum += amount;
    st.n++;
    if (crit && !st.crit) {
      st.crit = true;
      st.el.className = 'dmg crit';
      st.el.style.color = '#ff5a3a';
    }
    st.el.textContent = fmtDmg(st.sum);
    st.x = pos.x;
    st.y = pos.y;
    st.z = pos.z;
    st.t = Math.min(st.t, 0.05); // pop again and stay a little longer
    st.big = Math.min(1.6, 1 + Math.log10(st.n) * 0.35);
    return;
  }
  if (dmgBudget <= 0 && !(crit && dmgBudget > -4)) return;
  dmgBudget--;
  let el = dmgPool.pop();
  if (!el) {
    const old = dmgActive.shift();
    el = old.el;
    if (old.key && dmgStack.get(old.key) === old) dmgStack.delete(old.key);
  }
  el.textContent = fmtDmg(amount);
  el.className = 'dmg' + (crit ? ' crit' : '');
  el.style.color = color || (crit ? '#ff5a3a' : '#ffffff');
  el.style.display = 'block';
  const d = { el, x: pos.x, y: pos.y, z: pos.z, t: 0, life: crit ? 0.9 : 0.7, key, sum: amount, n: 1, crit, big: 1 };
  dmgActive.push(d);
  if (key) dmgStack.set(key, d);
}

export function floatText(pos, text, color = '#ffffff', big = false) {
  let el = dmgPool.pop();
  if (!el) el = dmgActive.shift().el;
  el.textContent = text;
  el.className = 'dmg text' + (big ? ' crit' : '');
  el.style.color = color;
  el.style.display = 'block';
  dmgActive.push({ el, x: pos.x, y: pos.y, z: pos.z, t: 0, life: 1.3 });
}

/** Chunky debris that tumbles and bounces (enemy deaths, crates, rocks). */
export function gibs(pos, color, count = 8, speed = 7, size = 0.35) {
  if (G.quality === 'low') count = Math.ceil(count * 0.6);
  for (let i = 0; i < count; i++) {
    const a = Math.random() * Math.PI * 2;
    const sp = speed * (0.4 + Math.random() * 0.6);
    pushParticle({
      x: pos.x, y: pos.y + 0.6, z: pos.z, vx: Math.cos(a) * sp, vy: 4 + Math.random() * speed, vz: Math.sin(a) * sp,
      life: 1.6 + Math.random() * 0.8, max: 2.4, size: size * (0.6 + Math.random() * 0.8), g: 26,
      c: pColor(color), rot: Math.random() * 6, spin: 6 + Math.random() * 10, rest: false,
    });
  }
}

export function updateBlobShadows() {
  const w = G.world;
  if (!w || !blobs) return;
  let n = 0;
  const add = (x, y, z, r, alpha = 1) => {
    if (n >= MAX_BLOBS) return;
    const gy = w.heightAt(x, z);
    const lift = Math.max(0, y - gy);
    const k = r * Math.max(0.35, 1 - lift * 0.08) * alpha;
    _m.compose(_v.set(x, gy + 0.06, z), _q.identity(), _s.set(k, 1, k));
    blobs.setMatrixAt(n++, _m);
  };
  const p = G.player;
  if (p && !p.dead && !MAT.high) add(p.pos.x, p.pos.y, p.pos.z, 1.6);
  for (const e of G.enemies) {
    if (e.dead && e.deathT < 0.15) continue;
    if (p && Math.abs(e.pos.x - p.pos.x) + Math.abs(e.pos.z - p.pos.z) > 90) continue;
    add(e.pos.x, e.pos.y, e.pos.z, e.radius * e.scale * 2.4);
  }
  for (const m of G.minions) if (!m.dead) add(m.pos.x, m.pos.y, m.pos.z, 1.3);
  blobs.count = n;
  blobs.instanceMatrix.needsUpdate = true;
}

/**
 * Screen shake is kept for big moments only (it was firing on almost every attack in big fights):
 *   'boss'  - boss / champion spawns, final form, boss kills, overtime stages: always
 *   'heavy' - a really heavy hit (huge ultimates, a hit taking 30%+ of your HP, boss slams):
 *             at most once every 5 s, and softer
 * Calls without a kind do nothing.
 */
let lastHeavy = -99;
export function shake(amount, kind = null) {
  if (!kind || G.save?.settings.screenShake === false) return;
  if (kind === 'heavy') {
    const now = performance.now() / 1000;
    if (now - lastHeavy < 5) return;
    lastHeavy = now;
    amount = Math.min(0.6, amount);
  }
  G.shake = Math.min(1.5, Math.max(G.shake, amount));
}

export function updateFx(dt) {
  dmgBudget = DMG_PER_FRAME;
  // particles
  let n = 0;
  for (let i = particlesArr.length - 1; i >= 0; i--) {
    const p = particlesArr[i];
    p.life -= dt;
    if (p.life <= 0) {
      particlesArr[i] = particlesArr[particlesArr.length - 1];
      particlesArr.pop();
    }
  }
  const w = G.world;
  for (const p of particlesArr) {
    p.vy -= p.g * dt;
    p.x += p.vx * dt;
    p.y += p.vy * dt;
    p.z += p.vz * dt;
    p.rot += dt * (p.rest ? 0 : 5 + p.spin);
    // falling debris bounces and settles on the terrain
    if (w && p.g > 4) {
      const gy = w.heightAt(p.x, p.z) + p.size * 0.4;
      if (p.y < gy) {
        p.y = gy;
        if (p.vy < -2) {
          p.vy = -p.vy * 0.38;
          p.vx *= 0.65;
          p.vz *= 0.65;
        } else {
          p.vy = 0;
          p.vx *= 0.8;
          p.vz *= 0.8;
          p.rest = true;
        }
      }
    }
    const k = p.size * Math.max(0.05, p.life / p.max);
    _q.setFromAxisAngle(UPV, p.rot);
    _m.compose(_v.set(p.x, p.y, p.z), _q, _s.set(k, k, k));
    pMesh.setMatrixAt(n, _m);
    pMesh.setColorAt(n, p.c);
    n++;
  }
  pMesh.count = n;
  pMesh.instanceMatrix.needsUpdate = true;
  if (pMesh.instanceColor) pMesh.instanceColor.needsUpdate = true;

  // rings: expand and fade
  let nr = 0;
  for (let i = rings.length - 1; i >= 0; i--) {
    const o = rings[i];
    o.t += dt;
    const k = o.t / o.life;
    if (k >= 1) { rings[i] = rings[rings.length - 1]; rings.pop(); continue; }
    const r = o.radius * (0.2 + 0.8 * Math.sqrt(k));
    _m.compose(_v.set(o.x, o.y, o.z), flatQ, _s.set(r, r, 1));
    layerSet(ringLayer, nr++, _m, o.c, 1 - k);
  }
  layerDone(ringLayer, nr);
  // telegraphs: faint disc, a disc filling up and a pulsing edge
  let nt = 0;
  for (let i = teles.length - 1; i >= 0; i--) {
    const o = teles[i];
    o.t += dt;
    if (o.t >= o.life) { teles[i] = teles[teles.length - 1]; teles.pop(); continue; }
    const k = Math.min(1, o.t / o.life);
    _v.set(o.x, o.y, o.z);
    _m.compose(_v, flatQ, _s.set(o.radius, o.radius, 1));
    layerSet(teleDisc, nt, _m, o.c, 0.18);
    layerSet(teleEdge, nt, _m, o.c, 0.5 + 0.5 * Math.sin(o.t * 20));
    _m.compose(_v, flatQ, _s.set(o.radius * k, o.radius * k, 1));
    layerSet(teleFill, nt, _m, o.c, 0.3);
    nt++;
  }
  layerDone(teleDisc, nt);
  layerDone(teleFill, nt);
  layerDone(teleEdge, nt);
  // beams: thin out and fade
  let nb = 0;
  for (let i = beams.length - 1; i >= 0; i--) {
    const o = beams[i];
    o.t += dt;
    const k = o.t / o.life;
    if (k >= 1) { beams[i] = beams[beams.length - 1]; beams.pop(); continue; }
    const w = o.width * Math.max(0.05, 1 - k);
    _m.compose(_v.set(o.x, o.y, o.z), o.q, _s.set(w, o.len, w));
    layerSet(beamLayer, nb++, _m, o.c, 1 - k);
  }
  layerDone(beamLayer, nb);

  // damage numbers
  const cam = G.camera;
  const sw = window.innerWidth, shh = window.innerHeight;
  for (let i = dmgActive.length - 1; i >= 0; i--) {
    const d = dmgActive[i];
    d.t += dt;
    if (d.t >= d.life) {
      d.el.style.display = 'none';
      dmgPool.push(d.el);
      dmgActive.splice(i, 1);
      if (d.key && dmgStack.get(d.key) === d) dmgStack.delete(d.key);
      continue;
    }
    _v.set(d.x, d.y + 1.5 + d.t * 2.2, d.z).project(cam);
    if (_v.z > 1) {
      d.el.style.opacity = 0;
      continue;
    }
    const sx = (_v.x * 0.5 + 0.5) * sw, sy = (-_v.y * 0.5 + 0.5) * shh;
    const pop = (d.t < 0.1 ? 1 + (0.1 - d.t) * 5 : 1) * (d.big || 1);
    d.el.style.transform = `translate(${sx}px, ${sy}px) translate(-50%,-50%) scale(${pop})`;
    d.el.style.opacity = Math.min(1, (d.life - d.t) * 3);
  }
}


/** Billboard HP bars over damaged, non-boss enemies. */
export function updateHpBars() {
  const cam = G.camera;
  let n = 0;
  const p = G.player;
  for (const e of G.enemies) {
    if (n >= 100) break;
    if (e.dead || e.isBoss || e.hp >= e.maxHp) continue;
    if (p && e.pos.distanceToSquared(p.pos) > 70 * 70) continue;
    const width = Math.max(1.2, e.radius * 1.6);
    _v.set(e.pos.x, e.pos.y + e.height * e.scale + 0.6, e.pos.z);
    _m.compose(_v, cam.quaternion, _s.set(width + 0.08, 0.2, 1));
    hpBg.setMatrixAt(n, _m);
    const frac = Math.max(0, e.hp / e.maxHp);
    // left-anchored fill: offset by half the width along camera right
    _s.set(1, 0, 0).applyQuaternion(cam.quaternion).multiplyScalar(-width / 2);
    _v.add(_s);
    _m.compose(_v, cam.quaternion, _s.set(width * frac, 0.13, 1));
    hpFill.setMatrixAt(n, _m);
    hpFill.setColorAt(n, _c.set(e.elite ? e.elite.color : e.shieldHp > 0 ? 0x66aaff : 0xff3b3b));
    n++;
  }
  hpBg.count = hpFill.count = n;
  hpBg.instanceMatrix.needsUpdate = true;
  hpFill.instanceMatrix.needsUpdate = true;
  if (hpFill.instanceColor) hpFill.instanceColor.needsUpdate = true;
}
