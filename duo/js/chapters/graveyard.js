// "Grave Matters" — a dream: the most goth Halloween ever. Map: tools/blender/graveyard.py.
//
// Route and solutions:
//  1 Graveyard:  ghosts (stomp) and skeletons (bonk). Photo 1 on the Nacht family mausoleum roof (Eileen
//                boosts off Nico). The chapel gate is locked — go west to the pumpkin patch.
//  2 Pumpkin patch (Sokoban): pumpkin A: south ×2, east ×4, south ×4 → plate A. Pumpkin B: north ×1,
//                west ×4, south ×1 → plate B (Eileen's Notice shows seed arrows; the scarecrow plate resets).
//                Both plates → the chapel gate swings open.
//  3 Chapel:     the organ. One stands on the bellows, the other presses the pedals in the order of the
//                hidden notes on the sheet music (Notice): Bat, Rose, Moon, Skull → the floor opens.
//  4 Crypt:      only Eileen fits through the caved-in passage → lever → the gate opens for Nico. Nico breaks
//                the cracked wall. Eileen notices the hidden planks over the ooze pit and stands on the
//                pressure stone (gate up 6 s) while Nico runs through and pulls the lever behind it.
//                Photo 2: the loose coffin in the west dead end (bonk).
//  5 Mausoleum:  escape room. Ghost candles (Notice) on coffins I–IV: 2, 4, 1, 3 → code 2413.
//  6 Greenhouse: flytraps (bonk), lily pads over the poisoned pond, the bell clapper on the island
//                (only Nico can lift it). Photo 3 on top of the potting shelf (boost).
//  7 Bell tower: ramps (ravens), the lift, the clapper into the bell, both on a rope → QTE → the reel.
import * as THREE from 'three';
import { lightPool, nightSky, mistBanks, motes, swingDoors } from './academy.js';

