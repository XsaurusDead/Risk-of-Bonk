// Rigged / static 3D models for survivors (instead of the built-in block models).
//
// CHAR_MODELS maps a survivor id to a .glb (converted from the uploaded packs into
// assets/models/game/). Models load on demand (the one you select), are cloned per
// use (SkeletonUtils keeps skeletons working) and animated by CharAnimator:
//   * models with animation clips play idle / run / jump / attack clips,
//   * rigged models without clips swing their arm and leg bones procedurally,
//   * static models waddle, hop and lunge like little toys.
// Costumes recolour the textures in the shader. Anything that fails to load falls
// back to the block model.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { buildCharacter as buildBlockCharacter, COSTUMES } from './models.js';
import { G } from '../core/state.js';
import { addSkinShader, createSkinFx } from './skinfx.js';
import { KIT, makeKitModel } from './bosskit.js';

const D = 'assets/models/game/chars/';
// All 17 survivors are modelled for the game in Blender in one consistent style
// (tools/blender/survivors.py): the same rig and proportion system, each holding the weapon it
// fights with, and six clips each — idle, run, jump, fall, land and a weapon-specific attack
// (swing, thrust, throw, cast, bow, pistols, rifle or minigun). "Muzzle" nodes mark where
// shots leave the weapon.
const ANIMS = {
  idle: 'idle', run: 'run', jump: 'jump', fall: 'fall', attack: 'attack', land: 'land',
  // one emote per skin (tools/blender/survivors.py)
  ...Object.fromEntries(['wave', 'taunt', 'frost', 'power', 'vanish', 'victory'].map((e) => ['emote_' + e, 'emote_' + e])),
};
const H = { normal: 2.25, slim: 2.25, heavy: 2.45, small: 1.85 };
const BUILD = {
  vanguard: 'normal', bonker: 'heavy', pyra: 'slim', glacia: 'slim', kestrel: 'slim', tinker: 'small', kaze: 'slim', morrow: 'slim',
  bulwark: 'heavy', nyx: 'slim', sol: 'heavy', rook: 'normal', vex: 'slim', echo: 'slim', grizzle: 'heavy', spark: 'small', mimic: 'normal',
};
export const CHAR_MODELS = Object.fromEntries(Object.entries(BUILD).map(([id, b]) => [id, { url: D + id + '.glb', height: H[b], anims: ANIMS }]));

// per-costume recolour of the model's textures
const COSTUME_LOOK = [
  null, // Classic: original colours
  { hue: 0.5, sat: 1.0, bright: 1.0 }, // Rival: opposite colours
  { hue: 0.0, sat: 0.1, bright: 1.5, tint: 0xeef8ff, lift: 0.3 }, // Arctic: white
  { hue: -0.03, sat: 1.2, bright: 0.45, emissive: 0x220500 }, // Inferno: charred, the lava glows through (skinfx.js)
  { hue: 0.72, sat: 0.9, bright: 0.5, emissive: 0x0a0418 }, // Shadow
  { hue: 0.0, sat: 0.12, bright: 1.25, tint: 0xffc850, emissive: 0x2a1800, lift: 0.42 }, // Golden: every survivor in the same gold
];

const templates = {};
const loading = {};
const loader = new GLTFLoader();

/** Load (once) the model for a survivor. Resolves true when it's ready. */
export function loadCharModel(id) {
  const def = CHAR_MODELS[id];
  if (!def) return Promise.resolve(false);
  if (templates[id]) return Promise.resolve(true);
  if (hasKitChar(id)) return Promise.resolve(true); // built in code (BossKit), nothing to download
  if (!loading[id]) {
    loading[id] = loader.loadAsync(def.url).then((g) => {
      // orientation fix (some models are authored lying down or facing sideways)
      const fix = new THREE.Group();
      if (def.fix) fix.rotation.set(def.fix.x || 0, def.fix.y || 0, def.fix.z || 0);
      fix.add(g.scene);
      fix.updateMatrixWorld(true);
      let clips = g.animations;
      if (def.inPlace) clips = clips.map(inPlace);
      // measure in the pose the model is actually shown in (idle clip), not the rig's rest pose:
      // some rigs (Mixamo) have a rest pose far above the animated feet
      const box = posedBox(fix, clips.find((c) => c.name === def.anims?.idle));
      templates[id] = { scene: fix, clips, height: box.max.y - box.min.y, minY: box.min.y };
      return true;
    }).catch((e) => {
      console.warn('[charmodels] could not load', def.url, e?.message);
      return false;
    });
  }
  return loading[id];
}

