// Characters. Each one starts as a placeholder built from simple shapes, to scale (Nico 1.70 m,
// Eileen 1.55 m) and dressed in their styles, with a small procedural animation rig driven by
// `animate()`. Characters that have a real model from Blender (MODEL_URLS, made by the generators in
// tools/blender/) swap it in as soon as the GLB has loaded; their clips then run on an AnimationMixer
// coupled to the same state `animate()` gets. Until then, or if loading fails, the placeholder stays.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';

const MODEL_URLS = {
  nico: new URL('../assets/models/nico.glb', import.meta.url).href,
  eileen: new URL('../assets/models/eileen.glb', import.meta.url).href,
  // the companions (tools/blender/pets.py); story/companions.js animates their bones itself
  klopsi: new URL('../assets/models/klopsi.glb', import.meta.url).href,
  nanami: new URL('../assets/models/nanami.glb', import.meta.url).href,
};
// Bones the upper-body clips (notice, wave) own; the legs keep walking underneath them.
// Must match OVERLAY_BONES in tools/blender/eileen.py (nico.py shares it).
const OVERLAY_BONES = new Set(['shoulder_R', 'upper_arm_R', 'forearm_R', 'hand_R', 'neck', 'head']);
const BASE_CLIPS = ['idle', 'walk', 'run', 'jump', 'fall'];
const OVERLAY_CLIPS = ['notice', 'wave'];
const WALK_SPEED = 1.1; // m/s the walk cycle was made for (feet don't slide at this speed)
const RUN_SPEED = 3.7;
const FADE = 0.16; // s cross-fade between clips
const AIR_GRACE = 0.08; // s off the ground before the air clips start (steps, tiny drops)

const assets = {};
/** The loaded glTF of a model (a promise; null when it has none or loading failed). */
export function loadAsset(who) {
  if (!MODEL_URLS[who]) return null;
  assets[who] ??= new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(MODEL_URLS[who]).catch((e) => {
    console.warn(`[models] could not load ${who}'s model, keeping the placeholder`, e);
    return null;
  });
  return assets[who];
}

/** Start downloading the real models early (e.g. while the lobby is open). */
export function preloadModels() {
  for (const who of Object.keys(MODEL_URLS)) loadAsset(who);
}

// very dark clothes get a faint purple self-glow so they still read in shadow
const toon = (color, extra = {}) => {
  const c = new THREE.Color(color);
  const dark = c.r + c.g + c.b < 0.25;
  return new THREE.MeshToonMaterial({ color, emissive: dark ? 0x1c1428 : 0x000000, ...extra });
};

function capsule(r, len, mat) {
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 4, 10), mat);
  m.castShadow = true;
  return m;
}
function ball(r, mat, ws = 14, hs = 10) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, ws, hs), mat);
  m.castShadow = true;
  return m;
}
function box(w, h, d, mat) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.castShadow = true;
  return m;
}
/** A limb that hangs from a joint: pivot group at the joint, mesh below it. */
function limb(r, len, mat) {
  const pivot = new THREE.Group();
  const m = capsule(r, len, mat);
  m.position.y = -(len / 2 + r * 0.6);
  pivot.add(m);
  pivot.userData.mesh = m;
  return pivot;
}

export const LOOKS = {
  nico: {
    height: 1.7,
    skin: 0xf1c9a5,
    hair: 0x1d1a22,
    eyes: 0x3d8bff,
    top: 0x17161c, // black jacket
    accent: 0xc0202a, // red punk details
    pants: 0x222634,
    shoes: 0x0c0c0e,
    style: 'punk',
  },
  eileen: {
    height: 1.55,
    skin: 0xf6d6c3,
    hair: 0x07060a, // very black
    eyes: 0x5a3416, // brown
    top: 0x121016,
    accent: 0x7b3fb8, // purple goth details
    pants: 0x121016,
    shoes: 0x0a0a0c,
    style: 'goth',
  },
};

