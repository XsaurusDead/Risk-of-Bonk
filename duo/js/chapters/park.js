// Chapter 3 — "Thrill Seekers": a day at the theme park (map: tools/blender/park.py). Themed lands,
// a giant carousel, a haunted mansion Eileen loved, and a wooden coaster with the reel piece on top.
//
// Route and solutions (the path runs towards -z):
//  A Boulevard: the carousel is stopped. Eileen squeezes into the operator booth (low door) and pulls
//    START; Nico bonks the brake wedge. Horses ride round and bob: horse → gold ledge (4.4) → Eileen
//    boosts off Nico onto the drum top and pulls the gate lever → the moon gate opens. Tin soldiers.
//    Photo 1 on the advertising column (boost).
//  B Temple garden: four gongs (red, gold, jade, blue). The scroll at the pagoda shows the order only
//    with Notice: gold 1, blue 2, red 3, jade 4. Nico bonks them in that order → the town gate opens.
//    Koi carry you over the broken bridge. Lantern spirits. Photo 2: hidden lily pads (Notice).
//  C Western town (escape room 1): saloon back room code = bottles (6) · clock (2) · mirror (8, Notice)
//    → 628. Back-room lever opens the mine gate; Nico bonks the boards. Outlaw crows.
//  D Mine (Sokoban): ore crate 1 south ×2 (falls into the trench), crate 2 east ×1 then south ×4 (over
//    crate 1, falls into the second cell) → walk across. Bell resets. Mine carts shuttle over the chasm.
//  E Canyon (timed): Nico stands on the pump (8 s steam) → the vent lifts Eileen onto the mesa → she
//    pulls the lift lever → Nico rides up. Tumbleweeds. Photo 3: pueblo roof via a hidden plank (boost).
//    Zipline to the mansion.
//  F Haunted mansion (escape room 2): ghosts only show while Eileen notices. Four portraits with ghost
//    candles (Notice): 3, 1, 4, 2 → step on the tiles fewest-first: 2nd, 4th, 1st, 3rd. Then the
//    bookcase cracks: Nico bonks it, Eileen crawls through and pulls the lever → ride exit opens.
//  G Coaster: grab the car (rail) up the lift hill → catwalk → jump to the summit, both: QTE → fireworks.
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x5a8ee0, bottom: 0xf8d8b8, fog: 0xf0dcc8, sun: 0xfff0d8 },
  env: { fogNear: 70, fogFar: 260, sunDir: [-14, 30, 16], sun: 2.1, hemi: 1.15, ground: 0x8a7a5a, exposure: 1.05, reflections: 0.65, shadow: 30 },
  camScale: 1.1,
};