/** Boot: the last played survivor (and the default one) so the menu shows them right away. */
// ---- survivors from BossKit (c_<id>: model, held weapon, 5 skins, idle / run / attack / ultimate /
// emote clips). Built in code, so there's nothing to download; the Blender GLBs stay as a fallback.
const hasKitChar = (id) => !!KIT._.B['c_' + id];

export async function preloadCharacterModels() {
  const last = G.save?.lastChar;
  await Promise.all([loadCharModel(last || 'vanguard'), loadCharModel('vanguard')]);
}

/** After boot: fetch every other survivor quietly, one after another, so the select screen never waits. */
export async function preloadAllCharacterModels() {
  for (const id of Object.keys(CHAR_MODELS)) {
    if (!templates[id]) await loadCharModel(id);
  }
}

/** Shown in the menu while a survivor's model is still downloading: a spinning ring in their colour. */
export function placeholderModel(color = 0xffffff) {
  const root = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.05, 8, 40, Math.PI * 1.5), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.8 }));
  ring.position.y = 1.2;
  root.add(ring);
  const dummy = () => new THREE.Object3D();
  const rig = { body: dummy(), head: dummy(), armL: dummy(), armR: dummy(), legL: dummy(), legR: dummy(), handR: dummy(), handL: dummy(), anim: null };
  rig.handL = rig.handR;
  return { root, rig, placeholder: true, ring };
}

export const hasCharModel = (id) => hasKitChar(id) || !!templates[id];

/** Bounding box of the (skinned) vertices with `clip` applied at its first frame. */
export function posedBox(obj, clip) {
  let mixer = null;
  if (clip) {
    mixer = new THREE.AnimationMixer(obj);
    mixer.clipAction(clip).play();
    mixer.update(0);
  }
  obj.updateMatrixWorld(true);
  const box = new THREE.Box3(), v = new THREE.Vector3();
  obj.traverse((o) => {
    if (!o.isMesh || !o.visible) return;
    const pos = o.geometry.attributes.position;
    if (o.isSkinnedMesh) o.skeleton.update();
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i);
      if (o.isSkinnedMesh) o.applyBoneTransform(i, v);
      box.expandByPoint(v.applyMatrix4(o.matrixWorld));
    }
  });
  if (mixer) {
    mixer.stopAllAction();
    mixer.uncacheRoot(obj);
  }
  return box.isEmpty() ? new THREE.Box3().setFromObject(obj) : box;
}

/** Mixamo-style runs move the hips forward; keep them on the spot (the game moves the player). */
function inPlace(clip) {
  const c = clip.clone();
  for (const t of c.tracks) {
    if (!/hips\.position$/i.test(t.name)) continue;
    const x0 = t.values[0], z0 = t.values[2];
    for (let i = 0; i < t.values.length; i += 3) {
      t.values[i] = x0;
      t.values[i + 2] = z0;
    }
  }
  return c;
}

/** Survivor model: the glTF one if it's loaded, otherwise the block model. */
/** opts.renderer: the renderer the model is drawn with (for its environment map; default the game's). */
export function buildCharacter(id, costume = 0, opts = {}) {
  if (hasKitChar(id)) {
    try {
      return buildKitCharacter(id, costume, opts);
    } catch (e) {
      console.warn('[charmodels] kit survivor failed, using the GLB', e);
    }
  }
  const t = templates[id];
  if (!t) return buildBlockCharacter(id, costume);
  try {
    return buildModel(id, costume, t);
  } catch (e) {
    console.warn('[charmodels] build failed, using block model', e);
    return buildBlockCharacter(id, costume);
  }
}

