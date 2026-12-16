// Companions: Klopsi the hamster with Nanami the leopard gecko on his head, plus a simple
// follower controller. They start as primitives; the real models from Blender
// (tools/blender/pets.py: klopsi.glb, nanami.glb) replace them once loaded, and the same
// procedural animation then drives their bones (hop, breathing, cheeks, mouth, blinking, tail).
// Model faces +Z, origin at the feet. ~0.45 m tall (stylised, oversized).
import * as THREE from 'three';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { loadAsset } from '../models.js';

const PET_SCALE = 1.2; // klopsi.glb is 0.375 m to the ear tips; in the game he is ~0.45 m

// ---- bone helpers for the loaded models ----
const _m = new THREE.Matrix4(), _v = new THREE.Vector3(), _s = new THREE.Vector3();
const _q = new THREE.Quaternion(), _e = new THREE.Euler();
const UP = new THREE.Vector3(0, 1, 0);

/** Rest data of every bone: lets us rotate / squash bones along model-space axes. */
function boneRig(model) {
  model.updateMatrixWorld(true);
  const inv = model.matrixWorld.clone().invert();
  const out = {};
  model.traverse((b) => {
    if (!b.isBone) return;
    _m.multiplyMatrices(inv, b.parent.matrixWorld).decompose(_v, _q, _s);
    const qp = _q.clone();                                   // parent's orientation in model space
    const qw = qp.clone().multiply(b.quaternion);            // the bone's own
    const up = UP.clone().applyQuaternion(qw.clone().invert());
    const a = [Math.abs(up.x), Math.abs(up.y), Math.abs(up.z)];
    out[b.name] = { bone: b, q0: b.quaternion.clone(), s0: b.scale.clone(), qp, qpi: qp.clone().invert(), qw, upAxis: 'xyz'[a.indexOf(Math.max(...a))] };
  });
  return out;
}

/** Rotate a bone by model-space Euler angles (x: nod, y: turn, z: tilt) around its rest pose. */
function boneTurn(R, name, x = 0, y = 0, z = 0) {
  const r = R[name];
  if (!r) return;
  _q.setFromEuler(_e.set(x, y, z, 'YXZ'));
  r.bone.quaternion.copy(r.qpi).multiply(_q).multiply(r.qp).multiply(r.q0);
}

/** Scale a bone: `v` along model-space up, `h` across (both relative to its rest scale). */
function boneScale(R, name, v = 1, h = 1) {
  const r = R[name];
  if (!r) return;
  r.bone.scale.copy(r.s0).multiplyScalar(h);
  r.bone.scale[r.upAxis] = r.s0[r.upAxis] * v;
}

function prepModel(gltf) {
  const model = SkeletonUtils.clone(gltf.scene);
  model.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true;
      o.frustumCulled = false; // skinned: the bind-pose bounds don't follow the bones
    }
  });
  return model;
}

/** Swap the primitives for klopsi.glb (and nanami.glb on his 'seat' bone). */
function attachPetModels(root, rig, kGltf, nGltf) {
  const model = prepModel(kGltf);
  model.name = 'klopsi_model';
  model.scale.setScalar(PET_SCALE);
  for (const c of rig.children) c.visible = false;
  rig.add(model);
  const K = boneRig(model);
  let N = null;
  if (nGltf && K.seat) {
    const gecko = prepModel(nGltf);
    gecko.name = 'nanami_model';
    N = boneRig(gecko);
    gecko.quaternion.copy(K.seat.qw).invert(); // upright in Klopsi's space whatever the bone's roll
    K.seat.bone.add(gecko);
  }
  root.userData.model = { K, N };
}

const SPHERE = new THREE.SphereGeometry(1, 22, 16);

// Soft toon ramp shared by all companion materials: keeps shadows bright and
// plush-looking (linear filtering avoids hard contour lines on the round shapes).
let _ramp = null;
function toonRamp() {
  if (_ramp) return _ramp;
  _ramp = new THREE.DataTexture(new Uint8Array([150, 215, 245, 255]), 4, 1, THREE.RedFormat);
  _ramp.minFilter = _ramp.magFilter = THREE.LinearFilter;
  _ramp.needsUpdate = true;
  return _ramp;
}
const toon = (color) => new THREE.MeshToonMaterial({ color, gradientMap: toonRamp() });

// Adds a scaled sphere to parent.
function blob(parent, mat, pos, scale, name) {
  const m = new THREE.Mesh(SPHERE, mat);
  m.position.set(...pos);
  if (typeof scale === 'number') m.scale.setScalar(scale);
  else m.scale.set(...scale);
  m.castShadow = true;
  if (name) m.name = name;
  parent.add(m);
  return m;
}

