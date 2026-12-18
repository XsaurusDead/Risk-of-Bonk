// Chapter 2 — "Wild at Heart": tiny Nico & Eileen in a giant Kölner Zoo (map: tools/blender/zoo.py).
// Nico leaned on a gate, every animal is out, and Klopsi is thrilled ("my people!").
//
// Route and solutions (the path runs towards -z):
//  A Entrance plaza: the turnstile is dead and jammed. Eileen crawls through the mouse hole into the
//    ticket booth and flips the power-strip switch; Nico bonks the ice cream out of the rotor. Geese.
//    Photo 1 on the bench seat (Eileen boosts off Nico's head).
//  B Elephant yard: the hippo-house door opens when both elephant scales carry a hay bale (players are
//    too light). The hay pen is bolted from inside: Eileen squeezes under the fence through the goose
//    hole and slides the bolt. Sokoban: bale 1 south ×3 then west ×2, bale 2 south ×3 then east ×1.
//    The bell outside resets the bales.
//  C Hippo house: stones, a surfacing hippo and a drifting log → island. Eileen boosts onto the keeper's
//    rock and stands on the button (drawbridge down for 9 s) → Nico runs across and pulls the lock lever
//    (bridge stays down). Photo 2: Eileen notices hidden leaf steps from the keeper's rock to a palm top.
//  D Aquarium (escape room 1): Nico bonks the toppled shelf off the whiteboard: "code = tank numbers of
//    clownfish · seahorses · gecko". The numbers are worn off — Eileen notices them: 4, 7, 2 → 472.
//  E Rainforest house: fallen trunk → giant leaf pads → mist updraft → canopy walk with monkeys → basket
//    ferry → vine zipline down. Photo 3 on the giant flower (side leaf + second mist vent).
//  F Penguin bay + keeper's shed (escape room 2): ice floes, chicks, the sea lion bounces you up the
//    cliff. Shed: Eileen through the cat flap, unbolts the door. Feeding board (two times only visible
//    with Notice): elephants 9:00, penguins 10:30, sea lions 11:15, hippos 14:00 → cabinet code E-P-S-H.
//    Fuse → Nico bonks the ivy off the fuse box → fuse in → elephant-house doors open.
//  G Elephant house: climb the hay stairs to the loft, both tickle the trunk (QTE) → the elephant sneezes
//    the reel piece out → outro.
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x6f9fe0, bottom: 0xf4e4c8, fog: 0xe3e9e6, sun: 0xfff0d6 },
  env: { fogNear: 70, fogFar: 260, sunDir: [-16, 30, 14], sun: 2.1, hemi: 1.15, ground: 0x8a7a5a, exposure: 1.05, reflections: 0.6, shadow: 30 },
  camScale: 1.1,
};