export function buildCharacter(who) {
  const L = LOOKS[who];
  const s = L.height / 1.7; // everything is designed for 1.70 m and scaled
  const root = new THREE.Group();
  const rig = new THREE.Group();
  rig.scale.setScalar(s);
  root.add(rig);

  const skin = toon(L.skin), hair = toon(L.hair), top = toon(L.top), pants = toon(L.pants), shoes = toon(L.shoes), acc = toon(L.accent);
  const metal = new THREE.MeshStandardMaterial({ color: 0xc9ccd6, metalness: 0.9, roughness: 0.3 });

  // hips are the pivot of the whole upper body
  const hips = new THREE.Group();
  hips.position.y = 0.86;
  rig.add(hips);

  // legs
  const legs = [];
  for (const side of [-1, 1]) {
    const leg = limb(0.075, 0.62, pants);
    leg.position.set(side * 0.1, 0, 0);
    const shoe = box(0.13, 0.1, 0.24, shoes);
    shoe.position.set(0, -0.83, 0.04);
    if (L.style === 'goth') {
      // chunky platform boots
      shoe.scale.set(1.05, 1.6, 1.05);
      shoe.position.y = -0.81;
    }
    leg.add(shoe);
    hips.add(leg);
    legs.push(leg);
  }

  // torso
  const chest = new THREE.Group();
  hips.add(chest);
  const torso = capsule(0.17, 0.34, top);
  torso.scale.set(1, 1, 0.72);
  torso.position.y = 0.3;
  chest.add(torso);

  if (L.style === 'goth') {
    // flared black skirt with a purple trim, corset lacing
    const skirt = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.42, 14, 1, true), toon(0x0d0b10, { side: THREE.DoubleSide }));
    skirt.position.y = -0.04;
    skirt.castShadow = true;
    hips.add(skirt);
    const trim = new THREE.Mesh(new THREE.TorusGeometry(0.29, 0.015, 6, 20), acc);
    trim.rotation.x = Math.PI / 2;
    trim.position.y = -0.24;
    hips.add(trim);
    const lace = box(0.05, 0.28, 0.02, acc);
    lace.position.set(0, 0.3, 0.125);
    chest.add(lace);
    const choker = new THREE.Mesh(new THREE.TorusGeometry(0.062, 0.012, 6, 16), acc);
    choker.rotation.x = Math.PI / 2;
    choker.position.y = 0.565;
    chest.add(choker);
  } else {
    // open jacket with red lining, belt with chain, a few studs
    const shirt = box(0.14, 0.34, 0.02, acc);
    shirt.position.set(0, 0.3, 0.12);
    chest.add(shirt);
    const belt = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.02, 6, 18), toon(0x09090b));
    belt.rotation.x = Math.PI / 2;
    belt.scale.set(1, 0.75, 1);
    hips.add(belt);
    const chain = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.008, 5, 16, Math.PI), metal);
    chain.position.set(0.15, -0.05, 0.03);
    chain.rotation.set(0, Math.PI / 2, Math.PI);
    hips.add(chain);
    for (const [x, y] of [[-0.12, 0.45], [-0.13, 0.35], [0.12, 0.45], [0.13, 0.35]]) {
      const stud = ball(0.014, metal, 6, 4);
      stud.position.set(x, y, 0.105);
      chest.add(stud);
    }
  }

  // arms
  const arms = [];
  for (const side of [-1, 1]) {
    const arm = limb(0.058, 0.5, top);
    arm.position.set(side * 0.235, 0.5, 0);
    const hand = ball(0.055, skin);
    hand.position.y = -0.66;
    arm.add(hand);
    chest.add(arm);
    arms.push(arm);
  }

  // head
  const head = new THREE.Group();
  head.position.y = 0.58;
  chest.add(head);
  const neck = capsule(0.05, 0.05, skin);
  neck.position.y = -0.02;
  head.add(neck);
  const skull = ball(0.12, skin, 18, 14);
  skull.scale.set(0.95, 1.08, 1);
  skull.position.y = 0.13;
  head.add(skull);
  for (const side of [-1, 1]) {
    const white = ball(0.024, toon(0xffffff), 10, 8);
    white.position.set(side * 0.045, 0.145, 0.105);
    white.scale.z = 0.5;
    head.add(white);
    const iris = ball(0.014, toon(L.eyes), 8, 6);
    iris.position.set(side * 0.045, 0.145, 0.117);
    head.add(iris);
    if (L.style === 'goth') {
      // winged eyeliner
      const wing = box(0.035, 0.006, 0.005, toon(0x000000));
      wing.position.set(side * 0.072, 0.155, 0.1);
      wing.rotation.z = side * 0.4;
      head.add(wing);
    }
  }
  const mouth = box(0.04, 0.008, 0.01, toon(L.style === 'goth' ? 0x3a1530 : 0x8a4b4b));
  mouth.position.set(0, 0.075, 0.112);
  head.add(mouth);

  // hair
  const hairGroup = new THREE.Group();
  head.add(hairGroup);
  const cap = ball(0.128, hair, 16, 10);
  cap.scale.set(1, 0.85, 1.05);
  cap.position.set(0, 0.18, -0.01);
  hairGroup.add(cap);
  const hairBack = []; // parts that swing
  if (L.style === 'goth') {
    // long straight black hair with a fringe
    const fringe = box(0.22, 0.06, 0.04, hair);
    fringe.position.set(0, 0.215, 0.1);
    hairGroup.add(fringe);
    const back = new THREE.Group();
    back.position.set(0, 0.2, -0.04);
    const strand = box(0.26, 0.5, 0.07, hair);
    strand.position.y = -0.25;
    back.add(strand);
    for (const side of [-1, 1]) {
      const s2 = box(0.05, 0.42, 0.06, hair);
      s2.position.set(side * 0.12, -0.2, 0.08);
      back.add(s2);
    }
    hairGroup.add(back);
    hairBack.push(back);
  } else {
    // messy spiky punk hair
    for (let i = 0; i < 9; i++) {
      const spike = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.13, 5), hair);
      const a = (i / 9) * Math.PI * 2;
      spike.position.set(Math.sin(a) * 0.06, 0.27, Math.cos(a) * 0.06 - 0.01);
      spike.rotation.set(Math.cos(a) * 0.6, 0, -Math.sin(a) * 0.6);
      spike.castShadow = true;
      hairGroup.add(spike);
    }
    const fringe = box(0.2, 0.05, 0.05, hair);
    fringe.position.set(0.02, 0.22, 0.1);
    fringe.rotation.z = -0.25;
    hairGroup.add(fringe);
  }

  // soft blob shadow helps judging jumps
  const blob = new THREE.Mesh(new THREE.CircleGeometry(0.32, 20), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false }));
  blob.rotation.x = -Math.PI / 2;
  blob.renderOrder = 1;

  root.userData = { rig, hips, chest, legs, arms, head, hairBack, blob, phase: 0, look: L };
  loadAsset(who)?.then((gltf) => gltf && attachModel(root, gltf));
  return root;
}