const ATMOS = [
  { z: 40, fog: 0xf0dcc8, near: 70, far: 260, hemi: 1.15, sun: 2.1 }, // boulevard
  { z: -50, fog: 0xf4dde4, near: 50, far: 200, hemi: 1.1, sun: 1.9 }, // temple garden (blossom haze)
  { z: -124, fog: 0xf0d2a8, near: 60, far: 240, hemi: 1.15, sun: 2.3 }, // western town (dusty)
  { z: -202, fog: 0x2a1a12, near: 16, far: 70, hemi: 0.45, sun: 0.4 }, // mine
  { z: -246, fog: 0xf2c48e, near: 60, far: 240, hemi: 1.2, sun: 2.4 }, // canyon
  { z: -322, fog: 0x2a2440, near: 24, far: 120, hemi: 0.5, sun: 0.6 }, // haunted hill + mansion
  { z: -398, fog: 0x3a3060, near: 60, far: 260, hemi: 0.75, sun: 0.9 }, // coaster at dusk
];
const LIGHTS = [
  { z: [-140, -166], at: [[-17, 8, -153, 0xffc070, 26]] }, // saloon
  { z: [-200, -246], at: [[0, 8, -210, 0xffb060, 24], [0, 8, -230, 0xffb060, 24]] }, // mine
  { z: [-334, -398], at: [[-10, 8, -350, 0xb08aff, 30], [-10, 8, -366, 0xffb060, 26], [10, 8, -385, 0xb08aff, 30]] }, // mansion
];

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/park.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  const A = (n) => M(n).toArray();
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -22;

  const T = { soldier: L.dyn('EN_soldier'), lantern: L.dyn('EN_lantern'), crow: L.dyn('EN_crow'), ghost: L.dyn('EN_ghost'), tumble: L.dyn('TUMBLE') };
  for (const t of Object.values(T)) t.visible = false;
  const cps = [['start', 'cp_A'], ['carousel', 'cp_A2'], ['garden', 'cp_B'], ['island', 'cp_B2'], ['farbank', 'cp_B3'], ['town', 'cp_C'], ['saloon', 'cp_C2'],
    ['mineportal', 'cp_C3'], ['mine', 'cp_D'], ['chasm', 'cp_D2'], ['canyon', 'cp_E'], ['mesa', 'cp_E2'], ['porch', 'cp_F'], ['hall', 'cp_F2'], ['station', 'cp_G']];
  for (const [id, m] of cps) L.checkpoint(id, M(m), 3.0, { noLamp: id === 'start' });

  // ------------------------------------------------------------------ atmosphere + a pool of point lights
  const hemi = L.scene.children.find((o) => o.isHemisphereLight);
  const sun = L.scene.children.find((o) => o.isDirectionalLight);
  const pool = [0, 1, 2].map(() => L.deco(new THREE.PointLight(0xffffff, 0, 30, 1.6)));
  const fogC = new THREE.Color(), cA = new THREE.Color(), cB = new THREE.Color();
  G.onUpdate((dt) => {
    const P = G.players;
    const z = ((P.nico?.pos.z ?? 0) + (P.eileen?.pos.z ?? 0)) / 2;
    let i = 0;
    while (i < ATMOS.length - 1 && z < ATMOS[i + 1].z) i++;
    const a = ATMOS[i], b = ATMOS[Math.min(i + 1, ATMOS.length - 1)];
    const k = b === a ? 0 : THREE.MathUtils.clamp((a.z - z - (a.z - b.z - 8)) / 8, 0, 1);
    fogC.copy(cA.setHex(a.fog)).lerp(cB.setHex(b.fog), k);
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
    await G.cutscene('cut:park_intro', [
      { cam: { pos: [0, 30, 34], look: [0, 14, 0], dur: 0 } },
      { fade: 'in', dur: 1.2 },
      {
        parallel: [
          { cam: { pos: [12, 12, 4], look: [0, 8, -24], dur: 9, ease: 'sine' } },
          { steps: [{ line: 'park_k_01' }, { line: 'park_e_01' }, { line: 'park_k_02' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [4, 2.4, 33], look: [0, 1.3, 27.5], dur: 9, ease: 'inOut' } },
          { steps: [{ line: 'park_n_01' }, { line: 'park_e_02' }, { line: 'park_na_01' }, { line: 'park_n_02' }, { line: 'park_k_03' }] },
        ],
      },
    ]);
    G.hint('The carousel is stopped. Eileen fits through the little booth door; Nico bonks the brake.');
  });

  // ================================================================== A: boulevard + carousel
  const car = M('car_center');
  const floorMesh = L.dyn('CAR_FLOOR');
  const floor = L.block([car.x - 12.4, 0, car.z - 12.4], [car.x + 12.4, 1.2, car.z + 12.4], { invisible: true, shape: 'cyl' });
  const running = () => L.has('lever:start') && L.has('brk:brake');
  const SPIN = (Math.PI * 2) / 24;
  L.breakable('brake', null, null, { mesh: L.dyn('BRK_brake'), color: 0x8a5a3a });
  L.lever('start', A('lever_start'), { mesh: L.dyn('LV_start'), label: 'Pull START', range: 2.0 });
  // four horses ride round (loop paths, decreasing angle like the turning floor) and bob up and down
  const horses = [];
  for (let k = 0; k < 4; k++) {
    const mesh = L.dyn('HORSE_' + (k + 1));
    const a0 = (k * Math.PI) / 2;
    const pts = [];
    for (let j = 0; j < 24; j++) {
      const a = a0 - (j * Math.PI * 2) / 24;
      pts.push([car.x + Math.cos(a) * 8, 2.75 + Math.sin(j * 1.57) * 0.55, car.z + Math.sin(a) * 8]);
    }
    const p0 = pts[0];
    const h = L.moving([p0[0] - 0.7, p0[1] - 0.15, p0[2] - 0.7], [p0[0] + 0.7, p0[1] + 0.15, p0[2] + 0.7], pts, 24, { mesh, loop: true, active: running });
    horses.push({ mesh, h });
  }
  G.onUpdate((dt) => {
    const on = running();
    floor.box.spin = on ? SPIN : 0;
    if (on) floorMesh.rotation.y += SPIN * dt;
    for (const { mesh } of horses) {
      const a = Math.atan2(mesh.position.z - car.z, mesh.position.x - car.x);
      mesh.rotation.y = Math.atan2(Math.sin(a), -Math.cos(a)); // nose along the (clockwise) ride
    }
  });
  L.onFlag('lever:start', () => G.bark(L.has('brk:brake') ? 'park_e_04' : 'park_n_03'));
  L.onFlag('brk:brake', () => L.has('lever:start') && G.bark('park_e_04'));
  L.zone(M('cp_A2'), 5, 4, 'any', () => {
    G.bark('park_k_04');
    setTimeout(() => G.bark('park_e_03'), 4200);
  });
  L.zone([car.x, 1.2, car.z], 11, 3, 'any', () => {
    if (!running()) return;
    G.bark('park_n_04');
    setTimeout(() => G.bark('park_k_05'), 3200);
    setTimeout(() => G.bark('park_na_02'), 7200);
  });
  L.lever('gate', A('lever_gate'), { label: 'Open the moon gate', range: 2.2 });
  L.door('moongate', [-4.5, 0, -50.5], [4.5, 8.6, -48], () => L.has('lever:gate'), { mesh: L.dyn('MOON_GATE'), slide: [9.4, 0, 0], speed: 0.5 });
  L.enemy('soldier1', { mesh: T.soldier, path: [[-8, 0, 16], [-8, 0, 2]], period: 7, radius: 0.45, height: 2.0 });
  L.enemy('soldier2', { mesh: T.soldier, path: [[8, 0, 10], [8, 0, -4], [3, 0, -6]], period: 9, radius: 0.45, height: 2.0, phase: 2 });
  L.enemy('soldier3', { mesh: T.soldier, path: [[-14, 0, -42], [14, 0, -42]], period: 11, radius: 0.45, height: 2.0 });
  L.zone([0, 0, 12], 8, 4, 'any', () => G.bark('park_k_06'));
  L.collectible('photo1', A('photo1'), 'Matching ears');

  // ================================================================== B: temple garden
  L.zone(M('cp_B'), 6, 4, 'any', () => {
    G.bark('park_e_05');
    setTimeout(() => G.bark('park_n_05'), 3600);
  });
  L.zone(M('scroll'), 3.5, 4, 'any', () => {
    G.bark('park_k_07');
    setTimeout(() => G.bark('park_na_03'), 4200);
    G.hint('Eileen: hold Notice at the scroll. Nico: bonk the gongs in that order.');
  });
  for (let k = 0; k < 4; k++) L.hidden('gongnum' + k, null, null, { mesh: L.dyn('HID_gong' + k), solid: false, range: 8 });
  const gongs = ['gold', 'blue', 'red', 'jade'].map((c) => ({ c, mesh: L.dyn('GONG_' + c), pos: M('gong_' + c), ring: 0 }));
  const ORDER = ['gold', 'blue', 'red', 'jade'];
  let seq = [];
  const bonk0 = L.bonk.bind(L);
  L.bonk = (p, dir) => {
    let hit = bonk0(p, dir);
    if (!L.has('gongs')) {
      for (const g of gongs) {
        if (Math.hypot(p.x - g.pos.x, p.z - (g.pos.z - 1)) < 1.9 && Math.abs(p.y - 2.2) < 2.6) {
          g.ring = 1;
          hit = true;
          seq.push(g.c);
          if (seq.join() !== ORDER.slice(0, seq.length).join()) {
            seq = g.c === ORDER[0] ? [g.c] : [];
            G.toast('Bwonnng… wrong gong. Start again.');
            G.bark('park_n_06');
          } else if (seq.length === 4) {
            L.setFlag('gongs');
          } else G.toast(['', 'Bong!', 'Bong! Bong!', 'Bong! Bong! Bong!'][seq.length]);
        }
      }
    }
    return hit;
  };
  G.onUpdate((dt) => {
    for (const g of gongs) {
      if (g.ring <= 0) continue;
      g.ring = Math.max(0, g.ring - dt * 0.8);
      g.mesh.rotation.x = Math.sin(g.ring * 30) * 0.12 * g.ring;
    }
  });
  L.onFlag('gongs', () => {
    for (const g of gongs) g.ring = 1;
    G.bark('park_k_08');
  });
  let gongBark = false;
  G.onUpdate(() => {
    if (!gongBark && L.hiddens.filter((h) => h.id.startsWith('gongnum') && h.reveal > 0.8).length >= 3) {
      gongBark = true;
      G.bark('park_e_06');
    }
  });
  L.door('towngate', [-4, 0.6, -123.3], [4, 8.2, -122.7], () => L.has('gongs'), { mesh: L.dyn('TOWN_GATE'), slide: [8.2, 0, 0], speed: 0.5 });
  // koi ferry over the broken bridge (hand-over in the middle)
  L.dyn('KOI_1').position.x = -0.9;
  L.dyn('KOI_2').position.x = 0.9;
  L.moving([-1.9, 0.1, -101.2], [0.1, 0.45, -97.2], [[-0.9, 0.275, -99.2], [-0.9, 0.275, -103.2]], 7, { mesh: L.dyn('KOI_1') });
  L.moving([-0.1, 0.1, -104.8], [1.9, 0.45, -100.8], [[0.9, 0.275, -102.8], [0.9, 0.275, -106.8]], 7, { mesh: L.dyn('KOI_2'), phase: 3.5 });
  for (let k = 1; k <= 3; k++) L.hidden('lily' + k, null, null, { mesh: L.dyn('HID_lily' + k), range: 11 });
  L.zone([7.5, 0, -59], 3, 3, 'any', () => G.bark('park_e_07'));
  L.collectible('photo2', A('photo2'), 'Cherry blossoms');
  L.enemy('lantern1', { mesh: T.lantern, path: [[-6, 0.6, -90], [-9, 0.6, -84], [-6, 0.6, -77]], period: 8, radius: 0.5, height: 1.6, hop: 0.3 });
  L.enemy('lantern2', { mesh: T.lantern, path: [[6, 0.6, -90], [9, 0.6, -86]], period: 6, radius: 0.5, height: 1.6, hop: 0.3, phase: 2 });
  L.enemy('lantern3', { mesh: T.lantern, path: [[-12, 0.6, -116], [12, 0.6, -116]], period: 12, radius: 0.5, height: 1.6, hop: 0.3 });

  // ================================================================== C: western town + saloon
  L.zone(M('cp_C'), 6, 4, 'any', () => {
    G.bark('park_k_09');
    setTimeout(() => G.bark('park_na_04'), 3600);
    setTimeout(() => G.bark('park_e_08'), 5600);
  });
  L.zone(M('note'), 3, 4, 'any', () => {
    G.bark('park_k_10');
    setTimeout(() => G.bark('park_n_07'), 3800);
    setTimeout(() => G.bark('park_e_09'), 7600);
  });
  L.hidden('mirror8', null, null, { mesh: L.dyn('HID_mirror'), solid: false, range: 10 });
  L.codeLock('back', A('lock_back'), '628', { title: 'Back room', hint: 'Three digits: bottles · clock · mirror', label: 'Try the lock' });
  L.door('back', [-26, 0.6, -152], [-25.4, 7.2, -148.4], () => L.has('code:back'), { mesh: L.dyn('DOOR_back'), slide: [0, 0, 3.8], speed: 0.6 });
  L.lever('mine', A('lever_mine'), { mesh: L.dyn('LV_mine'), label: 'Open the mine gate', range: 2.2 });
  L.breakable('boards', null, null, { mesh: L.dyn('BRK_boards'), color: 0xa08060 });
  L.door('minegate', [-4, 0.6, -200.8], [4, 8.0, -200.4], () => L.has('lever:mine') && L.has('brk:boards'), { mesh: L.dyn('GATE_mine'), slide: [0, 7.6, 0], speed: 0.5 });
  L.zone(M('boards'), 4, 4, 'nico', () => G.bark('park_n_08'));
  L.enemy('crow1', { mesh: T.crow, path: [[-4, 0.6, -132], [4, 0.6, -140], [-4, 0.6, -148]], period: 9, radius: 0.5, height: 1.4, hop: 0.2 });
  L.enemy('crow2', { mesh: T.crow, path: [[5, 0.6, -170], [-3, 0.6, -186]], period: 7, radius: 0.5, height: 1.4, hop: 0.2, phase: 2 });
  L.zone([0, 0.6, -136], 6, 4, 'any', () => G.bark('park_k_11'));

  // ================================================================== D: mine (Sokoban trench + carts)
  L.zone(M('cp_D'), 5, 4, 'any', () => {
    G.bark('park_k_12');
    setTimeout(() => G.bark('park_e_10'), 4200);
  });
  const ores = [[0, -209.0], [-2.5, -206.5]].map(([x, z], k) =>
    L.crate('ore' + (k + 1), [x - 1.23, 0.6, z - 1.23], [x + 1.23, 3.06, z + 1.23], { mesh: L.dyn('ORE_' + (k + 1)), step: 2.5 }),
  );
  const oreHome = ores.map((c) => c.center.clone());
  L.zone(M('bell_ore'), 1.6, 3, 'any', () => {
    ores.forEach((c, i) => {
      if (c.center.y > 0.5 && c.center.distanceTo(oreHome[i]) > 0.1) L.slideCrate(c, oreHome[i]);
    });
    G.toast('Ding! The miners bring the crates back.');
  }, { once: false });
  L.zone(M('bell_ore'), 4, 3, 'any', () => G.bark('park_k_13'));
  // one cart shuttles across the chasm (it waits a moment at each end); the second one is parked
  L.moving([-1.3, 1.5, -227.4], [1.3, 2.06, -224.2], [[0, 1.78, -225.8], [0, 1.78, -225.8], [0, 1.78, -234.2], [0, 1.78, -234.2]], 12, { mesh: L.dyn('CART_1') });
  L.dyn('CART_2').position.set(-4.6, 1.0, -240.5);
  L.zone(M('cp_D2'), 3, 3, 'any', () => G.bark('park_n_09'));

  // ================================================================== E: canyon (timed steam vent)
  L.zone(M('cp_E'), 6, 4, 'any', () => {
    G.bark('park_k_14');
    setTimeout(() => G.bark('park_e_11'), 3600);
    setTimeout(() => G.bark('park_n_10'), 7600);
  });
  L.button('steam', A('btn_steam'), 8, { size: 0.9, color: 0xc84a2a });
  const v = M('vent');
  L.fan([v.x - 1.6, v.y, v.z - 1.6], [v.x + 1.6, 14.6, v.z + 1.6], 40, { active: () => L.active('steam'), particles: 0xf4f0e8 });
  L.lever('lift', A('lever_lift'), { mesh: L.dyn('LV_lift'), label: 'Lower the lift', range: 2.2 });
  L.onFlag('lever:lift', () => G.bark('park_e_12'));
  L.moving([12, 0.6, -275], [16, 1.0, -272], [[14, 0.8, -273.5], [14, 0.8, -273.5], [14, 12.2, -273.5], [14, 12.2, -273.5]], 12, { mesh: L.dyn('LIFT'), active: () => L.has('lever:lift') });
  L.hidden('plank', null, null, { mesh: L.dyn('HID_plank'), range: 12 });
  L.zone([-23, 5.6, -284], 4, 3, 'any', () => G.bark('park_na_05'));
  L.collectible('photo3', A('photo3'), 'Our first rollercoaster photo');
  const zs = M('zip_start');
  L.rail('zip', [zs.toArray(), [9, 14.6, -312], [0, 14.4, -327]], { speed: 11, label: 'Zip to the manor', color: 0x8a6a4a });
  L.zone(M('cp_E2'), 5, 4, 'any', () => G.bark('park_k_15'));
  // tumbleweeds roll across the canyon floor on the shared clock
  for (let i = 0; i < 4; i++) {
    const m = T.tumble.clone(true);
    m.visible = true;
    const z = -258 - i * 7;
    const box = { min: new THREE.Vector3(), max: new THREE.Vector3() };
    L.hazard(m, (t) => {
      const u = ((t * 0.12 + i * 0.31) % 1) * 2 - 1;
      const x = u * 22 - 4;
      m.position.set(x, 1.5 + Math.abs(Math.sin(t * 3 + i)) * 0.8, z);
      m.rotation.z = -x * 1.1;
      box.min.set(x - 0.8, 0.6, z - 0.8);
      box.max.set(x + 0.8, 2.6, z + 0.8);
      return box;
    });
  }

  // ================================================================== F: haunted mansion
  L.zone(M('porch'), 5, 4, 'any', () => {
    G.bark('park_e_13');
    setTimeout(() => G.bark('park_n_11'), 3000);
    setTimeout(() => G.bark('park_e_14'), 6000);
    setTimeout(() => G.bark('park_n_12'), 9000);
    setTimeout(() => G.bark('park_e_15'), 13000);
  });
  // ghosts: barely visible unless Eileen notices
  const ghostMats = [];
  T.ghost.traverse((o) => {
    if (o.isMesh) {
      o.material = o.material.clone();
      o.material.transparent = true;
      ghostMats.push(o.material);
    }
  });
  const ghostPaths = [[[-8, 12, -344], [8, 12, -344]], [[10, 12, -352], [10, 12, -372], [-4, 12, -378]], [[-10, 12, -380], [4, 12, -360]]];
  ghostPaths.forEach((path, i) => L.enemy('ghost' + (i + 1), { mesh: T.ghost, path, period: 9 + i * 2, radius: 0.6, height: 1.8, hop: 0.4, stomp: false, phase: i * 1.7 }));
  G.onUpdate((dt) => {
    const e = G.players.eileen;
    const seen = e && e.noticing && e.pos.z < -330;
    for (const m of ghostMats) m.opacity += ((seen ? 0.75 : 0.07) - m.opacity) * Math.min(1, dt * 5);
  });
  L.zone(M('cp_F2'), 6, 4, 'any', () => {
    G.bark('park_k_16');
    setTimeout(() => G.bark('park_e_16'), 4000);
    G.hint('Eileen: hold Notice to see the ghosts (and more).');
  });
  for (let k = 0; k < 4; k++) L.hidden('candles' + k, null, null, { mesh: L.dyn('HID_candles' + k), solid: false, range: 10 });
  L.zone(M('tile_2'), 6, 4, 'any', () => {
    G.bark('park_k_17');
    setTimeout(() => G.bark('park_na_06'), 4200);
  });
  // tiles: step on them fewest-candles-first (candles 3,1,4,2 → tiles 2,4,1,3)
  const TORDER = [2, 4, 1, 3];
  const tiles = [1, 2, 3, 4].map((k) => ({ k, pos: M('tile_' + k), mesh: L.dyn('TILE_' + k), y0: L.dyn('TILE_' + k).position.y, on: false }));
  let tseq = [];
  G.onUpdate((dt) => {
    const P = [G.players.nico, G.players.eileen].filter(Boolean);
    for (const t of tiles) {
      const on = P.some((p) => Math.abs(p.pos.x - t.pos.x) < 1.2 && Math.abs(p.pos.z - t.pos.z) < 1.2 && Math.abs(p.pos.y - t.pos.y - 0.16) < 0.4);
      if (on && !t.on && !L.has('portraits')) {
        tseq.push(t.k);
        if (tseq.join() !== TORDER.slice(0, tseq.length).join()) {
          tseq = [t.k === TORDER[0] ? t.k : null].filter(Boolean);
          G.toast('The portraits giggle. Wrong order.');
        } else if (tseq.length === 4) L.setFlag('portraits');
      }
      t.on = on;
      const lit = L.has('portraits') || tseq.includes(t.k);
      t.mesh.position.y += (t.y0 + (on ? -0.08 : 0) - t.mesh.position.y) * Math.min(1, dt * 10);
      t.mesh.traverse((o) => o.isMesh && o.material.emissive && o.material.emissive.setHex(lit ? 0x553311 : 0));
    }
  });
  for (const t of tiles) t.mesh.traverse((o) => o.isMesh && (o.material = o.material.clone()));
  // the bookcase only cracks once the portraits are happy
  const bookMesh = L.dyn('BRK_bookcase');
  const bookBlock = L.block(...L.boxOf(bookMesh), { invisible: true });
  L.onFlag('portraits', () => {
    bookBlock.box.solid = false;
    L.breakable('bookcase', null, null, { mesh: bookMesh, color: 0x3a2418 });
    G.toast('Something cracks behind the bookcase…');
    G.bark('park_n_13');
  });
  L.onFlag('brk:bookcase', () => G.bark('park_e_17'));
  L.lever('ride', A('lever_ride'), { mesh: L.dyn('LV_ride'), label: 'Pull the lever', range: 2.2 });
  L.door('exit', [-3, 17, -399], [3, 24, -398], () => L.has('lever:ride'), { mesh: L.dyn('DOOR_exit'), slide: [0, 7.6, 0], speed: 0.5 });

  // ================================================================== G: the coaster
  const tr = [0, 1, 2, 3, 4].map((i) => M('track_' + i));
  L.rail('coaster', [[0, 19.6, -409.4], ...tr.map((p) => [p.x, p.y + 2.3, p.z])], { speed: 8, label: 'Ride the coaster', color: 0xb8bcc4 });
  L.zone(M('cp_G'), 6, 4, 'any', () => G.bark('park_k_18'));
  L.zone(M('catwalk'), 3, 3, 'any', () => {
    G.bark('park_k_19');
    setTimeout(() => G.bark('park_na_07'), 3200);
  });
  const reel = L.dyn('REEL');
  L.animate(reel, 'spin', { axis: 'y', speed: 1.2 });
  L.animate(reel, 'bob', { amp: 0.25, speed: 1.6 });
  const sm = M('summit');
  L.trigger([sm.x - 3, sm.y - 0.5, sm.z - 3.5], [sm.x + 3, sm.y + 3, sm.z + 3.5], 'both', () => {
    if (L.has('reel:park')) return;
    G.bark('park_n_14');
    G.startQTE('qte:park_hold', { type: 'hold', action: 'jump', label: 'Hold on together!', duration: 5, target: 2.0 }, () => L.setFlag('reel:park'));
  }, { once: false });
  L.zone(sm, 3, 3, 'any', () => !L.has('reel:park') && G.hint('Both of you on the summit — then hold on together!'));

  // fireworks: expanding sparkle shells on the shared clock once the reel is won
  const shells = [];
  const sparkMat = (c) => new THREE.PointsMaterial({ color: c, size: 0.5, transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  const launch = (pos, color) => {
    const n = 90;
    const dirs = Array.from({ length: n }, (_, i) => {
      const y = 1 - (2 * (i + 0.5)) / n, r = Math.sqrt(1 - y * y), a = i * 2.39996;
      return new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r);
    });
    const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    const pts = new THREE.Points(geo, sparkMat(color));
    pts.frustumCulled = false;
    pts.position.copy(pos);
    L.deco(pts);
    shells.push({ pts, dirs, t: 0 });
  };
  let nextShell = 0;
  G.onUpdate((dt, t) => {
    if (L.has('reel:park') && t > nextShell) {
      nextShell = t + 0.6;
      const k = Math.floor(t * 7) % 5;
      launch(new THREE.Vector3(-24 + ((t * 13) % 48), 52 + (k % 3) * 6, -478 + ((t * 7) % 20)), [0xff5a7a, 0xffd060, 0x7ad0ff, 0xb08aff, 0x8affb0][k]);
    }
    for (let i = shells.length - 1; i >= 0; i--) {
      const s = shells[i];
      s.t += dt;
      const r = 9 * (1 - Math.exp(-s.t * 2.2));
      const a = s.pts.geometry.attributes.position;
      s.dirs.forEach((d, j) => a.setXYZ(j, d.x * r, d.y * r - s.t * s.t * 1.6, d.z * r));
      a.needsUpdate = true;
      s.pts.material.opacity = Math.max(0, 1 - s.t / 2.2);
      if (s.t > 2.2) {
        L.group.remove(s.pts);
        shells.splice(i, 1);
      }
    }
  });
  L.onFlag('reel:park', async () => {
    L.burst(reel.position.clone(), 0xffe08a, 40, 6);
    await G.cutscene('cut:park_outro', [
      { cam: { pos: [sm.x + 9, sm.y + 3, sm.z + 7], look: [sm.x, sm.y + 1.5, sm.z], dur: 0 } },
      {
        parallel: [
          { cam: { pos: [sm.x - 6, sm.y + 5, sm.z + 12], look: [0, 50, -476], dur: 18, ease: 'sine' } },
          { steps: [{ line: 'park_k_20' }, { line: 'park_e_18' }, { line: 'park_n_15' }, { line: 'park_e_19' }, { line: 'park_n_16' }, { line: 'park_na_08' }] },
        ],
      },
      { fade: 'out', dur: 1.4 },
    ], { reel });
    G.chapterComplete();
  });
}