function recolour(mat, look, color) {
  const m = mat.clone();
  if (color != null && m.color) m.color = new THREE.Color(color);
  if (!look) return m;
  if (look.emissive) m.emissive = new THREE.Color(look.emissive);
  const u = { hue: look.hue * Math.PI * 2, sat: look.sat, bright: look.bright, lift: look.lift || 0 };
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uHue = { value: u.hue };
    sh.uniforms.uSat = { value: u.sat };
    sh.uniforms.uBright = { value: u.bright };
    sh.uniforms.uLift = { value: u.lift };
    sh.uniforms.uTint = { value: new THREE.Color(look.tint ?? 0xffffff) };
    sh.fragmentShader = 'uniform float uHue; uniform float uSat; uniform float uBright; uniform float uLift; uniform vec3 uTint;\n' + sh.fragmentShader.replace(
      '#include <map_fragment>',
      `#include <map_fragment>
      {
        // rotate hue around the grey axis, then saturation / brightness
        vec3 c = diffuseColor.rgb;
        const vec3 k = vec3(0.57735);
        float ca = cos(uHue), sa = sin(uHue);
        c = c * ca + cross(k, c) * sa + k * dot(k, c) * (1.0 - ca);
        float l = dot(c, vec3(0.299, 0.587, 0.114));
        diffuseColor.rgb = max(mix(vec3(l), c, uSat) * uBright, 0.0);
        diffuseColor.rgb = (diffuseColor.rgb * (1.0 - uLift) + uLift) * uTint; // lift dark parts, then tint (gold / ice skins)
      }`,
    );
  };
  m.customProgramCacheKey = () => `costume${look.hue}_${look.sat}_${look.bright}_${u.lift}_t`;
  return m;
}

/** The bone a mesh is mostly skinned to (e.g. the hand holding the sword). */
function mainBone(mesh) {
  const idx = mesh.geometry.attributes.skinIndex, wt = mesh.geometry.attributes.skinWeight;
  if (!idx || !mesh.skeleton) return null;
  const score = new Map();
  for (let i = 0; i < idx.count; i++) {
    for (let c = 0; c < 4; c++) {
      const j = idx.getComponent(i, c), w = wt.getComponent(i, c);
      if (w > 0) score.set(j, (score.get(j) || 0) + w);
    }
  }
  let best = -1, bw = -1;
  for (const [j, w] of score) if (w > bw) { bw = w; best = j; }
  return mesh.skeleton.bones[best] || null;
}

function buildBow() {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x8a5a2b, roughness: 0.8 });
  const limb = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.035, 6, 18, Math.PI * 0.95), wood);
  limb.rotation.z = Math.PI / 2 + Math.PI * 0.025;
  limb.position.x = -0.12;
  const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.16, 6), new THREE.MeshStandardMaterial({ color: 0x3a2410, roughness: 0.9 }));
  const string = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.82, 4), new THREE.MeshBasicMaterial({ color: 0xf2efe0 }));
  string.position.x = -0.12 - 0.02;
  g.add(limb, grip, string);
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return g;
}

function buildCrown() {
  const g = new THREE.Group();
  const gold = new THREE.MeshStandardMaterial({ color: 0xffcc33, metalness: 0.7, roughness: 0.3, emissive: 0x332200 });
  g.add(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.17, 0.08, 10, 1, true), gold));
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const c = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.09, 5), gold);
    c.position.set(Math.cos(a) * 0.15, 0.08, Math.sin(a) * 0.15);
    g.add(c);
  }
  return g;
}

