// The Blender-made environment set (tools/blender/env.py -> assets/models/game/env/):
//   env.glb       rocks and stone, plants and ground cover (instanced by the world as stage decoration)
//   sky.glb       sun, moon, star field, clouds and a ringed planet (sky decoration per stage)
//   lootbeam.glb  the light beam that stands on every dropped item
// Meshes carry vertex colours; the material is chosen here from the Blender material name.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MAT, addSway, litMaterial, windUniform } from './models.js';
import { addTriplanar } from './stone.js';

const D = 'assets/models/game/env/';
const env = new Map(); // name -> { parts:[{geometry, matName, castShadow}], height, width }
let skyParts = null; // name -> Object3D
let beamGeo = null; // name -> BufferGeometry

export function envReady() {
  return env.size > 0;
}
export function getEnvModel(name) {
  return env.get(name) || null;
}

/** Load the three files; never rejects (the game falls back to its procedural looks). */
export async function preloadEnv() {
  const loader = new GLTFLoader();
  const load = (f) => loader.loadAsync(D + f).catch((e) => { console.warn('[env] failed', f, e?.message); return null; });
  const [e, s, b] = await Promise.all([load('env.glb'), load('sky.glb'), load('lootbeam.glb')]);
  if (e) for (const o of e.scene.children) env.set(o.name, toParts(o));
  if (s) {
    skyParts = {};
    for (const o of s.scene.children) skyParts[o.name] = o;
  }
  if (b) {
    beamGeo = {};
    for (const o of b.scene.children) if (o.isMesh) beamGeo[o.name] = o.geometry;
  }
}

const NO_SHADOW = /Grass|Moss|Flowers|Pebbles|Fern|StarLily|GlowShroom|Mushrooms|Slab|Reeds/;
function toParts(root) {
  root.updateMatrixWorld(true);
  const parts = [];
  const box = new THREE.Box3();
  root.traverse((o) => {
    if (!o.isMesh) return;
    const geo = o.geometry.clone();
    geo.applyMatrix4(o.matrixWorld);
    for (const k of Object.keys(geo.attributes)) if (!['position', 'normal', 'color'].includes(k)) geo.deleteAttribute(k);
    geo.computeBoundingSphere();
    geo.computeBoundingBox();
    box.union(geo.boundingBox);
    parts.push({ geometry: geo, matName: o.material.name || 'env', castShadow: !NO_SHADOW.test(root.name) });
  });
  const size = box.getSize(new THREE.Vector3());
  return { parts, height: size.y, width: Math.max(size.x, size.z), env: true };
}

/** Lights the surface by its own (vertex x instance) colour: glowing caps, crystals, magma. */
function selfLit(m, k) {
  const prev = m.onBeforeCompile;
  m.onBeforeCompile = (shader, r) => {
    if (prev) prev(shader, r);
    shader.fragmentShader = shader.fragmentShader.replace(
      '#include <emissivemap_fragment>',
      `#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * ${k.toFixed(2)};`
    );
  };
  const prevKey = m.customProgramCacheKey?.bind(m);
  m.customProgramCacheKey = () => (prevKey ? prevKey() : '') + 'selflit' + k;
  return m;
}

const matCache = new Map();
/** Material for a Blender material name (`rock` gets the stage's rock texture as a detail layer). */
export function envMaterial(name, rockTex = 'rock') {
  const key = name + ':' + (name === 'rock' ? rockTex : '') + (MAT.high ? 'H' : 'L');
  if (matCache.has(key)) return matCache.get(key);
  let m;
  switch (name) {
    case 'rock':
      m = addTriplanar(litMaterial({ vertexColors: true, roughness: 0.95 }), { tex: rockTex, scale: 0.42, strength: 0.8 });
      break;
    case 'leaf':
      m = addSway(litMaterial({ vertexColors: true, roughness: 0.85, side: THREE.DoubleSide }), 0.05);
      break;
    case 'foliage':
      m = addSway(litMaterial({ vertexColors: true, roughness: 0.9 }), 0.025);
      break;
    case 'glow':
      m = selfLit(litMaterial({ vertexColors: true, roughness: 0.6 }), 1.1);
      break;
    case 'crystal':
      m = selfLit(litMaterial({ vertexColors: true, roughness: 0.25, metalness: 0.1 }), 0.4);
      break;
    case 'ice':
      m = selfLit(litMaterial({ vertexColors: true, roughness: 0.15, metalness: 0.15 }), 0.12);
      break;
    default:
      m = litMaterial({ vertexColors: true, roughness: 0.9 });
  }
  m.name = 'env_' + name;
  matCache.set(key, m);
  return m;
}

