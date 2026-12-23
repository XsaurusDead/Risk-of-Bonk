// Aus v2/js/staebe.js und haende.js übernommen (doku16.py), damit die Modelle hier so leuchten wie im Spiel
const ansicht = (() => {
// Kachelbares Rauschen für Flammen, Wasser- und Lichtbänder
let RAUSCH = null;
function rauschen() {
  if (RAUSCH) return RAUSCH; const N = 64, d = new Uint8Array(N * N * 4), g = (s, f) => { const r = []; let q = s; for (let i = 0; i < f * f; i++) { q = (q * 16807) % 2147483647; r.push(q / 2147483647); } return (x, y) => { x *= f; y *= f; const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v), k = (m, n) => r[(m % f) + (n % f) * f]; return (k(i, j) * (1 - a) + k(i + 1, j) * a) * (1 - b) + (k(i, j + 1) * (1 - a) + k(i + 1, j + 1) * a) * b; }; };
  const L = [[4, 8, 16], [8, 16, 32]].map((q, c) => q.map((f, i) => g(17 + c * 91 + i * 7, f)));
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const w = L.map(q => q.reduce((s, f, i) => s + f(x / N, y / N) * [.55, .3, .15][i], 0)); d.set([w[0] * 255, w[1] * 255, 0, 255], (y * N + x) * 4); }
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; t.userData.shared = true; return RAUSCH = t;
}

// Umgebung für den Glanz: Himmel, Horizontstreifen und zwei Lichter, damit Gold und Steine blitzen, wenn sich der Stab bewegt
const UMWELT = `float umwelt(vec3 r){ float h = 0.10 + smoothstep(-0.30, 0.06, r.y) * 0.30 + smoothstep(0.30, 0.95, r.y) * 0.30; h += smoothstep(0.10, 0.20, r.y) * smoothstep(0.58, 0.34, r.y) * 0.95; h -= smoothstep(0.03, -0.05, r.y) * smoothstep(-0.34, -0.12, r.y) * 0.22; h += 0.22 * smoothstep(0.55, 0.75, sin(atan(r.z, r.x) * 3.0)) * smoothstep(-0.1, 0.2, r.y) * smoothstep(0.8, 0.4, r.y);
  return max(0.03, h) + 2.6 * pow(max(0.0, dot(r, vec3(0.50, 0.62, 0.604))), 54.0) + 1.4 * pow(max(0.0, dot(r, vec3(-0.75, 0.35, -0.561))), 26.0); }\n`;