/** Swap the placeholder for the real (skinned, animated) model. */
function attachModel(root, gltf) {
  const u = root.userData;
  const model = SkeletonUtils.clone(gltf.scene);
  model.name = 'model';
  model.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true;
      o.frustumCulled = false; // skinned: the bind-pose bounds don't follow the animation
    }
  });
  root.add(model);
  u.rig.visible = false;

  const mixer = new THREE.AnimationMixer(model);
  const clips = Object.fromEntries(gltf.animations.map((c) => [c.name, c]));
  const upper = (t) => OVERLAY_BONES.has(t.name.slice(0, t.name.lastIndexOf('.')));
  const sub = (clip, keep, tag) => new THREE.AnimationClip(`${clip.name}:${tag}`, clip.duration, clip.tracks.filter(keep));
  const start = (a) => {
    a.play();
    a.setEffectiveWeight(0);
    return a;
  };
  const base = {};
  for (const name of BASE_CLIPS) {
    if (!clips[name]) continue;
    // full: the whole body; lower: without the overlay bones (used while notice / wave play on top)
    base[name] = { full: start(mixer.clipAction(clips[name])), lower: start(mixer.clipAction(sub(clips[name], (t) => !upper(t), 'lower'))) };
    if (name === 'jump') {
      for (const a of Object.values(base[name])) {
        a.setLoop(THREE.LoopOnce, 1);
        a.clampWhenFinished = true;
      }
    }
  }
  const over = {};
  for (const name of OVERLAY_CLIPS) if (clips[name]) over[name] = start(mixer.clipAction(sub(clips[name], upper, 'upper')));
  base.idle.full.setEffectiveWeight(1);
  u.anim = { mixer, base, over, cur: 'idle', overlay: null, airT: 0 };
}

function pickClip(A, dt, st) {
  A.airT = st.grounded ? 0 : A.airT + dt;
  if (!st.grounded && (A.airT > AIR_GRACE || st.vy > 0.5)) return st.vy > 0 ? 'jump' : 'fall';
  if (st.action === 'dash') return 'run';
  const s = st.speed;
  if (A.cur === 'run' ? s > 2.3 : s > 2.9) return 'run';
  if (A.cur === 'walk' ? s > 0.2 : s > 0.35) return 'walk';
  return 'idle';
}

