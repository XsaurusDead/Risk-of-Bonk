// "The Enchanted Academy" — a dream: a school of magic in a castle on a cliff above a misty lake.
// Map: tools/blender/academy.py → assets/maps/academy.glb.
//
// Route and solutions (seven areas):
//  1 Lake:      ride boat A from the jetty to the island (photo 1 on the gazebo roof: Eileen boosts off
//               Nico), boat B into the boathouse cave.
//  2 Boathouse: Sokoban. Eileen boosts onto the loft and pulls the hoist lever; Nico rides the hoist up and
//               bonks trunk B east once, then south three times → it drops onto plate P2. On the floor
//               trunk A: south ×3, east ×1, south ×4, east ×3 → plate P1 (Eileen's Notice shows chalk
//               arrows). Both plates → portcullis → the lift up to the courtyard. The bell plate resets.
//  3 Great hall: the doors swing open (cutscene). Suits of armour patrol (stomp / bonk). Both stand on the
//               lectern plates on the dais → the back door opens. Photo 2: Eileen notices hidden candle
//               stands above the high table → climb to the rose-window ledge.
//  4 Stair tower: S1 (static) → W1; ride S2 while it slides to E1; take S3 when it is down → W2; ride S4
//               to E2. Timed: one presses the button on W2 (gate up 9 s), the other runs through and pulls
//               the lever behind the gate (gate stays up).
//  5 Library:   flying books. Four hidden runes with numbers (Notice) + the rune tablet → code NOIR on the
//               restricted-section gate. Pull the red book → the shelf door sinks → stairs to potions.
//  6 Potions:   recipe on the lectern: Moonstone (Nico bonks the iron cupboard, only Nico can lift it),
//               Owl feather (storeroom behind a crawl hole — only Eileen fits), Glowcap (high ledge: boost),
//               Whisper root (on the jar shelf). Into the cauldron in that order; wrong order = blorp,
//               everything resets. Photo 3 in the small cupboard (bonk). The draught unseals the door.
//  7 Owlery → astronomy deck: gusts lift you every 5 s: floor → perch 1 → perch 2 → perch 3 → deck.
//               Owls patrol the perches. Star chart: step on the telescopes in the order the constellations
//               rise (Lantern 9, Raven 10, Cat 11, Crown midnight) → a rope of starlight (zipline).
//  8 Clock tower: spinning gears, pendulums, piston, clockwork beetles → the brakes: both stand on them →
//               QTE → the reel piece → outro.
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x050818, bottom: 0x232c58, fog: 0x151a36, sun: 0xa9bcff },
  env: { fogNear: 60, fogFar: 320, sunDir: [-30, 48, 42], sun: 1.25, hemi: 0.95, ground: 0x2a2224, exposure: 1.2, reflections: 0.35, shadow: 30 },
  camScale: 1.05,
};

// ====================================================================== shared atmosphere helpers
// (also used by the graveyard and snow-globe chapters)

/** A few point lights that follow the players to the nearest light markers (lt_*: data c, i, d). */
export function lightPool(L, G, { n = 4, gain = 1, flicker = 0.08 } = {}) {
  const spots = L.markers('lt_').map((m, k) => ({ p: m.pos, c: new THREE.Color(m.data.c ?? 0xffb766), i: m.data.i ?? 1, d: m.data.d ?? 12, ph: k * 1.7 }));
  const lights = [];
  for (let k = 0; k < n; k++) {
    const l = new THREE.PointLight(0xffffff, 0, 12, 1.4);
    l.castShadow = false;
    L.deco(l);
    lights.push(l);
  }
  const ctr = new THREE.Vector3();
  let tick = 0;
  let best = [];
  G.onUpdate((dt, t) => {
    const ps = Object.values(G.players).filter((p) => p.local);
    if (!ps.length) return;
    ctr.set(0, 0, 0);
    for (const p of ps) ctr.add(p.pos);
    ctr.multiplyScalar(1 / ps.length);
    if (tick++ % 8 === 0) {
      best = spots.map((s) => ({ s, d: s.p.distanceTo(ctr) })).sort((a, b) => a.d - b.d).slice(0, n);
    }
    for (let k = 0; k < n; k++) {
      const l = lights[k];
      const b = best[k];
      if (!b) {
        l.intensity = 0;
        continue;
      }
      const s = b.s;
      const d = s.p.distanceTo(ctr);
      const fade = Math.max(0, Math.min(1, 1.6 - d / (s.d * 1.5)));
      l.position.copy(s.p);
      l.color.copy(s.c);
      l.distance = s.d * 1.8;
      l.intensity = s.i * gain * 22 * fade * (1 - flicker + flicker * Math.sin(t * 9 + s.ph) * Math.sin(t * 5.3 + s.ph * 2));
    }
  });
  return lights;
}