// Tiny deterministic random so every Klopsi looks the same.
function rng(seed) {
  return () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
}

function buildEye(parent, x, y, z, r, mats) {
  const eye = new THREE.Group();
  eye.position.set(x, y, z);
  blob(eye, mats.eye, [0, 0, 0], r);
  blob(eye, mats.shine, [r * 0.35 * Math.sign(x || 1), r * 0.4, r * 0.75], r * 0.36);
  blob(eye, mats.shine, [-r * 0.3 * Math.sign(x || 1), -r * 0.35, r * 0.85], r * 0.16);
  parent.add(eye);
  return eye;
}

function buildNanami(mats) {
  const g = new THREE.Group();
  g.name = 'nanami';
  const M = { body: toon('#f2c14e'), belly: toon('#fbe3a0'), spot: toon('#3a2a1c') };

  // chubby body + legs gripping Klopsi's head
  const body = blob(g, M.body, [0, 0.022, 0], [0.042, 0.026, 0.07]);
  blob(g, M.belly, [0, 0.012, 0.004], [0.036, 0.018, 0.06]);
  for (const [x, z] of [[1, 0.04], [-1, 0.04], [1, -0.035], [-1, -0.035]]) {
    blob(g, M.body, [x * 0.045, 0.008, z], [0.022, 0.011, 0.016]);
    blob(g, M.belly, [x * 0.064, 0.002, z + 0.006], [0.012, 0.006, 0.013]);
  }
  // spots on the back
  const r = rng(7);
  for (let i = 0; i < 12; i++) {
    const a = (r() - 0.5) * 2.2, z = (r() - 0.5) * 0.11;
    const zn = z / 0.07, k = Math.sqrt(Math.max(0, 1 - zn * zn));
    const sr = 0.006 + r() * 0.003;
    blob(g, M.spot, [Math.sin(a) * 0.04 * k, 0.022 + Math.cos(a) * 0.025 * k, z], [sr, sr * 0.45, sr]);
  }

  // head (turns occasionally)
  const head = new THREE.Group();
  head.position.set(0, 0.032, 0.066);
  g.add(head);
  blob(head, M.body, [0, 0.01, 0.024], [0.046, 0.032, 0.046]);
  blob(head, M.belly, [0, -0.008, 0.026], [0.036, 0.018, 0.034]);  // pale chin
  // smile
  const smile = new THREE.Mesh(new THREE.TorusGeometry(0.02, 0.0025, 6, 16, Math.PI * 0.7), M.spot);
  smile.rotation.set(Math.PI / 2 - 0.35, 0, Math.PI * 1.15);
  smile.position.set(0, 0.0, 0.056);
  head.add(smile);
  blob(head, M.spot, [0.012, 0.04, 0.01], [0.006, 0.003, 0.006]);
  blob(head, M.spot, [-0.015, 0.038, -0.002], [0.005, 0.003, 0.005]);
  // big eyes with eyelids (geckos blink!)
  const eyes = [];
  for (const s of [1, -1]) {
    const eye = buildEye(head, s * 0.03, 0.026, 0.044, 0.018, mats);
    eye.rotation.y = s * 0.3;
    eyes.push(eye);
  }

  // chunky tail: chained segments for a sway
  const tail = [];
  let parent = g, z = -0.06;
  const radii = [0.03, 0.027, 0.022, 0.016, 0.011];
  radii.forEach((rad, i) => {
    const seg = new THREE.Group();
    seg.position.set(0, i === 0 ? 0.016 : -0.003, z);
    seg.rotation.x = i === 0 ? -0.45 : -0.22;   // drape down Klopsi's head
    parent.add(seg);
    blob(seg, M.body, [0, 0, -rad * 0.6], [rad, rad * 0.8, rad * 1.35]);
    if (i % 2 === 1) blob(seg, M.spot, [0, rad * 0.55, -rad * 0.6], [rad * 0.6, rad * 0.35, rad * 0.4]);
    tail.push(seg);
    parent = seg;
    z = -rad * 1.5;
  });

  g.userData.parts = { head, eyes, tail, body };
  return g;
}

