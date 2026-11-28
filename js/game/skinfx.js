// Survivor skins: every survivor has the same five unlockable skins (character levels 3 / 6 / 10 / 15 / 20).
// A skin is more than a recolour:
//   - an animated surface effect in the material shader (rim glow, frost sparkle, flowing lava
//     cracks, a starry void, a sweeping gold shine)
//   - an aura and footstep particles, attachments (ice crown, flame wisps, void ring, crown + halo)
//   - its own attack flourish at the weapon
//   - its own emote (animated in Blender: tools/blender/survivors.py), played on the select screen
//     and when you stand idle in a run, with effects synced to the animation
import * as THREE from 'three';
import { windUniform } from './models.js';
import { particles, ring } from './fx.js';
import { G } from '../core/state.js';

/** Per skin index (0 = Classic). Colours are linear-ish hex for the shader / particles. */
export const SKIN_FX = [
  { key: 'classic', emote: 'wave', desc: 'The original look. Emote: a friendly wave.' },
  { key: 'rival', emote: 'taunt', shader: 'rim', col: 0xff3a5a, trail: 0xff3a5a,
    desc: 'Opposite colours with a glowing crimson outline and speed streaks when you sprint. Emote: "come at me".' },
  { key: 'arctic', emote: 'frost', shader: 'frost', col: 0x9fe6ff, aura: 0xdff6ff, step: 0xcff2ff, attack: 0xa8ecff, attach: 'icecrown',
    desc: 'Frosted white with glinting ice crystals, an ice crown, drifting snow and frosty footsteps. Emote: shiver, then breathe out a frost cloud.' },
  { key: 'inferno', emote: 'power', shader: 'lava', col: 0xff5a10, aura: 0xff7a22, step: 0xff6a1a, attack: 0xffa040, attach: 'flames',
    desc: 'Charred armour split by flowing lava, rising embers, burning footprints and fiery attacks. Emote: power up and erupt in flames.' },
  { key: 'shadow', emote: 'vanish', shader: 'void', col: 0xa45cff, aura: 0x3a1a5a, step: 0x6a3aa8, attack: 0xc080ff, attach: 'voidring',
    desc: 'A body of starry void with a violet outline, trailing smoke and a ring of orbiting shadow orbs. Emote: spin, sink into the shadows, rise again.' },
  { key: 'golden', emote: 'victory', shader: 'gold', col: 0xffc840, aura: 0xffe27a, step: 0xffd24a, attack: 0xffe27a, attach: 'royal',
    desc: 'Polished gold with a sweeping shine, a crown and a turning halo, glittering sparkles everywhere. Emote: a triumphant fist to the sky.' },
];

// ------------------------------------------------------------------ material shader effects
const NOISE = /* glsl */ `
  float skHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float skNoise(vec3 x) {
    vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(skHash(i), skHash(i + vec3(1,0,0)), f.x), mix(skHash(i + vec3(0,1,0)), skHash(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(skHash(i + vec3(0,0,1)), skHash(i + vec3(1,0,1)), f.x), mix(skHash(i + vec3(0,1,1)), skHash(i + vec3(1,1,1)), f.x), f.y), f.z);
  }`;
const EFFECT = {
  // crimson fresnel outline, softly pulsing
  rim: `float fr = pow(max(1.0 - abs(dot(normal, normalize(vViewPosition))), 0.0), 2.4);
        totalEmissiveRadiance += uSkCol * fr * (1.1 + 0.3 * sin(uTime * 3.0));`,
  // ice: cold rim + glinting crystal specks that twinkle
  frost: `float fr = pow(max(1.0 - abs(dot(normal, normalize(vViewPosition))), 0.0), 2.0);
          vec3 cell = floor(vSkPos * 38.0);
          float h = skHash(cell);
          float glint = step(0.93, h) * pow(max(0.0, sin(uTime * (2.0 + h * 5.0) + h * 40.0)), 8.0);
          totalEmissiveRadiance += uSkCol * (fr * 0.75 + glint * 2.2);`,
  // lava: bright cracks flowing upward through the charred surface
  lava: `float n = skNoise(vSkPos * 5.0 + vec3(0.0, -uTime * 0.7, uTime * 0.2)) * 0.65 + skNoise(vSkPos * 11.0 - vec3(0.0, uTime * 1.3, 0.0)) * 0.35;
         float crack = 1.0 - smoothstep(0.0, 0.045, abs(n - 0.5));
         float fr = pow(max(1.0 - abs(dot(normal, normalize(vViewPosition))), 0.0), 3.0);
         diffuseColor.rgb *= 1.0 - crack * 0.6;
         totalEmissiveRadiance += uSkCol * (crack * (1.6 + 0.6 * sin(uTime * 4.0 + vSkPos.y * 6.0)) + fr * 0.5);`,
  // void: violet outline, slow nebula bands and twinkling stars inside the body
  void: `float fr = pow(max(1.0 - abs(dot(normal, normalize(vViewPosition))), 0.0), 2.2);
         vec3 sp = vSkPos * 22.0 + vec3(uTime * 0.6, 0.0, 0.0);
         float h = skHash(floor(sp));
         float star = step(0.965, h) * (0.5 + 0.5 * sin(uTime * 3.0 + h * 50.0));
         float neb = skNoise(vSkPos * 3.0 + vec3(0.0, uTime * 0.25, 0.0));
         diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 0.35, 0.6);
         totalEmissiveRadiance += uSkCol * (fr * 1.4 + neb * neb * 0.25) + vec3(star * 1.4);`,
  // gold: a band of shine sweeping up the body
  gold: `float sw = sin(vSkPos.y * 3.2 + vSkPos.x * 1.5 - uTime * 2.6);
         float band = smoothstep(0.86, 1.0, sw);
         float fr = pow(max(1.0 - abs(dot(normal, normalize(vViewPosition))), 0.0), 2.5);
         totalEmissiveRadiance += uSkCol * (band * 1.1 + fr * 0.35);`,
};