export const chapter = {
  sky: { top: 0x0a0514, bottom: 0x3a1d4c, fog: 0x231432, sun: 0xb9a0ff },
  env: { fogNear: 26, fogFar: 200, sunDir: [26, 44, 34], sun: 1.1, hemi: 0.95, ground: 0x1c2a1c, exposure: 1.22, reflections: 0.3, shadow: 28 },
  camScale: 1.0,
};

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/graveyard.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  const D = (n) => L.dyn(n);
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -30;
  for (const n of ['EN_ghost', 'EN_skeleton', 'EN_flytrap', 'EN_raven']) D(n).visible = false;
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

  // atmosphere
  lightPool(L, G, { n: 4, gain: 1 });
  nightSky(L, { moonDir: [0.3, 0.36, -0.88], moon: 0xeadcff, halo: 0xa070ff, size: 62 });
  mistBanks(L, G, { count: 26, min: [-60, 0.3, -100], max: [60, 1.6, 50], color: 0xb8a8e0, opacity: 0.16, size: [16, 30] });
  motes(L, G, { count: 110, min: [-34, 0.4, -24], max: [34, 4, 48], color: 0xa8ff90, size: 0.13 });
  motes(L, G, { count: 40, min: [-40, 0.5, -97], max: [-24, 4, -87], color: 0x90ffc0, size: 0.1, speed: 0.2 });
  motes(L, G, { count: 50, min: [20, 0.5, -78], max: [52, 6, -42], color: 0xc8ff80, size: 0.1, speed: 0.15 });

  const cps = [['start', 'spawn_nico'], ['patch', 'cp_patch'], ['chapel', 'cp_chapel'], ['crypt', 'cp_crypt'], ['crypt2', 'cp_crypt2'], ['crypt3', 'cp_crypt3'], ['maus', 'cp_maus'], ['green', 'cp_green'], ['green2', 'cp_green2'], ['tower', 'cp_tower'], ['belfry', 'cp_belfry']];
  for (const [id, m] of cps) L.checkpoint(id, M(m), 2.6, { noLamp: true });

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:graveyard_intro', [
      { cam: { pos: [0, 16, 74], look: [0, 4, 0], dur: 0 } },
      { fade: 'in', dur: 1.2 },
      {
        parallel: [
          { cam: { pos: [9, 8, 26], look: [0, 8, -50], dur: 12, ease: 'sine' } },
          { steps: [{ line: 'graveyard_k_01' }, { line: 'graveyard_e_01' }, { line: 'graveyard_n_01' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [2.5, 1.9, 50.5], look: [0, 1.2, 44], dur: 6, ease: 'inOut' } },
          { steps: [{ line: 'graveyard_e_02' }, { line: 'graveyard_n_02' }, { line: 'graveyard_k_02' }, { line: 'graveyard_na_01' }] },
        ],
      },
    ]);
    G.hint('The chapel gate at the far end is locked. Explore — mind the ghosts (jump on them) and skeletons (Nico bonks).');
  });

  // ------------------------------------------------------------------ 1: the graveyard
  const ghost = D('EN_ghost');
  const skel = D('EN_skeleton');
  const ghosts = [
    ['gh1', [[-12, 0.2, 30], [-12, 0.2, 8]], 9],
    ['gh2', [[14, 0.2, -4], [14, 0.2, 24]], 10],
    ['gh3', [[-26, 0.2, -14], [-6, 0.2, -14]], 9],
    ['gh4', [[-24, 0.2, -80], [12, 0.2, -80]], 14],
  ];
  ghosts.forEach(([id, path, period], k) => L.enemy(id, { mesh: ghost, path, period, phase: k * 1.3, radius: 0.55, height: 1.5, hop: 0.25, wobble: 1.4 }));
  L.enemy('sk1', { mesh: skel, path: [[-0.4, 0, 34], [-0.4, 0, 8]], period: 10, radius: 0.5, height: 1.9 });
  L.enemy('sk2', { mesh: skel, path: [[-31, 0, 0], [-18, 0, 0]], period: 7, phase: 2, radius: 0.5, height: 1.9 });
  L.zone([0, 0, 36], 5, 3, 'any', () => {
    G.bark('graveyard_k_03');
    after(3.5, () => G.bark('graveyard_n_03'));
  });
  L.zone([24, 0, -6], 6, 3, 'any', () => {
    G.bark('graveyard_e_03');
    G.hint("Eileen: stand on Nico's head and jump for a big boost.");
  });
  L.collectible('photo1', M('photo1'), 'Photo: our first Halloween costumes');
  L.zone([0, 0, -21], 5, 3, 'any', () => {
    if (!L.has('door:gate0')) say('graveyard_k_04');
  });

  // ------------------------------------------------------------------ 2: the pumpkin patch (Sokoban)
  const pxz = (i, j) => [-64 + 2.5 * i + 1.25, 20 - 2.5 * j - 1.25];
  const pHome = { A: pxz(4, 4), B: pxz(6, 13) };
  const pumpkins = {};
  for (const k of ['A', 'B']) {
    const [x, z] = pHome[k];
    pumpkins[k] = L.crate('pumpkin' + k, [x - 1.0, 0, z - 1.0], [x + 1.0, 1.64, z + 1.0], { mesh: D('PUMPKIN_' + k), step: 2.5 });
  }
  const pa = pxz(8, 10);
  const pb = pxz(2, 13);
  const PA = L.plate('PA', [pa[0], 0, pa[1]], { mesh: D('PL_PA'), size: 1.0 });
  const PB = L.plate('PB', [pb[0], 0, pb[1]], { mesh: D('PL_PB'), size: 1.0 });
  const crow = L.plate('crow', [-40.5, 0, 14.5], { mesh: D('PL_crow'), size: 0.7 });
  for (let k = 0; k < 6; k++) L.hidden('seed' + k, null, null, { mesh: D('SEED_' + k), solid: false, range: 14 });
  let crowWas = false;
  G.onUpdate(() => {
    if (crow.pressed && !crowWas && localNear([-40.5, 0, 14.5], 0.9) && !L.has('door:gate0')) {
      let moved = false;
      for (const [k, plate] of [['A', PA], ['B', PB]]) {
        const c = pumpkins[k];
        const on = Math.abs(c.center.x - plate.pos.x) < 0.6 && Math.abs(c.center.z - plate.pos.z) < 0.6;
        const [x, z] = pHome[k];
        if (!on && (Math.abs(c.center.x - x) > 0.1 || Math.abs(c.center.z - z) > 0.1)) {
          L.slideCrate(c, new THREE.Vector3(x, 0.82, z));
          moved = true;
        }
      }
      if (moved) G.bark('graveyard_k_06');
    }
    crowWas = crow.pressed;
    if (!L.has('door:gate0') && PA.pressed && PB.pressed) L.setFlag('door:gate0');
  });
  L.zone(M('cp_patch'), 5, 3, 'any', () => {
    say('graveyard_k_05', 'graveyard_na_02');
    G.hint('Nico: Bonk rolls a giant pumpkin one step. Both carved plates need a pumpkin. The plate by the scarecrow puts them back.');
  });
  let seedSeen = false;
  G.onUpdate(() => {
    const e = G.players.eileen;
    if (!seedSeen && e?.noticing && e.pos.x < -36 && e.pos.x > -66) {
      seedSeen = true;
      G.bark('graveyard_e_04');
    }
  });
  swingDoors(L, G, 'door:gate0', [[D('GATE_L'), 1], [D('GATE_R'), -1]], [[-3.2, 0, -24.25], [3.2, 3.6, -23.75]], { angle: 1.7, onOpen: () => G.bark('graveyard_n_04') });

  // ------------------------------------------------------------------ 3: the chapel organ
  L.zone(M('cp_chapel'), 4, 3, 'any', () => G.bark('graveyard_e_05'));
  L.zone([0, 0, -66], 6, 3, 'any', () => {
    say('graveyard_k_07', 'graveyard_na_03', 'graveyard_n_05');
    G.hint('One of you stands on the bellows (right) so the organ has air; the other plays the pedals. The order is on the music stand — Eileen notices.');
  });
  for (let k = 0; k < 4; k++) L.hidden('note' + k, null, null, { mesh: D('NOTE_' + k), solid: false, range: 10 });
  let noteSeen = false;
  G.onUpdate(() => {
    if (!noteSeen && L.hiddens.some((h) => h.id.startsWith('note') && h.reveal > 0.8)) {
      noteSeen = true;
      G.bark('graveyard_e_06');
    }
  });
  const ORDER = ['Bat', 'Rose', 'Moon', 'Skull'];
  const peds = {};
  for (const [name, x] of [['Bat', -4.5], ['Rose', -1.5], ['Moon', 1.5], ['Skull', 4.5]]) peds[name] = L.plate('ped_' + name, [x, 0, -67.8], { mesh: D('PL_ped_' + name), size: 0.75 });
  const bellows = L.plate('bellows', [7, 0, -69.2], { mesh: D('PL_bellows'), size: 0.8 });
  const pedWas = {};
  let orgIdx = 0;
  let noAirT = 0;
  G.onUpdate((dt) => {
    noAirT -= dt;
    if (L.has('organ:done')) return;
    for (const name of ORDER) {
      const p = peds[name].pressed;
      if (p && !pedWas[name]) {
        if (!bellows.pressed) {
          if (noAirT <= 0) {
            G.toast('Wheeze… the organ has no air. Someone needs to stand on the bellows.');
            noAirT = 6;
          }
        } else if (name === ORDER[orgIdx]) {
          orgIdx++;
          G.toast(['♪ a low, sad note', '♪ a deeper one', '♪ the chord grows', '♪ …'][orgIdx - 1]);
          if (orgIdx >= ORDER.length) L.setFlag('organ:done');
        } else {
          orgIdx = 0;
          G.bark('graveyard_k_08');
        }
      }
      pedWas[name] = p;
    }
  });
  L.door('trap', [-1.6, -0.3, -62], [1.6, 0, -52], () => L.has('organ:done'), { mesh: D('TRAPDOOR'), slide: [3.3, -0.06, 0], speed: 0.35 });
  L.onFlag('organ:done', () => {
    G.bark('graveyard_e_07');
    G.hint('The floor in front of the altar opened: stairs down into the crypt.');
  });

  // ------------------------------------------------------------------ 4: the crypt
  const cxz = (i, j) => [-12 + 4 * i, -64 - 4 * j];
  L.zone(M('cp_crypt'), 3, 3, 'any', () => {
    say('graveyard_k_09', 'graveyard_e_08', 'graveyard_n_06');
    G.hint('Only Eileen fits through the caved-in passage (south, then east). Nico waits at the iron gate.');
  });
  L.door('g1', null, null, () => L.has('lever:v1'), { mesh: D('DOOR_g1'), slide: [0, 3.7, 0], speed: 0.6 });
  L.lever('v1', [12, -8, -73], { mesh: D('LV_v1'), handle: D('LVH_v1'), label: 'Raise the gate' });
  L.breakable('wall', null, null, { mesh: D('BRK_wall') });
  L.zone([20, -8, -76], 3, 3, 'any', () => G.bark('graveyard_n_07'));
  for (let k = 0; k < 3; k++) {
    const x = cxz(4 + k, 5)[0];
    L.hidden('hb' + k, [x - 2, -8.12, -84.8], [x + 2, -8, -83.2], { mesh: D('HBRIDGE_' + k), range: 11 });
  }
  L.zone([16, -8, -84], 2.5, 3, 'any', () => {
    say('graveyard_k_10', 'graveyard_na_04');
    G.hint('Eileen: hold Notice at the edge — planks appear over the pit (only while you look).');
  });
  L.button('crypt', [0, -8, -84], 6, { mesh: D('BT_crypt'), size: 0.8 });
  const tg = D('DOOR_t');
  const tBlk = L.block([18, -8, -88.15], [22, -4.2, -87.85], { mesh: tg });
  const tY0 = tg.position.y;
  let tOpen = 0;
  G.onUpdate((dt) => {
    const want = L.active('crypt') || L.has('lever:v2') ? 1 : 0;
    tOpen += (want - tOpen) * Math.min(1, dt * (want ? 6 : 3));
    tg.position.y = tY0 + tOpen * 3.6;
    tBlk.box.solid = tOpen < 0.6;
  });
  L.lever('v2', [0, -8, -93.2], { mesh: D('LV_v2'), handle: D('LVH_v2'), label: 'Wedge the gate open' });
  L.zone([20, -8, -86], 2.5, 3, 'any', () => {
    say('graveyard_k_11');
    G.hint('Timed: the pressure stone across the pit holds this gate up for 6 seconds.');
  });
  L.onFlag('lever:v2', () => G.toast('The gate stays up now'));
  G.onUpdate(() => {
    if (L.active('crypt') && !L.has('lever:v2') && !L.has('bark:go')) {
      L.setFlag('bark:go');
      G.bark('graveyard_e_09');
    }
  });
  L.breakable('coffin', null, null, { mesh: D('BRK_coffin') });
  L.collectible('photo2', M('photo2'), 'Photo: the night we watched horror films until sunrise', { requires: 'brk:coffin' });
  L.enemy('sk3', { mesh: skel, path: [[-8, -8, -68], [6, -8, -68]], period: 8, radius: 0.5, height: 1.9 });
  L.enemy('sk4', { mesh: skel, path: [[4, -8, -92], [20, -8, -92]], period: 9, phase: 3, radius: 0.5, height: 1.9 });
  L.enemy('sk5', { mesh: skel, path: [[20, -8, -68], [20, -8, -75]], period: 5, phase: 1, radius: 0.5, height: 1.9 });

  // ------------------------------------------------------------------ 5: the mausoleum (escape room)
  L.zone(M('cp_maus'), 3, 3, 'any', () => {
    say('graveyard_k_12', 'graveyard_e_10', 'graveyard_na_05');
    G.hint('A four-digit lock on the bronze door. Eileen: Notice shows ghost candles on the coffins.');
  });
  for (let k = 0; k < 4; k++) L.hidden('gc' + k, null, null, { mesh: D('GCANDLE_' + k), solid: false, range: 12 });
  L.codeLock('maus', M('lock_pos'), '2413', { title: 'The Sisters’ Door', hint: 'Count the flames that only the living cannot see — coffin I, II, III, IV.', label: 'Try the bronze dial' });
  swingDoors(L, G, 'code:maus', [[D('MDOOR_L'), -1], [D('MDOOR_R'), 1]], [[-33.8, 0, -86.45], [-30.2, 4.8, -85.95]], { angle: 1.5, onOpen: () => G.bark('graveyard_n_08') });

  // ------------------------------------------------------------------ 6: the greenhouse
  L.zone(M('cp_green'), 3, 3, 'any', () => {
    say('graveyard_k_13', 'graveyard_e_11', 'graveyard_n_09', 'graveyard_na_06');
    G.hint('The bell clapper lies on the island in the poisoned pond. Ride the lily pads. Only Nico can carry it.');
  });
  for (const [nm, a, b, ph] of [['A', 27.6, 31.8, 0], ['B', 40.2, 44.4, 3.5]]) {
    L.moving([a - 1.3, -0.12, -59.3], [a + 1.3, 0, -56.7], [[a, -0.06, -58], [a, -0.06, -58], [b, -0.06, -58], [b, -0.06, -58]], 7, { mesh: D('LILY_' + nm), shape: 'cyl', phase: ph });
  }
  L.item('clapper', [36, 1.4, -58], { mesh: D('IT_clapper'), kind: 'clapper', who: 'nico', label: 'Lift the clapper' });
  const trap = D('EN_flytrap');
  const traps = [['ft1', [24.3, 0, -66]], ['ft2', [50.5, 0, -48.5]], ['ft3', [36, 0, -47.8]], ['ft4', [30, 0, -77]], ['ft5', [42, 0, -77]]];
  traps.forEach(([id, p], k) => L.enemy(id, { mesh: trap, path: [p, [p[0] + 0.4, p[1], p[2] + 0.3]], period: 3 + k * 0.4, phase: k, radius: 0.6, height: 1.9, hop: 0.12, wobble: 2.2, face: false, stomp: false }));
  L.collectible('photo3', M('photo3'), 'Photo: the pumpkin we carved together');

  // ------------------------------------------------------------------ 7: the bell tower
  L.zone(M('cp_tower'), 3, 3, 'any', () => {
    G.bark('graveyard_k_14');
    G.hint('Up the ramps, then the lift. Nico carries the clapper.');
  });
  const raven = D('EN_raven');
  L.enemy('rv1', { mesh: raven, path: [[66.9, 3.2, -45.6], [68.6, 3.2, -47.2]], period: 3, radius: 0.5, height: 0.9, hop: 0.3 });
  L.enemy('rv2', { mesh: raven, path: [[59.6, 9.6, -54.4], [61.0, 9.6, -53.0]], period: 3.6, phase: 1, radius: 0.5, height: 0.9, hop: 0.3 });
  L.moving([62.1, 12.5, -51.9], [65.9, 12.8, -48.1], [[64, 12.65, -50], [64, 12.65, -50], [64, 23.85, -50], [64, 23.85, -50]], 12, { mesh: D('LIFT') });
  L.zone(M('cp_belfry'), 3, 3, 'any', () => say('graveyard_e_12', 'graveyard_n_10', 'graveyard_e_13'));
  L.socket('bell', [64, 24, -47.4], 'clapper', { label: 'Hang the clapper in the bell', snap: [64, 26.6, -50] });
  L.onFlag('sock:bell', () => {
    G.bark('graveyard_k_15');
    G.hint('Both of you on a rope plate — then ring!');
  });
  const ropeA = L.plate('ropeA', [60.6, 24, -46.4], { mesh: D('PL_ropeA'), size: 0.7 });
  const ropeB = L.plate('ropeB', [67.4, 24, -53.6], { mesh: D('PL_ropeB'), size: 0.7 });
  const bell = D('BELL');
  const reel = D('REEL');
  reel.visible = false;
  let swing = 0;
  G.onUpdate((dt, t) => {
    if (L.has('sock:bell') && !L.has('qte:grave:done') && ropeA.pressed && ropeB.pressed) {
      G.startQTE('qte:grave', { type: 'mash', action: 'interact', label: 'Ring the bell!', duration: 5, target: 15 }, () => L.setFlag('reel:graveyard'));
    }
    if (L.has('reel:graveyard')) swing = Math.min(1, swing + dt * 0.5);
    bell.rotation.x = Math.sin(t * 2.4) * 0.35 * swing;
    const clap = L.items.find((i) => i.id === 'clapper');
    if (clap?.placed) clap.mesh.rotation.x = bell.rotation.x * 1.3;
    if (reel.visible) {
      reel.rotation.y += dt * 1.2;
      reel.position.y = 25.6 + Math.sin(t * 2) * 0.12;
    }
  });
  L.onFlag('reel:graveyard', async () => {
    reel.visible = true;
    reel.position.set(64, 25.6, -46.8);
    L.burst(reel.position.clone(), 0xffe08a, 40, 5);
    await G.cutscene('cut:graveyard_outro', [
      { cam: { orbit: [64, 25, -46.8], radius: 5, height: 1.4, lookHeight: 0.7, angleFrom: -30, angleTo: 30, dur: 0 } },
      {
        parallel: [
          { cam: { orbit: [64, 25, -46.8], radius: 5.5, height: 1.6, lookHeight: 0.7, angleFrom: -30, angleTo: 60, dur: 18, ease: 'sine' } },
          { steps: [{ line: 'graveyard_k_16' }, { line: 'graveyard_e_14' }, { line: 'graveyard_n_11' }, { line: 'graveyard_na_07' }, { line: 'graveyard_k_17' }] },
        ],
      },
      { fade: 'out', dur: 1.2 },
    ], { reel });
    G.chapterComplete();
  });
}