export function buildKlopsi() {
  const root = new THREE.Group();
  root.name = 'klopsi';
  const mats = {
    fur: toon('#e9a24f'), cream: toon('#fbe2bd'), belly: toon('#fff4e6'),
    pink: toon('#f59aa6'), ear: toon('#f0a0a8'),
    eye: new THREE.MeshBasicMaterial({ color: '#160d16' }),
    shine: new THREE.MeshBasicMaterial({ color: '#ffffff' }),
    mouth: new THREE.MeshBasicMaterial({ color: '#5a2330' }),
  };

  const rig = new THREE.Group();          // hop / squash
  root.add(rig);

  // round body with white belly
  const body = new THREE.Group();
  rig.add(body);
  blob(body, mats.fur, [0, 0.165, 0], [0.175, 0.165, 0.165]);
  blob(body, mats.belly, [0, 0.15, 0.06], [0.135, 0.13, 0.115]);
  blob(body, mats.fur, [0, 0.07, -0.13], 0.025);               // stub tail
  // feet + tiny paws
  for (const s of [1, -1]) {
    blob(rig, mats.pink, [s * 0.075, 0.014, 0.1], [0.032, 0.016, 0.045]);
    blob(body, mats.pink, [s * 0.055, 0.2, 0.165], [0.026, 0.022, 0.024]);
  }
  const paws = body.children.slice(-2);

  // head
  const head = new THREE.Group();
  head.position.set(0, 0.3, 0.03);
  rig.add(head);
  blob(head, mats.fur, [0, 0.01, 0], [0.135, 0.125, 0.125]);
  blob(head, mats.cream, [0, -0.025, 0.07], [0.08, 0.06, 0.07]);   // muzzle
  const cheeks = [];
  for (const s of [1, -1]) {
    cheeks.push(blob(head, mats.cream, [s * 0.088, -0.03, 0.055], [0.068, 0.06, 0.06]));
    blob(head, mats.pink, [s * 0.098, -0.012, 0.095], [0.022, 0.012, 0.01]); // blush
  }
  blob(head, mats.pink, [0, 0.006, 0.142], [0.019, 0.014, 0.014]);     // nose
  const mouth = blob(head, mats.mouth, [0, -0.04, 0.13], [0.018, 0.006, 0.01]);
  const eyes = [];
  for (const s of [1, -1]) eyes.push(buildEye(head, s * 0.06, 0.03, 0.099, 0.031, mats));
  // ears
  for (const s of [1, -1]) {
    const ear = new THREE.Group();
    ear.position.set(s * 0.085, 0.105, -0.01);
    ear.rotation.z = -s * 0.45;
    head.add(ear);
    blob(ear, mats.fur, [0, 0, 0], [0.045, 0.045, 0.018]);
    blob(ear, mats.ear, [0, -0.002, 0.012], [0.03, 0.03, 0.01]);
  }
  // whiskers
  const wMat = new THREE.LineBasicMaterial({ color: '#7a5a40' });
  const wPts = [];
  for (const s of [1, -1]) for (const dy of [0.012, -0.008]) {
    wPts.push(new THREE.Vector3(s * 0.04, -0.01, 0.13), new THREE.Vector3(s * 0.15, -0.01 + dy * 2.2, 0.12));
  }
  head.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(wPts), wMat));

  // Nanami sits on top
  const nanami = buildNanami(mats);
  nanami.position.set(0, 0.13, -0.005);
  nanami.scale.setScalar(1.15);
  head.add(nanami);
  const np = nanami.userData.parts;

  // ---- animation state ----
  const st = {
    t: Math.random() * 10, hop: 0, move: 0, talk: 0,
    blinkIn: 2 + Math.random() * 2, blinkT: 0,
    gBlinkIn: 3 + Math.random() * 3, gBlinkT: 0,
    gYaw: 0, gYawTarget: 0, gLookIn: 2,
    headYaw: 0, headYawTarget: 0, headLookIn: 3,
  };
  const smooth = (cur, to, rate, dt) => cur + (to - cur) * (1 - Math.exp(-rate * dt));

  root.userData.parts = { rig, body, head, cheeks, eyes, mouth, paws, nanami };
  Promise.all([loadAsset('klopsi'), loadAsset('nanami')]).then(([k, n]) => k && attachPetModels(root, rig, k, n));
  root.userData.update = (dt, state = {}) => {
    st.t += dt;
    st.move = smooth(st.move, state.moving ? 1 : 0, 10, dt);
    st.talk = smooth(st.talk, state.talking ? 1 : 0, 10, dt);
    const t = st.t;

    // hop while moving, gentle bob + breathing while idle
    if (state.moving || st.move > 0.05) st.hop += dt * 11;
    const h = Math.abs(Math.sin(st.hop));
    rig.position.y = h * 0.075 * st.move + Math.sin(t * 2.2) * 0.004 * (1 - st.move);
    const squash = 1 - 0.12 * (1 - h) * st.move;
    const breathe = Math.sin(t * 2.6) * 0.022 * (1 - st.move);
    rig.scale.set(1 + (1 - squash) * 0.6 - breathe * 0.4, squash + breathe, 1 + (1 - squash) * 0.6);
    rig.rotation.x = st.move * 0.12;
    paws.forEach((p, i) => { p.position.y = 0.2 + Math.sin(st.hop * 2 + i * Math.PI) * 0.012 * st.move; });

    // talking: puffed cheeks, flapping mouth, small nods
    const chatter = 0.5 + 0.5 * Math.sin(t * 15);
    const puff = 1 + st.talk * (0.12 + 0.18 * chatter);
    cheeks.forEach((c) => c.scale.set(0.068 * puff, 0.06 * puff, 0.06 * puff));
    mouth.scale.y = 0.006 + st.talk * 0.018 * Math.abs(Math.sin(t * 13));
    head.rotation.x = st.talk * Math.sin(t * 7) * 0.06 + Math.sin(t * 1.3) * 0.02;

    // look around now and then
    if ((st.headLookIn -= dt) <= 0) {
      st.headLookIn = 2 + Math.random() * 3;
      st.headYawTarget = st.move > 0.5 ? 0 : (Math.random() - 0.5) * 0.7;
    }
    st.headYaw = smooth(st.headYaw, st.headYawTarget * (1 - st.move), 4, dt);
    head.rotation.y = st.headYaw;
    head.rotation.z = Math.sin(t * 1.7) * 0.03;

    // blink
    if ((st.blinkIn -= dt) <= 0) { st.blinkIn = 2 + Math.random() * 3.5; st.blinkT = 0.14; }
    st.blinkT = Math.max(0, st.blinkT - dt);
    eyes.forEach((e) => { e.scale.y = st.blinkT > 0 ? 0.12 : 1; });

    // Nanami: tail sway, occasional head turn, slow blink
    np.tail.forEach((seg, i) => { seg.rotation.y = Math.sin(t * 1.8 - i * 0.7) * (0.18 + 0.1 * st.move); });
    if ((st.gLookIn -= dt) <= 0) {
      st.gLookIn = 1.5 + Math.random() * 3.5;
      st.gYawTarget = Math.random() < 0.35 ? 0 : (Math.random() - 0.5) * 1.6;
    }
    st.gYaw = smooth(st.gYaw, st.gYawTarget, 6, dt);
    np.head.rotation.y = st.gYaw - st.headYaw * 0.5;
    np.head.rotation.x = -0.1 + Math.sin(t * 0.9) * 0.05;
    if ((st.gBlinkIn -= dt) <= 0) { st.gBlinkIn = 3 + Math.random() * 4; st.gBlinkT = 0.3; }
    st.gBlinkT = Math.max(0, st.gBlinkT - dt);
    np.eyes.forEach((e) => { e.scale.y = st.gBlinkT > 0 ? 0.15 : 1; });
    np.body.scale.y = 0.026 * (1 + Math.sin(t * 1.4) * 0.05);

    // the same motion on the real models' bones
    const G = root.userData.model;
    if (!G) return;
    const K = G.K;
    boneTurn(K, 'head', head.rotation.x, head.rotation.y, head.rotation.z);
    const blink = st.blinkT > 0 ? 0.12 : 1;
    for (const s of ['_L', '_R']) {
      boneScale(K, 'eye' + s, blink);
      boneScale(K, 'cheek' + s, puff, puff);
    }
    boneScale(K, 'mouth', 1 + st.talk * 2.4 * Math.abs(Math.sin(t * 13)), 1 + st.talk * 0.3);
    paws.forEach((p, i) => boneTurn(K, i ? 'paw_R' : 'paw_L', -0.5 * st.move * Math.max(0, Math.sin(st.hop * 2 + i * Math.PI)) - st.talk * 0.35 * chatter));
    // ear twitch now and then
    if ((st.earIn = (st.earIn ?? 3) - dt) <= 0) { st.earIn = 2.5 + Math.random() * 4; st.earT = 0.25; st.earSide = Math.random() < 0.5 ? '_L' : '_R'; }
    st.earT = Math.max(0, (st.earT ?? 0) - dt);
    for (const s of ['_L', '_R']) boneTurn(K, 'ear' + s, s === st.earSide ? -Math.sin(st.earT * 25) * 0.25 : 0);
    const N = G.N;
    if (!N) return;
    boneTurn(N, 'head', np.head.rotation.x, np.head.rotation.y, 0);
    np.tail.forEach((seg, i) => boneTurn(N, `tail_${i + 1}`, 0, seg.rotation.y * 0.8, 0));
    for (const s of ['_L', '_R']) boneScale(N, 'eye' + s, st.gBlinkT > 0 ? 0.15 : 1);
    boneScale(N, 'body', 1 + Math.sin(t * 1.4) * 0.04);
  };
  root.userData.update(0);
  return root;
}

