// Animated world props built in Blender (tools/blender/props.py -> assets/models/game/props/*.glb):
// the stage portal, charge pillars, shrines, Moai, magnet statues and jump pads.
// Each GLB carries looping animation clips (rune stones orbiting, crystals spinning, emblems
// bobbing…). They're loaded at boot; models.js uses them when ready and falls back to its
// built-in shapes otherwise.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const NAMES = ['portal', 'pillar', 'shrine_heal', 'shrine_combat', 'shrine_boss', 'moai', 'magnet', 'jumppad'];
const lib = {};

export function preloadProps() {
  const loader = new GLTFLoader();
  return Promise.all(NAMES.map((n) => loader.loadAsync(`assets/models/game/props/${n}.glb`).then((g) => {
    lib[n] = { scene: g.scene, clips: g.animations };
  }).catch((e) => console.warn('[props] could not load', n, e?.message))));
}

export const hasProp = (name) => !!lib[name];

/**
 * A new instance of a prop: { group, mixer, nodes }. Materials are cloned per instance (so a
 * pillar's crystal can change colour on its own); every clip loops from a random phase.
 */
export function propClone(name) {
  const t = lib[name];
  if (!t) return null;
  const group = t.scene.clone(true);
  const mats = new Map();
  const nodes = {};
  group.traverse((o) => {
    if (o.name) nodes[o.name] ||= o;
    if (!o.isMesh) return;
    o.castShadow = true;
    o.receiveShadow = true;
    const conv = (m) => {
      if (!mats.has(m)) mats.set(m, m.clone());
      return mats.get(m);
    };
    o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material);
  });
  const mixer = new THREE.AnimationMixer(group);
  const phase = Math.random() * 4;
  for (const c of t.clips) {
    const a = mixer.clipAction(c);
    a.play();
  }
  mixer.update(phase);
  return { group, mixer, nodes };
}

/** All materials (of a node and its children) whose name starts with `prefix`. */
export function propMaterials(node, prefix) {
  const out = new Set();
  node?.traverse((o) => {
    if (!o.isMesh) return;
    for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m.name.startsWith(prefix)) out.add(m);
  });
  return [...out];
}
