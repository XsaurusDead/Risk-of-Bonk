// Animated skin surfaces for the BossKit survivors.
//
// The BossKit skins describe living surfaces ("flowing lava cracks", "glittering ice", "polished gold
// with sparkles", "glowing circuit lines", "skin of starry sky", "translucent ghost body"); in the kit
// they are still glow textures that only pulse. Here each style gets a small shader layer on the
// survivor's own materials, driven by the world position (so it runs seamlessly over all body parts
// and follows every animation):
//   inferno  - bright waves of lava flow through the cracks, hotter (yellow) at their crest
//   void     - the stars in the skin twinkle, each at its own pace
//   frost    - ice glitter: tiny points flash up all over the frosted surface
//   gold     - a shine sweeps up the body every few seconds, plus sparkles
//   neon     - scan pulses run up through the circuit lines
//   spectral - the ghost body shimmers in waves (opacity + glow) with a cold rim
//   bloom    - a soft pulsing pastel rim
//   rival    - a pulsing red rim
// All formulas are NaN-safe (no pow of negative numbers).
import * as THREE from 'three';

const HEAD = `
uniform float uKitT;
uniform vec3 uKitO;
uniform float uKitH;
uniform vec3 uKitC;
varying vec3 vKitPos;
float kitHash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
// round glitter points: cells of a 3D grid, lit where the surface passes near a cell's centre
float kitGlitter(vec3 p, float n, float speed, float sharp) {
  vec3 q = p * n;
  float h = kitHash(floor(q));
  float d = length(fract(q) - 0.5);
  return pow(max(0.0, sin(uKitT * speed * (1.0 + h) + h * 60.0)), sharp) * smoothstep(0.32, 0.0, d);
}
float kitRim(vec3 n) { return pow(clamp(1.0 - abs(dot(normalize(n), normalize(vViewPosition))), 0.0, 1.0), 2.5); }
`;

const FX = {
  inferno: { needs: (m) => !!m.emissiveMap, code: `
    vec3 kp = (vKitPos - uKitO) / uKitH;
    float f1 = sin(kp.y * 9.0 - uKitT * 2.4 + sin(kp.x * 7.0 + uKitT * 0.9) * 1.6 + kp.z * 5.0);
    float f2 = sin(kp.x * 11.0 + kp.z * 8.0 + uKitT * 1.7);
    float crest = 0.5 + 0.5 * f1;
    totalEmissiveRadiance *= 0.4 + 1.1 * crest * crest + 0.25 * (0.5 + 0.5 * f2);
    totalEmissiveRadiance += totalEmissiveRadiance * vec3(0.3, 0.45, 0.12) * crest * crest;` },
  void: { needs: (m) => !!m.emissiveMap, code: `
    vec3 q = vKitPos * 9.0;
    float tw = 0.5 + 0.5 * sin(q.x * 3.7 + uKitT * 2.1) * sin(q.y * 4.1 - uKitT * 1.7) * sin(q.z * 2.9 + uKitT * 1.3) * 2.0;
    tw = clamp(tw, 0.0, 1.0);
    totalEmissiveRadiance *= 0.35 + 1.3 * tw * tw;
    totalEmissiveRadiance += uKitC * kitGlitter(vKitPos, 11.0, 1.5, 10.0) * 0.8;` },
  frost: { needs: (m) => m.isMeshStandardMaterial, code: `
    float tw = kitGlitter(vKitPos, 12.0, 2.0, 10.0);
    totalEmissiveRadiance = totalEmissiveRadiance * (1.0 + tw * 4.0) + vec3(0.7, 0.9, 1.0) * tw * 0.9;
    totalEmissiveRadiance += uKitC * kitRim(normal) * 0.18;` },
  gold: { needs: (m) => m.isMeshStandardMaterial && m.metalness > 0.4, code: `
    vec3 kp = (vKitPos - uKitO) / uKitH;
    float sweep = kp.y + kp.x * 0.35 - (mod(uKitT * 0.55, 1.9) - 0.4);
    float band = exp(-sweep * sweep * 80.0);
    float tw = kitGlitter(vKitPos, 12.0, 2.5, 10.0);
    totalEmissiveRadiance += vec3(1.0, 0.86, 0.5) * (band * 0.55 + tw * 1.4);` },
  neon: { needs: (m) => !!m.emissiveMap, code: `
    vec3 kp = (vKitPos - uKitO) / uKitH;
    float sc = 0.5 + 0.5 * sin(kp.y * 14.0 - uKitT * 5.0);
    float flick = 0.92 + 0.08 * sin(uKitT * 37.0);
    totalEmissiveRadiance *= (0.5 + 1.7 * pow(sc, 6.0)) * flick;` },
  spectral: { needs: (m) => m.isMeshStandardMaterial, code: `
    vec3 kp = (vKitPos - uKitO) / uKitH;
    float w = 0.5 + 0.5 * sin(kp.y * 10.0 - uKitT * 2.5 + sin(kp.x * 6.0 + uKitT) * 0.8);
    diffuseColor.a *= 0.72 + 0.4 * w;
    totalEmissiveRadiance *= 0.7 + 0.8 * w;
    totalEmissiveRadiance += uKitC * kitRim(normal) * (0.45 + 0.35 * w);` },
  bloom: { needs: (m) => m.isMeshStandardMaterial, code: `
    totalEmissiveRadiance += uKitC * kitRim(normal) * (0.22 + 0.16 * sin(uKitT * 2.0));` },
  rival: { needs: (m) => m.isMeshStandardMaterial, code: `
    totalEmissiveRadiance += uKitC * kitRim(normal) * (0.2 + 0.3 * max(0.0, sin(uKitT * 4.0)));` },
};