function buildModel(id, costume, t) {
  const def = CHAR_MODELS[id];
  const model = cloneSkinned(t.scene);
  const s = def.height / t.height;
  const inner = new THREE.Group(); // scale + procedural motion
  inner.scale.setScalar(s);
  inner.position.y = -t.minY * s;
  inner.add(model);
  const root = new THREE.Group();
  root.add(inner);
  root.updateMatrixWorld(true);

  const look = COSTUME_LOOK[costume] || null;
  const mats = new Map();
  let hideMesh = null, headMesh = null, anyMesh = null;
  model.traverse((o) => {
    if (!o.isMesh) return;
    anyMesh ||= o;
    o.castShadow = true;
    o.frustumCulled = false; // skinned bounds don't follow the animation
    const conv = (mat) => {
      if (!mats.has(mat)) mats.set(mat, addSkinShader(recolour(mat, look, def.matColors?.[mat.name]), costume));
      return mats.get(mat);
    };
    o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material);
    if (def.hide && def.hide.test(o.name)) hideMesh = o;
    if (/hood|head/i.test(o.name)) headMesh = o;
  });

  // Kestrel: swap the fox's sword for a bow on the same hand bone
  let hand = null;
  if (hideMesh) {
    hand = mainBone(hideMesh);
    hideMesh.visible = false;
    if (def.prop === 'bow' && hand) {
      const geo = hideMesh.geometry;
      geo.computeBoundingBox();
      const pos = geo.attributes.position, v = new THREE.Vector3(), grip = new THREE.Vector3();
      const minY = geo.boundingBox.min.y, span = geo.boundingBox.max.y - minY;
      let n = 0;
      for (let i = 0; i < pos.count; i++) {
        v.fromBufferAttribute(pos, i);
        if (v.y < minY + span * 0.22) { grip.add(v); n++; }
      }
      if (n) grip.divideScalar(n);
      hideMesh.localToWorld(grip);
      const bow = buildBow();
      bow.scale.setScalar(1.25 / s);
      model.add(bow);
      bow.position.copy(model.worldToLocal(grip.clone()));
      bow.position.z += 0.06 / s;
      hand.attach(bow);
    }
  }
  // a node on top of the head that moves with it: skin attachments (crowns, halos, wisps) go here
  const headAnchor = new THREE.Object3D();
  {
    const top = new THREE.Vector3(0, def.height * 0.98, 0);
    const headBone = headMesh?.isSkinnedMesh ? mainBone(headMesh) : null;
    model.add(headAnchor);
    headAnchor.position.copy(model.worldToLocal(root.localToWorld(top)));
    headAnchor.scale.setScalar(1 / s);
    (headBone || model).attach(headAnchor);
  }

  // where shots leave the weapon (nodes from the Blender export)
  let muzzle = null, muzzleL = null;
  model.traverse((o) => {
    if (o.name === 'Muzzle') muzzle = o;
    else if (o.name === 'MuzzleL') muzzleL = o;
  });
  const anim = new CharAnimator(model, inner, t.clips, def);
  const _mp = new THREE.Vector3();
  const skin = createSkinFx(costume, { root, head: headAnchor, muzzle: muzzle ? () => muzzle.getWorldPosition(_mp) : null, height: def.height });
  // the game's block-model animation code drives these; for glTF models they're harmless stand-ins
  const dummy = () => new THREE.Object3D();
  const handR = hand || dummy();
  const rig = { body: dummy(), head: dummy(), armL: dummy(), armR: dummy(), legL: dummy(), legR: dummy(), handR, handL: handR, anim, muzzle, muzzleL, skin };
  return { root, rig, glb: true };
}

const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _ax = new THREE.Vector3();

/**
 * Cross-fades between clips; attacks and landings play once on top. When a model has
 * no clip for something, a procedural layer fills in (bone swings / toy waddle).
 */