// Fläche und Leuchtendes in einem Netz. Deckung der Eckfarbe: 1 … 0.5 = matt … Metall, 0.25 = leuchtet
function flaeche(map, normalMap, u) {
  const m = new THREE.MeshLambertMaterial({ map, normalMap, vertexColors: true, name: 'Stab' }); if (normalMap) m.normalScale.set(0.9, 0.9);
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vHoch;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvHoch = position.y;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying float vHoch; uniform float zeit, uLade, uStoss, uMisch, uWelle; uniform vec3 uFarbe, uGrund;\n${UMWELT}`).replace('#include <opaque_fragment>', `
      { float a = vColor.a, leu = step(a, 0.36), gla = (1.0 - leu) * clamp((1.0 - a) * 2.0, 0.0, 1.0); vec3 V = normalize(vViewPosition), alb = diffuseColor.rgb, R = inverseTransformDirection(reflect(-V, normal), viewMatrix); float nv = clamp(dot(normal, V), 0.0, 1.0), fr = pow(1.0 - nv, 3.0), env = umwelt(R);
        float licht = clamp(dot(reflectedLight.directDiffuse + reflectedLight.indirectDiffuse, vec3(0.30, 0.45, 0.25)) / max(0.04, dot(alb, vec3(0.30, 0.45, 0.25))), 0.10, 1.5);
        vec3 zf = mix(uGrund, uFarbe, uMisch); float nah = smoothstep(0.5, 2.35, vHoch), glut = nah * nah * (0.06 + 0.40 * uLade + 1.2 * uStoss);
        float met = smoothstep(0.55, 0.95, gla); vec3 spi = mix(vec3(env * (0.05 + 0.5 * fr)) * gla * 1.6, alb * env * 1.45 + vec3(0.42, 0.40, 0.36) * max(0.0, env - 1.05) * 0.55, met) * (0.16 + 0.84 * licht);
        vec3 fl = outgoingLight * (1.0 - 0.45 * met) + alb * 0.10 + spi + (alb + 0.12 * gla) * zf * glut * (0.5 + 0.8 * fr);
        // Energie läuft vom Griff zur Spitze
        float w1 = pow(0.5 + 0.5 * sin(vHoch * 4.6 - zeit * (2.4 + 9.0 * uLade)), 5.0), front = smoothstep(uWelle - 0.75, uWelle, vHoch) * smoothstep(uWelle + 0.18, uWelle, vHoch);
        float e = 0.62 + 0.12 * sin(zeit * 1.7 + vHoch * 2.0) + w1 * (0.16 + 0.70 * uLade) + front * 1.3 + 0.34 * uLade + 1.4 * uStoss; float lu = dot(alb, vec3(0.30, 0.45, 0.25));
        alb = max(vec3(0.0), mix(vec3(lu), alb, 1.0 + 0.45 * leu)); vec3 kern = mix(alb, zf * (0.10 + 1.15 * lu) + lu * lu * 0.22, uMisch * 0.72); float nah4 = nah * nah * nah * nah; vec3 le = kern * (e + env * env * 0.30) + vec3(0.17) * max(0.0, env - 1.5) * (1.0 - 0.5 * uLade) + zf * (0.10 * nah4 + fr * (0.34 + 0.4 * uLade) + (uLade * 0.42 + uStoss * 0.8) * nah4 * (0.35 + 0.65 * nv));
        outgoingLight = mix(fl, le, leu); }
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'stab'; return m;
}
// Durchsichtiges Licht: uv.x = 2 * Art + Laufweg, uv.y = quer; Arten: 0 Flamme, 1 Band, 2 Blitz, 3 Scheibe, 4 Faden
function licht(u) {
  const m = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false, name: 'Stablicht' });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { rausch: { value: rauschen() } }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vLU; varying float vHoch, vNr;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLU = uv; vHoch = position.y; vNr = fract(normal.x * 7.31 + normal.y * 3.17 + 11.0);').replace('#include <common>', '#include <common>\n#ifndef USE_UV\n#endif');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vLU; varying float vHoch, vNr; uniform float zeit, uLade, uStoss, uMisch; uniform vec3 uFarbe, uGrund; uniform sampler2D rausch;').replace('#include <opaque_fragment>', `
      float art = floor(vLU.x * 0.5 + 0.0001), l = vLU.x - art * 2.0, q = vLU.y, mi = 1.0 - abs(q * 2.0 - 1.0), t = zeit, A = 0.0, H = 0.0; float kr = 0.42 + 0.75 * uLade + 1.3 * uStoss;
      if (art < 0.5) { vec4 a = texture2D(rausch, vec2(q * 0.6 + vNr, l * 0.55 - t * 0.85)), b = texture2D(rausch, vec2(q * 1.3 - vNr, l * 1.1 - t * 1.5)); float n = a.r * 0.65 + b.g * 0.5, k = smoothstep(l * 0.80 - 0.02, l * 0.80 + 0.22, n * 1.1 - 0.10 + mi * 0.12); A = k * smoothstep(0.0, 0.55, mi) * smoothstep(0.0, 0.08, l); H = A * smoothstep(0.70, 0.05, l) * mi * 0.55; A *= 0.72; }
      else if (art < 1.5) { vec4 a = texture2D(rausch, vec2(l * 1.6 - t * 0.55, q * 0.5 + vNr)), b = texture2D(rausch, vec2(l * 3.1 - t * 1.1, q * 1.0 - vNr)); float n = a.r * 0.6 + b.g * 0.5; A = (0.20 + 1.1 * smoothstep(0.42, 0.80, n)) * smoothstep(0.0, 0.45, mi) * smoothstep(0.0, 0.12, l) * smoothstep(1.0, 0.88, l); H = A * smoothstep(0.62, 0.9, n); }
      else if (art < 2.5) { float z = floor(t * 14.0 + vNr * 13.0), an = step(0.62 - 0.45 * uLade - 0.4 * uStoss, fract(sin(z * 12.9898 + vNr * 78.233) * 43758.5453)); A = an * (pow(mi, 1.6) * 0.45 + pow(mi, 9.0) * 1.6) * (0.7 + 0.3 * sin(t * 90.0 + l * 20.0)); H = an * pow(mi, 7.0); }
      else if (art < 3.5) { float s = pow(max(0.0, 1.0 - q), 2.0), a = texture2D(rausch, vec2(l * 2.0 + t * 0.03, 0.3)).r; A = s * (0.55 + 0.9 * smoothstep(0.35, 0.8, a)); H = pow(max(0.0, 1.0 - q), 6.0); }
      else { float p = fract(l * 1.0 - t * 0.35 - vNr); A = pow(mi, 1.4) * (0.35 + 1.4 * smoothstep(0.80, 1.0, p)); H = pow(mi, 3.0) * smoothstep(0.88, 1.0, p); }
      vec3 zf = mix(uGrund, uFarbe, uMisch), gf = mix(diffuseColor.rgb, zf, uMisch * 0.75); outgoingLight = (gf * A + (gf * 0.65 + 0.35) * H * 0.8) * kr; diffuseColor.a = 1.0;
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'stablicht'; return m;
}

