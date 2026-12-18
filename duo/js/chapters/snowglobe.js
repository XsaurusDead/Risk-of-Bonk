// "Snow Globe" — memory: the Christmas market in Cologne, inside a giant snow globe. Map: tools/blender/snowglobe.py.
//
// Route and solutions:
//  1 Plaza (Sokoban): gift A: south, east ×3, south, east ×2, south → star plate A; gift B: west ×4, south ×3
//               → star plate B (Eileen's Notice shows snowflake arrows) → the ribbon gate drops.
//               Photo 1 on top of the tall present (Eileen boosts off Nico).
//  2 Square:    nutcrackers and gingerbread men (stomp / bonk). The carousel spins; photo 2 lies on its
//               canopy (boost from the snow next to it).
//  3 Mulled wine stall: the steam of the giant mug lifts you onto the counter, the second mug's steam
//               through the roof hatch; from the roof, three swinging gingerbread hearts to the viewing deck.
//  4 Ice rink:  floes drift across the cold water; Eileen notices extra floes to the east (photo 3).
//  5 Craftsman's hut (escape room): price tags on the shelf + the wish list on the bench (Notice) → 2947.
//               The storeroom shutter opens for 5 s while the cuckoo-clock button (high ledge) is pressed;
//               the other runs in and pulls the lever (shutter stays). Only Nico can lift the train key.
//  6 Train:     key into the locomotive → the North Pole Express shuttles round the viaduct to the terrace.
//  7 Terrace:   someone shakes the globe — snowstorm, rolling snowballs. Both at the pyramid → QTE (hold)
//               → calm → the reel on top of the pyramid → outro.
import * as THREE from 'three';
import { lightPool, nightSky, mistBanks, motes } from './academy.js';

export const chapter = {
  sky: { top: 0x081430, bottom: 0x2a3c6c, fog: 0x1c2a4c, sun: 0xc8daff },
  env: { fogNear: 70, fogFar: 300, sunDir: [-24, 46, 30], sun: 1.3, hemi: 1.15, ground: 0x6a7a9a, exposure: 1.15, reflections: 0.45, shadow: 30 },
  camScale: 1.0,
};

const RING_R = 74;
const RING_Y = 8;
const ringPt = (a, r = RING_R) => [Math.sin(a) * r, RING_Y, -60 - Math.cos(a) * r];