function canvasTex(size, draw) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  draw(c.getContext('2d'), size);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Stars, a moon with a halo (fog-free, centred on the camera). */
export function nightSky(L, { moonDir = [-0.35, 0.42, -0.84], moon = 0xf2eedc, halo = 0x9fb8ff, stars = 1400, size = 46, constellations = null } = {}) {
  const g = new THREE.Group();
  const R = 330;
  const pos = [];
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < stars; i++) {
    const y = rnd() * 0.95 + 0.03;
    const a = rnd() * Math.PI * 2;
    const r = Math.sqrt(1 - y * y);
    pos.push(Math.cos(a) * r * R, y * R, Math.sin(a) * r * R);
  }
  const sg = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const pts = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xdfe6ff, size: 1.3, sizeAttenuation: true, fog: false, transparent: true, opacity: 0.85, depthWrite: false }));
  pts.frustumCulled = false;
  g.add(pts);
  const dir = new THREE.Vector3(...moonDir).normalize();
  const moonTex = canvasTex(256, (c, s) => {
    const gr = c.createRadialGradient(s / 2, s / 2, s * 0.05, s / 2, s / 2, s * 0.48);
    gr.addColorStop(0, '#fffdf2');
    gr.addColorStop(0.8, '#ece6cf');
    gr.addColorStop(1, 'rgba(230,224,200,0)');
    c.fillStyle = gr;
    c.beginPath();
    c.arc(s / 2, s / 2, s * 0.46, 0, Math.PI * 2);
    c.fill();
    c.fillStyle = 'rgba(160,150,130,0.35)';
    for (const [x, y, r] of [[0.4, 0.38, 0.09], [0.6, 0.55, 0.12], [0.35, 0.62, 0.06], [0.58, 0.3, 0.05], [0.7, 0.42, 0.04]]) {
      c.beginPath();
      c.arc(x * s, y * s, r * s, 0, Math.PI * 2);
      c.fill();
    }
  });
  const haloTex = canvasTex(128, (c, s) => {
    const gr = c.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
    gr.addColorStop(0, 'rgba(255,255,255,0.9)');
    gr.addColorStop(0.25, 'rgba(255,255,255,0.35)');
    gr.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = gr;
    c.fillRect(0, 0, s, s);
  });
  const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: moonTex, color: moon, fog: false, depthWrite: false }));
  m.scale.setScalar(size);
  m.position.copy(dir).multiplyScalar(R * 0.95);
  const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex, color: halo, fog: false, depthWrite: false, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending }));
  h.scale.setScalar(size * 4.5);
  h.position.copy(m.position);
  g.add(h, m);
  for (const o of [m, h]) o.frustumCulled = false;
  const extra = {};
  if (constellations) {
    for (const [name, c] of Object.entries(constellations)) {
      const d = new THREE.Vector3(...c.dir).normalize();
      const up = new THREE.Vector3(0, 1, 0);
      const right = new THREE.Vector3().crossVectors(d, up).normalize();
      const up2 = new THREE.Vector3().crossVectors(right, d).normalize();
      const P = c.pts.map(([x, y]) => d.clone().multiplyScalar(R * 0.9).addScaledVector(right, (x - 0.5) * c.size).addScaledVector(up2, (y - 0.5) * c.size));
      const lg = new THREE.BufferGeometry().setFromPoints(P);
      const line = new THREE.Line(lg, new THREE.LineBasicMaterial({ color: 0x8fa6e0, fog: false, transparent: true, opacity: 0.45, depthWrite: false }));
      const dots = new THREE.Points(lg, new THREE.PointsMaterial({ color: 0xe8eeff, size: 4.2, fog: false, transparent: true, depthWrite: false }));
      for (const o of [line, dots]) o.frustumCulled = false;
      g.add(line, dots);
      extra[name] = { line, dots };
    }
  }
  g.renderOrder = -0.5;
  pts.onBeforeRender = (r, s, cam) => g.position.copy(cam.position);
  L.deco(g);
  return { group: g, constellations: extra };
}

/** Soft fog banks (sprites) drifting over an area. */
export function mistBanks(L, G, { count = 18, min, max, color = 0xb8c4e8, opacity = 0.16, size = [18, 36] }) {
  const tex = canvasTex(128, (c, s) => {
    const gr = c.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
    gr.addColorStop(0, 'rgba(255,255,255,1)');
    gr.addColorStop(0.5, 'rgba(255,255,255,0.45)');
    gr.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = gr;
    c.fillRect(0, 0, s, s);
  });
  const list = [];
  for (let i = 0; i < count; i++) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color, transparent: true, opacity, depthWrite: false }));
    const k = (i * 0.618) % 1, q = (i * 0.379 + 0.2) % 1;
    const s = size[0] + (size[1] - size[0]) * ((i * 0.53) % 1);
    sp.scale.set(s, s * 0.35, 1);
    sp.position.set(min[0] + (max[0] - min[0]) * k, min[1] + (max[1] - min[1]) * ((i * 0.27) % 1), min[2] + (max[2] - min[2]) * q);
    sp.userData.base = sp.position.clone();
    L.deco(sp);
    list.push(sp);
  }
  G.onUpdate((dt, t) => {
    for (let i = 0; i < list.length; i++) {
      const sp = list[i];
      sp.position.x = sp.userData.base.x + Math.sin(t * 0.05 + i) * 6;
      sp.position.z = sp.userData.base.z + Math.cos(t * 0.04 + i * 1.3) * 4;
    }
  });
  return list;
}

let dotTex = null;
/** Drifting glowing motes (fireflies, dust, embers, snow) in a box. */
export function motes(L, G, { count = 120, min, max, color = 0xffe7a0, size = 0.12, speed = 0.3, fall = 0, additive = true }) {
  const pos = new Float32Array(count * 3);
  const seeds = [];
  for (let i = 0; i < count; i++) seeds.push([(i * 0.618) % 1, (i * 0.414 + 0.3) % 1, (i * 0.732 + 0.1) % 1, i * 1.37]);
  const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pos, 3));
  dotTex ||= canvasTex(64, (c, s) => {
    const gr = c.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
    gr.addColorStop(0, 'rgba(255,255,255,1)');
    gr.addColorStop(0.3, 'rgba(255,255,255,0.8)');
    gr.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = gr;
    c.fillRect(0, 0, s, s);
  });
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color, size: size * 1.9, map: dotTex, transparent: true, opacity: 0.95, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending }));
  pts.frustumCulled = false;
  L.deco(pts);
  const sx = max[0] - min[0], sy = max[1] - min[1], sz = max[2] - min[2];
  G.onUpdate((dt, t) => {
    for (let i = 0; i < count; i++) {
      const s = seeds[i];
      let y = s[1] * sy + Math.sin(t * speed + s[3]) * 0.6;
      if (fall) y = (((s[1] - t * fall / sy) % 1) + 1) % 1 * sy;
      pos[i * 3] = min[0] + s[0] * sx + Math.sin(t * speed * 0.7 + s[3] * 2) * 1.2;
      pos[i * 3 + 1] = min[1] + y;
      pos[i * 3 + 2] = min[2] + s[2] * sz + Math.cos(t * speed * 0.6 + s[3]) * 1.2;
    }
    geo.attributes.position.needsUpdate = true;
  });
  return pts;
}