// per-area atmosphere: fog colour/range, hemisphere + sun strength (blended by the players' z)
const ATMOS = [
  { z: 40, fog: 0xe3e9e6, near: 70, far: 260, hemi: 1.15, sun: 2.1 }, // A/B outdoors
  { z: -96, fog: 0xdfe8d8, near: 45, far: 170, hemi: 1.05, sun: 1.7 }, // C hippo house (humid)
  { z: -180, fog: 0x0b1730, near: 18, far: 95, hemi: 0.42, sun: 0.5 }, // D aquarium (dark)
  { z: -252, fog: 0xa9c6a2, near: 22, far: 120, hemi: 1.0, sun: 1.5 }, // E rainforest (misty)
  { z: -344, fog: 0xe4edf4, near: 60, far: 230, hemi: 1.2, sun: 2.2 }, // F penguin bay (cold)
  { z: -428, fog: 0x3b2a1c, near: 26, far: 120, hemi: 0.55, sun: 0.8 }, // G elephant house (warm, dim)
];
// a small pool of point lights moved to wherever the players are
const LIGHTS = [
  { z: [-2, -22], at: [[-24, 9, -10, 0xffd59a, 26]] }, // ticket booth
  { z: [-181, -250], at: [[-20, 9, -192, 0x5aa8ff, 30], [20, 9, -211, 0x5aa8ff, 30], [-20, 9, -230, 0xffb060, 26]] },
  { z: [-392, -414], at: [[-23, 13, -403, 0xffd59a, 26]] },
  { z: [-428, -496], at: [[-12, 22, -450, 0xffc27a, 40], [12, 22, -470, 0xffc27a, 40], [0, 18, -462, 0xffe0b0, 26]] },
];

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/zoo.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  const A = (n) => M(n).toArray();
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -20;

  // templates for enemies stay hidden
  const T = { goose: L.dyn('EN_goose'), monkey: L.dyn('EN_monkey'), penguin: L.dyn('EN_penguin') };
  for (const t of Object.values(T)) t.visible = false;

  const cps = [['start', 'cp_A'], ['yard', 'cp_B'], ['pen', 'cp_B2'], ['hippo', 'cp_C'], ['island', 'cp_C2'], ['bank', 'cp_C3'], ['aquarium', 'cp_D'],
    ['jungle', 'cp_E'], ['mist', 'cp_E2'], ['canopy', 'cp_E3'], ['vine', 'cp_E4'], ['bay', 'cp_F'], ['floe', 'cp_F2'], ['shore', 'cp_F3'], ['elephants', 'cp_G'], ['loft', 'cp_G2']];
  for (const [id, m] of cps) L.checkpoint(id, M(m), 3.0, { noLamp: id === 'start' });

  // ------------------------------------------------------------------ atmosphere + light pool
  const hemi = L.scene.children.find((o) => o.isHemisphereLight);
  const sun = L.scene.children.find((o) => o.isDirectionalLight);
  const pool = [0, 1, 2].map(() => {
    const p = new THREE.PointLight(0xffffff, 0, 30, 1.6);
    L.deco(p);
    return p;
  });
  const fogC = new THREE.Color(), cA = new THREE.Color(), cB = new THREE.Color();
  G.onUpdate((dt) => {
    const P = G.players;
    const z = ((P.nico?.pos.z ?? 0) + (P.eileen?.pos.z ?? 0)) / 2;
    let i = 0;
    while (i < ATMOS.length - 1 && z < ATMOS[i + 1].z) i++;
    const a = ATMOS[i], b = ATMOS[Math.min(i + 1, ATMOS.length - 1)];
    // blend over the last 8 m before the next area
    const k = b === a ? 0 : THREE.MathUtils.clamp((a.z - z - (a.z - b.z - 8)) / 8, 0, 1);
    cA.setHex(a.fog);
    cB.setHex(b.fog);
    fogC.copy(cA).lerp(cB, k);
    const s = Math.min(1, dt * 2.5);
    if (L.scene.fog) {
      L.scene.fog.color.lerp(fogC, s);
      L.scene.fog.near += (a.near + (b.near - a.near) * k - L.scene.fog.near) * s;
      L.scene.fog.far += (a.far + (b.far - a.far) * k - L.scene.fog.far) * s;
    }
    if (hemi) hemi.intensity += (a.hemi + (b.hemi - a.hemi) * k - hemi.intensity) * s;
    if (sun) sun.intensity += (a.sun + (b.sun - a.sun) * k - sun.intensity) * s;
    const set = LIGHTS.find((l) => z < l.z[0] + 6 && z > l.z[1] - 6);
    pool.forEach((p, j) => {
      const d = set?.at[j];
      if (d) {
        p.position.set(d[0], d[1], d[2]);
        p.color.setHex(d[3]);
        p.distance = d[4];
      }
      p.intensity += ((d ? 60 : 0) - p.intensity) * s;
    });
  });

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:zoo_intro', [
      { cam: { pos: [0, 42, 60], look: [0, 22, 34], dur: 0 } },
      { fade: 'in', dur: 1.2 },
      {
        parallel: [
          { cam: { pos: [14, 18, 40], look: [0, 10, 10], dur: 9, ease: 'sine' } },
          { steps: [{ line: 'zoo_k_01' }, { line: 'zoo_n_01' }, { line: 'zoo_e_01' }, { line: 'zoo_n_02' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [-10, 6, 14], look: [8, 6, -22], dur: 8, ease: 'inOut' } },
          { steps: [{ line: 'zoo_e_02' }, { line: 'zoo_n_03' }, { line: 'zoo_na_01' }, { line: 'zoo_k_02' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [3.5, 2.6, 29], look: [0, 1.2, 24], dur: 6, ease: 'inOut' } },
          { steps: [{ line: 'zoo_e_03' }, { line: 'zoo_k_03' }, { line: 'zoo_na_02' }] },
        ],
      },
    ]);
    G.hint('Find a way through the turnstile. Eileen fits through small gaps; Nico bonks things that are stuck.');
  });

  // ================================================================== A: entrance plaza
  const turn = L.dyn('TURNSTILE');
  const tz = -22;
  const gate = L.door('turnstile', [2.6, 0, tz - 1], [13.4, 16, tz + 1], () => L.has('lever:power') && L.has('brk:icecream'), { mesh: turn, slide: [0, 0, 0] });
  let turnA = 0;
  G.onUpdate((dt) => {
    if (L.has('door:turnstile') && turnA < Math.PI / 2) {
      turnA = Math.min(Math.PI / 2, turnA + dt * 1.2);
      turn.rotation.y = turnA;
    }
  });
  L.block([7.4, 0, tz - 0.6], [8.6, 16, tz + 0.6], { invisible: true });
  L.breakable('icecream', null, null, { mesh: L.dyn('BRK_icecream'), color: 0xf29bb0 });
  L.lever('power', A('lever_power'), { label: 'Flip the switch', range: 2.6, who: 'any' });
  // the rocker: a glowing red switch on the power strip (built here so it can flip)
  const rocker = new THREE.Mesh(new THREE.CapsuleGeometry(0.35, 0.9, 4, 10), new THREE.MeshStandardMaterial({ color: 0xd23a2a, emissive: 0x551008, roughness: 0.35 }));
  rocker.rotation.z = Math.PI / 2;
  rocker.position.copy(M('lever_power')).add(new THREE.Vector3(0, 0.25, 0));
  rocker.rotation.x = 0.35;
  L.deco(rocker);
  L.onFlag('lever:power', () => {
    rocker.rotation.x = -0.35;
    rocker.material.emissive.setHex(0x22aa44);
    rocker.material.color.setHex(0x3ac05a);
    G.bark('zoo_e_05');
  });
  L.zone([8, 0, -16], 6, 5, 'any', () => {
    G.bark('zoo_k_04');
    setTimeout(() => G.bark('zoo_k_05'), 3200);
  });
  L.zone([-12.5, 0, -9], 2.2, 3, 'nico', () => G.bark('zoo_n_04'));
  L.zone([-15.6, 0.3, -9], 1.4, 3, 'eileen', () => G.bark('zoo_e_04'));
  L.onFlag('brk:icecream', () => G.bark('zoo_n_05'));
  L.onFlag('door:turnstile', () => G.toast('The turnstile turns!'));
  // geese on the plaza
  L.enemy('goose1', { mesh: T.goose, path: [[-6, 0, 10], [-6, 0, -6], [4, 0, -12]], period: 9, radius: 0.55, height: 1.15 });
  L.enemy('goose2', { mesh: T.goose, path: [[14, 0, 12], [26, 0, 0]], period: 7, radius: 0.55, height: 1.15, phase: 2 });
  L.zone([0, 0, 8], 9, 4, 'any', () => {
    G.bark('zoo_k_06');
    setTimeout(() => G.bark('zoo_n_06'), 3300);
    setTimeout(() => G.bark('zoo_e_06'), 5800);
  });
  L.collectible('photo1', A('photo1'), 'The first ticket');

  // ================================================================== B: elephant yard, hay pen
  L.enemy('goose3', { mesh: T.goose, path: [[-22, 0, -40], [-22, 0, -76], [-14, 0, -86]], period: 12, radius: 0.55, height: 1.15 });
  L.enemy('goose4', { mesh: T.goose, path: [[14, 0, -40], [24, 0, -54]], period: 6, radius: 0.55, height: 1.15, phase: 1 });
  L.zone(M('cp_B'), 8, 4, 'any', () => {
    G.bark('zoo_k_07');
    setTimeout(() => G.bark('zoo_n_07'), 3600);
    setTimeout(() => G.bark('zoo_k_08'), 6000);
    setTimeout(() => G.bark('zoo_e_07'), 9000);
  });
  L.zone([0, 0, -64], 4, 4, 'any', () => {
    if (L.has('lever:pen')) return;
    G.bark('zoo_k_09');
    setTimeout(() => G.bark('zoo_na_03'), 3400);
  });
  L.door('pengate', [-3, 0, -68.3], [3, 7.6, -67.5], () => L.has('lever:pen'), { mesh: L.dyn('PEN_GATE'), slide: [5.8, 0, 0], speed: 0.7 });
  L.lever('pen', [-7.4, 0, -71], { mesh: L.dyn('LV_pen'), label: 'Slide the bolt', range: 2.0 });
  L.onFlag('lever:pen', () => {
    G.bark('zoo_e_08');
    setTimeout(() => G.bark('zoo_n_08'), 4200);
    G.hint('Nico: Bonk a bale to push it one step. Both elephant scales need a bale.');
  });
  const CELL = 3;
  const cell = (c, r) => [-7.5 + CELL * c, 0, -70 - CELL * r];
  const bales = [['bale1', 'BALE_1', cell(2, 1)], ['bale2', 'BALE_2', cell(4, 1)]].map(([id, dyn, p]) =>
    L.crate(id, [p[0] - 1.5, 0, p[2] - 1.5], [p[0] + 1.5, 1.8, p[2] + 1.5], { mesh: L.dyn(dyn), step: CELL }),
  );
  const homes = bales.map((c) => c.center.clone());
  const scales = [cell(0, 4), cell(5, 4)].map((p, k) => ({ p, top: L.dyn('SCALE_' + (k + 1)), needle: L.dyn('NEEDLE_' + (k + 1)), y0: L.dyn('SCALE_' + (k + 1)).position.y, on: false }));
  const loaded = (s) => bales.some((c) => Math.abs(c.center.x - s.p[0]) < 0.6 && Math.abs(c.center.z - s.p[2]) < 0.6 && c.t >= 1);
  G.onUpdate((dt) => {
    for (const s of scales) {
      s.on = loaded(s);
      s.top.position.y += (s.y0 + (s.on ? -0.12 : 0) - s.top.position.y) * Math.min(1, dt * 8);
      s.needle.rotation.z += ((s.on ? -1.9 : 0) - s.needle.rotation.z) * Math.min(1, dt * 3);
    }
  });
  L.door('hippogate', [-6, 0, -94.3], [6, 13, -92.7], () => scales.every((s) => s.on), { mesh: L.dyn('GATE_C'), slide: [0, 12.6, 0], speed: 0.45 });
  L.onFlag('door:hippogate', () => G.bark('zoo_k_11'));
  // the bell brings fresh hay (resets the bales that are not on a scale)
  let bellSwing = 0;
  L.zone(M('bell'), 1.6, 3, 'any', () => {
    bellSwing = 1;
    if (L.has('door:hippogate')) return;
    bales.forEach((c, i) => {
      const onScale = scales.some((s) => Math.abs(c.center.x - s.p[0]) < 0.6 && Math.abs(c.center.z - s.p[2]) < 0.6);
      if (!onScale && c.center.distanceTo(homes[i]) > 0.1) L.slideCrate(c, homes[i]);
    });
    G.toast('Ding! Fresh hay.');
  }, { once: false });
  L.zone(M('bell'), 5, 3, 'any', () => G.bark('zoo_k_10'));
  G.onUpdate((dt) => {
    if (bellSwing > 0) bellSwing = Math.max(0, bellSwing - dt * 0.5);
  });

  // ================================================================== C: hippo house
  L.zone(M('cp_C'), 6, 4, 'any', () => {
    G.bark('zoo_e_09');
    setTimeout(() => G.bark('zoo_k_12'), 3000);
  });
  // the hippo surfaces (back = platform) and dives on a 10 s cycle
  const hip = L.dyn('HIPPO_1');
  const upY = 0.3;
  L.moving([-1.6, upY - 0.6, -116], [1.6, upY, -111], [[0, upY - 0.3, -113.5], [0, upY - 0.3, -113.5], [0, -3.2, -113.5], [0, -3.2, -113.5]], 10, { mesh: hip });
  L.zone([0, 0, -110], 3, 3, 'any', () => G.bark('zoo_n_09'));
  // a second (sleepy) hippo bobs by the wall
  const hip2 = L.dyn('HIPPO_2');
  hip2.position.set(-18, -3.9, -146);
  L.animate(hip2, 'bob', { amp: 0.35, speed: 0.8 });
  // the drifting log
  L.moving([-3.2, -0.2, -123.6], [3.2, 0.25, -121.4], [[-6, 0.025, -122.5], [6, 0.025, -122.5]], 7, { mesh: L.dyn('LOG_1') });
  // drawbridge: Eileen holds the button up on the keeper's rock, Nico runs, Nico locks it
  L.button('bridge', A('btn_bridge'), 9, { size: 0.9 });
  const bridgeMesh = L.dyn('DRAWBRIDGE');
  const bridge = L.block([-2.5, 0.1, -152], [2.5, 0.6, -140], { invisible: true });
  let bridgeA = 1.25;
  G.onUpdate((dt) => {
    const down = L.active('bridge') || L.has('lever:bridgelock');
    bridgeA += ((down ? 0 : 1.25) - bridgeA) * Math.min(1, dt * (down ? 4 : 1.5));
    bridgeMesh.rotation.x = bridgeA;
    bridge.box.solid = bridgeA < 0.12;
  });
  L.lever('bridgelock', A('lever_bridge'), { mesh: L.dyn('LV_bridge'), label: 'Lock the bridge', range: 2.2 });
  L.zone(M('cp_C2'), 6, 4, 'any', () => {
    G.bark('zoo_k_13');
    setTimeout(() => G.bark('zoo_na_04'), 3600);
    setTimeout(() => G.bark('zoo_n_10'), 5600);
    G.hint("Eileen: stand on Nico's head and jump to reach the keeper's rock.");
  });
  let bridgeBark = false;
  G.onUpdate(() => {
    if (!bridgeBark && L.active('bridge')) {
      bridgeBark = true;
      G.bark('zoo_e_10');
    }
  });
  L.onFlag('lever:bridgelock', () => G.bark('zoo_n_11'));
  // hidden leaf steps to photo 2
  for (let k = 1; k <= 3; k++) L.hidden('leaf' + k, null, null, { mesh: L.dyn('HID_c' + k), range: 12 });
  L.zone(M('btn_bridge'), 3, 3, 'eileen', () => G.bark('zoo_k_14'));
  L.collectible('photo2', A('photo2'), 'Hippo yawning');

  // ================================================================== D: aquarium (escape room 1)
  L.zone(M('cp_D'), 6, 4, 'any', () => {
    G.bark('zoo_k_15');
    setTimeout(() => G.bark('zoo_e_11'), 4200);
    setTimeout(() => G.bark('zoo_n_12'), 8400);
  });
  L.breakable('shelf', null, null, { mesh: L.dyn('BRK_shelf'), color: 0x3a9ab8 });
  L.onFlag('brk:shelf', () => {
    G.bark('zoo_n_13');
    setTimeout(() => G.bark('zoo_k_16'), 3000);
    setTimeout(() => G.bark('zoo_na_06'), 7000);
    G.hint('Eileen: hold Notice near the tank plaques to see their numbers.');
  });
  const nums = ['clown', 'seahorse', 'piranha', 'turtle', 'reef', 'gecko'];
  for (const n of nums) L.hidden('num_' + n, null, null, { mesh: L.dyn('NUM_' + n), solid: false, range: 7 });
  let numsSeen = 0;
  G.onUpdate(() => {
    if (numsSeen < 0) return;
    const seen = L.hiddens.filter((h) => h.id.startsWith('num_') && h.reveal > 0.8).length;
    if (seen >= 2 && L.has('brk:shelf')) {
      numsSeen = -1;
      G.bark('zoo_e_12');
    }
  });
  L.zone(M('num_gecko'), 5, 4, 'any', () => {
    G.bark('zoo_na_05');
    setTimeout(() => G.bark('zoo_e_13'), 3000);
    setTimeout(() => G.bark('zoo_n_14'), 6200);
    setTimeout(() => G.bark('zoo_e_14'), 9400);
  });
  L.codeLock('staff', A('lock_staff'), '472', { title: 'Staff door', hint: 'Three digits. The whiteboard knows which tanks.', label: 'Type the code' });
  L.door('staff', null, null, () => L.has('code:staff'), { mesh: L.dyn('DOOR_staff'), slide: [0, 9.2, 0], speed: 0.6 });
  for (const [i, j] of L.dyns('JELLY_').entries()) {
    L.animate(j, 'bob', { amp: 0.6, speed: 0.6 + i * 0.13, phase: i * 1.3 });
    L.animate(j, 'pulse', { amp: 0.06, speed: 2.2 + i * 0.2, phase: i });
  }

  // ================================================================== E: rainforest house
  L.zone(M('cp_E'), 6, 4, 'any', () => {
    G.bark('zoo_k_17');
    G.hint('Leaves hold you from above. Mist lifts you up — just float.');
  });
  L.zone(M('capybara'), 5, 4, 'any', () => {
    G.bark('zoo_k_20');
    setTimeout(() => G.bark('zoo_na_07'), 3600);
  });
  const fm = M('fan_mist');
  L.fan([fm.x - 1.7, fm.y, fm.z - 1.7], [fm.x + 1.7, 17.2, fm.z + 1.7], 42, { particles: 0xe8fff4 });
  L.zone(fm, 3, 4, 'any', () => G.bark('zoo_e_15'));
  // flower route: leaf → second mist column → giant flower
  L.fan([-8.6, 8, -301.6], [-4.0, 23.6, -296.4], 42, { particles: 0xfff0f8 });
  L.zone([-1, 14, -299.5], 2.5, 3, 'any', () => G.bark('zoo_e_16'));
  L.collectible('photo3', A('photo3'), 'Monkey business');
  // canopy: monkeys and the basket ferry
  L.enemy('monkey1', { mesh: T.monkey, path: [[6, 14, -293.5], [6, 14, -302.5]], period: 6, radius: 0.5, height: 1.25, hop: 0.25 });
  L.enemy('monkey2', { mesh: T.monkey, path: [[4.5, 14, -313], [7.5, 14, -323]], period: 5.5, radius: 0.5, height: 1.25, hop: 0.25, phase: 1.5 });
  L.zone([6, 14, -292], 3, 4, 'any', () => {
    G.bark('zoo_k_18');
    setTimeout(() => G.bark('zoo_n_15'), 3500);
  });
  L.moving([4.1, 13.7, -307.8], [7.9, 14.0, -304.2], [[6, 13.85, -306], [6, 13.85, -309]], 6, { mesh: L.dyn('BASKET') });
  // vine zipline down to the exit boardwalk
  const zs = M('zip_start'), ze = M('zip_end');
  L.rail('vine', [zs.toArray(), [3.8, 10.5, -329.5], ze.toArray()], { speed: 10, label: 'Grab the vine', color: 0x6a7a3a });
  L.zone(M('cp_E3'), 3, 3, 'any', () => G.bark('zoo_k_19'));

  // ================================================================== F: penguin bay + keeper's shed
  L.zone(M('cp_F'), 6, 4, 'any', () => {
    G.bark('zoo_e_17');
    setTimeout(() => G.bark('zoo_n_16'), 3000);
    setTimeout(() => G.bark('zoo_k_21'), 6200);
  });
  L.moving([-2, 0.2, -357.5], [2, 0.6, -353.5], [[-12, 0.4, -355.5], [2, 0.4, -355.5]], 12, { mesh: L.dyn('FLOE_1') });
  L.moving([-12, 0.2, -375], [-8, 0.6, -371], [[-10, 0.4, -368.3], [-10, 0.4, -376.3]], 10, { mesh: L.dyn('FLOE_2'), phase: 2 });
  for (const f of L.dyns('FLOE_')) L.animate(f, 'sway', { axis: 'z', amp: 0.03, speed: 1.3 });
  L.enemy('chick1', { mesh: T.penguin, path: [[-14, 1.0, -362], [-7, 1.0, -362]], period: 5, radius: 0.45, height: 1.3, hop: 0.15 });
  L.enemy('chick2', { mesh: T.penguin, path: [[-14, 1.0, -380], [-4, 1.0, -380]], period: 6, radius: 0.45, height: 1.3, hop: 0.15, phase: 2 });
  L.enemy('chick3', { mesh: T.penguin, path: [[-6, 4.6, -394], [8, 4.6, -394], [8, 4.6, -410]], period: 10, radius: 0.45, height: 1.3, hop: 0.15 });
  L.enemy('chick4', { mesh: T.penguin, path: [[-10, 4.6, -418], [-10, 4.6, -404]], period: 6, radius: 0.45, height: 1.3, hop: 0.15, phase: 3 });
  // the sea lion's back is a bounce pad up the cliff
  const sl = M('sealion');
  L.block([sl.x - 1.7, 1.0, sl.z - 1.3], [sl.x + 1.7, 3.1, sl.z + 1.3], { invisible: true, bounce: 16 });
  L.zone(sl, 6, 4, 'any', () => {
    G.bark('zoo_k_22');
    setTimeout(() => G.bark('zoo_e_18'), 3600);
    setTimeout(() => G.bark('zoo_n_17'), 7600);
  });
  // shed: cat flap → unbolt the door
  L.zone([-12, 4.6, -397], 3, 3, 'any', () => G.bark('zoo_k_23'));
  L.lever('shed', A('lever_shed'), { mesh: L.dyn('LV_shed'), label: 'Unbolt the door', range: 2.2 });
  L.door('shed', [-14.8, 4.9, -406], [-14, 13.6, -400], () => L.has('lever:shed'), { mesh: L.dyn('DOOR_shed'), slide: [0, 0, -5.8], speed: 0.7 });
  L.zone(M('board'), 4, 4, 'any', () => {
    G.bark('zoo_e_19');
    setTimeout(() => G.bark('zoo_na_08'), 3600);
    setTimeout(() => G.bark('zoo_k_24'), 6400);
    setTimeout(() => G.bark('zoo_e_20'), 9200);
  });
  for (const d of L.dyns('HID_time_')) L.hidden(d.name, null, null, { mesh: d, solid: false, range: 9 });
  L.codeLock('cabinet', A('lock_cab'), 'EPSH', {
    symbols: ['E', 'H', 'P', 'S'],
    title: 'Key cabinet — feeding order',
    hint: 'E elephants · H hippos · P penguins · S sea lions',
    label: 'Turn the dials',
  });
  L.door('cabinet', null, null, () => L.has('code:cabinet'), { mesh: L.dyn('CAB_door'), slide: [0, 0, 5.6], speed: 0.8 });
  const fuseMesh = L.dyn('FUSE');
  fuseMesh.visible = false;
  L.onFlag('code:cabinet', () => {
    fuseMesh.visible = true;
    L.item('fuse', [-26.9, 4.9, -400.4], { mesh: fuseMesh, kind: 'fuse', label: 'Take the fuse' });
    G.bark('zoo_n_18');
    setTimeout(() => G.bark('zoo_k_25'), 3200);
  });
  L.breakable('ivy', null, null, { mesh: L.dyn('BRK_ivy'), color: 0x3f7434 });
  const fs = M('fuse_socket');
  L.onFlag('brk:ivy', () => L.socket('fusebox', fs, 'fuse', { label: 'Put the fuse in', snap: [fs.x, fs.y + 1.4, fs.z - 1.2] }));
  L.onFlag('sock:fusebox', () => G.bark('zoo_e_21'));
  const gd = (k) => L.door('elephantdoor' + k, null, null, () => L.has('sock:fusebox'), { mesh: L.dyn('DOOR_G' + k), slide: [k === 1 ? -6.8 : 6.8, 0, 0], speed: 0.4 });
  gd(1);
  gd(2);

  // ================================================================== G: elephant house (climax)
  const ele = L.dyn('ELEPHANT');
  const trunk = L.dyn('TRUNK');
  const reel = L.dyn('REEL');
  L.animate(trunk, 'sway', { axis: 'y', amp: 0.02, speed: 0.7 });
  L.animate(reel, 'spin', { axis: 'z', speed: 0.8 });
  L.zone(M('cp_G'), 6, 4, 'any', () => {
    G.bark('zoo_e_22');
    setTimeout(() => G.bark('zoo_e_23'), 3000);
    setTimeout(() => G.bark('zoo_n_19'), 7000);
    setTimeout(() => G.bark('zoo_e_24'), 10000);
    setTimeout(() => G.bark('zoo_n_20'), 12600);
  });
  L.zone(M('hay_2'), 3, 3, 'any', () => {
    G.bark('zoo_k_26');
    setTimeout(() => G.bark('zoo_na_09'), 3600);
  });
  const loft = M('loft');
  L.trigger([loft.x - 4, loft.y - 0.5, loft.z - 4], [loft.x + 4, loft.y + 3, loft.z + 4], 'both', () => {
    if (L.has('reel:zoo')) return;
    G.bark('zoo_n_21');
    G.startQTE('qte:zoo_tickle', { type: 'mash', action: 'interact', label: 'Tickle the trunk together!', duration: 5, target: 14 }, () => L.setFlag('reel:zoo'));
  }, { once: false });
  L.zone(loft, 4, 3, 'any', () => {
    if (!L.has('reel:zoo')) G.hint('Both of you on the loft: tickle the trunk together!');
  });

  // the sneeze: a shake, a puff, the reel drops onto the loft; then the outro
  let sneeze = -1;
  const reelFrom = reel.position.clone();
  const reelTo = new THREE.Vector3(loft.x, loft.y + 1.3, loft.z + 0.5);
  G.onUpdate((dt) => {
    if (sneeze < 0) return;
    sneeze += dt;
    const k = Math.min(1, sneeze / 1.4);
    ele.rotation.x = Math.sin(sneeze * 22) * 0.025 * (1 - k);
    trunk.rotation.x = Math.sin(sneeze * 16) * 0.04 * (1 - k);
    reel.position.lerpVectors(reelFrom, reelTo, k * k);
    reel.position.y += Math.sin(k * Math.PI) * 2.5;
  });
  L.onFlag('reel:zoo', async () => {
    sneeze = 0;
    L.burst(reelFrom.clone(), 0xe8d8b0, 40, 6);
    await new Promise((r) => setTimeout(r, 1500));
    await G.cutscene('cut:zoo_outro', [
      { cam: { pos: [9, loft.y + 3, loft.z + 9], look: [0, loft.y + 3, loft.z - 6], dur: 0 } },
      {
        parallel: [
          { cam: { orbit: [reelTo.x, reelTo.y - 1, reelTo.z], radius: 9, height: 3.5, lookHeight: 1.5, angleFrom: 30, angleTo: 130, dur: 16 } },
          { steps: [{ line: 'zoo_k_27' }, { line: 'zoo_e_25' }, { line: 'zoo_n_22' }, { line: 'zoo_na_10' }, { line: 'zoo_e_26' }, { line: 'zoo_n_23' }, { line: 'zoo_e_27' }] },
        ],
      },
      { fade: 'out', dur: 1.2 },
    ], { reel });
    G.chapterComplete();
  });
}