class CharAnimator {
  constructor(model, inner, clips, def) {
    this.model = model;
    this.inner = inner;
    this.baseY = inner.position.y;
    this.def = def;
    this.mixer = new THREE.AnimationMixer(model);
    this.actions = {};
    for (const [k, n] of Object.entries(def.anims || {})) {
      const clip = clips.find((c) => c.name === n);
      if (!clip) continue;
      const a = this.mixer.clipAction(clip);
      if (k === 'attack' || k === 'land' || k === 'jump' || k.startsWith('emote_')) {
        a.setLoop(THREE.LoopOnce, 1);
        a.clampWhenFinished = true;
      }
      this.actions[k] = a;
    }
    // bones to swing when there's no run clip
    this.swing = [];
    if (def.swing && !this.actions.run) {
      const byName = {};
      model.traverse((o) => { if (o.isBone) byName[o.name] = o; });
      const add = (name, sign, amp) => { const b = byName[name]; if (b) this.swing.push({ b, rest: b.quaternion.clone(), sign, amp }); };
      add(def.swing.legs[0], 1, 0.6);
      add(def.swing.legs[1], -1, 0.6);
      add(def.swing.arms[0], -1, 0.45);
      add(def.swing.arms[1], 1, 0.45);
    }
    this.toy = !!def.toy || (!this.actions.run && !this.swing.length);
    this.procedural = this.toy || this.swing.length > 0;
    this.base = null;
    this.oneShot = null;
    this.oneShotT = 0;
    this.lastAttack = -9;
    this.t = 0;
    this.phase = 0;
    this.k = 0; // 0 idle .. 1 running (smoothed)
    this.atk = 0;
    this.air = 0;
    this.play('idle', 0);
  }

  play(name, fade = 0.18) {
    const a = this.actions[name];
    if (!a || this.base === name) return;
    const prev = this.base ? this.actions[this.base] : null;
    a.reset();
    a.enabled = true;
    a.setEffectiveWeight(1);
    a.play();
    if (prev && fade > 0) prev.crossFadeTo(a, fade, false);
    else if (prev) prev.stop();
    this.base = name;
  }

  /** Play an emote over everything else; returns its length in seconds (0 if the model has none). */
  emote(name) {
    const a = this.actions[name];
    if (!a) return 0;
    this.once(name, 1);
    if (this.base) this.actions[this.base].setEffectiveWeight(0);
    this.emoting = a.getClip().duration;
    return this.emoting;
  }

  /** One-shot clip (attack / land); models without one get a procedural lunge. */
  once(name, speed = 1) {
    if (this.emoting > 0 && name !== 'attack' && !name.startsWith('emote_')) return; // let the emote finish
    if (name === 'attack') this.emoting = 0;
    if (name === 'attack') {
      if (this.t - this.lastAttack < 0.3) return; // don't restart it every shot at high attack speed
      this.lastAttack = this.t;
      this.atk = 1;
    }
    const a = this.actions[name];
    if (!a) return;
    if (this.oneShot && this.oneShot !== a) this.oneShot.fadeOut(0.08);
    a.reset();
    a.timeScale = speed;
    a.setEffectiveWeight(1);
    a.fadeIn(0.06);
    a.play();
    if (this.base) this.actions[this.base].setEffectiveWeight(0.15);
    this.oneShot = a;
    this.oneShotT = a.getClip().duration / speed - 0.12;
  }

  /** state: 'idle' | 'run' | 'jump' | 'fall'; runSpeed scales the run cycle. */
  update(dt, state, runSpeed = 1) {
    this.t += dt;
    if (this.emoting > 0) {
      this.emoting -= dt;
      if (state !== 'idle') this.emoting = 0; // moving / jumping cancels the emote
      else if (this.emoting > 0) {
        if (this.base) this.actions[this.base].setEffectiveWeight(0);
        this.mixer.update(dt);
        return;
      }
      if (this.oneShot) { this.oneShot.fadeOut(0.15); this.oneShot = null; }
      if (this.base) this.actions[this.base].setEffectiveWeight(1);
    }
    let clipState = state;
    if (!this.actions[clipState]) clipState = state === 'fall' && this.actions.jump ? 'jump' : state === 'jump' || state === 'fall' ? (this.actions.run ? this.base : 'idle') : clipState;
    this.play(clipState);
    if (clipState === 'run' && this.actions.run) this.actions.run.timeScale = runSpeed * (this.def.runScale || 1);
    if (this.oneShot) {
      this.oneShotT -= dt;
      if (this.oneShotT <= 0) {
        this.oneShot.fadeOut(0.15);
        this.oneShot = null;
        if (this.base) this.actions[this.base].setEffectiveWeight(1);
      }
    }
    this.mixer.update(dt);
    if (this.procedural) this.proceduralPose(dt, state, runSpeed);
    else if (this.atk > 0) this.atk = Math.max(0, this.atk - dt * 4);
  }