// ------------------------------------------------------------------ sky decoration
const SKY_MAT = {
  sky: () => new THREE.MeshBasicMaterial({ vertexColors: true, fog: false, side: THREE.DoubleSide }),
  skyadd: () => new THREE.MeshBasicMaterial({ vertexColors: true, fog: false, side: THREE.DoubleSide, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }),
};
function skyMesh(name) {
  const src = skyParts?.[name];
  if (!src) return null;
  const o = src.clone(true);
  o.traverse((m) => {
    if (!m.isMesh) return;
    const add = m.material.name === 'skyadd';
    m.material = SKY_MAT[add ? 'skyadd' : 'sky']();
    // the sun disc and the moon keep their full brightness (no tone mapping) so they outshine their glow
    if (name === 'Sun_Core' || name === 'Moon') m.material.toneMapped = false;
    m.frustumCulled = false;
    m.renderOrder = add ? -8 : -9;
  });
  return o;
}
function tint(o, hex, k = 1) {
  o?.traverse((m) => { if (m.isMesh) m.material.color.set(hex).multiplyScalar(k); });
}

function twinkle(mat) {
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = windUniform;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uTime;')
      .replace(
        '#include <color_vertex>',
        `#include <color_vertex>
        vec3 sq = floor(position * 60.0);
        float ph = fract(sin(dot(sq, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
        vColor.rgb *= 0.55 + 0.45 * sin(uTime * (1.2 + ph * 2.5) + ph * 6.283);`
      );
  };
  mat.customProgramCacheKey = () => 'twinkle';
}

/**
 * Build the sky decoration once (null if sky.glb is missing). Returns a group to parent to the
 * sky dome plus `apply(stage, sunDir)` and `update(dt, camPos)`.
 */
export function buildSkyDecor() {
  if (!skyParts) return null;
  const group = new THREE.Group();
  const sun = new THREE.Group();
  const sunCore = skyMesh('Sun_Core'), sunHalo = skyMesh('Sun_Halo'), sunRays = skyMesh('Sun_Rays');
  for (const o of [sunHalo, sunRays, sunCore]) if (o) sun.add(o);
  const moon = new THREE.Group();
  const moonBody = skyMesh('Moon'), moonHalo = skyMesh('Moon_Halo');
  for (const o of [moonHalo, moonBody]) if (o) moon.add(o);
  const stars = skyMesh('Stars');
  if (stars) {
    stars.traverse((m) => { if (m.isMesh) twinkle(m.material); });
    stars.scale.setScalar(380);
    stars.renderOrder = -9.5;
  }
  const planet = new THREE.Group();
  const pBody = skyMesh('Planet'), pRing = skyMesh('Planet_Ring');
  for (const o of [pBody, pRing]) if (o) planet.add(o);
  const clouds = new THREE.Group();
  const cloudSrc = [1, 2, 3, 4].map((i) => skyMesh('Cloud_' + i)).filter(Boolean);
  group.add(sun, moon, planet, clouds);
  if (stars) group.add(stars);

  const billboards = [sun, moon, planet];
  let raysSpin = 0;
  const api = {
    group,
    /** stage.skyfx: { sun, moon, stars, clouds, planet, cloudTint, moonTint } */
    apply(stage, sunDir) {
      const f = stage.skyfx || { sun: 1, clouds: 10 };
      const dir = sunDir.clone().normalize();
      sun.visible = !!f.sun;
      moon.visible = !!f.moon;
      sun.position.copy(dir).multiplyScalar(330);
      sun.scale.setScalar(13 * (f.sun || 1));
      const sc = new THREE.Color(stage.sun);
      tint(sunCore, new THREE.Color(0xffffff).lerp(sc, 0.3).getHex(), 1.6);
      tint(sunHalo, sc.getHex(), 0.9);
      tint(sunRays, sc.getHex(), 0.8);
      // night skies: the moon hangs where the light comes from
      moon.position.copy(dir).multiplyScalar(330);
      moon.scale.setScalar(15 * (f.moon || 1));
      tint(moonBody, f.moonTint ?? 0xffffff, 1.15);
      tint(moonHalo, f.moonTint ?? 0xc8d8ff, 0.8);
      if (stars) {
        stars.visible = !!f.stars;
        tint(stars, 0xffffff, (f.stars || 0) * 1.4);
      }
      planet.visible = !!f.planet;
      planet.position.set(-0.62, 0.42, -0.66).normalize().multiplyScalar(345);
      planet.scale.setScalar(32);
      // a ring of clouds around the horizon
      clouds.clear();
      const n = f.clouds || 0;
      const ct = new THREE.Color(f.cloudTint ?? 0xffffff);
      let seed = 7;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
      for (let i = 0; i < n && cloudSrc.length; i++) {
        const c = cloudSrc[i % cloudSrc.length].clone(true);
        c.traverse((m) => { if (m.isMesh) { m.material = m.material.clone(); m.material.color.copy(ct); } });
        const a = (i / n) * Math.PI * 2 + rnd() * 0.5;
        const d = 240 + rnd() * 70;
        c.position.set(Math.cos(a) * d, 50 + rnd() * 70, Math.sin(a) * d);
        c.rotation.y = -a + Math.PI / 2 + (rnd() - 0.5) * 0.6;
        c.scale.set(18 + rnd() * 12, 12 + rnd() * 8, 18 + rnd() * 12);
        clouds.add(c);
      }
      return !!(f.sun || f.moon);
    },
    update(dt, camPos) {
      for (const b of billboards) if (b.visible) b.lookAt(camPos);
      raysSpin += dt * 0.05;
      if (sunRays) sunRays.rotation.z = raysSpin;
      if (pRing) pRing.rotation.z += dt * 0.01;
      clouds.rotation.y += dt * 0.004;
      if (stars) stars.rotation.y += dt * 0.002;
    },
  };
  return api;
}