/** Add a skin's animated surface effect to a (cloned) survivor material. */
export function addSkinShader(m, skinIdx) {
  const fx = SKIN_FX[skinIdx];
  if (!fx?.shader) return m;
  const prev = m.onBeforeCompile;
  const col = { value: new THREE.Color(fx.col) };
  m.onBeforeCompile = (sh, r) => {
    if (prev) prev(sh, r);
    sh.uniforms.uTime = windUniform;
    sh.uniforms.uSkCol = col;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vSkPos;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvSkPos = position;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vSkPos;\nuniform float uTime;\nuniform vec3 uSkCol;\n' + NOISE)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{\n' + EFFECT[fx.shader] + '\n}');
  };
  const prevKey = m.customProgramCacheKey?.bind(m);
  m.customProgramCacheKey = () => (prevKey ? prevKey() : '') + '|skin' + fx.shader;
  if (fx.shader === 'gold' && m.isMeshStandardMaterial) {
    m.metalness = 0.3; // (no environment map: real metal would read dark)
    m.roughness = Math.min(m.roughness, 0.35);
  }
  return m;
}

// ------------------------------------------------------------------ attachments
function glowMat(color, opacity = 1) {
  return new THREE.MeshBasicMaterial({ color, transparent: opacity < 1, opacity, depthWrite: opacity >= 1, toneMapped: false });
}
function buildAttachment(kind, unit) {
  const g = new THREE.Group();
  const parts = { spin: [], orbit: [], flicker: [] };
  if (kind === 'icecrown') {
    const ice = new THREE.MeshStandardMaterial({ color: 0xcff4ff, emissive: 0x3aa8e0, emissiveIntensity: 0.6, roughness: 0.15, metalness: 0.1 });
    for (let i = 0; i < 7; i++) {
      const a = (i / 7) * Math.PI * 2, h = i % 2 ? 0.16 : 0.26;
      const c = new THREE.Mesh(new THREE.ConeGeometry(0.035, h, 6), ice);
      c.position.set(Math.cos(a) * 0.15, h / 2, Math.sin(a) * 0.15);
      c.rotation.set(Math.sin(a) * 0.25, 0, -Math.cos(a) * 0.25);
      g.add(c);
    }
  } else if (kind === 'flames') {
    // three flickering flame wisps rising off the head
    const m = glowMat(0xff7a22, 0.85);
    m.blending = THREE.AdditiveBlending;
    for (let i = 0; i < 3; i++) {
      const f = new THREE.Mesh(new THREE.ConeGeometry(0.07 - i * 0.012, 0.32 - i * 0.05, 8), m);
      f.position.set((i - 1) * 0.08, 0.14, (i % 2) * -0.05);
      g.add(f);
      parts.flicker.push(f);
    }
  } else if (kind === 'voidring') {
    const ringM = glowMat(0xb46aff, 0.8);
    ringM.blending = THREE.AdditiveBlending;
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.012, 6, 48), ringM);
    r.rotation.x = Math.PI / 2;
    r.position.y = 0.05;
    g.add(r);
    parts.spin.push(r);
    const orbM = new THREE.MeshStandardMaterial({ color: 0x120a20, emissive: 0x7a2aff, emissiveIntensity: 0.9, roughness: 0.3 });
    for (let i = 0; i < 3; i++) {
      const o = new THREE.Mesh(new THREE.SphereGeometry(0.06, 14, 10), orbM);
      g.add(o);
      parts.orbit.push({ o, a: (i / 3) * Math.PI * 2, r: 0.42 });
    }
  } else if (kind === 'royal') {
    const gold = new THREE.MeshStandardMaterial({ color: 0xffcc33, metalness: 0.8, roughness: 0.25, emissive: 0x442200 });
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.17, 0.08, 18, 1, true), gold);
    g.add(band);
    for (let i = 0; i < 5; i++) {
      const a = (i / 5) * Math.PI * 2;
      const c = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.1, 8), gold);
      c.position.set(Math.cos(a) * 0.15, 0.08, Math.sin(a) * 0.15);
      g.add(c);
      const gem = new THREE.Mesh(new THREE.SphereGeometry(0.02, 8, 6), glowMat(i % 2 ? 0xff3a5a : 0x3ad0ff));
      gem.position.set(Math.cos(a) * 0.165, 0.02, Math.sin(a) * 0.165);
      g.add(gem);
    }
    const halo = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.014, 8, 48), glowMat(0xffe27a));
    halo.rotation.x = Math.PI / 2;
    halo.position.y = 0.28;
    g.add(halo);
    parts.spin.push(halo);
  }
  g.scale.setScalar(unit);
  return { g, parts };
}