/** The famous twin-spired cathedral as a fog-free silhouette far behind the glass (inspired, not a copy). */
function cathedral(L) {
  const g = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: 0x0c1022, fog: false });
  const win = new THREE.MeshBasicMaterial({ color: 0xffc070, fog: false });
  const shape = new THREE.Shape();
  const pts = [[-90, 0], [-90, 70], [-80, 70], [-80, 150], [-70, 175], [-62, 240], [-54, 175], [-44, 150], [-44, 70], [-30, 70], [-30, 95], [0, 115], [30, 95], [30, 70], [44, 70], [44, 150], [54, 175], [62, 240], [70, 175], [80, 150], [80, 70], [90, 70], [90, 0]];
  shape.moveTo(...pts[0]);
  for (const p of pts.slice(1)) shape.lineTo(...p);
  const m = new THREE.Mesh(new THREE.ShapeGeometry(shape), mat);
  g.add(m);
  for (const sx of [-62, 62]) {
    for (let k = 0; k < 5; k++) {
      const w = new THREE.Mesh(new THREE.PlaneGeometry(4, 10), win);
      w.position.set(sx + (k % 2 ? 5 : -5), 80 + k * 16, 0.5);
      g.add(w);
    }
    for (let k = 0; k < 7; k++) {
      const c = new THREE.Mesh(new THREE.ConeGeometry(2.2, 14, 4), mat);
      c.position.set(sx + (k - 3) * 4.2, 150 + 7, 0);
      g.add(c);
    }
  }
  for (let k = 0; k < 6; k++) {
    const w = new THREE.Mesh(new THREE.PlaneGeometry(5, 16), win);
    w.position.set(-25 + k * 10, 40, 0.5);
    g.add(w);
  }
  g.position.set(30, -40, -395);
  g.scale.setScalar(0.85);
  g.traverse((o) => (o.frustumCulled = false));
  L.deco(g);
  return g;
}

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/snowglobe.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  const D = (n) => L.dyn(n);
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -25;
  for (const n of ['EN_nut', 'EN_ginger', 'SNOWBALL']) D(n).visible = false;
  const timers = [];
  const after = (sec, fn) => timers.push({ t: sec, fn });
  G.onUpdate((dt) => {
    for (let i = timers.length - 1; i >= 0; i--) {
      timers[i].t -= dt;
      if (timers[i].t <= 0) timers.splice(i, 1)[0].fn();
    }
  });
  const say = (...ids) => ids.forEach((id, i) => after(i * 2.9, () => G.bark(id)));
  const localNear = (p, r) => Object.values(G.players).some((pl) => pl.local && Math.hypot(pl.pos.x - p[0], pl.pos.z - p[2]) < r && Math.abs(pl.pos.y - p[1]) < 1);

  // atmosphere: stars & moon outside the glass, the cathedral, gentle snowfall inside
  lightPool(L, G, { n: 4, gain: 1.1 });
  nightSky(L, { moonDir: [-0.45, 0.5, -0.74], moon: 0xf4f0e0, halo: 0x9fc0ff, size: 52 });
  cathedral(L);
  motes(L, G, { count: 420, min: [-70, 0, -140], max: [70, 45, 20], color: 0xffffff, size: 0.16, speed: 0.4, fall: 1.4, additive: false });
  mistBanks(L, G, { count: 10, min: [-60, 0.4, -140], max: [60, 1.6, 10], color: 0xdce8ff, opacity: 0.12, size: [18, 30] });
  const cps = [['start', 'spawn_nico'], ['square', 'cp_square'], ['stall', 'cp_stall'], ['roof', 'cp_roof'], ['deck', 'cp_deck'], ['rink', 'cp_rink'], ['rink2', 'cp_rink2'], ['hut', 'cp_hut'], ['station', 'cp_station'], ['terrace', 'cp_terrace']];
  for (const [id, m] of cps) L.checkpoint(id, M(m), 2.6, { noLamp: true });

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:snowglobe_intro', [
      { cam: { pos: [0, 44, 30], look: [0, 6, -70], dur: 0 } },
      { fade: 'in', dur: 1.4 },
      {
        parallel: [
          { cam: { pos: [-26, 16, 4], look: [0, 10, -40], dur: 12, ease: 'sine' } },
          { steps: [{ line: 'snowglobe_k_01' }, { line: 'snowglobe_e_01' }, { line: 'snowglobe_n_01' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [2.6, 2.0, 31], look: [0, 1.2, 24.5], dur: 6, ease: 'inOut' } },
          { steps: [{ line: 'snowglobe_e_02' }, { line: 'snowglobe_n_02' }, { line: 'snowglobe_k_02' }, { line: 'snowglobe_na_01' }] },
        ],
      },
    ]);
    G.hint('Nico: Bonk pushes the giant presents one step. Both golden stars need a present to open the ribbon gate.');
  });

  // ------------------------------------------------------------------ 1: the plaza (Sokoban)
  const gxz = (i, j) => [-10 + 2.5 * i + 1.25, 22 - 2.5 * j - 1.25];
  const gHome = { A: gxz(1, 1), B: gxz(6, 1) };
  const gifts = {};
  for (const k of ['A', 'B']) {
    const [x, z] = gHome[k];
    gifts[k] = L.crate('gift' + k, [x - 1.0, 0, z - 1.0], [x + 1.0, 1.9, z + 1.0], { mesh: D('GIFT_' + k), step: 2.5 });
  }
  const ga = gxz(6, 4), gb = gxz(2, 4);
  const GA = L.plate('GA', [ga[0], 0, ga[1]], { mesh: D('PL_GA'), size: 1.0 });
  const GB = L.plate('GB', [gb[0], 0, gb[1]], { mesh: D('PL_GB'), size: 1.0 });
  for (let k = 0; k < 7; k++) L.hidden('flake' + k, null, null, { mesh: D('FLAKE_' + k), solid: false, range: 14 });
  L.door('ribbon', null, null, () => GA.pressed && GB.pressed, { mesh: D('RIBBON'), slide: [0, -3.0, 0], speed: 0.5 });
  L.onFlag('door:ribbon', () => G.toast('The ribbon falls — the market is open!'));
  L.zone([0, 0, 16], 6, 3, 'any', () => say('snowglobe_k_03', 'snowglobe_na_02'));
  let flakeSeen = false;
  G.onUpdate(() => {
    const e = G.players.eileen;
    if (!flakeSeen && e?.noticing && e.pos.z > 8 && e.pos.z < 24) {
      flakeSeen = true;
      G.bark('snowglobe_e_03');
    }
    // a present pushed into a corner can be called back: stand on its star while it's stuck… (fallback below)
  });
  // fallback reset: both stand on the plaza's centre for 3 s while no gate → presents go home
  let resetT = 0;
  G.onUpdate((dt) => {
    if (L.has('door:ribbon')) return;
    const n = G.players.nico, e = G.players.eileen;
    const near = (p) => p && Math.hypot(p.pos.x, p.pos.z - 24.5) < 1.6;
    resetT = near(n) && near(e) ? resetT + dt : 0;
    if (resetT > 3 && localNear([0, 0, 24.5], 1.6)) {
      resetT = -999;
      for (const k of ['A', 'B']) {
        const [x, z] = gHome[k];
        L.slideCrate(gifts[k], new THREE.Vector3(x, 0.95, z));
      }
      G.toast('The presents hop back to where they were');
      after(1, () => (resetT = 0));
    }
  });
  L.collectible('photo1', M('photo1'), 'Photo: two cold noses at the Christmas market');

  // ------------------------------------------------------------------ 2: the market square
  L.zone(M('cp_square'), 6, 3, 'any', () => say('snowglobe_k_04', 'snowglobe_n_03'));
  const nut = D('EN_nut'), gin = D('EN_ginger');
  L.enemy('nut1', { mesh: nut, path: [[-16, 0, 2], [-16, 0, -22], [16, 0, -22], [16, 0, 2]], loop: true, period: 34, radius: 0.55, height: 2.5, wobble: 0.6 });
  L.enemy('nut2', { mesh: nut, path: [[-20, 0.1, -79], [20, 0.1, -79]], period: 12, radius: 0.55, height: 2.5, wobble: 0.6 });
  L.enemy('gin1', { mesh: gin, path: [[-8, 0, -1], [8, 0, -1]], period: 7, radius: 0.55, height: 1.5, hop: 0.35 });
  L.enemy('gin2', { mesh: gin, path: [[10, 0, -19], [-10, 0, -19]], period: 8, phase: 2, radius: 0.55, height: 1.5, hop: 0.35 });
  L.enemy('gin3', { mesh: gin, path: [[-20, 0.1, -101], [20, 0.1, -101]], period: 10, phase: 4, radius: 0.55, height: 1.5, hop: 0.35 });
  // the carousel and its canopy (both spin)
  const car = M('carousel');
  const sp = 0.45;
  L.block([car.x - 7, 0.4, car.z - 7], [car.x + 7, 1.2, car.z + 7], { shape: 'cyl', spin: sp, mesh: D('CAROUSEL') });
  L.block([car.x - 8.2, 4.8, car.z - 8.2], [car.x + 8.2, 5.2, car.z + 8.2], { shape: 'cyl', spin: sp, mesh: D('CANOPY') });
  L.animate(D('CAROUSEL'), 'spin', { axis: 'y', speed: sp });
  L.animate(D('CANOPY'), 'spin', { axis: 'y', speed: sp });
  L.zone([car.x, 0, car.z], 9, 3, 'any', () => {
    say('snowglobe_e_04', 'snowglobe_n_04');
    G.hint('Something lies on the carousel roof. Eileen: jump off Nico’s head from the snow beside it.');
  });
  L.collectible('photo2', M('photo2'), 'Photo: the carousel ride (somebody was dizzy)');

  // ------------------------------------------------------------------ 3: the mulled wine stall
  L.zone([0, 0, -22], 5, 3, 'any', () => {
    say('snowglobe_k_05', 'snowglobe_e_05');
    G.hint('Walk into the steam beside the giant mug: it lifts you up to the counter.');
  });
  const steam = [];
  for (const [mn, mx] of [[[-2.6, -0.5, -26.1], [2.6, 14.5, -20.9]], [[-2.4, 9.0, -38.4], [2.4, 24.5, -33.6]]]) {
    L.fan(mn, mx, 56, { particles: 0xffffff });
    const h = mx[1] - mn[1];
    const col = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 1.8, h, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.06, depthWrite: false, side: THREE.DoubleSide }));
    col.position.set((mn[0] + mx[0]) / 2, mn[1] + h / 2, (mn[2] + mx[2]) / 2);
    L.deco(col);
    steam.push(col);
  }
  G.onUpdate((dt, t) => steam.forEach((c, k) => (c.rotation.y = t * (0.8 + k * 0.3))));
  L.zone(M('cp_roof'), 5, 3, 'any', () => say('snowglobe_k_06', 'snowglobe_n_05', 'snowglobe_e_06'));
  const hearts = [];
  [-49, -54.5, -60].forEach((z, k) => {
    const pts = [[-4, 17.6, z], [-2.1, 18.15, z], [0, 18.4, z], [2.1, 18.15, z], [4, 17.6, z]];
    const m = L.moving([-1.5, 18.225, z - 1.4], [1.5, 18.575, z + 1.4], pts, 8, { mesh: D('HEART_' + k), phase: -k * 0.35 });
    hearts.push([m, D('RIBBON_' + k), z]);
  });
  G.onUpdate(() => {
    for (const [m, rib] of hearts) {
      const x = m.box.cx, y = m.box.max.y;
      rib.rotation.z = Math.atan2(x, 29.6 - y);
      m.mesh.rotation.z = rib.rotation.z * 0.5;
    }
  });

  // the garland zipline from the viewing deck down to the rink
  L.rail('slide', ['zip_deck', 'zip_mid1', 'zip_mid2', 'zip_rink'].map((n) => M(n).toArray()), { speed: 11, label: 'Slide down the garland', visible: false });
  L.zone(M('cp_deck'), 3, 3, 'any', () => G.hint('Grab the garland (E) and slide down to the ice rink.'));

  // ------------------------------------------------------------------ 4: the ice rink
  L.zone(M('cp_rink'), 5, 3, 'any', () => {
    say('snowglobe_k_07');
    G.hint('Hop from floe to floe. The cold water sends you back.');
  });
  [-85, -90, -95].forEach((z, k) => {
    L.moving([-1.7, -0.35, z - 1.7], [1.7, 0.2, z + 1.7], [[-6, -0.075, z], [-6, -0.075, z], [6, -0.075, z], [6, -0.075, z]], 7, { mesh: D('FLOE_' + k), phase: k * 2.3 });
  });
  [12.5, 17.5].forEach((x, k) => L.hidden('hf' + k, [x - 1.5, -0.25, -91.5], [x + 1.5, 0.15, -88.5], { mesh: D('HFLOE_' + k), range: 13 }));
  L.zone([6, 0, -90], 3, 3, 'eileen', () => G.bark('snowglobe_na_03'));
  L.collectible('photo3', M('photo3'), 'Photo: holding hands on the ice');

  // ------------------------------------------------------------------ 5: the craftsman's hut (escape room)
  L.zone(M('cp_hut'), 4, 3, 'any', () => {
    say('snowglobe_k_08', 'snowglobe_e_07', 'snowglobe_na_04');
    G.hint('A four-digit lock on the back door. Eileen: hold Notice at the workbench.');
  });
  L.hidden('wish', null, null, { mesh: D('WISHLIST'), solid: false, range: 6 });
  let wishSeen = false;
  G.onUpdate(() => {
    if (!wishSeen && L.hiddens.find((h) => h.id === 'wish')?.reveal > 0.8) {
      wishSeen = true;
      G.bark('snowglobe_e_08');
    }
  });
  L.codeLock('hut', M('lock_pos'), '2947', { title: 'The Craftsman’s Back Door', hint: 'Four digits: the prices on the shelf, in the order of the wish list.', label: 'Try the number lock' });
  L.door('hut', null, null, () => L.has('code:hut'), { mesh: D('HUTDOOR'), slide: [3.6, 0, 0], speed: 0.6 });
  L.button('cuckoo', [-8, 4.8, -107.7], 5, { mesh: D('BT_cuckoo'), size: 0.8 });
  const sh = D('SHUTTER');
  const shBlk = L.block([5.85, 0, -125.45], [6.15, 3.4, -118.45], { mesh: sh });
  const shY0 = sh.position.y;
  let shOpen = 0;
  G.onUpdate((dt) => {
    const want = L.active('cuckoo') || L.has('lever:store') ? 1 : 0;
    shOpen += (want - shOpen) * Math.min(1, dt * (want ? 6 : 3));
    sh.position.y = shY0 + shOpen * 3.2;
    shBlk.box.solid = shOpen < 0.6;
  });
  L.zone([2, 0, -121], 4, 3, 'any', () => {
    G.bark('snowglobe_k_09');
    G.hint('Timed: the cuckoo-clock button (up on the ledge by the door) opens the storeroom shutter for 5 seconds.');
  });
  L.lever('store', [12.2, 0, -124.8], { mesh: D('LV_store'), handle: D('LVH_store'), label: 'Prop the shutter open' });
  L.breakable('crate', null, null, { mesh: D('BRK_crate'), onBreak: () => L.burst(new THREE.Vector3(11.6, 1, -120), 0xffd060, 30, 5) });
  L.item('key', [9, 0, -124], { mesh: D('IT_key'), kind: 'key', who: 'nico', label: 'Take the train key' });
  L.onFlag('cp:station', () => {});

  // ------------------------------------------------------------------ 6: the train
  L.zone(M('cp_station'), 5, 3, 'any', () => G.bark('snowglobe_k_10'));
  L.socket('loco', [6.5, 8, -131.3], 'key', { label: 'Put the key in the locomotive', snap: [7.4, 10.6, -133.6] });
  const cars = [['LOCO', 0.1], ['WAGON_1', 0.05], ['WAGON_2', 0.0]].map(([n, off]) => {
    const mesh = D(n);
    const [x, y, z] = ringPt(off);
    const b = L.block([x - 1.6, y + 0.35, z - 1.6], [x + 1.6, y + 0.85, z + 1.6], { mesh });
    return { mesh, off, b };
  });
  let trainT0 = null;
  L.onFlag('sock:loco', () => {
    trainT0 = L.time;
    const it = L.items.find((i) => i.id === 'key');
    if (it) after(0.8, () => (it.mesh.visible = false));
    G.bark('snowglobe_n_06');
    G.hint('The train leaves every minute — hop onto a wagon and get off at the pyramid terrace.');
  });
  const A1 = Math.PI / 2 - 0.05;
  const CYCLE = 56;
  const ease = (k) => k * k * (3 - 2 * k);
  G.onUpdate((dt, t) => {
    let s = 0;
    if (trainT0 !== null) {
      const u = (((t - trainT0) % CYCLE) + CYCLE) % CYCLE;
      if (u < 6) s = 0;
      else if (u < 28) s = ease((u - 6) / 22);
      else if (u < 34) s = 1;
      else s = 1 - ease((u - 34) / 22);
    }
    const a = s * A1;
    for (const c of cars) {
      const ang = a + c.off;
      const [x, y, z] = ringPt(ang);
      c.b.box.moveTo(x, y + 0.6, z);
      c.mesh.position.set(x, y + 0.6, z);
      c.mesh.rotation.y = Math.atan2(Math.cos(ang), Math.sin(ang));
    }
  });
  let rideSaid = false;
  G.onUpdate(() => {
    if (rideSaid || trainT0 === null) return;
    if (Object.values(G.players).some((p) => cars.some((c) => p.body.ground === c.b.box))) {
      rideSaid = true;
      after(4, () => G.bark('snowglobe_e_09'));
    }
  });

  // ------------------------------------------------------------------ 7: the terrace, the storm, the QTE
  const pyr = M('pyr');
  const pyramid = D('PYRAMID'), prop = D('PROPELLER');
  L.animate(pyramid, 'spin', { axis: 'y', speed: 0.35 });
  L.animate(prop, 'spin', { axis: 'y', speed: 0.9 });
  const reel = D('REEL');
  reel.visible = false;
  L.trigger([53.5, 7.5, -71.5], [71, 12, -48.5], 'both', () => L.setFlag('storm'));
  const storm = { on: false, k: 0 };
  const balls = [];
  const sbTpl = D('SNOWBALL');
  const lanes = [
    { ax: 'x', c: -67.5, from: 54, to: 71, period: 4.2, ph: 0 },
    { ax: 'x', c: -52.5, from: 71, to: 54, period: 3.6, ph: 1.4 },
    { ax: 'z', c: 56, from: -71, to: -49, period: 5.0, ph: 2.2 },
  ];
  for (const ln of lanes) {
    const m = sbTpl.clone(true);
    m.visible = false;
    L.deco(m);
    const box = { min: new THREE.Vector3(), max: new THREE.Vector3() };
    L.hazard(m, (t) => {
      if (!storm.on || L.has('qte:snow:done')) {
        m.visible = false;
        box.min.set(0, -99, 0);
        box.max.set(0, -98, 0);
        return box;
      }
      m.visible = true;
      const u = (((t + ln.ph) / ln.period) % 1 + 1) % 1;
      const v = ln.from + (ln.to - ln.from) * u;
      const x = ln.ax === 'x' ? v : ln.c;
      const z = ln.ax === 'x' ? ln.c : v;
      m.position.set(x, RING_Y + 0.15 + 1.3, z);
      if (ln.ax === 'x') m.rotation.z = -v / 1.3;
      else m.rotation.x = v / 1.3;
      box.min.set(x - 1.2, RING_Y, z - 1.2);
      box.max.set(x + 1.2, RING_Y + 2.6, z + 1.2);
      return box;
    });
    balls.push(m);
  }
  void balls;
  L.onFlag('storm', async () => {
    storm.on = true;
    if (L.scene.fog) {
      storm.near = L.scene.fog.near;
      storm.far = L.scene.fog.far;
    }
    await G.cutscene('cut:snowglobe_storm', [
      { cam: { pos: [44, 22, -36], look: [62, 10, -60], dur: 0 } },
      {
        parallel: [
          { cam: { pos: [40, 30, -84], look: [62, 10, -60], dur: 7, ease: 'sine' } },
          { steps: [{ line: 'snowglobe_k_11' }, { line: 'snowglobe_na_05' }, { line: 'snowglobe_n_07' }, { line: 'snowglobe_e_10' }] },
        ],
      },
    ]);
    G.hint('The globe is being shaken! Dodge the snowballs and get to the pyramid together.');
  });
  const blizzard = motes(L, G, { count: 600, min: [44, 8, -80], max: [80, 30, -40], color: 0xffffff, size: 0.2, speed: 2.0, fall: 9, additive: false });
  blizzard.visible = false;
  G.onUpdate((dt, t) => {
    const calm = L.has('qte:snow:done');
    const target = storm.on && !calm ? 1 : 0;
    storm.k += (target - storm.k) * Math.min(1, dt * 1.5);
    blizzard.visible = storm.k > 0.05;
    blizzard.material.opacity = storm.k;
    L.group.position.set(Math.sin(t * 31) * 0.12 * storm.k, Math.sin(t * 23) * 0.08 * storm.k, Math.cos(t * 27) * 0.12 * storm.k);
    if (L.scene.fog && storm.near !== undefined) {
      L.scene.fog.near = storm.near * (1 - storm.k * 0.8);
      L.scene.fog.far = storm.far * (1 - storm.k * 0.7);
    }
    if (storm.on && !calm) {
      const n = G.players.nico, e = G.players.eileen;
      const near = (p) => p && Math.hypot(p.pos.x - pyr.x, p.pos.z - pyr.z) < 6 && p.pos.y > 7.5;
      if (near(n) && near(e)) {
        G.startQTE('qte:snow', { type: 'hold', action: 'interact', label: 'Hold on to each other!', duration: 5, target: 2.4 }, () => L.setFlag('reel:snowglobe'));
      }
    }
  });
  L.onFlag('reel:snowglobe', async () => {
    const rp = M('reel_pos');
    reel.visible = true;
    reel.position.copy(rp);
    L.burst(rp.clone(), 0xffe08a, 40, 5);
    await G.cutscene('cut:snowglobe_outro', [
      { cam: { orbit: [rp.x, rp.y - 4, rp.z], radius: 10, height: 2, lookHeight: 3.5, angleFrom: 80, angleTo: 120, dur: 0 } },
      {
        parallel: [
          { cam: { orbit: [rp.x, rp.y - 4, rp.z], radius: 11, height: 3, lookHeight: 3.5, angleFrom: 80, angleTo: 150, dur: 20, ease: 'sine' } },
          { steps: [{ line: 'snowglobe_k_12' }, { line: 'snowglobe_e_11' }, { line: 'snowglobe_n_08' }, { line: 'snowglobe_e_12' }, { line: 'snowglobe_na_06' }, { line: 'snowglobe_k_13' }] },
        ],
      },
      { fade: 'out', dur: 1.2 },
    ], { reel });
    G.chapterComplete();
  });
  const reelY = M('reel_pos').y;
  G.onUpdate((dt, t) => {
    if (reel.visible) {
      reel.rotation.y += dt * 1.1;
      reel.position.y = reelY + Math.sin(t * 2) * 0.15;
    }
  });
}
