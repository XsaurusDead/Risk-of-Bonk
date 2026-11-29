// Animated GLB models for enemies / bosses (assets/models/game/*.glb).
//
// spawnEnemy() is synchronous, so models are loaded ahead of time (stage start preloads the
// stage boss). If a model isn't ready yet, the enemy falls back to its procedural model.
import * as THREE from 'three';
import { G } from '../core/state.js';
import { buildKitModel, prewarmKit, KIT_IDS } from './bosskit.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { posedBox } from './charmodels.js';

const D = 'assets/models/game/';

/**
 * height: model height in metres (matches the enemy's `height` so hitboxes/HP bars line up)
 * anims: game state -> clip name. `speed` scales a clip's playback.
 */
export const ENEMY_MODELS = {
  blackhorn: {
    url: D + 'blackhorn.glb', height: 6.5,
    anims: { idle: 'idle', walk: 'walk', run: 'run', roar: 'roar', leap: 'leap', crouch: 'crouch' },
    speed: { run: 1.15, walk: 1.1 },
    // boss pattern -> clip. `impact`: seconds into the clip where the hit lands; `fit` stretches
    // the clip over the whole wind-up, otherwise it starts so the impact lines up
    patterns: {
      slam: { anim: 'leap', impact: 2.2, fit: true },
      charge: { windup: 'idle', windupTs: 2.5, windupUntil: 0.8, anim: 'run', ts: 1.8, loop: true },
      default: { anim: 'roar', ts: 1.1 },
    },
    runAbove: 6.5,
  },
  // RAVENHIDE - Retro PSX Werewolf (assets/models/Enemies)
  ravenhide: {
    url: D + 'ravenhide.glb', height: 4.6,
    anims: {
      idle: 'idle werewolf', walk: 'walk werewolf', run: 'run cuadruped werewolf.002', roar: 'roar werewolf', leap: 'front attack werewolf.001',
      slash: 'SLASH attack werewolf.002', death: 'death werewolf.002', hit: 'hit reaction werewolf.001', crouch: 'walk cuadruped werewolf.001',
    },
    speed: { run: 1.0, walk: 1.2 },
    patterns: {
      slam: { windup: 'roar', windupTs: 1.6, anim: 'leap', impact: 0.45 },
      swipe: { anim: 'slash', impact: 0.5 },
      charge: { windup: 'roar', windupTs: 2, windupUntil: 0.8, anim: 'run', ts: 1.5, loop: true },
      default: { anim: 'roar', ts: 1.1 },
    },
    runAbove: 5,
  },
};

// ---- every enemy and boss, modelled in Blender (tools/blender/enemies.py -> assets/models/game/enemies/)
const BLENDER_ENEMIES = [
  'slime', 'snow_slime', 'goblin_archer', 'ice_imp', 'fire_imp', 'shroom_shaman', 'sporeling', 'bone_warrior', 'frost_skeleton', 'shadow_skeleton',
  'void_reaver', 'null_shade', 'yeti', 'stone_golem', 'obsidian_brute', 'cactus_spitter', 'pumpkin_creeper', 'dune_ram', 'magma_hound', 'scarab',
  'glow_beetle', 'wisp', 'frost_wisp', 'ember_wisp', 'eye_stalker', 'void_bomber', 'storm_cloud', 'cave_bat', 'reef_lurker', 'cave_lurker',
  'ice_lurker', 'sand_wurm', 'cursed_spirit', 'reaper',
];
const BLENDER_BOSSES = ['stone_colossus', 'scorpion_king', 'frost_titan', 'spore_mother', 'inferno_drake', 'void_herald', 'apex_sovereign'];
for (const id of BLENDER_ENEMIES) {
  ENEMY_MODELS[id] = {
    url: D + 'enemies/' + id + '.glb', blender: true,
    anims: { idle: 'idle', walk: 'walk', run: 'run', attack: 'attack', death: 'death' },
    patterns: { default: { anim: 'attack', ts: 1.3 } },
  };
}
for (const id of BLENDER_BOSSES) {
  ENEMY_MODELS[id] = {
    url: D + 'enemies/' + id + '.glb', blender: true, boss: true,
    anims: { idle: 'idle', walk: 'walk', run: 'run', attack: 'attack', death: 'death', roar: 'roar', leap: 'leap', crouch: 'crouch', spin: 'spin' },
    speed: { run: 1.1 },
    patterns: {
      slam: { windup: 'crouch', windupTs: 1, anim: 'leap', impact: 0.7 },
      swipe: { anim: 'attack', impact: 0.27 },
      charge: { windup: 'roar', windupTs: 2, windupUntil: 0.8, anim: 'run', ts: 1.5, loop: true },
      spin: { anim: 'spin', ts: 1.4, loop: true },
      default: { anim: 'roar', ts: 1.1 },
    },
    runAbove: 6,
  };
}

// ---- the procedural BossKit bosses (js/game/bosskit.js): built in code, nothing to download
// regular enemies (e_<stage>_<id>) and the Overtime Deathbringer are "baked": one skinned mesh per
// enemy (2-3 draw calls), cloned from a per-type template; bosses / champions keep full detail
for (const id of KIT_IDS) {
  const regular = id.startsWith('e_') || id === 'deathbringer';
  ENEMY_MODELS['kit:' + id] = { kit: id, boss: !regular, bake: regular, detail: id === 'deathbringer' ? 0.55 : undefined };
}
const ELITE_AFFIX = { blazing: 'blazing', glacial: 'glacial', overloading: 'overload', vampiric: 'vampiric' };
const kitOpts = (def, o = {}) => ({
  bake: !!def.bake, detail: def.detail, shadows: !def.bake, quality: G.quality,
  elite: !!o.elite, affix: o.elite ? ELITE_AFFIX[o.elite] : undefined, boss: !!def.boss,
});