// ------------------------------------------------------------------ per-model controller
const _v = new THREE.Vector3(), _w = new THREE.Vector3();

/**
 * Attach a skin's effects to a built survivor. `head` is a node at the top of the head,
 * `muzzle()` returns where shots leave the weapon. Returns { update, onAttack, onEmote }.
 */
export function createSkinFx(skinIdx, { root, head, muzzle, height = 2.2 }) {
  const fx = SKIN_FX[skinIdx] || SKIN_FX[0];
  let att = null;
  if (fx.attach && head) {
    att = buildAttachment(fx.attach, height / 2.2);
    head.add(att.g);
  }
  let t = Math.random() * 5, auraT = 0, stepT = 0, breathT = 2, emoteT = -1, emoteFired = {};
  const low = () => G.quality === 'low';
  const at = (y) => root.localToWorld(_v.set((Math.random() - 0.5) * 0.7, y, (Math.random() - 0.5) * 0.7));
  const headPos = () => (head ? head.getWorldPosition(_w) : root.localToWorld(_w.set(0, height, 0)));

  // effects synced to each emote (seconds into the clip)
  const EMOTE_FX = {
    wave: [],
    taunt: [[1.4, () => ring(root.position.clone().setY(root.position.y + 0.1), 2.2, fx.col, 0.5)]],
    frost: [[1.75, () => {
      const p = headPos().clone();
      const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(root.quaternion);
      for (let i = 0; i < 4; i++) particles(p.clone().addScaledVector(fwd, 0.3 + i * 0.25), 0xeaf9ff, 6, 1.5, 1.1, 0.16, -0.5);
      ring(root.position.clone().setY(root.position.y + 0.1), 2.6, fx.col, 0.7);
    }]],
    power: [[0.4, () => particles(at(0.3), fx.aura, 10, 2, 0.6, 0.12, -3)],
      [1.15, () => {
        ring(root.position.clone().setY(root.position.y + 0.1), 3.4, fx.col, 0.6);
        particles(root.localToWorld(_v.set(0, height * 0.5, 0)), 0xffa040, 26, 8, 0.9, 0.15, -4);
        particles(root.localToWorld(_v.set(0, 0.2, 0)), 0xff5a10, 24, 6, 0.7, 0.2, 6);
      }]],
    vanish: [[0.5, () => particles(root.localToWorld(_v.set(0, height * 0.4, 0)), 0x2a1040, 30, 4, 1.0, 0.24, -1)],
      [1.0, () => ring(root.position.clone().setY(root.position.y + 0.1), 2.4, fx.col, 0.8)],
      [1.6, () => particles(root.localToWorld(_v.set(0, height * 0.5, 0)), 0xb46aff, 26, 5, 0.8, 0.15, 0)]],
    victory: [[0.5, () => {
      particles(headPos().clone().setY(headPos().y + 0.5), 0xffe27a, 36, 7, 1.0, 0.14, 5);
      ring(root.position.clone().setY(root.position.y + 0.1), 2.8, fx.col, 0.6);
    }], [1.3, () => particles(headPos().clone().setY(headPos().y + 0.6), 0xffd24a, 14, 4, 0.8, 0.12, 4)],
      [1.75, () => particles(headPos().clone().setY(headPos().y + 0.6), 0xffd24a, 14, 4, 0.8, 0.12, 4)]],
  };

  return {
    fx,
    emote: 'emote_' + fx.emote,
    /** ctx: { moving, speed, grounded, menu } */
    update(dt, ctx = {}) {
      t += dt;
      if (att) {
        for (const s of att.parts.spin) s.rotation.z += dt * 1.2;
        for (const o of att.parts.orbit) {
          o.a += dt * 1.6;
          o.o.position.set(Math.cos(o.a) * o.r, 0.05 + Math.sin(o.a * 2 + t) * 0.05, Math.sin(o.a) * o.r);
        }
        att.parts.flicker.forEach((f, i) => {
          const k = 1 + Math.sin(t * (13 + i * 3) + i) * 0.18;
          f.scale.set(1 / k, k, 1 / k);
        });
      }
      // emote-synced effects
      if (emoteT >= 0) {
        emoteT += dt;
        (EMOTE_FX[fx.emote] || []).forEach(([time, fn], i) => {
          if (!emoteFired[i] && emoteT >= time) { emoteFired[i] = 1; fn(); }
        });
        if (emoteT > 4) emoteT = -1;
      }
      const rate = low() ? 2 : 1;
      auraT -= dt;
      stepT -= dt;
      const moving = ctx.moving, sp = ctx.speed || 0;
      switch (fx.key) {
        case 'rival':
          // speed streaks while sprinting / bunny hopping
          if (sp > 8.5 && auraT <= 0) { auraT = 0.03 * rate; particles(at(height * (0.3 + Math.random() * 0.5)), fx.trail, 1, 0.3, 0.35, 0.2, 0); }
          break;
        case 'arctic':
          if (auraT <= 0) { auraT = 0.16 * rate; particles(at(height * (0.6 + Math.random() * 0.6)), fx.aura, 1, 0.4, 1.6, 0.14, 0.6); }
          breathT -= dt;
          if (breathT <= 0 && !moving) { breathT = 2.6; particles(headPos(), 0xf4fbff, 3, 0.6, 0.9, 0.12, -0.4); }
          if (moving && ctx.grounded && stepT <= 0) { stepT = 0.26 * rate; particles(root.localToWorld(_v.set(0, 0.08, 0)), fx.step, 3, 1.4, 0.5, 0.18, 2); }
          break;
        case 'inferno':
          if (auraT <= 0) { auraT = 0.07 * rate; particles(at(height * (0.15 + Math.random() * 0.7)), Math.random() < 0.3 ? 0xffd27a : fx.aura, 1, 0.6, 1.0, 0.13, -3); }
          if (moving && ctx.grounded && stepT <= 0) { stepT = 0.2 * rate; particles(root.localToWorld(_v.set(0, 0.05, 0)), fx.step, 3, 1.2, 0.45, 0.22, -4); }
          break;
        case 'shadow':
          if (auraT <= 0) { auraT = (moving ? 0.05 : 0.14) * rate; particles(at(height * (0.2 + Math.random() * 0.6)), fx.aura, 1, 0.5, 1.1, 0.2, -0.8); }
          if (moving && ctx.grounded && stepT <= 0) { stepT = 0.24 * rate; particles(root.localToWorld(_v.set(0, 0.05, 0)), fx.step, 2, 0.8, 0.6, 0.16, -0.5); }
          break;
        case 'golden':
          if (auraT <= 0) { auraT = 0.11 * rate; particles(at(height * (0.2 + Math.random() * 0.9)), Math.random() < 0.5 ? 0xffffff : fx.aura, 1, 0.3, 0.8, 0.1, -0.3); }
          if (moving && ctx.grounded && stepT <= 0) { stepT = 0.3 * rate; particles(root.localToWorld(_v.set(0, 0.06, 0)), fx.step, 2, 1.6, 0.45, 0.14, 6); }
          break;
      }
    },
    /** A flourish at the weapon on every (visible) attack. */
    onAttack() {
      if (!fx.attack) return;
      const p = muzzle ? muzzle() : headPos();
      if (!p) return;
      const n = fx.key === 'inferno' ? 6 : fx.key === 'golden' ? 5 : 4;
      particles(p, fx.attack, low() ? Math.ceil(n / 2) : n, fx.key === 'inferno' ? 3 : 2.2, 0.35, fx.key === 'shadow' ? 0.25 : 0.16, fx.key === 'inferno' ? -2 : 0);
    },
    onEmote() {
      emoteT = 0;
      emoteFired = {};
    },
  };
}