  proceduralPose(dt, state, runSpeed) {
    const running = state === 'run';
    this.k += ((running ? 1 : 0) - this.k) * Math.min(1, dt * 10);
    this.air += ((state === 'jump' || state === 'fall' ? 1 : 0) - this.air) * Math.min(1, dt * 12);
    this.phase += dt * (running ? 10 * runSpeed : 0);
    this.atk = Math.max(0, this.atk - dt * 4);
    const k = this.k;
    const sw = Math.sin(this.phase);
    const toy = this.toy ? 1 : 0.35;
    const breathe = Math.sin(this.t * 2.2) * 0.012;
    // hop + waddle + forward lean, a lunge on attacks, stretch in the air
    this.inner.position.y = this.baseY + Math.abs(sw) * 0.07 * this.def.height * k * toy;
    this.inner.rotation.set(0.12 * k + 0.35 * this.atk - 0.08 * this.air, Math.sin(this.atk * Math.PI) * 0.35, sw * 0.13 * k * toy);
    const st = 1 + breathe + 0.08 * this.air - 0.05 * this.atk;
    this.inner.scale.set(this.inner.scale.x, this.inner.scale.x * st, this.inner.scale.x);
    // limb swings around the character's left-right axis (works whatever the rig's bone axes are)
    if (this.swing.length) {
      this.inner.getWorldQuaternion(_q);
      const amp = sw * k + (this.air ? 0.4 * this.air : 0);
      for (const s of this.swing) {
        _ax.set(1, 0, 0).applyQuaternion(_q);
        s.b.parent.getWorldQuaternion(_q2);
        _ax.applyQuaternion(_q2.invert()).normalize();
        const atkArm = s.amp < 0.5 && s.sign > 0 ? -1.2 * this.atk : 0;
        _q2.setFromAxisAngle(_ax, s.sign * s.amp * amp + atkArm);
        s.b.quaternion.copy(s.rest).premultiply(_q2);
      }
    }
  }
}


// ---------------------------------------------------------------- BossKit survivors
/**
 * Drives a BossKit survivor with the same interface as CharAnimator: idle / run base clips,
 * attacks and the ultimate on the upper body (the legs keep running), full-body emotes.
 */
class KitCharAnimator {
  constructor(anim) {
    this.k = anim.kit;
    this.actions = anim.actions;
    this.t = 0;
    this.emoting = 0;
    this.lastAttack = -9;
    this.base = 'idle';
    this.frozen = false;
    this.k.play('idle', { fade: 0 });
  }
  update(dt, state, runSpeed = 1) {
    this.t += dt;
    if (this.emoting > 0) {
      this.emoting -= dt;
      if (state !== 'idle') this.emoting = 0; // moving cancels the emote
      else {
        this.k.update(dt);
        return;
      }
    }
    const want = state === 'idle' ? 'idle' : 'run';
    if (this.base !== want) {
      this.k.play(want, { fade: 0.18 });
      this.base = want;
    }
    // in the air the run cycle slows down to a gentle pedal
    this.k.state.ts = want === 'run' ? (state === 'run' ? Math.max(0.6, runSpeed) : 0.35) : 1;
    this.k.update(dt);
  }
  /** One-shots: 'attack' and 'ult' play on the upper body; 'land' / 'jump' have no clip here. */
  once(name, speed = 1) {
    if (!this.actions[name] || (name !== 'attack' && name !== 'ult')) return;
    if (name === 'attack') {
      if (this.t - this.lastAttack < 0.25) return; // don't restart it every shot at high attack speed
      this.lastAttack = this.t;
    }
    if (this.emoting > 0) {
      this.emoting = 0;
      this.base = null;
    }
    this.k.layer(name, { timeScale: name === 'ult' ? 1 : speed });
  }
  /** The skin's emote (full body); returns its length in seconds. */
  emote() {
    if (!this.actions.emote) return 0;
    this.k.play('emote', { once: true, restart: true, fade: 0.15 });
    this.base = 'emote';
    this.emoting = this.actions.emote.getClip().duration;
    return this.emoting;
  }
}