// Follows a target like a pet: trails behind/beside it while it moves,
// stays put while it idles (unless too far or too close). No collision.
// Read `follower.moving` to drive the model's hop animation.
export class CompanionFollower {
  constructor(group, opts = {}) {
    this.group = group;
    this.distance = opts.distance ?? 1.4;  // behind the target
    this.side = opts.side ?? 0.7;          // ... and a bit to the side (~1.6 m total)
    this.maxSpeed = opts.maxSpeed ?? 8;
    this.teleportDist = opts.teleportDist ?? 18;
    this.vel = new THREE.Vector3();
    this.moving = false;
    this._last = null;
    this._tv = new THREE.Vector3();        // smoothed target velocity
    this._sideSign = 1;
    this._desired = new THREE.Vector3();
    this._tmp = new THREE.Vector3();
  }

  teleport(pos) {
    this.group.position.copy(pos);
    this.vel.set(0, 0, 0);
    this._last = null;
    this._tv.set(0, 0, 0);
  }

  update(dt, targetPos, lookAt) {
    if (!(dt > 0) || !targetPos) return;
    const pos = this.group.position;
    const tmp = this._tmp;

    // estimate target velocity
    if (this._last) {
      tmp.subVectors(targetPos, this._last).divideScalar(dt);
      if (tmp.lengthSq() > 400) tmp.set(0, 0, 0); // ignore teleports of the target
      this._tv.lerp(tmp, 1 - Math.exp(-6 * dt));
    } else this._last = new THREE.Vector3();
    this._last.copy(targetPos);

    tmp.subVectors(pos, targetPos); tmp.y = 0;
    const dist = tmp.length();
    if (dist > this.teleportDist) {
      this.teleport(this._desired.set(targetPos.x - 1, targetPos.y, targetPos.z - 1));
      this._last = targetPos.clone();
      return;
    }

    const d = this._desired;
    const tSpeed = Math.hypot(this._tv.x, this._tv.z);
    if (tSpeed > 0.6) {
      // trail behind the direction of travel, on whichever side we already are
      const dx = this._tv.x / tSpeed, dz = this._tv.z / tSpeed;
      const px = dz, pz = -dx;
      if (dist > 0.3) this._sideSign = (tmp.x * px + tmp.z * pz) >= 0 ? 1 : -1;
      d.set(targetPos.x - dx * this.distance + px * this.side * this._sideSign, 0,
        targetPos.z - dz * this.distance + pz * this.side * this._sideSign);
    } else if (dist > this.distance + 0.5 || dist < 0.7) {
      const want = dist > 0.01 ? (dist < 0.7 ? 1.0 : this.distance + 0.2) / dist : 0;
      d.set(targetPos.x + tmp.x * want, 0, targetPos.z + tmp.z * want);
      if (dist <= 0.01) d.set(targetPos.x - this.distance, 0, targetPos.z);
    } else d.set(pos.x, 0, pos.z);

    // steer toward the desired point with smoothing
    tmp.set(d.x - pos.x, 0, d.z - pos.z).multiplyScalar(3.2);
    const max = Math.max(this.maxSpeed, tSpeed * 1.3);
    if (tmp.length() > max) tmp.setLength(max);
    this.vel.lerp(tmp, 1 - Math.exp(-8 * dt));
    pos.x += this.vel.x * dt;
    pos.z += this.vel.z * dt;
    pos.y += (targetPos.y - pos.y) * (1 - Math.exp(-10 * dt));

    const speed = Math.hypot(this.vel.x, this.vel.z);
    this.moving = speed > 0.35;

    // face travel direction, otherwise the lookAt point
    let yaw = null;
    if (speed > 0.25) yaw = Math.atan2(this.vel.x, this.vel.z);
    else if (lookAt) yaw = Math.atan2(lookAt.x - pos.x, lookAt.z - pos.z);
    if (yaw !== null) {
      const r = this.group.rotation;
      let dy = (yaw - r.y) % (Math.PI * 2);
      if (dy > Math.PI) dy -= Math.PI * 2;
      if (dy < -Math.PI) dy += Math.PI * 2;
      r.y += dy * (1 - Math.exp(-8 * dt));
    }
  }
}