/** Two door leaves (dyn, origin at their hinges) that swing open once `flag` is set; blocker = collider. */
export function swingDoors(L, G, flag, leaves, blocker, { angle = 1.55, speed = 0.7, onOpen } = {}) {
  const b = L.block(blocker[0], blocker[1], { invisible: true });
  let k = 0;
  L.onFlag(flag, () => {
    b.box.solid = false;
    onOpen?.();
  });
  const base = leaves.map(([o]) => o.rotation.y);
  G.onUpdate((dt) => {
    if (!L.has(flag) || k >= 1) return;
    k = Math.min(1, k + dt * speed);
    const e = 1 - Math.pow(1 - k, 3);
    leaves.forEach(([o, s], i) => (o.rotation.y = base[i] + s * angle * e));
  });
  return b;
}

// ====================================================================== the chapter
export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/academy.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  const D = (n) => L.dyn(n);
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -30;
  for (const n of ['EN_armour', 'EN_book', 'EN_book2', 'EN_owl', 'EN_beetle']) D(n).visible = false;
  // game-time timers (deterministic on both screens, pause with the game)
  const timers = [];
  const after = (sec, fn) => timers.push({ t: sec, fn });
  G.onUpdate((dt) => {
    for (let i = timers.length - 1; i >= 0; i--) {
      timers[i].t -= dt;
      if (timers[i].t <= 0) timers.splice(i, 1)[0].fn();
    }
  });
  const say = (...ids) => ids.forEach((id, i) => after(i * 2.9, () => G.bark(id)));
  const once = (pos, r, h, who, fn) => L.zone(pos, r, h, who, fn);

  // atmosphere
  lightPool(L, G, { n: 4, gain: 1 });
  const constel = {
    Lantern: { dir: [0, 0.62, -1], size: 70, pts: [[0.2, 0.15], [0.32, 0.3], [0.2, 0.5], [0.08, 0.3], [0.2, 0.62], [0.2, 0.15]].map(([x, y]) => [x * 2.2, y * 1.4]) },
    Raven: { dir: [1, 0.62, 0], size: 70, pts: [[0.05, 0.4], [0.3, 0.55], [0.55, 0.5], [0.75, 0.62], [0.9, 0.55], [0.55, 0.5], [0.45, 0.25]] },
    Cat: { dir: [0, 0.62, 1], size: 70, pts: [[0.1, 0.2], [0.4, 0.2], [0.55, 0.45], [0.5, 0.7], [0.58, 0.85], [0.45, 0.72], [0.32, 0.78], [0.4, 0.45]] },
    Crown: { dir: [-1, 0.62, 0], size: 70, pts: [[0.1, 0.3], [0.15, 0.7], [0.3, 0.45], [0.5, 0.8], [0.7, 0.45], [0.85, 0.7], [0.9, 0.3], [0.1, 0.3]] },
  };
  const sky = nightSky(L, { constellations: constel });
  mistBanks(L, G, { count: 22, min: [-60, 0.6, -8], max: [60, 3.5, 90], opacity: 0.13 });
  motes(L, G, { count: 90, min: [-20, 0.5, -8], max: [20, 6, 64], color: 0xfff0a8, size: 0.14 });
  motes(L, G, { count: 80, min: [-12, 21, -108], max: [12, 34, -52], color: 0xffd9a0, size: 0.09, speed: 0.15 });
  motes(L, G, { count: 70, min: [21, 47, -145], max: [63, 64, -101], color: 0xfff4d8, size: 0.07, speed: 0.12, additive: false });

  const cps = [['start', 'spawn_nico'], ['cave', 'cp_cave'], ['court', 'cp_court'], ['hall', 'cp_hall'], ['tower', 'cp_tower'], ['W1', 'cp_W1'], ['E1', 'cp_E1'], ['W2', 'cp_W2'], ['E2', 'cp_E2'],
    ['library', 'cp_library'], ['potions', 'cp_potions'], ['owlery', 'cp_owlery'], ['deck', 'cp_deck'], ['clock', 'cp_clock'], ['clock2', 'cp_clock2']];
  for (const [id, m] of cps) L.checkpoint(id, M(m), id.length <= 2 ? 2.4 : 3.0, { noLamp: true });

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:academy_intro', [
      { cam: { pos: [0, 46, 128], look: [0, 40, -60], dur: 0 } },
      { fade: 'in', dur: 1.2 },
      {
        parallel: [
          { cam: { pos: [14, 18, 36], look: [0, 42, -90], dur: 13, ease: 'sine' } },
          { steps: [{ line: 'academy_k_01' }, { line: 'academy_e_01' }, { line: 'academy_n_01' }, { line: 'academy_e_02' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [3.8, 2.7, 67], look: [0, 1.6, 58], dur: 7, ease: 'inOut' } },
          { steps: [{ line: 'academy_k_02' }, { line: 'academy_na_01' }, { line: 'academy_n_02' }, { line: 'academy_e_03' }] },
        ],
      },
    ]);
    G.hint('Wait for the little boat at the end of the jetty and ride it across the lake.');
  });

  // ------------------------------------------------------------------ 1: the lake
  // boats: collider = the deck; paths pause at each end ([a, a, b, b] ping-pong)
  const boatA = L.moving([-0.95, 0.33, 41.2], [0.95, 0.83, 45.2], [[0, 0.58, 43.2], [0, 0.58, 43.2], [0, 0.58, 35.6], [0, 0.58, 35.6]], 22, { mesh: D('BOAT_A') });
  const boatB = L.moving([-0.95, 0.33, 7.2], [0.95, 0.83, 11.2], [[0, 0.58, 6.4], [0, 0.58, 6.4], [0, 0.58, -5], [0, 0.58, -17.95], [0, 0.58, -17.95]], 34, { mesh: D('BOAT_B'), phase: 6 });
  G.onUpdate((dt, t) => {
    // a gentle rocking
    for (const [b, k] of [[boatA, 0], [boatB, 1]]) {
      b.mesh.rotation.z = Math.sin(t * 1.3 + k) * 0.025;
      b.mesh.rotation.x = Math.sin(t * 0.9 + k * 2) * 0.015;
    }
  });
  once(M('spawn_nico'), 6, 4, 'any', () => {});
  L.zone([0, 1, 46.5], 2.5, 3, 'any', () => G.bark('academy_k_03'));
  L.zone([0, 1.5, 21], 5, 4, 'any', () => {
    say('academy_e_04', 'academy_n_03');
    G.hint("Eileen: stand on Nico's head and jump — a big boost. Something glints on the gazebo roof.");
  });
  L.collectible('photo1', M('photo1'), 'Photo: Eileen in a borrowed wizard hat');

  // ------------------------------------------------------------------ 2: the boathouse (Sokoban)
  const cave = M('cp_cave');
  const trunkHome = { A: [5, 1.0, -31], B: [-11, 4.6, -43] };
  const trunks = {};
  for (const k of ['A', 'B']) {
    const [x, y, z] = trunkHome[k];
    trunks[k] = L.crate('trunk' + k, [x - 0.9, y, z - 0.9], [x + 0.9, y + 1.25, z + 0.9], { mesh: D('TRUNK_' + k), step: 2 });
  }
  const P1 = L.plate('P1', [13, 1.0, -45], { mesh: D('PL_P1'), size: 0.9 });
  const P2 = L.plate('P2', [-9, 1.0, -37], { mesh: D('PL_P2'), size: 0.9 });
  const bell = L.plate('bell', [-1, 1.0, -45.4], { mesh: D('PL_bell'), size: 0.7 });
  let bellWas = false;
  G.onUpdate(() => {
    const on = bell.pressed;
    if (on && !bellWas) {
      const local = Object.values(G.players).some((p) => p.local && Math.hypot(p.pos.x + 1, p.pos.z + 45.4) < 0.9);
      if (local && !L.has('door:cave')) {
        let moved = false;
        for (const [k, plate] of [['A', P1], ['B', P2]]) {
          const c = trunks[k];
          const onPlate = Math.abs(c.center.x - plate.pos.x) < 0.5 && Math.abs(c.center.z - plate.pos.z) < 0.5;
          const [x, y, z] = trunkHome[k];
          if (!onPlate && (Math.abs(c.center.x - x) > 0.1 || Math.abs(c.center.z - z) > 0.1)) {
            L.slideCrate(c, new THREE.Vector3(x, y + 0.625, z));
            moved = true;
          }
        }
        if (moved) G.bark('academy_k_06');
      }
    }
    bellWas = on;
    // a trunk that somehow fell out of the world comes home
    for (const k of ['A', 'B']) {
      const c = trunks[k];
      if (c.center.y < -5 && c.t >= 1) {
        const [x, y, z] = trunkHome[k];
        L.slideCrate(c, new THREE.Vector3(x, y + 0.625, z));
      }
    }
  });
  for (let k = 0; k < 7; k++) L.hidden('chalk' + k, null, null, { mesh: D('CHALK_' + k), solid: false, range: 14 });
  L.lever('hoist', [-8.5, 4.6, -45.6], { mesh: D('LV_hoist'), handle: D('LVH_hoist'), label: 'Lower the hoist' });
  L.moving([-6, 1.0, -42.4], [-3.6, 1.3, -40], [[-4.8, 1.15, -41.2], [-4.8, 1.15, -41.2], [-4.8, 4.45, -41.2], [-4.8, 4.45, -41.2]], 10, { mesh: D('HOIST'), active: () => L.has('lever:hoist') });
  L.onFlag('lever:hoist', () => G.toast('The hoist creaks into motion'));
  L.door('cave', [8.7, 1.0, -27.3], [9.0, 4.6, -21.7], () => P1.pressed && P2.pressed, { mesh: D('DOOR_cave'), slide: [0, 3.6, 0], speed: 0.6 });
  L.onFlag('door:cave', () => {
    G.bark('academy_n_04');
    G.hint('The lift in the cage goes up to the castle courtyard.');
  });
  L.moving([9.1, 1.0, -26.9], [12.9, 1.3, -22.1], [[11, 1.15, -24.5], [11, 1.15, -24.5], [11, 19.85, -24.5], [11, 19.85, -24.5]], 24, { mesh: D('LIFT'), active: () => L.has('door:cave') });
  L.zone(cave, 6, 4, 'any', () => {
    say('academy_k_04', 'academy_na_02');
    G.hint('Nico: Bonk pushes a trunk one step. Get both trunks onto the brass plates. The plate by the bell puts them back.');
  });
  L.zone([-9, 1, -40], 4, 3, 'any', () => {
    G.bark('academy_k_05');
    G.hint("Eileen: hold Notice to see hidden chalk marks. Jump off Nico's head to reach the loft.");
  });
  let chalkSeen = false;
  G.onUpdate(() => {
    const e = G.players.eileen;
    if (!chalkSeen && e?.noticing && e.pos.z < -28 && e.pos.z > -47 && e.pos.y < 6) {
      chalkSeen = true;
      G.bark('academy_e_05');
    }
  });

  // ------------------------------------------------------------------ 3: courtyard + great hall
  L.zone(M('cp_court'), 6, 4, 'any', () => G.bark('academy_k_07'));
  swingDoors(L, G, 'door:hallfront', [[D('HALLDOOR_L'), 1], [D('HALLDOOR_R'), -1]], [[-3, 20, -49.45], [3, 29, -48.95]]);
  L.trigger([-5, 19.5, -48.5], [5, 25, -40], 'any', () => L.setFlag('door:hallfront'));
  L.trigger([-12, 19.5, -60], [12, 30, -52], 'any', async () => {
    await G.cutscene('cut:academy_hall', [
      { cam: { pos: [0, 21.8, -53], look: [0, 31, -80], dur: 0 } },
      {
        parallel: [
          { cam: { pos: [0, 26, -66], look: [0, 40, -100], dur: 9, ease: 'sine' } },
          { steps: [{ line: 'academy_e_06' }, { line: 'academy_n_05' }, { line: 'academy_k_08' }] },
        ],
      },
    ]);
    G.hint('Two lectern plates on the dais. The suits of armour are not just decoration: stomp them or bonk them.');
  });
  for (let k = 0; k < 6; k++) L.animate(D('FLOATC_' + k), 'bob', { amp: 0.35, speed: 0.8 + k * 0.13, phase: k * 1.1 });
  const arm = D('EN_armour');
  L.enemy('arm1', { mesh: arm, path: [[0, 20, -58], [0, 20, -95]], period: 15, radius: 0.6, height: 2.0, wobble: 0.5 });
  L.enemy('arm2', { mesh: arm, path: [[11.2, 20, -60], [11.2, 20, -94]], period: 12, phase: 3, radius: 0.6, height: 2.0, wobble: 0.5 });
  L.enemy('arm3', { mesh: arm, path: [[-10.6, 20, -94], [-10.6, 20, -60]], period: 13, phase: 5, radius: 0.6, height: 2.0, wobble: 0.5 });
  L.zone([0, 20, -60], 4, 4, 'any', () => G.bark('academy_n_06'));
  const lectL = L.plate('lectL', [-5, 21, -100.6], { mesh: D('PL_lect_L'), size: 0.75 });
  const lectR = L.plate('lectR', [5, 21, -100.6], { mesh: D('PL_lect_R'), size: 0.75 });
  L.zone([0, 21, -101], 8, 3, 'any', () => {
    G.bark('academy_na_03');
    after(3.5, () => G.bark('academy_k_09'));
  });
  swingDoors(L, G, 'door:hallback', [[D('HBDOOR_L'), 1], [D('HBDOOR_R'), -1]], [[-2.3, 20, -110.4], [2.3, 27.8, -109.95]], { onOpen: () => G.bark('academy_e_07') });
  G.onUpdate(() => {
    if (!L.has('door:hallback') && lectL.pressed && lectR.pressed) L.setFlag('door:hallback');
  });
  const steps = [[-3.5, 23.6, -106.5], [-1.0, 25.3, -107.4], [1.6, 27.0, -106.4], [4.0, 28.6, -105.2]];
  // once Eileen has noticed the candle stands they stay (so Nico can climb too)
  const hcs = steps.map((p, k) => L.hidden('hc' + k, [p[0] - 0.75, p[1] - 0.25, p[2] - 0.75], [p[0] + 0.75, p[1] + 0.05, p[2] + 0.75], { mesh: D('HCANDLE_' + k), range: 14, permanentFlag: 'hc:seen' }));
  G.onUpdate(() => {
    if (!L.has('hc:seen') && hcs.some((h) => h.reveal > 0.9)) {
      L.setFlag('hc:seen');
      G.toast('The candle stands stay lit');
    }
  });
  L.collectible('photo2', M('photo2'), 'Photo: dinner by candlelight');

  // ------------------------------------------------------------------ 4: the stair tower
  L.zone(M('cp_tower'), 5, 4, 'any', () => {
    G.bark('academy_k_10');
    G.hint('Wait until a staircase lines up with your landing. The moving ones carry you along.');
  });
  L.zone(M('cp_W1'), 3, 3, 'any', () => say('academy_e_08', 'academy_n_07'));
  L.moving([-7, 26.5, -121.5], [7, 33, -118.5], [[0, 29.75, -120], [0, 29.75, -120], [0, 29.75, -127.25], [0, 29.75, -127.25]], 16, { mesh: D('STAIR_S2'), shape: 'ramp', axis: 'x', up: 1 });
  L.moving([-7, 33, -132.0], [7, 39.5, -129.2], [[0, 36.25, -130.6], [0, 36.25, -130.6], [0, 42.75, -130.6], [0, 42.75, -130.6]], 14, { mesh: D('STAIR_S3'), shape: 'ramp', axis: 'x', up: -1, phase: 3 });
  L.moving([-7, 39.5, -135.05], [7, 46, -132.15], [[0, 42.75, -133.6], [0, 42.75, -133.6], [0, 42.75, -120], [0, 42.75, -120]], 18, { mesh: D('STAIR_S4'), shape: 'ramp', axis: 'x', up: 1, phase: 7 });
  L.button('tower', [-10.5, 39.5, -128], 9, { mesh: D('BT_tower'), size: 0.8 });
  const gate = D('DOOR_tower');
  const gateBlk = L.block([12.15, 46, -121.0], [12.45, 49.9, -117.3], { mesh: gate });
  const gateY0 = gate.position.y;
  let gateOpen = 0;
  G.onUpdate((dt) => {
    const want = L.active('tower') || L.has('lever:tower') ? 1 : 0;
    gateOpen += (want - gateOpen) * Math.min(1, dt * (want ? 5 : 3));
    gate.position.y = gateY0 + gateOpen * 3.7;
    gateBlk.box.solid = gateOpen < 0.6;
  });
  L.lever('tower', [16, 46, -121], { mesh: D('LV_tower'), handle: D('LVH_tower'), label: 'Jam the gate open' });
  L.onFlag('lever:tower', () => G.bark('academy_n_08'));
  L.zone(M('cp_W2'), 3, 3, 'any', () => {
    say('academy_k_11', 'academy_na_04');
    G.hint('Timed: one of you stands on the button (the gate up on the far landing opens for 9 s), the other runs through.');
  });

  // ------------------------------------------------------------------ 5: the library
  L.zone(M('cp_library'), 4, 4, 'any', () => say('academy_e_09', 'academy_n_09', 'academy_k_12'));
  const books = [
    ['b1', 'EN_book', [[24, 46.45, -115.4], [52, 46.45, -115.4]], 12, 0],
    ['b2', 'EN_book2', [[52, 46.45, -122.9], [24, 46.45, -122.9]], 11, 2],
    ['b3', 'EN_book', [[28, 53.95, -101.5], [60, 53.95, -101.5]], 14, 1],
    ['b4', 'EN_book2', [[24, 53.95, -144.4], [52, 53.95, -144.4]], 13, 4],
    ['b5', 'EN_book', [[29, 46.45, -126], [29, 46.45, -143]], 9, 3],
    ['b6', 'EN_book2', [[47, 46.45, -143], [47, 46.45, -126]], 10, 6],
  ];
  for (const [id, m, path, period, phase] of books) L.enemy(id, { mesh: D(m), path, period, phase, radius: 0.55, height: 0.9, hop: 0.25, wobble: 1.6 });
  for (let k = 1; k <= 4; k++) L.hidden('rune' + k, null, null, { mesh: D('RUNE_' + k), solid: false, range: 13 });
  let runeSeen = false;
  G.onUpdate(() => {
    const e = G.players.eileen;
    if (runeSeen || !e?.noticing) return;
    for (const h of L.hiddens) if (h.id.startsWith('rune') && h.reveal > 0.8) {
      runeSeen = true;
      G.bark('academy_e_10');
      break;
    }
  });
  L.codeLock('forbidden', M('lock_pos'), 'NOIR', {
    symbols: 'AEILMNORSTUX'.split(''),
    title: 'The Restricted Section',
    hint: 'Four old letters, in the order of their numbers. Runes hide around the library; the stone tablet translates them.',
    label: 'Try the rune lock',
  });
  L.zone(M('lock_pos'), 4, 3, 'any', () => {
    say('academy_k_13', 'academy_na_05');
    G.hint('Eileen: hold Notice around the library (also up on the gallery) to find the numbered runes.');
  });
  L.door('forbidden', null, null, () => L.has('code:forbidden'), { mesh: D('DOOR_forbidden'), slide: [0, 0, -5.2], speed: 0.5 });
  L.onFlag('code:forbidden', () => G.bark('academy_e_11'));
  L.lever('book', [60.6, 46, -143], { mesh: D('LV_book'), handle: D('LVH_book'), label: 'Pull the red book' });
  L.door('secret', null, null, () => L.has('lever:book'), { mesh: D('DOOR_secret'), slide: [0, -3.5, 0], speed: 0.45 });
  L.onFlag('lever:book', () => G.bark('academy_n_10'));

  // ------------------------------------------------------------------ 6: potions
  L.zone(M('cp_potions'), 4, 4, 'any', () => G.bark('academy_k_14'));
  L.zone([40.5, 42, -163], 3, 3, 'any', () => {
    G.bark('academy_e_12');
    G.hint('Carry the four ingredients to the cauldron in the order of the recipe. Wrong order: blorp.');
  });
  L.breakable('moon', null, null, { mesh: D('BRK_moon') });
  L.breakable('photo', null, null, { mesh: D('BRK_photo') });
  L.zone([30, 42, -165], 3, 3, 'any', () => G.bark('academy_k_15'));
  L.zone([62, 42, -165], 3, 3, 'any', () => G.bark('academy_e_13'));
  const items = {};
  const mkItem = (id, pos, label, who = 'any') => (items[id] = L.item(id, pos, { mesh: D('IT_' + id), kind: id, label, who }));
  mkItem('feather', [70.5, 42, -168.5], 'Take the owl feather');
  mkItem('glowcap', [35, 47, -154.8], 'Pick the glowcap');
  mkItem('root', [29.6, 44.4, -177.6], 'Pull the whisper root');
  L.onFlag('brk:moon', () => mkItem('moonstone', [28.6, 42, -165], 'Lift the moonstone', 'nico'));
  L.collectible('photo3', M('photo3'), 'Photo: our first potion (it exploded)', { requires: 'brk:photo' });
  // the brew: one set of rim sockets per step; a wrong ingredient resets the attempt
  const RECIPE = ['moonstone', 'feather', 'glowcap', 'root'];
  const cz = M('cauldron');
  const snap = [cz.x, cz.y + 3.4, cz.z];
  const brew = { attempt: 0, step: 0, used: [], sockets: [] };
  const openStep = () => {
    brew.sockets.forEach((s) => (s.filled = s.filled || { id: '_closed' }));
    brew.sockets = [];
    for (let j = 0; j < 4; j++) {
      const a = (j / 4) * Math.PI * 2;
      const id = `brew_${brew.attempt}_${brew.step}_${j}`;
      const s = L.socket(id, [cz.x + Math.cos(a) * 2.5, cz.y, cz.z + Math.sin(a) * 2.5], RECIPE, { label: 'Add to the cauldron', snap });
      s.snap.set(...snap);
      brew.sockets.push(s);
      L.onFlag('sock:' + id, () => onAdd(s));
    }
  };
  const onAdd = (s) => {
    const it = s.filled;
    if (!it || !it.kind) return;
    brew.used.push(it);
    after(0.7, () => (it.mesh.visible = false));
    if (it.kind !== RECIPE[brew.step]) {
      // blorp: everything back to where it came from
      L.burst(new THREE.Vector3(...snap), 0x7dff6a, 40, 7);
      say('academy_n_11', 'academy_na_06');
      G.toast('Blorp! Wrong order — the cauldron spits everything out.');
      const back = brew.used.slice();
      brew.used = [];
      brew.attempt++;
      brew.step = 0;
      after(0.9, () => {
        for (const x of back) {
          x.placed = null;
          x.holder = null;
          x.pos.copy(x.home);
          x.mesh.visible = true;
        }
      });
      openStep();
      return;
    }
    brew.step++;
    L.burst(new THREE.Vector3(...snap), [0xb8ffb0, 0x9fc8ff, 0xd8b0ff, 0xfff0a0][brew.step - 1], 24, 4);
    if (brew.step >= RECIPE.length) {
      L.setFlag('brew:done');
      brew.sockets.forEach((x) => (x.filled = x.filled || { id: '_closed' }));
    } else {
      G.toast(['The draught turns silver.', 'It smells of rain.', 'It hums quietly.'][brew.step - 1]);
      openStep();
    }
  };
  openStep();
  L.door('potions', null, null, () => L.has('brew:done'), { mesh: D('DOOR_potions'), slide: [0, -7.4, 0], speed: 0.4 });
  L.onFlag('brew:done', () => {
    G.bark('academy_k_16');
    L.burst(new THREE.Vector3(...snap), 0xd8b0ff, 60, 9);
    G.hint('The warded door at the back is open: on to the owlery.');
  });

  // ------------------------------------------------------------------ 7: owlery + astronomy deck
  L.zone(M('cp_owlery'), 4, 4, 'any', () => {
    say('academy_e_14', 'academy_n_12', 'academy_k_17');
    G.hint('Every few seconds a gust blows up through the grate. Ride it and steer onto the next perch.');
  });
  const gustOn = () => ((L.time % 5.5) + 5.5) % 5.5 < 3.2;
  L.fan([39, 41.5, -205], [49, 96, -195], 62, { active: gustOn, particles: 0xdfe8ff });
  const gustMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(4.6, 4.2, 47, 24, 1, true),
    new THREE.MeshBasicMaterial({ color: 0xc9d8ff, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }),
  );
  gustMesh.position.set(44, 65.5, -200);
  L.deco(gustMesh);
  G.onUpdate((dt, t) => {
    gustMesh.material.opacity += ((gustOn() ? 0.07 : 0) - gustMesh.material.opacity) * Math.min(1, dt * 5);
    gustMesh.rotation.y = t * 2.5;
  });
  motes(L, G, { count: 40, min: [35, 43, -209], max: [53, 88, -191], color: 0xe8dcc8, size: 0.16, speed: 0.2, fall: 0.6, additive: false });
  const owl = D('EN_owl');
  L.enemy('owl1', { mesh: owl, path: [[36, 54, -192], [36, 54, -208]], period: 10, radius: 0.5, height: 1.2, hop: 0.2 });
  L.enemy('owl2', { mesh: owl, path: [[51.8, 66, -208], [51.8, 66, -192]], period: 9, phase: 2, radius: 0.5, height: 1.2, hop: 0.2 });
  L.enemy('owl3', { mesh: owl, path: [[36.4, 78, -193], [36.4, 78, -207]], period: 8, phase: 4, radius: 0.5, height: 1.2, hop: 0.2 });
  // the star chart: step on the telescopes in the order the constellations rise
  const ORDER = ['Lantern', 'Raven', 'Cat', 'Crown'];
  const telPlates = {
    Lantern: L.plate('tel_Lantern', [44, 90, -206.6], { mesh: D('PL_tel_Lantern'), size: 0.75 }),
    Raven: L.plate('tel_Raven', [50.6, 90, -200], { mesh: D('PL_tel_Raven'), size: 0.75 }),
    Cat: L.plate('tel_Cat', [44, 90, -193.4], { mesh: D('PL_tel_Cat'), size: 0.75 }),
    Crown: L.plate('tel_Crown', [37.4, 90, -200], { mesh: D('PL_tel_Crown'), size: 0.75 }),
  };
  const was = {};
  let starIdx = 0;
  let clunkT = 0;
  const glowConst = (name, on) => {
    const c = sky.constellations[name];
    if (!c) return;
    c.line.material.color.setHex(on ? 0xffd67a : 0x8fa6e0);
    c.line.material.opacity = on ? 0.95 : 0.45;
    c.dots.material.color.setHex(on ? 0xfff0b0 : 0xe8eeff);
    c.dots.material.size = on ? 6.5 : 4.2;
  };
  G.onUpdate((dt, t) => {
    if (L.has('stars:done')) return;
    clunkT -= dt;
    for (const name of ORDER) {
      const p = telPlates[name].pressed;
      if (p && !was[name]) {
        if (name === ORDER[starIdx]) {
          glowConst(name, true);
          starIdx++;
          G.toast(`The ${name} shines through the telescope`);
          if (starIdx >= ORDER.length) L.setFlag('stars:done');
        } else if (ORDER.indexOf(name) >= starIdx || starIdx === 0) {
          starIdx = 0;
          for (const n of ORDER) glowConst(n, false);
          if (clunkT <= 0) {
            G.bark('academy_k_18');
            clunkT = 8;
          }
        }
      }
      was[name] = p;
    }
  });
  L.zone([40, 90, -192.2], 3.5, 3, 'any', () => {
    say('academy_e_15', 'academy_na_07');
    G.hint('Stand on the plate behind each telescope, in the order the constellations rise.');
  });
  const zs = M('zip_start');
  const ze = M('zip_end');
  const zipPts = [[zs.x, zs.y + 2.0, zs.z], [33, 95.2, -196.8], [26, 90.5, -201], [ze.x, ze.y, ze.z]];
  L.onFlag('stars:done', async (net) => {
    for (const n of ORDER) glowConst(n, true);
    L.rail('zip', zipPts, { speed: 10, label: 'Ride the starlight', visible: false });
    const curve = new THREE.CatmullRomCurve3(zipPts.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
    const rope = new THREE.Mesh(new THREE.TubeGeometry(curve, 80, 0.06, 8), new THREE.MeshBasicMaterial({ color: 0xfff1b8 }));
    const glow = new THREE.Mesh(new THREE.TubeGeometry(curve, 80, 0.22, 8), new THREE.MeshBasicMaterial({ color: 0xffd67a, transparent: true, opacity: 0.25, depthWrite: false, blending: THREE.AdditiveBlending }));
    L.deco(rope);
    L.deco(glow);
    await G.cutscene('cut:academy_stars', [
      { cam: { pos: [46, 91.6, -197], look: [44, 120, -260], dur: 0 } },
      {
        parallel: [
          { cam: { pos: [42, 92.5, -196], look: [20, 105, -250], dur: 12, ease: 'sine' } },
          { steps: [{ line: 'academy_e_16' }, { line: 'academy_n_14' }, { line: 'academy_e_17' }, { line: 'academy_n_15' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [38, 93, -192], look: [18, 84, -205], dur: 4, ease: 'inOut' } },
          { steps: [{ line: 'academy_n_13' }] },
        ],
      },
    ]);
    G.hint('Grab the rope of starlight by the north-west corner (E) and slide to the clock tower.');
  });

  // ------------------------------------------------------------------ 8: the clock tower
  L.zone(M('cp_clock'), 4, 4, 'any', () => {
    say('academy_k_19', 'academy_na_08');
    G.hint('Climb the turning gears. Mind the pendulums and the clockwork beetles.');
  });
  const stopped = () => L.has('reel:academy');
  const GEARS = [['A', 12.0, -210.0, 2.2, 81.7, 0.6], ['B', 7.6, -211.6, 2.0, 83.4, -0.7], ['C', 3.2, -210.0, 2.0, 85.1, 0.8], ['G', 13.2, -201.0, 2.0, 92.9, 0.75], ['H', 13.2, -206.0, 2.0, 94.6, -0.8], ['I', 13.2, -210.6, 2.0, 96.3, 0.85]];
  const gearBoxes = [];
  for (const [nm, x, z, r, top, sp] of GEARS) {
    const mesh = D('GEAR_' + nm);
    const g = L.block([x - r, top - 0.5, z - r], [x + r, top, z + r], { shape: 'cyl', spin: sp, mesh });
    gearBoxes.push(g.box);
    L.animate(mesh, 'spin', { axis: 'y', speed: sp, when: () => !stopped() });
  }
  L.onFlag('reel:academy', () => gearBoxes.forEach((b) => (b.spin = 0)));
  L.moving([-1.5, 85.9, -198.5], [1.5, 86.4, -196.2], [[0, 86.15, -197.35], [0, 86.15, -197.35], [0, 90.95, -197.35], [0, 90.95, -197.35]], 8, { mesh: D('PISTON') });
  for (const [nm, ph] of [['P1', 0], ['P2', 2.1]]) {
    const mk = L.marker('pend_' + nm);
    L.pendulum(mk.pos, mk.data.length ?? 8.6, 0.7, 4.2, { mesh: D('PEND_' + nm), axis: 'z', radius: 0.75, phase: ph });
  }
  for (const [nm, axis, sp] of [['WG_main', 'z', 0.35], ['WG_west', 'x', -0.5], ['WG_east', 'x', 0.6], ['WG_south', 'z', -0.7], ['WG_south2', 'z', 1.1]]) L.animate(D(nm), 'spin', { axis, speed: sp, when: () => !stopped() });
  const beetle = D('EN_beetle');
  L.enemy('beetle1', { mesh: beetle, path: [[2, 80, -199.5], [14, 80, -199.5]], period: 8, radius: 0.55, height: 0.7 });
  L.enemy('beetle2', { mesh: beetle, path: [[3.5, 91.2, -197.4], [13, 91.2, -197.4]], period: 7, phase: 2, radius: 0.55, height: 0.7 });
  L.enemy('beetle3', { mesh: beetle, path: [[-0.2, 86.4, -207.5], [-0.2, 86.4, -199.5]], period: 6, phase: 1, radius: 0.55, height: 0.7 });
  // the clock hands (hours + minutes) on all four faces
  const hands = [];
  for (const [f, axis, sgn] of [['S', 'z', -1], ['N', 'z', 1], ['W', 'x', 1], ['E', 'x', -1]]) for (const k of ['h', 'm']) hands.push([D(`HAND_${f}_${k}`), axis, sgn, k === 'h' ? 1 / 12 : 1]);
  let clockT = 11.6;
  G.onUpdate((dt) => {
    if (!stopped()) clockT += dt / 400;
    for (const [o, axis, sgn, r] of hands) if (o) o.rotation[axis] = sgn * clockT * r * Math.PI * 2;
  });
  const brakeL = L.plate('brakeL', [3.6, 97.8, -212.6], { mesh: D('PL_brakeL'), size: 0.7 });
  const brakeR = L.plate('brakeR', [9.4, 97.8, -212.6], { mesh: D('PL_brakeR'), size: 0.7 });
  L.zone([6.5, 97.8, -212.5], 4.5, 3, 'any', () => {
    G.bark('academy_k_20');
    G.hint('Both of you on a brake plate — then pull together!');
  });
  const reel = D('REEL');
  const rp = M('reel_pos');
  reel.position.copy(rp);
  reel.scale.setScalar(0.8);
  G.onUpdate((dt, t) => {
    if (!stopped()) reel.rotation.z += dt * 0.6;
    if (!L.has('qte:academy:done') && brakeL.pressed && brakeR.pressed) {
      G.startQTE('qte:academy', { type: 'mash', action: 'interact', label: 'Pull the brakes together!', duration: 5, target: 14 }, () => L.setFlag('reel:academy'));
    }
  });
  L.onFlag('reel:academy', async () => {
    reel.position.set(6.5, 100.4, -210.4);
    reel.rotation.set(0, 0, 0);
    reel.scale.setScalar(1);
    L.burst(reel.position.clone(), 0xffe08a, 40, 5);
    await G.cutscene('cut:academy_outro', [
      { cam: { orbit: [6.5, 99.6, -210.4], radius: 5.2, height: 1.2, lookHeight: 0.8, angleFrom: -40, angleTo: 40, dur: 0 } },
      {
        parallel: [
          { cam: { orbit: [6.5, 99.6, -210.4], radius: 5.2, height: 1.2, lookHeight: 0.8, angleFrom: -40, angleTo: 45, dur: 20, ease: 'sine' } },
          { call: () => {}, skippable: true },
          { steps: [{ line: 'academy_k_21' }, { line: 'academy_e_18' }, { line: 'academy_n_16' }, { line: 'academy_e_19' }, { line: 'academy_na_09' }, { line: 'academy_k_22' }] },
        ],
      },
      { fade: 'out', dur: 1.2 },
    ], { reel });
    G.chapterComplete();
  });
  G.onUpdate((dt, t) => {
    if (L.has('reel:academy')) {
      reel.rotation.y += dt * 1.2;
      reel.position.y = 100.4 + Math.sin(t * 2) * 0.12;
    }
  });
}