/** Drive the mixer from the same state the procedural rig uses. */
function animateModel(A, dt, st) {
  const next = pickClip(A, dt, st);
  if (next !== A.cur) {
    if (next === 'jump') for (const a of Object.values(A.base.jump)) a.reset().play();
    A.cur = next;
  }
  const ov = st.action === 'notice' || st.action === 'wave' ? st.action : null;
  if (ov && ov !== A.overlay && A.over[ov]) A.over[ov].reset().play();
  A.overlay = ov && A.over[ov] ? ov : null;

  const step = dt / FADE;
  const fade = (a, target) => {
    const w = a.getEffectiveWeight();
    a.setEffectiveWeight(w + Math.max(-step, Math.min(step, target - w)));
  };
  for (const [name, b] of Object.entries(A.base)) {
    fade(b.full, name === A.cur && !A.overlay ? 1 : 0);
    fade(b.lower, name === A.cur && A.overlay ? 1 : 0);
  }
  for (const [name, a] of Object.entries(A.over)) fade(a, name === A.overlay ? 1 : 0);

  // feet should roughly match the ground speed
  const ts = (name, v) => {
    for (const a of Object.values(A.base[name] || {})) a.timeScale = v;
  };
  ts('walk', Math.min(1.8, Math.max(0.6, st.speed / WALK_SPEED)));
  ts('run', st.action === 'dash' ? 1.6 : Math.min(1.45, Math.max(0.75, st.speed / RUN_SPEED)));
  A.mixer.update(dt);
}

/**
 * Procedural animation. state: { speed (m/s), grounded, vy, action: null|'bonk'|'notice'|'dash'|'wave', t }
 */
export function animate(model, dt, st) {
  const u = model.userData;
  if (u.anim) {
    animateModel(u.anim, dt, st);
    return;
  }
  const k = Math.min(1, dt * 14);
  const run = Math.min(1, st.speed / 5);
  u.phase += dt * (3 + st.speed * 1.9);
  const sw = Math.sin(u.phase);
  const lerp = (o, key, v) => (o[key] += (v - o[key]) * k);

  let legA = sw * 0.75 * run, armA = -sw * 0.65 * run, lean = run * 0.12, bob = Math.abs(Math.cos(u.phase)) * 0.04 * run;
  let armOut = 0.08, headTilt = 0;
  if (!st.grounded) {
    // tuck when jumping, spread when falling
    legA = st.vy > 0 ? 0.55 : -0.25;
    armA = st.vy > 0 ? -2.4 : -1.2;
    armOut = 0.35;
    bob = 0;
  }
  if (st.action === 'dash') {
    lean = 0.5;
    armA = 1.1;
    legA = -0.4;
  }
  lerp(u.legs[0].rotation, 'x', legA);
  lerp(u.legs[1].rotation, 'x', -legA);
  lerp(u.arms[0].rotation, 'x', armA);
  lerp(u.arms[1].rotation, 'x', -armA * (st.grounded ? 1 : -1) * (st.action === 'dash' ? -1 : 1));
  lerp(u.arms[0].rotation, 'z', -armOut);
  lerp(u.arms[1].rotation, 'z', armOut);
  lerp(u.chest.rotation, 'x', lean);
  u.hips.position.y = 0.86 + bob;

  // holding something overhead, or hanging from a zipline: both arms up
  if (st.carry || st.action === 'ride') {
    u.arms[0].rotation.x = u.arms[1].rotation.x = -3.0;
    u.arms[0].rotation.z = -0.25;
    u.arms[1].rotation.z = 0.25;
    if (st.action === 'ride') {
      u.legs[0].rotation.x = 0.35;
      u.legs[1].rotation.x = 0.1;
    }
  }
  // ability poses override the right arm (and the head)
  if (st.action === 'bonk') {
    // big overhead swing: wind-up then slam
    const t = Math.min(1, st.t / 0.32);
    u.arms[1].rotation.x = t < 0.4 ? -2.8 * (t / 0.4) : -2.8 + (t - 0.4) / 0.6 * 3.6;
    u.arms[0].rotation.x = u.arms[1].rotation.x * 0.8;
    u.chest.rotation.x = t < 0.4 ? -0.15 : 0.35;
  } else if (st.action === 'notice') {
    // hand over the eyes, scanning around
    u.arms[1].rotation.x = -2.3;
    u.arms[1].rotation.z = 0.9;
    headTilt = Math.sin(performance.now() / 300) * 0.5;
  } else if (st.action === 'wave') {
    u.arms[1].rotation.x = -2.9;
    u.arms[1].rotation.z = 0.4 + Math.sin(performance.now() / 110) * 0.35;
  }
  lerp(u.head.rotation, 'y', headTilt);
  for (const h of u.hairBack) lerp(h.rotation, 'x', 0.15 + run * 0.35 + (st.grounded ? 0 : Math.max(-0.2, Math.min(0.6, -st.vy * 0.06))));
}