// The BossKit viewer lights its models with an environment map (a sky gradient plus two light panels in
// the skin theme's colours, PMREM-filtered): that is what makes gold, diamond, ice, clearcoat and metal
// shine and lets highlights glide over the surface as the survivor moves. The game world has no
// environment map, so survivors get the viewer's one on their own materials (nothing else changes).
// (one set per renderer: the pause menu's portrait has its own WebGL context)
const kitEnvsBy = new WeakMap();
function kitEnvMap(theme, renderer = G.renderer) {
  const THEMES = KIT._.THEMES;
  const th = THEMES[theme] || THEMES.studio || THEMES.meadows;
  if (!renderer || !th) return null;
  let kitEnvs = kitEnvsBy.get(renderer);
  if (!kitEnvs) kitEnvsBy.set(renderer, (kitEnvs = new Map()));
  if (kitEnvs.has(th)) return kitEnvs.get(th);
  const es = new THREE.Scene();
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { a: { value: new THREE.Color(th.top) }, b: { value: new THREE.Color(th.bot) } },
    vertexShader: 'varying vec3 vp;void main(){vp=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform vec3 a;uniform vec3 b;varying vec3 vp;void main(){float h=clamp(vp.y*1.4+.25,0.,1.);gl_FragColor=vec4(mix(b,a,pow(h,.8)),1.);}',
  }));
  es.add(sky);
  const pan = new THREE.Mesh(new THREE.PlaneGeometry(60, 30), new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide }));
  pan.position.set(60, 90, 80);
  pan.lookAt(0, 0, 0);
  es.add(pan);
  const pan2 = new THREE.Mesh(new THREE.PlaneGeometry(40, 60), new THREE.MeshBasicMaterial({ color: th.rim, side: THREE.DoubleSide }));
  pan2.position.set(-80, 40, -90);
  pan2.lookAt(0, 0, 0);
  es.add(pan2);
  const pm = new THREE.PMREMGenerator(renderer);
  const tex = pm.fromScene(es, 0.03).texture;
  pm.dispose();
  es.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); });
  kitEnvs.set(th, tex);
  return tex;
}

function buildKitCharacter(id, costume, opts = {}) {
  const def = CHAR_MODELS[id];
  // effects of the survivor's own clips only for the ultimate and the emote (not every shot)
  const m = makeKitModel('c_' + id, { skin: costume || 0, shadows: true, events: (clip) => clip === 'ult' || clip === 'emote' });
  m.inner.scale.setScalar((def?.height || 2.2) / m.h0);
  const env = kitEnvMap(m.boss?.theme, opts.renderer);
  m.group.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = true;
    for (const mt of Array.isArray(o.material) ? o.material : [o.material]) {
      if (!env || !mt?.isMeshStandardMaterial || mt.userData.kitEnv) continue;
      mt.userData.kitEnv = true;
      mt.envMap = env;
      mt.envMapIntensity = (mt.envMapIntensity ?? 1) * 0.75; // the viewer's scene.environmentIntensity
      mt.needsUpdate = true;
    }
  });
  const R = m.rig;
  // (the skins' animated surfaces — flowing lava, sparkle, stars, neon, ghost — are the kit's own shaders)
  const anim = new KitCharAnimator(m.anim);
  const dummy = () => new THREE.Object3D();
  const muzzle = R.j.mzR || R.j.mz || R.j.mzB || R.j.tipW || R.j.hdR || null;
  const muzzleL = R.j.mzL || R.j.hdL || null;
  // the skin lives in the model itself (surface, attachments, aura, emote clip)
  const skin = { emote: 'emote', kit: true, update() {}, onAttack() {}, onEmote() {} };
  const rig = {
    body: dummy(), head: dummy(), armL: dummy(), armR: dummy(), legL: dummy(), legR: dummy(),
    handR: R.j.hdR || dummy(), handL: R.j.hdL || R.j.hdR || dummy(), anim, muzzle, muzzleL, skin,
  };
  return { root: m.group, rig, glb: true, kit: true };
}