// ------------------------------------------------------------------ item light beams
const BEAM_VERT = /* glsl */ `
  varying vec2 vUv; varying vec3 vN; varying vec3 vV;
  void main() {
    vUv = uv;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vN = normalize(normalMatrix * normal);
    vV = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv;
  }`;
const BEAM_FRAG = /* glsl */ `
  uniform vec3 uColor; uniform float uTime; uniform float uAlpha; uniform float uMode;
  varying vec2 vUv; varying vec3 vN; varying vec3 vV;
  void main() {
    // NaN-safe: never take a power of a negative number (real GPUs return NaN, bloom turns it into a black square)
    float v = clamp(vUv.y, 0.0, 1.0), a;
    if (uMode < 0.5) {            // core column: bright middle, soft edges, light rising up
      float face = clamp(abs(dot(normalize(vN), normalize(vV))), 0.0, 1.0);
      float fade = pow(max(1.0 - v, 0.0), 1.7) * smoothstep(0.0, 0.05, v);
      float flow = 0.6 + 0.4 * sin(v * 38.0 - uTime * 5.0 + vUv.x * 12.566);
      a = pow(face, 1.6) * fade * flow;
    } else if (uMode < 1.5) {     // spiral ribbons
      a = pow(max(1.0 - v, 0.0), 1.3) * (0.55 + 0.45 * sin(v * 22.0 - uTime * 7.0));
    } else {                      // rune circle on the ground
      a = 0.75 + 0.25 * sin(uTime * 3.0 + vUv.x * 6.283 * 3.0);
    }
    a = clamp(a * uAlpha, 0.0, 4.0);
    gl_FragColor = vec4(uColor * a, min(a, 1.0));
  }`;
function beamMat(color, mode, alpha) {
  return new THREE.ShaderMaterial({
    uniforms: { uColor: { value: new THREE.Color(color) }, uTime: windUniform, uAlpha: { value: alpha }, uMode: { value: mode } },
    vertexShader: BEAM_VERT, fragmentShader: BEAM_FRAG,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  });
}

const BEAM_TIER = {
  common: { h: 3.5, r: 0.22, a: 0.55, spiral: false, rune: false },
  rare: { h: 9, r: 0.28, a: 0.8, spiral: false, rune: true },
  epic: { h: 13, r: 0.32, a: 0.95, spiral: true, rune: true },
  legendary: { h: 18, r: 0.38, a: 1.1, spiral: true, rune: true },
  mythic: { h: 22, r: 0.42, a: 1.2, spiral: true, rune: true },
};
/** A light beam for an item of `rarity` (null without lootbeam.glb). Stands on y = 0. */
export function lootBeam(rarity, color) {
  if (!beamGeo) return null;
  const T = BEAM_TIER[rarity] || BEAM_TIER.common;
  const g = new THREE.Group();
  const core = new THREE.Mesh(beamGeo.Beam_Core, beamMat(color, 0, T.a));
  core.scale.set(T.r, T.h, T.r);
  core.renderOrder = 6;
  g.add(core);
  if (T.spiral) {
    const sp = new THREE.Mesh(beamGeo.Beam_Spiral, beamMat(color, 1, T.a * 0.8));
    sp.scale.set(T.r * 1.6, T.h * 0.6, T.r * 1.6);
    sp.renderOrder = 6;
    g.add(sp);
    g.userData.spiral = sp;
  }
  if (T.rune) {
    const rn = new THREE.Mesh(beamGeo.Beam_Rune, beamMat(color, 2, T.a * 0.7));
    rn.scale.setScalar(1.25);
    rn.position.y = 0.04;
    rn.renderOrder = 6;
    g.add(rn);
    g.userData.rune = rn;
  }
  for (const m of g.children) m.frustumCulled = false;
  g.userData.tick = (dt) => {
    if (g.userData.spiral) g.userData.spiral.rotation.y += dt * 1.6;
    if (g.userData.rune) g.userData.rune.rotation.y -= dt * 0.5;
  };
  return g;
}