const templates = {};
const loading = {};
const loader = new GLTFLoader();

export function loadEnemyModel(key) {
  const def = ENEMY_MODELS[key];
  if (!def) return Promise.resolve(false);
  if (def.kit) {
    prewarmKit(def.kit, kitOpts(def)); // build one ahead of time so the spawn doesn't hitch
    return Promise.resolve(true);
  }
  if (templates[key]) return Promise.resolve(true);
  loading[key] ||= loader.loadAsync(def.url).then((g) => {
    const box = posedBox(g.scene, g.animations.find((c) => c.name === def.anims.idle));
    templates[key] = { scene: g.scene, clips: g.animations, height: box.max.y - box.min.y, minY: box.min.y };
    return true;
  }).catch((e) => {
    console.warn('[enemymodels] could not load', def.url, e?.message);
    return false;
  });
  return loading[key];
}

export const hasEnemyModel = (key) => !!templates[key] || !!ENEMY_MODELS[key]?.kit;

/**
 * A fresh animated instance: { group, mat, anim }. The group's origin is at the feet and
 * it's `height` metres tall (before the enemy's own scale).
 */
/** Prebuild a stage enemy's elite forms in idle time (one per affix). */
export function prewarmElites(key) {
  const def = ENEMY_MODELS[key];
  if (!def?.kit || !def.bake) return;
  for (const e of Object.keys(ELITE_AFFIX)) prewarmKit(def.kit, kitOpts(def, { elite: e }));
}

export function buildEnemyModel(key, height, opts = {}) {
  if (ENEMY_MODELS[key]?.kit) return buildKitModel(ENEMY_MODELS[key].kit, height, kitOpts(ENEMY_MODELS[key], opts));
  const def = ENEMY_MODELS[key], t = templates[key];
  if (!def || !t) return null;
  const inner = cloneSkinned(t.scene);
  const k = (height || def.height) / t.height;
  inner.scale.setScalar(k);
  inner.position.y = -t.minY * k;
  // one material per instance so hit flashes / elite tints don't leak to other copies.
  // Blender enemies: the vertex-coloured "body" gets the per-instance copy; the emissive "glow"
  // material stays shared (it never flashes), so each enemy is at most two draw calls.
  let mat = null;
  inner.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = !def.blender || !!def.boss;
    const srcs = Array.isArray(o.material) ? o.material : [o.material];
    const conv = (src) => {
      if (def.blender && src.name === 'glow') return src;
      mat ||= src.clone();
      if (!mat.emissive) mat.emissive = new THREE.Color(0);
      return mat;
    };
    o.material = Array.isArray(o.material) ? srcs.map(conv) : conv(srcs[0]);
    if (def.blender && o.isSkinnedMesh) {
      // cull off-screen enemies: bounds from the posed mesh, padded for the animations
      o.frustumCulled = true;
      o.userData.padBounds = true;
    } else o.frustumCulled = false; // skinned: the bind-pose bounds don't follow the animation
  });
  const group = new THREE.Group();
  group.add(inner);
  const mixer = new THREE.AnimationMixer(inner);
  const actions = {};
  for (const [state, name] of Object.entries(def.anims)) {
    const clip = t.clips.find((c) => c.name === name);
    if (clip) actions[state] = mixer.clipAction(clip);
    else console.warn('[enemymodels]', key, 'has no clip', name);
  }
  // an all-glow model (no body part) still needs a material for flashes / tints
  mat ||= new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0x000000 });
  if (def.blender) {
    // posed bounds for culling (idle pose), padded so swings / leaps stay inside
    mixer.update(0);
    inner.updateMatrixWorld(true);
    inner.traverse((o) => {
      if (!o.userData.padBounds) return;
      o.computeBoundingSphere();
      o.boundingSphere.radius *= 1.7;
    });
  }
  return { group, mat, anim: { mixer, actions, cur: null, speed: def.speed || {}, cfg: def } };
}

/** Cross-fade to `state` (no-op if it's already playing). `once` plays it a single time. */
// game states a kit boss has no own clip for
const KIT_ALIAS = { run: 'walk', roar: 'special', leap: 'special', crouch: 'idle', spin: 'attack' };
export function playAnim(anim, state, { fade = 0.2, timeScale = 1, once = false, restart = false } = {}) {
  if (anim.kit) {
    const has = (n) => anim.actions[n];
    const name = has(state) ? state : has(KIT_ALIAS[state]) ? KIT_ALIAS[state] : 'idle';
    anim.kit.play(name, { fade, timeScale: timeScale * (state === 'run' ? 1.6 : 1), once, restart });
    return;
  }
  const a = anim.actions[state] || anim.actions.idle;
  if (!a) return;
  a.timeScale = timeScale * (anim.speed[state] || 1);
  if (anim.cur === a && !restart) return;
  a.reset();
  a.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity);
  a.clampWhenFinished = once;
  a.enabled = true;
  if (anim.cur && anim.cur !== a) a.crossFadeFrom(anim.cur, fade, false);
  a.play();
  anim.cur = a;
}
