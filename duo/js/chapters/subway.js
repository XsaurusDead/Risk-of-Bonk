// Chapter 1 — "Footlong": tiny Nico & Eileen in a giant sandwich shop (map: tools/blender/subway.py).
//
// Route and solutions:
//  1 Floor:   Nico bonks the napkin pack twice (west) next to the chair → both climb crate → seat.
//             Eileen boosts off Nico's head onto the table and pulls a napkin → ramp for Nico.
//             Climb the salt shaker → napkin dispenser → zipline (pennant string) to the soda station.
//  2 Drinks:  one stands on the red button on the drip tray → fizz updraft lifts the other onto the
//             machine; the button up there lifts the first one. Lever up there knocks the giant straw
//             down → bridge to the front counter. Photo 1 on the machine roof.
//  3 Bread:   run under the sawing knife when it lifts; Nico bonks the glove box away and carries the cheese.
//  4 Toppings: carry lettuce, tomato, olive (from their bins) + cheese into the four slots on the bread
//             (order ticket). Jalapeño bin = lava. Pickles & olive bombs. Eileen notices platforms in
//             the onion bin → sneeze-guard top → photo 3.
//  5 Oven:    the order tray shuttles to the back counter once the sandwich is done; ride the conveyor
//             through the oven, passing the heat curtains when they're dark. Chip bag hides photo 2.
//             Climb the cup stacks, zipline down to the register.
//  6 Till:    code = footlong price × 2 = 14.98 → 1498 (menu board + Eileen's hidden note).
//             Both pull the drawer (QTE) → reel piece → outro.
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0xfff4de, bottom: 0xf3e6cc, fog: 0xf3e9d6, sun: 0xfff1d8 },
  env: { fogNear: 60, fogFar: 220, sunDir: [-12, 30, 18], sun: 1.6, hemi: 1.25, ground: 0x8a7a66, exposure: 1.05, reflections: 0.7, shadow: 26, background: false },
  camScale: 1.05,
};

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/subway.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -20;
  L.scene.background = new THREE.Color(0xf3e9d6);

  // hide the enemy templates
  const pickleT = L.dyn('EN_pickle');
  const oliveT = L.dyn('EN_olive');
  pickleT.visible = oliveT.visible = false;

  for (const [id, m] of [['start', 'spawn_nico'], ['table', 'cp_table'], ['soda', 'cp_soda'], ['bread', 'cp_bread'], ['bins', 'cp_bins'], ['tray', 'cp_tray'], ['oven', 'cp_oven'], ['register', 'cp_register']]) {
    L.checkpoint(id, M(m), 3.0, { noLamp: id === 'start' });
  }

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:subway_intro', [
      { cam: { pos: [44, 3, 42], look: [30, 1.5, 34], dur: 0 } },
      { fade: 'in', dur: 1.0 },
      {
        parallel: [
          { cam: { pos: [20, 26, 34], look: [-4, 9, -10], dur: 9, ease: 'sine' } },
          { steps: [{ line: 'subway_k_01' }, { line: 'subway_e_01' }, { line: 'subway_n_01' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [36, 2.4, 30], look: [32, 1.2, 36], dur: 6, ease: 'inOut' } },
          { steps: [{ line: 'subway_e_02' }, { line: 'subway_n_02' }, { line: 'subway_na_01' }, { line: 'subway_k_02' }] },
        ],
      },
    ]);
    G.hint('Nico: Bonk (Q / right mouse) pushes the napkin pack one step. Make a step up to the chair.');
  });

  // ------------------------------------------------------------------ area 1: floor → chair → table
  const pack = L.crate('napkins', null, null, { mesh: L.dyn('DYN_napkin_pack'), step: 2.6 });
  pack.mesh.attach(L.dyn('DYN_napkin_band'));
  L.zone(M('spawn_nico'), 10, 4, 'any', () => G.bark('subway_k_03'));
  L.zone(M('chair_seat'), 2.6, 3, 'any', () => {
    G.bark('subway_e_03');
    setTimeout(() => G.bark('subway_n_03'), 2600);
  });

  // the napkin Eileen pulls becomes a ramp from the seat up to the table
  const rampMesh = L.dyn('DYN_napkin_ramp');
  const ramp = L.block([-11.5, 4.0, 22.8], [-8.5, 7.4, 26.0], { shape: 'ramp', axis: 'z', up: -1, mesh: rampMesh });
  ramp.box.solid = false;
  rampMesh.visible = false;
  L.lever('napkin', M('napkin_pull'), { label: 'Pull a napkin', range: 2.2 });
  L.onFlag('lever:napkin', () => {
    ramp.box.solid = true;
    rampMesh.visible = true;
    rampMesh.scale.set(1, 0.05, 1);
    G.bark('subway_e_04');
    setTimeout(() => G.bark('subway_n_04'), 2400);
  });
  G.onUpdate((dt) => {
    if (rampMesh.visible && rampMesh.scale.y < 1) rampMesh.scale.y = Math.min(1, rampMesh.scale.y + dt * 2.5);
  });
  L.zone(M('cp_table'), 4, 3, 'eileen', () => G.hint('Eileen: pull a napkin out of the dispenser (E) so Nico can walk up.'));

  // zipline: pennant string from the napkin dispenser to the soda station
  const zs = M('zip_start');
  L.rail('zip1', [[zs.x, zs.y + 1.95, zs.z], [-24, 13.0, 8], [-38, 11.45, 5]], { speed: 11, visible: false, label: 'Grab the string' });
  L.zone(zs, 2.2, 3, 'any', () => G.bark('subway_k_04'));

  // ------------------------------------------------------------------ area 2: soda station
  const nz = M('fizz_nozzle');
  L.button('fizzA', L.dyn('DYN_fizz_btn_a').position.clone(), 6, { mesh: L.dyn('DYN_fizz_btn_a'), size: 1.1 });
  L.button('fizzB', L.dyn('DYN_fizz_btn_b').position.clone(), 6, { mesh: L.dyn('DYN_fizz_btn_b'), size: 1.1 });
  L.fan([nz.x - 1.4, nz.y, nz.z - 1.3], [nz.x + 1.4, 21.6, nz.z + 1.3], 40, { active: () => L.active('fizzA') || L.active('fizzB'), particles: 0xfff1d0 });
  // a visible column of fizz while it's on
  const fizz = new THREE.Mesh(
    new THREE.CylinderGeometry(1.1, 0.6, 12, 20, 1, true),
    new THREE.MeshStandardMaterial({ color: 0x6a3418, emissive: 0x3a1a08, transparent: true, opacity: 0.0, roughness: 0.1, side: THREE.DoubleSide, depthWrite: false }),
  );
  fizz.position.set(nz.x, nz.y + 6, nz.z);
  L.deco(fizz);
  G.onUpdate((dt, t) => {
    const on = L.active('fizzA') || L.active('fizzB');
    fizz.material.opacity += ((on ? 0.45 : 0) - fizz.material.opacity) * Math.min(1, dt * 6);
    fizz.rotation.y = t * 3;
  });
  L.zone(M('cp_soda'), 4, 3, 'any', () => {
    G.bark('subway_k_05');
    setTimeout(() => G.bark('subway_na_02'), 3200);
    G.hint('Stand on the red button: the soda fizz lifts your partner onto the machine. The button on top does the same for you.');
  });
  L.collectible('photo1', M('photo1'), 'Photo: our first order');

  // the giant straw: knocked down from the machine roof it becomes a bridge to the counter
  const straw = L.dyn('DYN_straw_bridge');
  const sd = M('straw_bridge_dest');
  const strawBridge = L.block([sd.x - 0.55, 9.5, -7.4], [sd.x + 0.55, 10.6, 0.6], { invisible: true });
  strawBridge.box.solid = false;
  const strawFrom = straw.position.clone();
  const strawTo = new THREE.Vector3(sd.x, 10.05, -3.4);
  straw.scale.z = 0.8; // 8 m: from the soda counter exactly to the edge of the front counter
  let strawT = 0;
  L.lever('straw', M('straw_lever'), { label: 'Knock the straw down' });
  L.onFlag('lever:straw', () => {
    strawT = 0.001;
    G.bark('subway_k_06');
  });
  G.onUpdate((dt) => {
    if (strawT <= 0 || strawT >= 1) return;
    strawT = Math.min(1, strawT + dt * 1.6);
    const k = strawT * strawT;
    straw.position.lerpVectors(strawFrom, strawTo, k);
    straw.position.y += Math.sin(strawT * Math.PI) * 1.5;
    straw.rotation.x = Math.sin(strawT * Math.PI * 2) * 0.15;
    if (strawT >= 1) {
      strawBridge.box.solid = true;
      L.burst(strawTo.clone(), 0xf6f2ea, 18, 4);
    }
  });

  // ------------------------------------------------------------------ area 3: bread knife, glove box, cheese
  const knife = L.dyn('DYN_knife');
  const k0 = knife.position.clone();
  const knifeBox = { min: new THREE.Vector3(), max: new THREE.Vector3() };
  const far = { min: new THREE.Vector3(0, -999, 0), max: new THREE.Vector3(0, -998, 0) };
  let knifeDown = true;
  L.hazard(null, (t) => {
    // saws up and down: down 45% of the time
    const u = (t / 3.4) % 1;
    const lift = u < 0.45 ? 0 : u < 0.55 ? (u - 0.45) / 0.1 : u < 0.9 ? 1 : 1 - (u - 0.9) / 0.1;
    knife.position.set(k0.x, k0.y + lift * 3.2, k0.z + Math.sin(t * 9) * 0.6 * (1 - lift));
    knifeDown = lift < 0.5;
    if (!knifeDown) return far;
    knifeBox.min.set(-30.7, 9.5, -15.5);
    knifeBox.max.set(-29.7, 11.9, -5.5);
    return knifeBox;
  });
  L.zone(M('cp_bread'), 4, 3, 'any', () => G.bark('subway_k_07'));
  L.breakable('gloves', null, null, { mesh: L.dyn('DYN_glove_box'), color: 0x2a64b0 });
  L.zone([-28.5, 9.5, -11], 3, 4, 'any', () => {
    if (L.has('brk:gloves')) return;
    G.bark('subway_e_06');
    setTimeout(() => G.bark('subway_n_06'), 2400);
  });
  L.item('cheese', M('cheese_spot'), { mesh: L.dyn('DYN_cheese'), kind: 'cheese', who: 'nico', label: 'Lift the cheese' });
  L.zone(M('cheese_spot'), 3, 3, 'any', () => G.bark('subway_k_08'));

  // ------------------------------------------------------------------ area 4: toppings + order #42
  const mats = {
    tomato: new THREE.MeshStandardMaterial({ color: 0xd8352a, roughness: 0.35 }),
    tomatoIn: new THREE.MeshStandardMaterial({ color: 0xf26a4e, roughness: 0.5 }),
    lettuce: new THREE.MeshStandardMaterial({ color: 0x6ab83f, roughness: 0.6, side: THREE.DoubleSide }),
    olive: new THREE.MeshStandardMaterial({ color: 0x1d1a1e, roughness: 0.2, metalness: 0.1 }),
    pimento: new THREE.MeshStandardMaterial({ color: 0xd2302a, roughness: 0.4 }),
  };
  const tomatoMesh = new THREE.Group();
  const t1 = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.22, 28), mats.tomato);
  const t2 = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.24, 28), mats.tomatoIn);
  for (let i = 0; i < 4; i++) {
    const seed = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), new THREE.MeshStandardMaterial({ color: 0xf7e0a0 }));
    seed.position.set(Math.cos(i * 1.57) * 0.3, 0.13, Math.sin(i * 1.57) * 0.3);
    tomatoMesh.add(seed);
  }
  tomatoMesh.add(t1, t2);
  const lettuceMesh = new THREE.Mesh(new THREE.SphereGeometry(0.8, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.45), mats.lettuce);
  lettuceMesh.scale.set(1.1, 0.45, 0.8);
  const oliveMesh = new THREE.Group();
  const ol = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.17, 12, 20), mats.olive);
  ol.rotation.x = Math.PI / 2;
  const pim = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.3, 12), mats.pimento);
  oliveMesh.add(ol, pim);
  for (const g of [tomatoMesh, lettuceMesh, oliveMesh]) g.traverse((o) => o.isMesh && (o.castShadow = true));
  L.group.add(tomatoMesh, lettuceMesh, oliveMesh);
  L.item('lettuce', [-16.35, 8.25, -12.4], { mesh: lettuceMesh, kind: 'lettuce', label: 'Take a lettuce leaf' });
  L.item('tomato', [-13.35, 8.6, -10.5], { mesh: tomatoMesh, kind: 'tomato', label: 'Take a tomato slice' });
  L.item('olive', [-1.35, 8.55, -10.0], { mesh: oliveMesh, kind: 'olive', label: 'Take an olive' });
  const kinds = ['cheese', 'lettuce', 'tomato', 'olive'];
  for (const k of kinds) {
    const p = M('sock_' + k);
    L.socket(k, p, k, { label: `Put the ${k} on (#${kinds.indexOf(k) + 1})`, snap: [p.x, p.y + 0.05, p.z] });
  }
  G.onUpdate(() => {
    if (!L.has('sandwich') && kinds.every((k) => L.has('sock:' + k))) L.setFlag('sandwich');
  });
  L.zone(M('cp_bins'), 4, 3, 'any', () => {
    G.bark('subway_k_09');
    setTimeout(() => G.bark('subway_na_03'), 5200);
    G.hint('Order #42: carry cheese, lettuce, tomato and olive onto the bread (Interact to pick up and place). Jalapeños burn!');
  });
  // jalapeño bin = lava
  L.killZone([3.3, 8.0, -14.3], [6.0, 8.75, -8.7]);
  // olive bombs roll around their bin, pickles guard the bread
  L.enemy('olive1', { mesh: oliveT, path: [[-2.2, 8.2, -13.6], [-0.5, 8.2, -9.2]], period: 3.4, radius: 0.6, height: 1.2, hop: 0.5, color: 0x1d1a1e });
  L.enemy('pickle1', { mesh: pickleT, path: [[1.6, 8.2, -13.7], [1.6, 8.2, -9.3]], period: 4.2, radius: 0.55, height: 1.9, color: 0x5d8a2a });
  L.enemy('pickle2', { mesh: pickleT, path: [[9.5, 9.5, -13.9], [22.8, 9.5, -13.9]], period: 9, radius: 0.55, height: 1.9, color: 0x5d8a2a });
  L.enemy('pickle3', { mesh: pickleT, path: [[22.8, 9.5, -8.6], [9.5, 9.5, -8.6]], period: 8, phase: 2, radius: 0.55, height: 1.9, color: 0x5d8a2a });
  L.zone([1.6, 8.2, -11.5], 4, 3, 'any', () => G.bark('subway_k_10'));
  // Eileen notices floating onion rings that lead up to the sneeze guard
  [[-8.4, 10.1, -13.0], [-8.4, 11.9, -11.9], [-8.4, 13.5, -11.0]].forEach((p, i) => {
    L.hidden('onion' + i, [p[0] - 0.9, p[1] - 0.3, p[2] - 0.9], [p[0] + 0.9, p[1], p[2] + 0.9], { color: 0xe9d8e8, range: 11 });
  });
  L.zone([-8.4, 8.2, -11.5], 1.6, 3, 'eileen', () => {
    G.bark('subway_e_07');
    setTimeout(() => G.bark('subway_n_07'), 2600);
  });
  L.collectible('photo3', M('photo3'), 'Photo: the sauce lecture');

  // the finished sandwich closes; the tray starts shuttling to the back counter
  const breadTop = L.dyn('DYN_bread_top');
  const btTo = breadTop.position.clone().add(new THREE.Vector3(0, 9.5 + 1.25, 0));
  breadTop.visible = false;
  let btT = 0;
  L.onFlag('sandwich', () => {
    breadTop.visible = true;
    btT = 0.001;
    G.toast('🥪 Order #42 is ready!', 3);
    G.bark('subway_e_08');
    setTimeout(() => G.bark('subway_n_08'), 2200);
    setTimeout(() => G.bark('subway_k_11'), 4600);
  });
  G.onUpdate((dt) => {
    if (btT <= 0 || btT >= 1) return;
    btT = Math.min(1, btT + dt * 1.2);
    const k = 1 - Math.pow(1 - btT, 3);
    breadTop.position.set(btTo.x, btTo.y + (1 - k) * 8, btTo.z);
    if (btT >= 1) L.burst(btTo.clone().add(new THREE.Vector3(0, 1, 0)), 0xf0dcae, 30, 5);
  });
  L.moving(null, null, [M('tray_front'), M('tray_back')], 7.5, { mesh: L.dyn('DYN_tray'), active: () => L.has('sandwich') });

  // ------------------------------------------------------------------ area 5: the oven
  for (const b of L.boxes) if (b.conv) b.conv = [2.5, 0]; // belt speed (also set in the map)
  L.block([16, 10.2, -42.6], [34, 18.5, -39.5], { invisible: true }); // no sneaking behind the oven
  const coils = [0, 1, 2, 3].map((i) => [L.dyn('DYN_coil' + i), L.dyn('DYN_coilT' + i)]);
  const coilMats = coils.map(([a, b]) => {
    const m = a.material.clone();
    a.material = b.material = m;
    return m;
  });
  const curtains = coils.map(([a]) => {
    const p = a.position;
    const c = new THREE.Mesh(new THREE.PlaneGeometry(8, 4.4), new THREE.MeshBasicMaterial({ color: 0xff6a2a, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
    c.rotation.y = Math.PI / 2;
    c.position.set(p.x, 12.5, -35);
    L.deco(c);
    return c;
  });
  const hot = (i, t) => ((t * 0.42 + i * 0.27) % 1) < 0.36;
  coils.forEach(([a], i) => {
    const x = a.position.x;
    const box = { min: new THREE.Vector3(x - 0.6, 10.2, -39), max: new THREE.Vector3(x + 0.6, 15, -31) };
    L.hazard(null, (t) => (hot(i, t) ? box : far));
  });
  G.onUpdate((dt, t) => {
    coils.forEach((_, i) => {
      const h = hot(i, t);
      // warn shortly before it turns on
      const u = (t * 0.42 + i * 0.27) % 1;
      const warn = !h && u > 0.88;
      coilMats[i].emissiveIntensity = h ? 6 : warn ? 2 + Math.sin(t * 40) * 1.5 : 0.25;
      curtains[i].material.opacity = h ? 0.35 + Math.sin(t * 20 + i) * 0.08 : 0;
    });
  });
  L.zone(M('cp_oven'), 4, 3, 'any', () => {
    G.bark('subway_k_12');
    setTimeout(() => G.bark('subway_n_09'), 4400);
    setTimeout(() => G.bark('subway_e_09'), 7600);
  });
  L.breakable('chips', null, null, { mesh: L.dyn('DYN_chips'), color: 0xe0402a });
  L.collectible('photo2', M('photo2'), 'Photo: two straws, one cup', { requires: 'brk:chips' });
  const z2 = M('zip2_start');
  L.rail('zip2', [[z2.x, z2.y + 1.95, z2.z], [42, 19.5, -25], [34.2, 11.45, -11.8]], { speed: 12, label: 'Grab the zipline' });
  L.zone([40, 9.5, -36], 4, 4, 'any', () => G.bark('subway_k_13'));

  // ------------------------------------------------------------------ area 6: the till
  const note = L.dyn('DYN_note');
  for (const n of ['DYN_note_t1', 'DYN_note_t2', 'DYN_note_t3']) note.attach(L.dyn(n));
  L.hidden('note', null, null, { mesh: note, solid: false, range: 9 });
  L.codeLock('till', M('keypad'), '1498', { title: 'Till drawer', hint: 'Four digits.', label: 'Type on the keypad' });
  L.zone(M('cp_register'), 5, 4, 'any', () => {
    G.bark('subway_k_14');
    G.hint('Eileen: hold Notice near the till. Someone left a note.');
  });
  L.zone(M('keypad'), 3, 4, 'eileen', () => {
    G.bark('subway_e_10');
    setTimeout(() => G.bark('subway_n_10'), 3200);
    setTimeout(() => G.bark('subway_na_04'), 5600);
  });
  const drawer = L.dyn('DYN_drawer');
  const d0 = drawer.position.clone();
  let drawerT = 0;
  // the reel piece waiting in the drawer
  const reel = makeReelPiece();
  reel.position.copy(M('reel'));
  reel.visible = false;
  L.deco(reel);
  L.onFlag('code:till', () => G.toast('The drawer is stuck… pull together!', 3));
  L.trigger([24, 9, -15], [36, 14, -7], 'both', () => {
    if (!L.has('code:till') || L.has('reel:subway')) return;
    G.startQTE('qte:subway_drawer', { type: 'mash', action: 'interact', label: 'Pull the drawer!', duration: 6, target: 16 }, () => L.setFlag('reel:subway'));
  }, { once: false });
  G.onUpdate((dt, t) => {
    if (L.has('reel:subway') && drawerT < 1) {
      drawerT = Math.min(1, drawerT + dt * 1.5);
      drawer.position.set(d0.x, d0.y, d0.z - drawerT * 3.2);
    }
    if (reel.visible) {
      reel.rotation.y = t * 1.5;
      reel.position.y = M('reel').y + 1.5 + Math.sin(t * 2) * 0.2;
    }
  });
  L.onFlag('reel:subway', async () => {
    reel.visible = true;
    L.burst(reel.position.clone(), 0xffe08a, 40, 6);
    await G.cutscene('cut:subway_outro', [
      {
        parallel: [
          { cam: { orbit: 'reel', radius: 7, height: 2.5, lookHeight: 0, angleFrom: 200, angleTo: 300, dur: 16 } },
          { steps: [{ line: 'subway_k_15' }, { line: 'subway_e_11' }, { line: 'subway_n_11' }, { line: 'subway_e_12' }, { line: 'subway_na_05' }] },
        ],
      },
      { fade: 'out', dur: 1.2 },
    ], { reel });
    G.chapterComplete();
  });
}

/** A glowing piece of film reel (the chapter's prize). */
function makeReelPiece() {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0x2b2b33, metalness: 0.8, roughness: 0.3, emissive: 0x2a1a50, emissiveIntensity: 0.6 });
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 0.18, 40, 1, false, 0, Math.PI * 1.25), mat);
  disc.rotation.x = Math.PI / 2;
  g.add(disc);
  const film = new THREE.Mesh(new THREE.TorusGeometry(1.35, 0.12, 8, 40, Math.PI * 1.3), new THREE.MeshStandardMaterial({ color: 0x1a1410, roughness: 0.4, emissive: 0xffb040, emissiveIntensity: 0.4 }));
  g.add(film);
  for (let i = 0; i < 5; i++) {
    const h = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.2, 16), new THREE.MeshBasicMaterial({ color: 0x0d0a14 }));
    const a = (i / 5) * Math.PI * 1.2 + 0.2;
    h.position.set(Math.cos(a) * 0.7, Math.sin(a) * 0.7, 0);
    h.rotation.x = Math.PI / 2;
    g.add(h);
  }
  const glow = new THREE.Mesh(new THREE.SphereGeometry(1.8, 20, 12), new THREE.MeshBasicMaterial({ color: 0xffd78a, transparent: true, opacity: 0.15, depthWrite: false }));
  g.add(glow);
  const light = new THREE.PointLight(0xffd78a, 6, 12);
  g.add(light);
  return g;
}
