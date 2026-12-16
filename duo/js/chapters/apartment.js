// Chapter — "Home Sweet Box": moving day in their first flat. The heroes are tiny (world x10).
// Map: tools/blender/apartment.py (all spots are markers / dyn objects in the .glb).
//
// Route and solutions:
//  1 Hallway  Shoebox stairs up onto the box canyon. Sokoban: Nico pushes the three small boxes west into
//             the chasm (all in one row — Eileen notices tape arrows on row 5): A (5,2) west twice; C (7,3)
//             north twice then west twice (lands on A); B (2,1) south three times, then west four times.
//             Red RESET sticker puts the boxes back. Photo 1: Nico climbs the VINYL box (NW) and bonks
//             "NICO'S STUFF (FRAGILE?)". Down the steps; baby gate: Eileen boosts off Nico (on the box)
//             over the gate and opens the latch from the living-room side.
//  2 Living   Flat-pack step shelf, escape room. Leaflet: 2 dowels → 2 screws → Allen key, in that order.
//             Dowel 1 under the sofa (only Eileen fits under), dowel 2 on the sofa back (pouf → bouncy seat
//             cushions → back). Screws in the PARTS bag on the coffee table (Nico bonks it; books are steps).
//             Allen key on the TV stand (boxes are steps), guarded by toy robots. Assembled → three more
//             tiers rise → stairs up to the kitchen bar. Photo 2: wall shelf above the sofa (boost).
//  3 Kitchen  The floor is lava. Bar (robots) → north counter: the hob (three plates heat in a wave; wait on
//             the cork coasters) → counter end → jump onto the bathroom door handle (locked) → apron hook →
//             corner counter → sink (ride the sponge) → microwave (OPEN button holds the door 7 s; photo 3 on
//             the turntable) → fridge: PIN = candles on the sill (3) · bats (3 + 2 only Eileen notices = 5) ·
//             hamsters (1) · geckos (2) = 3512. Inside: jam jar → jump through the gap onto the upper glass
//             shelf; Nico bonks the ice cube → door key. Back to the door: key in the keyhole, both stand on
//             the handle → door opens.
//  4 Bathroom HOT button on the bath stool (stool → step stool → laundry basket → bath stool) runs the tap
//             for 16 s: the current carries the rubber duck west (mind the drip). Under the vent Eileen jumps
//             off Nico's head into the vent (only she fits), crawls through the wall into the bedroom, lands
//             on the dresser and stomps the bedroom-side door handle → the door opens for Nico.
//  5 Bedroom  The vacuum robot patrols; dust bunnies. Beanbag bounces onto the gaming desk → sideboard.
//  6 Pets     Klopsi's estate: Eileen crawls through the tube, lifts the latch → Nico comes in; running in the
//             wheel powers the lift → upper level → picture hook. Nanami's terrarium: Nico slides the glass
//             door, the warm rock's updraft lifts you through the lid gap → the framed photo.
//  7 Bed      Duvet ramp → pillows bounce onto the headboard; hook + frame into the wall spot; both on the
//             headboard → QTE (hold it straight) → reel piece → outro.
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x1a1430, bottom: 0x6a4a6a, fog: 0x3a2a36, sun: 0xffc890 },
  env: { fogNear: 70, fogFar: 260, sunDir: [-16, 26, 8], sun: 1.7, hemi: 1.15, ground: 0x5a4030, exposure: 1.12, reflections: 0.55, shadow: 28 },
  camScale: 1.05,
};

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/apartment.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  const A = (v) => [v.x, v.y, v.z];
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -20;
  const far = { min: new THREE.Vector3(0, -999, 0), max: new THREE.Vector3(0, -998, 0) };
  const dummy = () => new THREE.Object3D();
  const later = (ms, fn) => setTimeout(fn, ms);
  const seq = (ids, gap = 2700) => ids.forEach((id, i) => later(i * gap, () => G.bark(id)));

  // templates
  const dustT = L.dyn('EN_dust');
  const robotT = L.dyn('EN_robot');
  const vacT = L.dyn('VACUUM');
  const lampT = L.dyn('CP_lamp');
  for (const o of [dustT, robotT, vacT, lampT]) o.visible = false;

  // ------------------------------------------------------------------ lights: warm lamps follow you around
  const lampSpots = [
    [-20, 15, 33], [25, 15, 33], [-26, 15, -4], [-30.5, 15.5, 0.5], [24, 15, -6], [15, 12.5, -25], [41.5, 16.5, 16],
    [28, 15, -46], [21, 14, -40], [-20, 15, -60], [-38, 9.5, -89], [-10, 9.5, -89], [-47, 15, -52.8], [-46, 15, -40],
  ];
  const lights = [0, 1, 2, 3].map(() => {
    const l = new THREE.PointLight(0xffb878, 900, 60, 1.6);
    L.deco(l);
    return l;
  });
  let lightT = 0;
  G.onUpdate((dt) => {
    lightT -= dt;
    if (lightT > 0) return;
    lightT = 0.5;
    const p = G.players.nico.pos.clone().add(G.players.eileen.pos).multiplyScalar(0.5);
    const near = lampSpots.map((s) => [s, (s[0] - p.x) ** 2 + (s[2] - p.z) ** 2]).sort((a, b) => a[1] - b[1]);
    lights.forEach((l, i) => l.position.set(...near[i][0]));
  });
  // a cool fridge light (only while the fridge is open) and a red one over the hob
  const fridgeLight = new THREE.PointLight(0xbfe4ff, 0, 18, 1.5);
  fridgeLight.position.set(41.3, 15.5, 16);
  L.deco(fridgeLight);

  // ------------------------------------------------------------------ checkpoints with little lanterns
  const cp = (id, m, size = 3) => {
    const pos = M(m);
    L.checkpoint(id, pos, size, { noLamp: true });
    const lamp = lampT.clone(true);
    lamp.visible = true;
    lamp.position.set(pos.x + size * 0.5, pos.y, pos.z);
    const flames = [];
    lamp.traverse((o) => {
      if (o.isMesh && o.material?.name?.includes('cp_flame')) {
        o.material = o.material.clone();
        flames.push(o.material);
      }
    });
    L.deco(lamp);
    L.onFlag('cp:' + id, () => {
      for (const f of flames) {
        f.color.setHex(0xffd27a);
        f.emissive.setHex(0xffa83a);
        f.emissiveIntensity = 4;
      }
    });
  };
  cp('start', 'cp_start');
  cp('sok', 'sok_entry', 2);
  cp('gate', 'sok_exit');
  cp('living', 'cp_living');
  cp('bar', 'cp_bar');
  cp('bath', 'cp_bath');
  cp('bedroom', 'cp_bedroom');
  cp('pets', 'cp_pets', 2);

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:apartment_intro', [
      { cam: { pos: [44, 2.2, 33], look: [36, 1.4, 32.5], dur: 0 } },
      { fade: 'in', dur: 1.0 },
      {
        parallel: [
          { cam: { pos: [26, 20, 42], look: [-6, 4, 30], dur: 10, ease: 'sine' } },
          { steps: [{ line: 'apartment_k_01' }, { line: 'apartment_e_01' }, { line: 'apartment_n_01' }, { line: 'apartment_k_02' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [-6, 14, 40], look: [-11, 7.5, 39], dur: 6, ease: 'inOut' } },
          { steps: [{ line: 'apartment_e_02' }, { line: 'apartment_n_02' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [41, 3.2, 28], look: [37, 1.4, 32.5], dur: 6, ease: 'inOut' } },
          { steps: [{ line: 'apartment_na_01' }, { line: 'apartment_k_03' }] },
        ],
      },
    ]);
    G.hint('Climb the shoeboxes onto the box canyon. Nico: Bonk (Q / right mouse) pushes small boxes one step.');
  });

  // ================================================================== 1 HALLWAY
  L.enemy('dust0', { mesh: dustT, path: [[30, 0, 27], [20, 0, 27], [20, 0, 40], [30, 0, 40]], loop: true, period: 14, radius: 0.6, height: 1.2, hop: 0.15, color: 0x8e8a86 });
  L.zone(M('sok_entry'), 5, 4, 'any', () => {
    seq(['apartment_k_04']);
    G.hint('Push all three small boxes into the gap in the same row to make a bridge. Stuck? Stand on the red RESET sticker.');
  });
  const crates = ['a', 'b', 'c'].map((n) => {
    const p = M('crate_' + n);
    const c = L.crate(n, [p.x - 1.22, p.y, p.z - 1.22], [p.x + 1.22, p.y + 2.5, p.z + 1.22], { mesh: L.dyn('CRATE_' + n), step: 2.5 });
    c.home = c.center.clone();
    return c;
  });
  L.hidden('soktape', null, null, { mesh: L.dyn('HINT_sok'), solid: false, range: 14 });
  L.zone(M('sok_entry'), 6, 4, 'eileen', () => later(6000, () => seq(['apartment_e_03', 'apartment_n_03', 'apartment_na_02'])));
  // reset sticker
  const resetPad = M('sok_reset');
  L.dyn('PAD_reset');
  L.trigger([resetPad.x - 1, resetPad.y - 0.3, resetPad.z - 1], [resetPad.x + 1, resetPad.y + 1.5, resetPad.z + 1], 'any', () => {
    let moved = false;
    for (const c of crates) {
      if (c.center.distanceTo(c.home) > 0.1) {
        L.slideCrate(c, c.home);
        moved = true;
      }
    }
    if (moved) {
      G.bark('apartment_k_05');
      G.toast('Klopsi restacks the boxes', 2);
    }
  }, { once: false });
  let inHole = 0;
  G.onUpdate(() => {
    const n = crates.filter((c) => c.t >= 1 && c.center.y < 4.9 && c.center.y > 2).length;
    if (n > inHole) {
      if (n === 1) G.bark('apartment_n_04');
      if (n === 3) G.bark('apartment_e_04');
    }
    inHole = n;
  });
  L.zone(M('sok_reset'), 2.5, 3, 'any', () => G.bark('apartment_k_05'));
  // photo 1 in Nico's fragile box
  L.breakable('fragile', null, null, { mesh: L.dyn('BRK_fragile'), color: 0xc39a68 });
  L.collectible('photo1', M('photo1'), "Photo: the box labelled 'FRAGILE?'", { requires: 'brk:fragile' });
  // dust bunnies in the west hallway
  L.enemy('dust1', { mesh: dustT, path: [[-46, 0, 30], [-24, 0, 30]], period: 9, radius: 0.6, height: 1.2, hop: 0.15, color: 0x8e8a86 });
  L.enemy('dust2', { mesh: dustT, path: [[-24, 0, 38], [-46, 0, 38]], period: 11, phase: 3, radius: 0.6, height: 1.2, hop: 0.15, color: 0x8e8a86 });
  // the baby gate
  const gateMesh = L.dyn('DOOR_gate');
  const gate = L.door('gate', [-39.8, 0, 20.75], [-31.2, 7.6, 21.25], () => L.has('lever:gate'), { mesh: gateMesh, slide: [0, 0, 0] });
  L.lever('gate', M('lever_gate'), { mesh: L.dyn('LEVER_gate'), handle: dummy(), label: 'Open the latch', range: 2.2 });
  let gateT = 0;
  G.onUpdate((dt) => {
    if (!L.has('door:gate') || gateT >= 1) return;
    gateT = Math.min(1, gateT + dt * 0.9);
    gateMesh.rotation.y = (1 - Math.pow(1 - gateT, 3)) * 1.7;
  });
  L.zone(M('gate_boost'), 6, 4, 'any', () => {
    G.bark('apartment_k_06');
    later(3000, () => G.bark('apartment_k_07'));
    G.hint("Eileen: stand on Nico's head (he waits on the box) and jump — a big boost over the gate.");
  });
  L.zone(M('lever_gate'), 3, 4, 'eileen', () => G.bark('apartment_e_05'));
  L.onFlag('lever:gate', () => later(1500, () => G.bark('apartment_n_05')));

  // ================================================================== 2 LIVING ROOM
  L.zone(M('cp_living'), 5, 4, 'any', () => {
    seq(['apartment_k_08', 'apartment_e_06', 'apartment_n_06', 'apartment_e_07', 'apartment_k_09']);
    G.hint('The leaflet: 2 dowels, then 2 screws, then the Allen key — into the holes on the panel by the shelf.');
  });
  L.item('dowel1', M('dowel1'), { mesh: L.dyn('ITEM_dowel1'), kind: 'dowel', label: 'Take the dowel' });
  L.item('dowel2', M('dowel2'), { mesh: L.dyn('ITEM_dowel2'), kind: 'dowel', label: 'Take the dowel' });
  L.zone(M('dowel1'), 3, 2, 'eileen', () => G.bark('apartment_e_08'));
  L.zone(M('pouf'), 3.5, 3, 'any', () => G.bark('apartment_k_10'));
  // parts bag → two screws (heavy: Nico)
  const s1 = L.dyn('ITEM_screw1'), s2 = L.dyn('ITEM_screw2');
  s1.visible = s2.visible = false;
  L.breakable('bag', null, null, { mesh: L.dyn('BRK_bag'), color: 0xdfe6ea });
  L.onFlag('brk:bag', () => {
    s1.visible = s2.visible = true;
    L.item('screw1', M('screw1'), { mesh: s1, kind: 'screw', who: 'nico', label: 'Lift the screw' });
    L.item('screw2', M('screw2'), { mesh: s2, kind: 'screw', who: 'nico', label: 'Lift the screw' });
    G.bark('apartment_e_09');
  });
  L.zone(M('screw1'), 3, 3, 'nico', () => {
    if (!L.has('brk:bag')) G.bark('apartment_n_07');
  });
  L.item('allen', M('allen'), { mesh: L.dyn('ITEM_allen'), kind: 'allen', who: 'nico', label: 'Lift the Allen key' });
  const rt = M('robot_tv');
  L.enemy('robot1', { mesh: robotT, path: [[-32, rt.y, rt.z], [-18.5, rt.y, rt.z]], period: 7, radius: 0.6, height: 2.2, color: 0xb83a3a });
  L.enemy('robot2', { mesh: robotT, path: [[-18.5, rt.y, rt.z], [-32, rt.y, rt.z]], period: 9, phase: 2, radius: 0.6, height: 2.2, color: 0xb83a3a });
  L.enemy('dust3', { mesh: dustT, path: [[-34, 0, 8], [-34, 0, 14], [-24, 0, 14], [-24, 0, 8]], loop: true, period: 12, radius: 0.6, height: 1.2, hop: 0.15, color: 0x8e8a86 });
  L.zone(M('allen'), 6, 4, 'any', () => seq(['apartment_k_11', 'apartment_n_08']));
  // sockets in order
  const sockOrder = [['s_dowel1', 'dowel', 'Push the dowel in (step 1)'], ['s_dowel2', 'dowel', 'Push the dowel in (step 1)'], ['s_screw1', 'screw', 'Screw it in (step 2)'], ['s_screw2', 'screw', 'Screw it in (step 2)'], ['s_allen', 'allen', 'Turn the key (step 3)']];
  const socks = sockOrder.map(([id, kind, label]) => {
    const p = M(id);
    const s = L.socket(id, p, kind === 'dowel' ? 'dowel' : 'locked', { label, snap: [p.x, p.y - 0.25, p.z] });
    s.realKind = kind;
    return s;
  });
  G.onUpdate(() => {
    const dowels = L.has('sock:s_dowel1') && L.has('sock:s_dowel2');
    const screws = L.has('sock:s_screw1') && L.has('sock:s_screw2');
    socks[2].accepts = socks[3].accepts = dowels ? 'screw' : 'locked';
    socks[4].accepts = dowels && screws ? 'allen' : 'locked';
    if (dowels && screws && L.has('sock:s_allen') && !L.has('shelf')) L.setFlag('shelf');
  });
  L.trigger([-15, 0, 0], [-2, 4, 8], 'any', (list) => {
    const p = list[0];
    const k = p?.carrying?.kind;
    if ((k === 'screw' && !(L.has('sock:s_dowel1') && L.has('sock:s_dowel2'))) || (k === 'allen' && !(L.has('sock:s_screw1') && L.has('sock:s_screw2')))) {
      G.bark(Math.random() < 0.5 ? 'apartment_k_12' : 'apartment_na_03');
      G.hint('Leaflet order: dowels first, then screws, then the Allen key.');
    }
  }, { once: false });
  // the shelf assembles: panels vanish, tiers 3-5 rise into place
  const panels = L.dyn('PANELS');
  const tiers = [3, 4, 5].map((i) => {
    const m = L.dyn('TIER' + i);
    const top = [5.4, 7.2, 9.0][i - 3];
    const x0 = [-10.2, -7.8, -5.4][i - 3];
    const b = L.block([x0, 0, 8.0], [x0 + 2.4, top, 14.0], { invisible: true });
    b.box.solid = false;
    const y0 = m.position.y;
    m.position.y = y0 - top - 0.5;
    m.visible = false;
    return { m, b, y0, top };
  });
  const panelBox = L.boxes.find((b) => Math.abs(b.min.x + 14) < 0.01 && Math.abs(b.max.y - 0.95) < 0.01);
  let shelfT = -1;
  L.onFlag('shelf', async () => {
    shelfT = 0;
    if (panelBox) panelBox.solid = false;
    await G.cutscene('cut:apartment_shelf', [
      { cam: { pos: [-22, 8, 6], look: [-8, 4.5, 11], dur: 0 } },
      { parallel: [{ cam: { pos: [-20, 12, -2], look: [-6, 6, 11], dur: 6, ease: 'sine' } }, { steps: [{ wait: 2.2 }, { line: 'apartment_n_09' }, { line: 'apartment_e_10' }] }] },
      { parallel: [{ cam: { pos: [-16, 4, 2], look: [-12, 2.5, 8], dur: 5, ease: 'inOut' } }, { steps: [{ line: 'apartment_n_10' }, { line: 'apartment_e_11' }] }] },
    ]);
    G.hint('The shelf is a staircase now — up to the kitchen bar!');
  });
  G.onUpdate((dt) => {
    if (shelfT < 0 || shelfT >= 1.6) return;
    shelfT = Math.min(1.6, shelfT + dt * 0.6);
    panels.visible = shelfT < 0.2;
    tiers.forEach((t, i) => {
      const k = Math.max(0, Math.min(1, (shelfT - i * 0.25) / 0.8));
      t.m.visible = k > 0;
      const e = 1 - Math.pow(1 - k, 3);
      t.m.position.y = t.y0 - (t.top + 0.5) * (1 - e) + Math.sin(k * Math.PI) * 0.6;
      if (k >= 1 && !t.b.box.solid) {
        t.b.box.solid = true;
        L.burst(new THREE.Vector3(-9 + i * 2.4, t.top, 11), 0xece6dc, 16, 4);
      }
    });
  });
  L.breakable('gift', null, null, { mesh: L.dyn('BRK_gift'), color: 0x5a2e6e });
  L.collectible('photo2', M('photo2'), 'Photo: our first flat viewing', { requires: 'brk:gift' });

  // ================================================================== 3 KITCHEN (floor is lava)
  L.zone(M('cp_bar'), 4, 4, 'any', () => {
    seq(['apartment_k_13', 'apartment_n_11', 'apartment_k_14']);
    G.hint('Kitchen rule: the floor is lava. Stay on the counters.');
  });
  L.enemy('robot3', { mesh: robotT, path: [[2.6, 9, -24], [2.6, 9, -9]], period: 8, radius: 0.6, height: 2.2, color: 0xb83a3a });
  L.enemy('robot4', { mesh: robotT, path: [[-2.6, 9, -2], [-2.6, 9, 9]], period: 7, phase: 1, radius: 0.6, height: 2.2, color: 0xb83a3a });
  // the hob: three plates heat up in a wave
  const plates = [1, 2, 3].map((i) => {
    const m = L.dyn('PLATE' + i);
    const mats = [];
    m.traverse((o) => {
      if (o.isMesh) {
        o.material = o.material.clone();
        mats.push(o.material);
      }
    });
    return { m, mats, x: M('plate' + i).x };
  });
  const HOB_P = 4.5;
  const hobU = (i, t) => (((t - i * 1.5) % HOB_P) + HOB_P) % HOB_P;
  plates.forEach((p, i) => {
    const box = { min: new THREE.Vector3(p.x - 1.3, 8.95, -28.3), max: new THREE.Vector3(p.x + 1.3, 9.3, -21.65) };
    L.hazard(null, (t) => (hobU(i, t) < 2.5 ? box : far));
  });
  G.onUpdate((dt, t) => {
    plates.forEach((p, i) => {
      const u = hobU(i, t);
      const hot = u < 2.5;
      const warn = !hot && u > HOB_P - 0.6;
      const e = hot ? 2.5 + Math.sin(t * 12 + i) * 0.4 : warn ? 0.8 + Math.sin(t * 40) * 0.6 : 0.05;
      for (const m of p.mats) {
        m.emissive.setHex(0xff3a10);
        m.emissiveIntensity = e;
      }
    });
  });
  L.zone([9.0, 9, -25], 3, 4, 'any', () => seq(['apartment_k_15', 'apartment_e_12', 'apartment_n_12']));
  // the bathroom door, its handle and the apron hook (standable while the door is shut)
  const bathDoor = L.dyn('DOOR_bath');
  const bathHandle = L.dyn('HANDLE_bath');
  const bdBlock = L.block([30.2, 0, -29.3], [38.8, 21, -28.7], { invisible: true });
  const handleBlock = L.block([31.0, 10.3, -28.75], [33.4, 10.72, -27.8], { invisible: true });
  const hookBlock = L.block([35.8, 10.3, -28.75], [37.0, 10.7, -27.5], { invisible: true });
  L.zone(M('counter_end'), 3, 4, 'any', () => {
    if (!L.has('sock:keyhole')) seq(['apartment_k_17', 'apartment_n_13', 'apartment_e_13', 'apartment_n_14']);
  });
  L.socket('keyhole', M('keyhole'), 'doorkey', { label: 'Put the key in the lock', snap: A(M('keyhole')) });
  L.onFlag('sock:keyhole', () => G.bark('apartment_k_21'));
  // both on the handle (polled, so it also works when they were already standing there when the key went in)
  const onHandle = (p) => p.pos.x > 30.6 && p.pos.x < 33.6 && p.pos.y > 10.4 && p.pos.y < 15 && p.pos.z > -29.2 && p.pos.z < -27.2;
  G.onUpdate(() => {
    if (L.has('sock:keyhole') && !L.has('bathdoor') && onHandle(G.players.nico) && onHandle(G.players.eileen)) L.setFlag('bathdoor');
  });
  let bathT = -1;
  L.onFlag('bathdoor', async () => {
    bathT = 0;
    const key = L.items.find((i) => i.id === 'doorkey');
    if (key) key.mesh.visible = false;
    await G.cutscene('cut:apartment_bathdoor', [
      { cam: { pos: [26, 13, -20], look: [33, 10.5, -28.5], dur: 0 } },
      { parallel: [{ cam: { pos: [28, 12, -18], look: [34, 9, -32], dur: 4.5, ease: 'sine' } }, { steps: [{ line: 'apartment_e_17' }, { line: 'apartment_n_16' }] }] },
      { fade: 'out', dur: 0.6 },
      { move: { actor: 'nico', to: [33.5, 0, -34], dur: 0 } },
      { move: { actor: 'eileen', to: [35.5, 0, -34], dur: 0 } },
      { face: { actor: 'nico', target: [25, -50], dur: 0 } },
      { face: { actor: 'eileen', target: [25, -50], dur: 0 } },
      { call: () => L.setFlag('cp:bath') },
      { cam: { pos: [38, 9, -31.5], look: [24, 5, -52], dur: 0 } },
      { fade: 'in', dur: 0.8 },
      { parallel: [{ cam: { pos: [36, 13, -33], look: [21, 7, -57], dur: 7, ease: 'sine' } }, { steps: [{ line: 'apartment_k_22' }, { line: 'apartment_na_05' }, { line: 'apartment_k_23' }] }] },
    ]);
    // the cutscene placed the models; in case it was skipped, put the players there too
    for (const [w, x] of [['nico', 33.5], ['eileen', 35.5]]) {
      const p = G.players[w];
      if (p.pos.z > -30) {
        p.body.pos.set(x, 0.2, -34);
        p.body.vel.set(0, 0, 0);
      }
    }
    G.hint('Press the HOT button on the bath stool and jump on the duck. Under the vent: Eileen jumps off Nico’s head.');
  });
  G.onUpdate((dt) => {
    if (bathT < 0 || bathT >= 1) return;
    bathT = Math.min(1, bathT + dt * 0.8);
    bdBlock.box.solid = handleBlock.box.solid = hookBlock.box.solid = false;
    const k = 1 - Math.pow(1 - bathT, 3);
    bathHandle.rotation.z = bathT < 0.2 ? -bathT * 2.5 : -0.5 * (1 - k);
    bathDoor.rotation.y = -k * 1.65;
    if (bathT > 0.15 && bathHandle.parent !== bathDoor) bathDoor.attach(bathHandle);
  });
  // the sink: ride the sponge
  const sponge = L.dyn('SPONGE');
  const sb = L.boxOf(sponge);
  const scy = (sb[0][1] + sb[1][1]) / 2;
  L.moving(null, null, [[M('sponge_a').x, scy, M('sponge_a').z], [M('sponge_b').x, scy, M('sponge_b').z]], 7, { mesh: sponge });
  L.zone([41.5, 9, -22], 3, 4, 'any', () => G.bark('apartment_k_16'));
  // microwave: OPEN button holds the door 7 s, photo 3 spins on the turntable
  const mwDoor = L.dyn('MW_door');
  const btnMw = L.dyn('BTN_mw');
  L.button('mw', M('btn_mw'), 7, { mesh: btnMw, size: 0.9 });
  const mwBlock = L.block([40.5, 9.0, -6.0], [41.05, 13.1, -0.9], { invisible: true });
  let mwOpen = 0;
  G.onUpdate((dt) => {
    const on = L.active('mw');
    mwBlock.box.solid = !on;
    mwOpen += ((on ? 1 : 0) - mwOpen) * Math.min(1, dt * 6);
    mwDoor.rotation.y = mwOpen * 1.7;
  });
  L.zone(M('btn_mw'), 3, 4, 'any', () => G.bark('apartment_k_20'));
  L.collectible('photo3', M('photo3'), 'Photo: our first late-night pizza');
  // fridge: PIN 3512
  const fDoor = L.dyn('FRIDGE_door');
  const fBlock = L.block([37.6, 1.5, 12.35], [45.0, 18.4, 13.2], { invisible: true });
  const bats = ['HIDE_bat1', 'HIDE_bat2'].map((n) => L.hidden(n, null, null, { mesh: L.dyn(n), solid: false, range: 11 }));
  L.codeLock('fridge', M('keypad'), '3512', { title: 'Fridge PIN', hint: 'Candles on the sill · bats · hamsters · geckos', label: 'Type the fridge PIN', range: 3.8 });
  L.zone(M('keypad'), 4, 4, 'any', () => seq(['apartment_k_18', 'apartment_e_14', 'apartment_k_19']));
  L.zone(M('keypad'), 4, 4, 'eileen', () => {
    later(9000, () => seq(['apartment_e_15', 'apartment_na_04']));
    G.hint('Eileen: hold Notice near the fridge door and count again.');
  });
  let fridgeT = -1;
  L.onFlag('code:fridge', async () => {
    fridgeT = 0;
    for (const b of bats) {
      L.hiddens.splice(L.hiddens.indexOf(b), 1);
      b.mesh.visible = false;
      b.sparkles.visible = false;
    }
    await G.cutscene('cut:apartment_fridge', [
      { cam: { pos: [36, 14, 2], look: [41, 11, 15], dur: 0 } },
      { parallel: [{ cam: { pos: [37.5, 12.5, 6], look: [41.5, 11, 17], dur: 4, ease: 'sine' } }, { steps: [{ wait: 1.5 }, { line: 'apartment_n_15' }, { line: 'apartment_e_16' }] }] },
    ]);
  });
  G.onUpdate((dt) => {
    if (fridgeT < 0 || fridgeT >= 1) return;
    fridgeT = Math.min(1, fridgeT + dt * 0.7);
    fBlock.box.solid = false;
    fDoor.rotation.y = (1 - Math.pow(1 - fridgeT, 3)) * 1.95;
    fridgeLight.intensity = fridgeT * 500;
  });
  // cold air: a faint mist inside the fridge
  L.fan([38.4, 9.1, 13.4], [44.2, 17.6, 19.3], 0.01, { particles: 0xdff2ff, active: () => fridgeT > 0 });
  L.breakable('ice', null, null, { mesh: L.dyn('BRK_ice'), color: 0xcfeaff });
  const keyMesh = L.dyn('ITEM_doorkey');
  keyMesh.visible = false;
  L.onFlag('brk:ice', () => {
    keyMesh.visible = true;
    L.item('doorkey', M('doorkey'), { mesh: keyMesh, kind: 'doorkey', label: 'Take the door key' });
  });

  // ================================================================== 4 BATHROOM: duck raft, vent
  const duck = L.dyn('DUCK');
  const rest = M('duck_rest');
  const endX = M('vent_mouth').x - 0.4;
  const d0 = duck.position.clone();
  const duckBack = L.block([rest.x - 0.6, rest.y, rest.z - 0.95], [rest.x + 1.4, rest.y + 1.05, rest.z + 0.95], { invisible: true });
  const duckHead = L.block([rest.x - 1.9, rest.y, rest.z - 0.8], [rest.x - 0.6, rest.y + 2.6, rest.z + 0.8], { invisible: true });
  const backC = duckBack.box.min.clone().add(duckBack.box.max).multiplyScalar(0.5);
  const headC = duckHead.box.min.clone().add(duckHead.box.max).multiplyScalar(0.5);
  const tapBtn = L.button('tap', M('btn_tap'), 16, { mesh: L.dyn('BTN_tap'), size: 0.9 });
  let duckStart = null;
  const duckX = (t) => {
    if (duckStart === null) return rest.x;
    const go = (u) => rest.x + (endX - rest.x) * Math.min(1, Math.max(0, (u - 1.5) / 8));
    if (t < tapBtn.until) return go(t - duckStart);
    const xw = go(tapBtn.until - duckStart);
    const k = Math.min(1, (t - tapBtn.until) / 9);
    return xw + (rest.x - xw) * (k * k * (3 - 2 * k));
  };
  G.onUpdate((dt, t) => {
    if (L.active('tap') && duckStart === null) duckStart = tapBtn.until - tapBtn.secs;
    if (!L.active('tap') && duckStart !== null && t > tapBtn.until + 9) duckStart = null;
    const x = duckX(t);
    const bob = Math.sin(t * 2.2) * 0.06;
    duck.position.set(d0.x + (x - rest.x), d0.y + bob, d0.z);
    duck.rotation.z = Math.sin(t * 1.7) * 0.03;
    duckBack.box.moveTo(backC.x + (x - rest.x), backC.y + bob, backC.z);
    duckHead.box.moveTo(headC.x + (x - rest.x), headC.y + bob, headC.z);
  });
  // the drip
  const drip = L.dyn('DROP');
  const dp = M('drip');
  const dropBox = { min: new THREE.Vector3(), max: new THREE.Vector3() };
  L.hazard(null, (t) => {
    const u = (t % 1.6) / 1.6;
    if (u > 0.4) {
      drip.position.set(dp.x, -200, dp.z);
      return far;
    }
    const y = dp.y - (u / 0.4) ** 2 * 3.2;
    drip.position.set(dp.x, y - 0.6, dp.z);
    dropBox.min.set(dp.x - 0.3, y - 0.6, dp.z - 0.3);
    dropBox.max.set(dp.x + 0.3, y, dp.z + 0.3);
    return dropBox;
  });
  L.zone(M('btn_tap'), 3, 3, 'any', () => G.bark('apartment_n_17'));
  L.zone([rest.x, 4.4, rest.z], 3, 3, 'eileen', () => G.bark('apartment_e_18'));
  // Eileen in the vent → bedroom side; nobody may get stuck on the bedroom floor before the door is open
  L.trigger([9.0, 9.5, -64], [14, 12, -62], 'eileen', () => G.bark('apartment_e_19'));
  L.zone([7, 9, -58], 3, 3, 'eileen', () => later(2600, () => G.bark('apartment_n_18')));
  G.onUpdate(() => {
    const p = G.players.eileen;
    if (p.local && !L.has('lever:bedhandle') && p.pos.x < 9.8 && p.pos.z < -30 && p.pos.y < 3) {
      p.body.pos.set(7.0, 9.1, -58);
      p.body.vel.set(0, 0, 0);
      G.hint('Climb back onto the dresser and stomp the door handle.');
    }
  });
  // the bedroom door: Eileen stomps the handle on the bedroom side
  const bedDoor = L.dyn('DOOR_bed');
  const bedBlock = L.block([10.75, 0, -49.8], [11.25, 21, -41.2], { invisible: true });
  const bedHandle = L.block([9.65, 10.3, -49.6], [10.75, 10.72, -47.2], { invisible: true });
  L.lever('bedhandle', M('handle_bed'), { mesh: new THREE.Object3D(), handle: dummy(), label: 'Stomp the handle', range: 1.9 });
  let bedT = -1;
  L.onFlag('lever:bedhandle', async () => {
    bedT = 0;
    G.bark('apartment_e_20');
    later(2500, () => G.bark('apartment_k_24'));
    G.hint('Nico, come through! The pets’ corner is on the long sideboard — the beanbag bounces you onto the desk.');
  });
  G.onUpdate((dt) => {
    if (bedT < 0 || bedT >= 1) return;
    bedT = Math.min(1, bedT + dt * 0.6);
    bedBlock.box.solid = bedHandle.box.solid = false;
    bedDoor.rotation.y = (1 - Math.pow(1 - bedT, 3)) * 1.6;
  });

  // ================================================================== 5 BEDROOM: vacuum, gaming corner
  L.enemy('vacuum', { mesh: vacT, path: [[-4, 0, -38], [-4, 0, -60], [-26, 0, -60], [-26, 0, -40]], loop: true, period: 32, radius: 1.85, height: 1.1, stomp: false, bonk: false, wobble: 0.15, color: 0x1c1c22 });
  L.zone([-2, 0, -45], 5, 4, 'any', () => G.bark('apartment_k_25'));
  L.enemy('dust4', { mesh: dustT, path: [[-12, 0, -66.5], [-36, 0, -66.5]], period: 10, radius: 0.6, height: 1.2, hop: 0.15, color: 0x8e8a86 });
  L.enemy('dust5', { mesh: dustT, path: [[-38, 0, -52], [-38, 0, -64]], period: 7, phase: 2, radius: 0.6, height: 1.2, hop: 0.15, color: 0x8e8a86 });
  L.enemy('robot5', { mesh: robotT, path: [[-44.0, 7.4, -42.8], [-44.0, 7.4, -32.4]], period: 6, radius: 0.6, height: 2.2, color: 0xb83a3a });
  const chair = L.dyn('CHAIR');
  const cpos = M('chair');
  L.block([cpos.x - 2.1, cpos.y, cpos.z - 2.1], [cpos.x + 2.1, cpos.y + 0.7, cpos.z + 2.1], { invisible: true, shape: 'cyl', spin: 0.7 });
  L.animate(chair, 'spin', { axis: 'y', speed: 0.7 });
  L.zone(M('beanbag'), 3.5, 4, 'any', () => G.hint('The beanbag bounces — aim for the desk.'));

  // ================================================================== 6 PETS' CORNER
  L.zone(M('cp_pets'), 4, 4, 'any', async () => {
    await G.cutscene('cut:apartment_estate', [
      { cam: { pos: [-36, 13, -52], look: [-47, 9.5, -66], dur: 0 } },
      { parallel: [{ cam: { pos: [-38, 12, -72], look: [-47, 9.5, -66], dur: 9, ease: 'sine' } }, { steps: [{ line: 'apartment_k_26' }, { line: 'apartment_k_27' }, { line: 'apartment_n_19' }] }] },
      { parallel: [{ cam: { pos: [-39, 11, -45], look: [-47, 10, -51], dur: 7, ease: 'sine' } }, { steps: [{ line: 'apartment_e_21' }, { line: 'apartment_na_06' }, { line: 'apartment_k_30' }] }] },
    ]);
    G.hint('Eileen: crawl through the orange tube into the cage and lift the latch. Nico: slide the terrarium door.');
  });
  // cage door (latched from the inside)
  L.lever('cage', M('cage_latch'), { mesh: L.dyn('LEVER_cage'), handle: dummy(), label: 'Lift the latch', range: 1.6 });
  L.door('cage', [-44.25, 7.35, -70], [-43.95, 12.6, -66], () => L.has('lever:cage'), { mesh: L.dyn('CAGE_door'), slide: [0, 4.6, 0], speed: 0.7 });
  L.zone(M('tube'), 2, 3, 'nico', () => G.bark('apartment_n_19'));
  // the wheel powers the lift
  const wheel = L.dyn('WHEEL');
  const wp = M('wheel');
  L.block([wp.x - 1.05, wp.y - 0.1, wp.z - 1.6], [wp.x + 1.05, wp.y, wp.z + 1.6], { invisible: true, conv: [0, -3.2] });
  let power = 0;
  G.onUpdate((dt) => {
    const running = Object.values(G.players).filter((p) => Math.abs(p.pos.x - wp.x) < 1.1 && Math.abs(p.pos.z - wp.z) < 1.7 && Math.abs(p.pos.y - wp.y) < 0.6 && p.speed > 2);
    if (running.length) {
      power += dt;
      wheel.rotation.x -= dt * 5;
      if (power > 4 && !L.has('cage:power')) {
        L.setFlag('cage:power');
        G.toast('Klopsi Power Station: ONLINE', 2.5);
      }
    } else if (L.has('cage:power')) wheel.rotation.x -= dt * 1.2;
  });
  L.zone(wp, 2, 3, 'any', () => seq(['apartment_k_28', 'apartment_n_20']));
  const lo = M('lift_lo'), hi = M('lift_hi');
  L.moving([lo.x - 1.0, lo.y, lo.z - 1.0], [lo.x + 1.0, lo.y + 0.3, lo.z + 1.0], [[lo.x, lo.y + 0.15, lo.z], [hi.x, hi.y + 0.15, hi.z]], 7, { mesh: L.dyn('LIFT'), active: () => L.has('cage:power') });
  L.item('hook', M('hook'), { mesh: L.dyn('ITEM_hook'), kind: 'hook', label: 'Take the picture hook' });
  L.zone(M('hook'), 2.5, 3, 'any', () => G.bark('apartment_k_29'));
  // terrarium
  const tDoor = L.dyn('TERRA_door');
  L.lever('terra', M('terra_handle'), { mesh: new THREE.Object3D(), handle: dummy(), who: 'nico', label: 'Slide the glass door', range: 2.0 });
  L.door('terra', [-44.7, 7.35, -55.85], [-44.4, 13.3, -51.1], () => L.has('lever:terra'), { mesh: tDoor, slide: [0, 0, 4.5], speed: 0.8 });
  L.onFlag('lever:terra', () => later(800, () => G.bark('apartment_n_21')));
  const ud = M('updraft');
  L.fan([ud.x - 1.1, ud.y - 0.6, ud.z - 1.1], [ud.x + 1.1, 16.8, ud.z + 1.1], 42, { particles: 0xffb070 });
  L.item('frame', M('frame'), { mesh: L.dyn('ITEM_frame'), kind: 'frame', label: 'Take our photo' });

  // ================================================================== 7 THE BED: hang the photo together
  const ws = M('wall_spot');
  const wallFrame = L.dyn('WALL_frame');
  wallFrame.visible = false;
  L.socket('hook', [ws.x, ws.y, ws.z], 'hook', { label: 'Put the hook on the wall', snap: [ws.x, ws.y + 4.6, ws.z - 0.2] });
  const frameSock = L.socket('framespot', [ws.x, ws.y, ws.z + 0.2], 'locked', { label: 'Hang the photo', snap: [ws.x, ws.y + 2.2, ws.z - 0.2] });
  G.onUpdate(() => {
    frameSock.accepts = L.has('sock:hook') ? 'frame' : 'locked';
  });
  L.zone([-24, 6, -82], 6, 4, 'any', () => {
    if (!L.has('reel:apartment')) G.bark('apartment_k_31');
  });
  const onHead = (p) => Math.abs(p.pos.x - ws.x) < 5 && p.pos.y > ws.y - 0.3 && p.pos.y < ws.y + 4 && p.pos.z > ws.z - 1.2 && p.pos.z < ws.z + 1.4;
  let qteBark = false;
  G.onUpdate(() => {
    if (!L.has('sock:hook') || !L.has('sock:framespot') || L.has('reel:apartment')) return;
    if (!onHead(G.players.nico) || !onHead(G.players.eileen)) return;
    if (!qteBark) {
      qteBark = true;
      G.bark('apartment_e_22');
    }
    G.startQTE('qte:apartment_frame', { type: 'hold', action: 'interact', label: 'Hold it straight… together!', duration: 5, target: 1.6 }, () => L.setFlag('reel:apartment'));
  });
  L.zone([ws.x, ws.y, ws.z], 5, 4, 'any', () => {
    if (!L.has('sock:framespot')) G.hint('Put the hook on the wall first, then hang the photo — then both stand up here.');
  });

  const reel = L.dyn('REEL');
  reel.visible = false;
  const reelLight = new THREE.PointLight(0xffd78a, 0, 14, 1.5);
  L.deco(reelLight);
  L.onFlag('reel:apartment', async () => {
    const it = L.items.find((i) => i.id === 'frame');
    if (it) it.mesh.visible = false;
    wallFrame.visible = true;
    reel.visible = true;
    reel.position.set(ws.x, ws.y + 9.5, ws.z + 4);
    reelLight.position.copy(reel.position);
    reelLight.intensity = 300;
    L.burst(reel.position.clone(), 0xffe08a, 40, 6);
    G.bark('apartment_e_23');
    await G.cutscene('cut:apartment_outro', [
      { cam: { pos: [ws.x + 9, 13, ws.z + 15], look: [ws.x, 14, ws.z], dur: 0 } },
      { parallel: [{ cam: { orbit: 'reel', radius: 9, height: 1.5, lookHeight: -1.5, angleFrom: -40, angleTo: 40, dur: 16 } }, { steps: [{ line: 'apartment_n_22' }, { line: 'apartment_e_23' }, { line: 'apartment_k_32' }, { line: 'apartment_n_23' }] }] },
      { parallel: [{ cam: { pos: [ws.x, 9, ws.z + 22], look: [ws.x, 12, ws.z], dur: 10, ease: 'sine' } }, { steps: [{ line: 'apartment_e_24' }, { line: 'apartment_n_24' }, { line: 'apartment_e_25' }, { line: 'apartment_na_07' }] }] },
      { fade: 'out', dur: 1.4 },
    ], { reel });
    G.chapterComplete();
  });
  G.onUpdate((dt, t) => {
    if (!reel.visible) return;
    reel.rotation.y = t * 1.2;
    reel.position.y = ws.y + 9.5 + Math.sin(t * 2) * 0.25;
  });
}