const COLORS = { inferno: 0xff7a20, void: 0xc08aff, frost: 0x8ae8ff, gold: 0xffe08a, neon: 0x2affe8, spectral: 0x9affe8, bloom: 0xff9ad0, rival: 0xff2a3a };

/**
 * Adds the style's animated surface to every fitting material under `root`. Returns the uniforms to
 * drive each frame with `updateKitSkinFx(fx, dt, root)`, or null for styles without one (classic).
 */
export function addKitSkinFx(root, style, height) {
  const fx = FX[style];
  if (!fx) return null;
  const u = {
    uKitT: { value: Math.random() * 10 },
    uKitO: { value: new THREE.Vector3() },
    uKitH: { value: Math.max(0.5, height || 2.2) },
    uKitC: { value: new THREE.Color(COLORS[style] || 0xffffff) },
  };
  let n = 0;
  root.traverse((o) => {
    if (!o.isMesh || o.userData.noOutline) return;
    for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
      if (!m || m.userData.kitFx || !fx.needs(m)) continue;
      m.userData.kitFx = style;
      const prev = m.onBeforeCompile;
      m.onBeforeCompile = (sh, r) => {
        prev?.call(m, sh, r);
        Object.assign(sh.uniforms, u);
        sh.vertexShader = 'varying vec3 vKitPos;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  vKitPos = (modelMatrix * vec4(transformed, 1.0)).xyz;');
        // (the helpers go right before main(): they use three.js's own varyings)
        sh.fragmentShader = sh.fragmentShader.replace('void main() {', HEAD + 'void main() {').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + fx.code);
      };
      const key = m.customProgramCacheKey?.bind(m);
      m.customProgramCacheKey = () => (key ? key() : '') + '|kitfx:' + style;
      m.needsUpdate = true;
      n++;
    }
  });
  return n ? u : null;
}

/** Advance the surface animation and follow the model (call once per frame). */
export function updateKitSkinFx(u, dt, root) {
  if (!u) return;
  u.uKitT.value += dt;
  root.getWorldPosition(u.uKitO.value);
}