const satt = (c, f) => { c.set(f); const h = c.getHSL({}); return c.setHSL(h.h, Math.min(1, h.s * 1.1 + (h.s > 0.08 ? 0.08 : 0)), h.l * 0.80); };
function kleidstoff(map, rel, u) {
  const m = flaeche(map, rel, u), alt = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => {
    alt(s, r); s.uniforms.uTuch = u.uTuch; s.uniforms.uZier = u.uZier;
    s.fragmentShader = s.fragmentShader.replace('uniform vec3 uFarbe, uGrund;', 'uniform vec3 uFarbe, uGrund, uTuch, uZier;').replace('#include <color_fragment>', `{ vec3 c = vColor.rgb; float k = max(c.r, c.b); if (c.g < 0.03 * k && k > 0.02 && vColor.a > 0.4) { float rot = step(0.5 * k, c.r), blau = step(0.5 * k, c.b); c = k * (rot * blau > 0.5 ? uTuch : rot > 0.5 ? uZier : uTuch * 0.30); } diffuseColor.rgb *= c; }`);
  };
  m.customProgramCacheKey = () => 'stab-hand'; m.name = 'Handschuh'; return m;
}

const u = { zeit: { value: 0 }, uLade: { value: 0 }, uStoss: { value: 0 }, uMisch: { value: 0 }, uWelle: { value: 9 }, uFarbe: { value: new THREE.Color() }, uGrund: { value: new THREE.Color() }, uTuch: { value: new THREE.Color('#3a3f9e') }, uZier: { value: new THREE.Color('#c8862a') } }, Q = new THREE.Quaternion(); let stoffe = [], dreher = []; const FARBE = {"SK_Schluessel": "#ffd040", "SK_Rolle_0": "#c8d0dc", "SK_Rolle_1": "#4a9aff", "SK_Rolle_2": "#b060ff", "SK_Rolle_3": "#ffc030", "SK_Muenzen": "#ffc83a", "SK_Seele": "#8affc0", "SK_Strahl": "#ffffff", "SK_Heiltrank": "#ff3a50", "SK_Manatrank": "#3a8aff", "SK_Guertel": "#ffc040", "SK_Hand_R": "#6ab0ff", "SK_Hand_L": "#6ab0ff", "SK_Robe": "#4a5ad0", "SK_Oberarm": "#4a5ad0", "SK_Huelle_Schild": "#8fe4ff", "SK_Huelle_Schleier": "#8a4ae0", "SK_Huelle_Stein": "#d8b070"};
return { schwebt: (m) => !/Robe/.test(m.name),
  an(o, m) { if (!scene.background) { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 256; const f = g.createRadialGradient(128, 110, 6, 128, 128, 170); f.addColorStop(0, '#3c4c92'); f.addColorStop(.5, '#1d2752'); f.addColorStop(1, '#0a0e22'); g.fillStyle = f; g.fillRect(0, 0, 256, 256); scene.background = new THREE.CanvasTexture(c); scene.background.colorSpace = THREE.SRGBColorSpace; }
    const kleid = /Hand|Robe|Oberarm|Guertel/.test(m.name); satt(u.uGrund.value, kleid ? '#6ab0ff' : m.name === 'SK_Strahl' ? '#ffb030' : FARBE[m.name]); u.uFarbe.value.copy(u.uGrund.value); u.uMisch.value = m.name === 'SK_Strahl' ? 1 : 0; for (const s of stoffe) s.dispose(); let map = null, rel = null; o.traverse(q => { if (q.isMesh && q.material.map) { map = q.material.map; rel = q.material.normalMap; } }); if (map) { o.userData.b = [map, rel]; } else if (o.userData.b) [map, rel] = o.userData.b; const F = kleid ? kleidstoff(map, rel, u) : flaeche(map, rel, u), L = licht(u); stoffe = [F, L]; dreher = []; o.traverse(q => { if (q.isMesh) { const li = /Licht/.test(q.userData.stoff ??= q.material.name); q.material = li ? L : F; if (li) q.renderOrder = 6; } const d = q.userData.dreh; if (d) dreher.push({ q, ax: new THREE.Vector3(d[0], d[1], d[2]), v: d[3], w: 0, alt: q.quaternion.clone() }); }); o.rotation.x = Math.PI / 2; o.updateMatrixWorld(true); },
  takt(dt) { u.zeit.value += dt; for (const d of dreher) { d.w = (d.w + d.v * dt) % 1; if (!d.q.quaternion.equals(d.neu || d.q.quaternion)) d.alt.copy(d.q.quaternion); d.q.quaternion.copy(d.alt).multiply(Q.setFromAxisAngle(d.ax, d.w * Math.PI * 2)); (d.neu ||= new THREE.Quaternion()).copy(d.q.quaternion); } } }; })();
