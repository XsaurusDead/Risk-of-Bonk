// Chapter "Salt & Sand" (beach): a holiday by the sea, in the future, at golden hour — miniature heroes on a giant beach.
// Map: tools/blender/beach.py -> assets/maps/beach.glb. The path runs towards -z, the sea is at +x and at the far end.
//   A1 towel camp      the cooler latch: Eileen boosts off Nico onto the lid, Nico climbs the carry handle
//   A2 the cooler      Sokoban: two ice cubes into the meltwater trench make a bridge (bottle cap = reset)
//   A3 tide pools      stepping rocks, crabs, Eileen's hidden stones, a starfish trampoline, photo on a sea stack
//   A4 sandcastle      both plates lower the drawbridge; shell mosaics give the code 4-2-7-3; Nico clears the stairs;
//                      the kite string is a zipline to the ice cream stand
//   A5 ice cream stand scoops bounce over the dipper well; flavour tubs in the chalk order (cherry, lemon, pistachio —
//                      the numbers only show with Notice; Nico clears the pistachio tub) open the staff door
//   A6 the pier        swinging fishing hooks, a timed gangway (one holds the red lid, one runs), fishing-line zipline,
//                      a rowing boat across the waves
//   A7 lighthouse      Nico carries the message in a bottle up; he bonks the vent grate, Eileen crawls to the switch;
//                      the warm updraft lifts them to the gallery; sunset; uncork the bottle together (QTE) -> reel piece
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x55609e, bottom: 0xffb47c, fog: 0xf2c6a0, sun: 0xffcf9a },
  env: { fogNear: 80, fogFar: 380, sunDir: [-34, 20, -44], sun: 2.7, hemi: 1.2, ground: 0x9c7d58, exposure: 1.05, reflections: 0.5, shadow: 28 },
  camScale: 1,
};

const ORDER = ['cherry', 'lemon', 'pistachio'];

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/beach.glb', import.meta.url).href, G.progress);
  const P = (n) => L.marker(n).pos;
  const A = (n) => L.marker(n).pos.toArray();
  L.spawns.nico.copy(P('spawn_nico'));
  L.spawns.eileen.copy(P('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -20;
  const once = new Set();
  const bark1 = (id) => { if (!once.has(id)) { once.add(id); G.bark(id); } };
  const barks = (ids, gap = 2600) => ids.forEach((id, i) => setTimeout(() => bark1(id), i * gap));
  const hint1 = (key, text) => { if (!once.has('h:' + key)) { once.add('h:' + key); G.hint(text); } };
  const has = (f) => L.has(f);

  // ------------------------------------------------------------------ checkpoint lanterns (lit when reached)
  const CPS = ['start', 'cooler', 'tide', 'rocks', 'shelf', 'castle', 'court', 'keeptop', 'stand', 'freezer', 'pier', 'hooks', 'gang', 'jetty', 'island', 'landing', 'top'];
  for (const id of CPS) {
    const lamp = L.dyn('lamp_' + id);
    const glows = [];
    lamp?.traverse((o) => {
      if (o.isMesh && o.material?.emissive) {
        o.material = o.material.clone();
        if (o.material.emissiveIntensity > 1 || o.material.name?.includes('glow')) {
          o.material.emissiveIntensity = 0.15;
          glows.push(o.material);
        }
      }
    });
    L.checkpoint(id, A('cp_' + id), 2.6, { mesh: lamp });
    L.onFlag('cp:' + id, () => glows.forEach((m) => (m.emissiveIntensity = 4)));
  }
  // the sea breathes a little
  const sea = L.dyn('sea');
  if (sea) L.animate(sea, 'bob', { amp: 0.06, speed: 0.8 });

  // enemy templates (clone first, hide after)
  const tCrab = L.dyn('EN_crab'), tAnt = L.dyn('EN_ant'), tGull = L.dyn('EN_gull');
  const crab = (id, path, o = {}) => L.enemy(id, { mesh: tCrab, path, period: o.period ?? 7, loop: !!o.loop, phase: o.phase || 0, radius: 1.0, height: 1.3, wobble: 0.6 });
  const ring = (c, r, y, n = 8) => Array.from({ length: n }, (_, i) => [c[0] + Math.cos((i / n) * Math.PI * 2) * r, y, c[2] + Math.sin((i / n) * Math.PI * 2) * r]);

  // ==================================================================== A1 towel camp
  G.onStart(async () => {
    const k = G.players;
    await G.cutscene('cut:intro', [
      { move: { actor: 'klopsi', to: [-1.5, 0.12, 5.0], dur: 0 } },
      { face: { actor: 'nico', target: [0, -60], dur: 0 } },
      { face: { actor: 'eileen', target: [0, -60], dur: 0 } },
      { cam: { pos: [70, 70, -330], look: [16, 20, -366], dur: 0 } },
      { fade: 'in', dur: 1.2 },
      {
        parallel: [
          { steps: [
            { cam: { pos: [60, 40, -200], look: [16, 8, -150], dur: 6, ease: 'sine' } },
            { cam: { pos: [40, 20, -40], look: [10, 2, -40], dur: 6, ease: 'sine' } },
            { cam: { pos: [2, 4.5, 17], look: [-1.5, 1.4, 5], dur: 6, ease: 'sine' } },
          ] },
          { steps: [{ wait: 3 }, { line: 'beach_k_01' }, { line: 'beach_na_01' }, { line: 'beach_e_01' }] },
        ],
      },
      { line: 'beach_k_02' },
      { face: { actor: 'nico', target: 'eileen', dur: 0.4 } },
      { line: 'beach_n_01' },
      { face: { actor: 'eileen', target: 'nico', dur: 0.4 } },
      { cam: { pos: [-1.5, 10, 12], look: [-1.5, 14, -8], dur: 2.5 } },
      { line: 'beach_e_02' },
      { line: 'beach_n_02' },
      { cam: { pos: [-1.0, 3.0, 14], look: [-1.5, 1.2, 8], dur: 2 } },
      { line: 'beach_e_03' },
      { cam: { pos: [6, 6, 16], look: [16, 4, -30], dur: 3 } },
      { line: 'beach_k_03' },
      { line: 'beach_na_02' },
    ]);
    G.hint('Find the reel piece — the lighthouse is far out at sea. Start with the cooler behind the windbreak.');
  });
  // photo #1 inside the sand-bucket tower
  L.breakable('bucket', null, null, { mesh: L.dyn('bucket_tower'), onBreak: () => G.bark('beach_n_10') });
  L.collectible('photo1', A('photo1'), 'Two towels, one umbrella', { requires: 'brk:bucket' });
  L.zone(P('photo1').toArray(), 5, 4, 'any', () => hint1('bucket', 'Something glints inside that sand tower. Nico could Bonk it.'));

  // the cooler lid: Eileen (boosted off Nico at the top of the bodyboard) pops the latch
  const lid = L.dyn('cooler_lid');
  L.lever('latch', A('lever_latch'), { mesh: L.dyn('latch_handle'), handle: L.dyn('latch_handle'), label: 'Pop the latch', range: 1.7 });
  L.door('lid', [5.8, 8, -39.2], [24.2, 8.7, -19.8], () => has('lever:latch'), { mesh: new THREE.Object3D() });
  let lidA = 0;
  G.onUpdate((dt) => {
    const target = has('door:lid') ? 1.95 : 0;
    if (lidA !== target) {
      lidA = Math.min(target, lidA + dt * 1.4);
      lid.rotation.z = lidA;
    }
  });
  L.onFlag('door:lid', (net) => { if (!net) G.bark('beach_e_04'); });
  L.trigger([10, 0, -16], [20, 6, -6], 'any', () => {
    bark1('beach_k_04');
    G.hint("Eileen: climb onto Nico's head at the top of the bodyboard and jump up onto the lid.");
  });

  // ==================================================================== A2 the cooler (Sokoban)
  const crates = [
    L.crate('iceA', null, null, { mesh: L.dyn('ice_A'), step: 1.6 }),
    L.crate('iceB', null, null, { mesh: L.dyn('ice_B'), step: 1.6 }),
  ];
  const homes = crates.map((c) => c.center.clone());
  L.button('reset', [8.4, 1.6, -21.7], 1.0, { mesh: L.dyn('btn_reset'), size: 0.9 });
  let resetWas = false;
  G.onUpdate(() => {
    const on = L.active('reset');
    if (on && !resetWas && !has('bridge:ice')) {
      crates.forEach((c, i) => { if (c.t >= 1) L.slideCrate(c, homes[i]); });
      G.toast('The ice cubes slide back.');
    }
    resetWas = on;
    // both cubes in the trench (the same lane) -> the bridge is done
    if (!has('bridge:ice')) {
      const inTrench = crates.filter((c) => c.t >= 1 && c.center.y < 1.2 && c.center.z < -25.6 && c.center.z > -32);
      if (inTrench.length === 2 && Math.abs(inTrench[0].center.x - inTrench[1].center.x) < 0.5) L.setFlag('bridge:ice');
    }
  });
  L.onFlag('bridge:ice', () => barks(['beach_e_05', 'beach_n_04']));
  const cin0 = P('cooler_in_min'), cin1 = P('cooler_in_max');
  L.trigger(cin0.toArray(), [cin1.x, 6, cin1.z], 'any', () => {
    barks(['beach_n_03', 'beach_k_05', 'beach_na_03', 'beach_k_06']);
    setTimeout(() => G.hint('Nico: Bonk pushes an ice cube one step. Two cubes in the same lane bridge the meltwater. The red bottle cap resets them.'), 9000);
    setTimeout(() => { if (!has('bridge:ice')) G.bark('beach_na_04'); }, 75000);
  });
  // cold air inside the cooler: the fog turns icy while you're in it
  const fog = L.scene.fog;
  const warm = { c: fog.color.clone(), n: fog.near, f: fog.far };
  const icy = new THREE.Color(0xbfe2ee);
  G.onUpdate((dt) => {
    const p = (window.game?.local || G.players.nico).pos;
    const inside = p.x > cin0.x && p.x < cin1.x && p.z > cin0.z && p.z < cin1.z && p.y < 9.5;
    const k = Math.min(1, dt * 2.5);
    fog.color.lerp(inside ? icy : warm.c, k);
    fog.near += ((inside ? 6 : warm.n) - fog.near) * k;
    fog.far += ((inside ? 70 : warm.f) - fog.far) * k;
  });

  // ==================================================================== A3 tide pools
  crab('crab0', [[9, 0, -41.8], [31, 0, -42.5]], { period: 8 });
  crab('crab1', ring(A('rock_P1'), 3.0, P('rock_P1').y), { period: 10, loop: true });
  crab('crab2', [[-6, 5.6, -95.5], [26, 5.6, -95.5]], { period: 11, phase: 2 });
  L.trigger([5, -1, -44], [36, 4, -36], 'any', () => {
    bark1('beach_k_07');
    G.hint('Crabs: jump on their shells, or Nico Bonks them. Falling in the water sends you back.');
  });
  L.hidden('stone1', null, null, { mesh: L.dyn('hid_stone1'), range: 13 });
  L.hidden('stone2', null, null, { mesh: L.dyn('hid_stone2'), range: 13 });
  L.hidden('stone3', null, null, { mesh: L.dyn('hid_stone3'), range: 13 });
  L.hidden('plank', null, null, { mesh: L.dyn('hid_plank'), range: 14 });
  L.collectible('photo2', A('photo2'), 'A sea stack at sunset');
  L.zone(A('rock_R4'), 3.2, 3, 'any', () => {
    barks(['beach_e_06', 'beach_na_05']);
    G.hint('Eileen: hold Notice — the stones under the water are only solid while she looks. Nico, stay close behind her!');
  });
  L.zone(A('mk_hid_stone1'), 2, 3, 'nico', () => bark1('beach_n_05'));
  L.zone(A('rock_R5'), 3.4, 3, 'any', () => bark1('beach_k_08'));
  L.zone(A('rock_P1'), 6, 3, 'any', () => hint1('plank', 'There might be more hidden out to the right… Eileen?'));
  L.onFlag('cp:shelf', () => barks(['beach_e_07', 'beach_n_06'], 3200));

  // ==================================================================== A4 the sandcastle
  const pl = L.plate('pL', A('mk_plate_L'), { mesh: L.dyn('plate_L'), size: 1.4 });
  const pr = L.plate('pR', A('mk_plate_R'), { mesh: L.dyn('plate_R'), size: 1.4 });
  const bridge = L.dyn('drawbridge');
  bridge.rotation.x = -Math.PI / 2;
  L.door('bridge', [13.5, 0, -124.5], [18.5, 6, -122], () => pl.pressed && pr.pressed, { mesh: new THREE.Object3D() });
  const deck = L.block([13.5, -0.3, -122], [18.5, 0.3, -115.6], { invisible: true });
  deck.box.solid = false;
  let brA = -Math.PI / 2;
  G.onUpdate((dt) => {
    if (has('door:bridge') && brA < 0) {
      brA = Math.min(0, brA + dt * 1.1);
      bridge.rotation.x = brA;
      if (brA > -0.3) deck.box.solid = true;
    }
  });
  L.onFlag('door:bridge', () => G.bark('beach_k_10'));
  L.trigger([-6, 0, -115], [38, 6, -104], 'any', () => {
    barks(['beach_k_09', 'beach_n_07', 'beach_e_08']);
    setTimeout(() => G.hint('Two shell plates: stand on both at the same time to lower the drawbridge.'), 7000);
  });
  // shell mosaics + the lock
  for (let i = 1; i <= 3; i++) L.hidden('snail' + i, null, null, { mesh: L.dyn('hid_snail' + i), solid: false, range: 16 });
  L.codeLock('keep', A('lock_keep'), '4273', {
    title: 'The Keep Door',
    hint: 'Scallop · Cockle · Snail · Star — "count what the sea gave"',
    label: 'Turn the shell dials',
    mesh: L.dyn('keep_lock'),
  });
  L.door('keep', null, null, () => has('code:keep'), { mesh: L.dyn('keep_door'), slide: [2.5, 0, 0] });
  L.trigger([2.5, 0, -131], [29.5, 5, -124.5], 'any', () => {
    barks(['beach_k_11', 'beach_e_09']);
    setTimeout(() => G.hint('Count each kind of shell on the courtyard walls. Eileen may see more than the others.'), 6000);
    setTimeout(() => { if (!has('code:keep')) G.bark('beach_na_06'); }, 60000);
  });
  L.onFlag('code:keep', () => G.bark('beach_e_10'));
  L.breakable('sandpile', null, null, { mesh: L.dyn('sandpile') });
  L.zone(A('keep_step11'), 1.6, 3, 'any', () => {
    if (!has('brk:sandpile')) { bark1('beach_n_08'); hint1('pile', 'Nico: Bonk the sand heap off the stairs.'); }
  });
  L.rail('kite', [A('kite0'), A('kite1'), A('kite2')], { visible: false, speed: 10, label: 'Grab the kite string' });
  L.onFlag('cp:keeptop', () => bark1('beach_k_12'));

  // ==================================================================== A5 the ice cream stand
  L.enemy('ant1', { mesh: tAnt, path: [[3.2, 11, -187.4], [11.2, 11, -187.6]], period: 6, radius: 0.8, height: 1.8 });
  L.enemy('ant2', { mesh: tAnt, path: [[21, 11, -187.3], [31.5, 11, -187.3]], period: 7, phase: 1, radius: 0.8, height: 1.8 });
  L.enemy('ant3', { mesh: tAnt, path: [[21.5, 9.4, -193.4], [31.2, 9.4, -193.4]], period: 8, phase: 3, radius: 0.8, height: 1.8 });
  L.onFlag('cp:stand', () => { barks(['beach_k_13', 'beach_k_14']); G.hint('The scoops in the dipper well bounce you across. The water is ice-cold — stay on the scoops.'); });
  L.breakable('debris', null, null, { mesh: L.dyn('debris') });
  L.breakable('tipjar', null, null, { mesh: L.dyn('tipjar'), onBreak: () => G.bark('beach_n_10') });
  for (let i = 1; i <= 3; i++) L.hidden('num' + i, null, null, { mesh: L.dyn('hid_num' + i), solid: false, range: 16 });
  L.collectible('photo3', A('photo3'), 'Black cherry, two spoons');
  const TUBS = ['vanilla', 'lemon', 'cherry', 'strawberry', 'pistachio'];
  const tubBtns = TUBS.map((nm) => L.button('tub_' + nm, A('mk_tub_' + nm), 0.8, { mesh: L.dyn('tub_' + nm), size: 0.9 }));
  const lastUntil = new Map();
  const events = [];
  let wrongT = -99;
  G.onUpdate((dt, t) => {
    if (has('trio')) return;
    let fresh = false;
    tubBtns.forEach((b, i) => {
      if (b.until > 0 && b.until !== lastUntil.get(b.id)) {
        lastUntil.set(b.id, b.until);
        events.push({ id: TUBS[i], t: b.until - b.secs });
        fresh = true;
      }
    });
    if (!fresh) return;
    events.sort((a, b) => a.t - b.t);
    const seq = [];
    for (const e of events) if (seq[seq.length - 1] !== e.id) seq.push(e.id);
    const last = seq.slice(-3);
    if (last.join() === ORDER.join()) L.setFlag('trio');
    else if (seq.length >= 3 && t - wrongT > 8 && seq[seq.length - 1] !== ORDER[0] && seq.slice(-2).join() !== ORDER.slice(0, 2).join()) {
      // the newest press can't be part of a correct run: the freezer grumbles
      wrongT = t;
      G.bark('beach_k_15');
    }
  });
  L.trigger([20.5, 9, -200], [32, 13, -192], 'any', () => {
    barks(['beach_e_11', 'beach_na_07']);
    setTimeout(() => G.hint('Step into the flavour tubs in the right order. The chalk numbers on the menu only show for Eileen.'), 6000);
  });
  L.zone(A('mk_tub_pistachio'), 2, 3, 'any', () => { if (!has('brk:debris')) { bark1('beach_n_09'); hint1('debris', 'Nico: Bonk the broken waffle off the pistachio tub.'); } });
  L.door('staff', null, null, () => has('trio'), { mesh: L.dyn('staff_door'), slide: [4.1, 0, 0] });
  L.onFlag('trio', () => { G.bark('beach_e_12'); G.toast('The staff door unlocks with a cheerful ding.'); });

  // ==================================================================== A6 the pier
  L.enemy('gull1', { mesh: tGull, path: [[18.6, 3, -224.5], [19.2, 3, -238.5]], period: 7, radius: 0.8, height: 2.0 });
  L.enemy('gull2', { mesh: tGull, path: [[10, 3, -276], [24, 3, -282], [14, 3, -287]], period: 12, loop: true, radius: 0.8, height: 2.0 });
  L.trigger([13, 2, -216], [21, 6, -210], 'any', () => bark1('beach_k_16'));
  [[3.2, 0.0], [3.8, 1.1], [3.4, 2.3]].forEach(([per, ph], i) =>
    L.pendulum(A('pivot' + (i + 1)), 8.0, 0.85, per, { mesh: L.dyn('hook' + (i + 1)), axis: 'z', radius: 0.7, phase: ph }));
  L.zone([17, 3, -236], 3, 3, 'any', () => barks(['beach_e_13', 'beach_n_11']));
  // timed gangway
  L.button('btnA', A('mk_btnA'), 4.5, { mesh: L.dyn('btnA'), size: 0.95 });
  L.button('btnB', A('mk_btnB'), 4.5, { mesh: L.dyn('btnB'), size: 0.95 });
  const gw = L.dyn('gangway');
  const gang = L.block([13, 2.7, -268], [21, 3.0, -260], { invisible: true });
  let gwA = Math.PI / 2;
  gw.rotation.x = gwA;
  G.onUpdate((dt) => {
    const open = L.active('btnA') || L.active('btnB');
    const target = open ? 0 : Math.PI / 2;
    gwA += Math.sign(target - gwA) * Math.min(Math.abs(target - gwA), dt * (open ? 5 : 1.6));
    gw.rotation.x = gwA;
    gang.box.solid = gwA < 0.3;
  });
  L.trigger([13, 2, -259], [21, 6, -252], 'any', () => {
    bark1('beach_k_17');
    G.hint('Timed bridge: one of you stands on the red lid back on the pier, the other runs across. The far side has a lid too.');
  });
  L.trigger([8, 2, -270], [26, 6, -268], 'any', () => bark1('beach_e_14'));
  L.rail('fishline', [A('zip0'), A('zip1'), A('zip2')], { visible: false, speed: 9, label: 'Slide down the fishing line' });
  L.trigger([14.6, 6, -299.5], [17, 12, -290], 'any', () => bark1('beach_k_18'));
  // the rowing boat: a moving floor with low invisible sides, rocking on the waves
  const B0 = P('boat0'), B1 = P('boat1');
  // the boat waits a few seconds at the jetty and at the island (repeated end points = a pause)
  const path = (dx) => [[B0.x + dx, B0.y, B0.z], [B0.x + dx, B0.y, B0.z], [B0.x + dx, B0.y + 0.25, (B0.z + B1.z) / 2], [B1.x + dx, B1.y, B1.z], [B1.x + dx, B1.y, B1.z]];
  const boat = L.dyn('boat');
  L.moving([B0.x - 1.7, B0.y - 0.15, B0.z - 4], [B0.x + 1.7, B0.y + 0.15, B0.z + 4], path(0), 26, { mesh: boat });
  for (const dx of [-1.85, 1.85]) {
    const side = L.moving([B0.x + dx - 0.15, B0.y + 0.15, B0.z - 4], [B0.x + dx + 0.15, B0.y + 1.2, B0.z + 4], path(dx).map((p) => [p[0], p[1] + 0.525, p[2]]), 26, { mesh: new THREE.Object3D() });
    side.box.noCam = true;
  }
  G.onUpdate((dt, t) => { boat.rotation.z = Math.sin(t * 1.3) * 0.035; boat.rotation.x = Math.sin(t * 0.9 + 1) * 0.02; });
  L.zone([16, 0.8, -316], 4, 3, 'any', () => barks(['beach_n_12', 'beach_e_15']));

  // ==================================================================== A7 the lighthouse
  crab('crab4', [[19, 0.8, -353.5], [31, 0.8, -354.5]], { period: 6 });
  L.item('bottle', A('mk_bottle'), { mesh: L.dyn('bottle'), kind: 'bottle', who: 'nico', label: 'Lift the bottle (heavy)' });
  L.zone(A('mk_bottle'), 5, 3, 'any', () => {
    barks(['beach_k_19', 'beach_n_13']);
    G.hint('Only Nico can carry the bottle. Bring it to the top of the lighthouse.');
  });
  L.trigger([11, 2, -362], [21, 8, -357], 'any', () => bark1('beach_k_20'));
  L.breakable('grate', null, null, { mesh: L.dyn('vent_grate'), onBreak: () => G.bark('beach_n_14') });
  L.lever('vent', A('vent_lever'), { mesh: L.dyn('vent_box'), handle: L.dyn('vent_handle'), label: 'Flip the vent switch', who: 'eileen', range: 1.3 });
  L.fan(A('vent_min'), A('vent_max'), 42, { mesh: L.dyn('vent_fan'), active: () => has('lever:vent') });
  L.onFlag('lever:vent', () => { G.bark('beach_e_17'); G.toast('The vent roars to life.'); });
  L.onFlag('cp:landing', () => {
    barks(['beach_e_16', 'beach_na_08']);
    setTimeout(() => G.hint('Nico: Bonk the rusty grate. Eileen: crawl into the low vent duct and flip the switch.'), 6000);
  });
  // the gallery: bottle cradle, sunset, the cork QTE, the reel
  const sockPos = A('sock_bottle');
  L.socket('cradle', sockPos, 'bottle', { label: 'Lay the bottle in the cradle', snap: [sockPos[0], sockPos[1] + 0.55, sockPos[2]] });
  const reel = L.dyn('reel');
  let qteOn = false;
  let sunsetDone = false;
  reel.visible = false;
  const reelHome = reel.position.clone();
  L.onFlag('sock:cradle', async () => {
    const bottle = L.dyn('bottle');
    bottle.rotation.z = Math.PI / 2;
    await G.cutscene('cut:sunset', [
      { cam: { pos: [sockPos[0] - 9, sockPos[1] + 3, sockPos[2] - 8], look: [sockPos[0], sockPos[1] + 1.5, sockPos[2]], dur: 0 } },
      { line: 'beach_k_21' },
      { cam: { pos: [sockPos[0] + 4, sockPos[1] + 2.2, sockPos[2] + 4], look: [-160, 36, -640], dur: 5, ease: 'sine' } },
      { line: 'beach_e_18' },
      { face: { actor: 'nico', target: 'eileen', dur: 0.5 } },
      { line: 'beach_n_15' },
      { face: { actor: 'eileen', target: 'nico', dur: 0.5 } },
      { line: 'beach_e_19' },
      { line: 'beach_n_16' },
      { cam: { pos: [sockPos[0] + 7, sockPos[1] + 1.6, sockPos[2] + 2], look: [sockPos[0], sockPos[1] + 1.4, sockPos[2]], dur: 3, ease: 'sine' } },
      { line: 'beach_e_20' },
      { line: 'beach_na_09' },
    ]);
    sunsetDone = true;
    G.hint('Stand next to the bottle together and pull the cork!');
  });
  G.onUpdate(() => {
    if (qteOn || !sunsetDone || has('reel:beach')) return;
    const near = (p) => p && Math.hypot(p.pos.x - sockPos[0], p.pos.z - sockPos[2]) < 3.2 && Math.abs(p.pos.y - sockPos[1]) < 2;
    if (!near(G.players.nico) || !near(G.players.eileen)) return;
    qteOn = true;
    G.startQTE('qte:hold', { type: 'hold', action: 'interact', label: 'Hold the bottle steady!', duration: 4, target: 1.4 }, () =>
      G.startQTE('qte:cork', { type: 'mash', action: 'interact', label: 'Twist the cork!', duration: 5, target: 12 }, () => L.setFlag('reel:beach')));
  });
  let reelT = -1;
  G.onUpdate((dt) => {
    if (reelT < 0) return;
    reelT += dt;
    reel.position.y = reelHome.y + Math.min(1.6, reelT * 0.8);
    reel.rotation.y += dt * 1.5;
  });
  L.onFlag('reel:beach', async () => {
    reel.visible = true;
    reelT = 0;
    L.burst(reel.position.clone(), 0xffe08a, 30, 4);
    await G.cutscene('cut:outro', [
      { parallel: [
        { cam: { orbit: 'reel', radius: 6.5, height: 1.2, lookHeight: 0, angleFrom: -140, angleTo: -40, dur: 16 } },
        { steps: [{ line: 'beach_k_22' }, { line: 'beach_e_21' }, { line: 'beach_n_17' }, { line: 'beach_k_23' }, { line: 'beach_na_10' }] },
      ] },
      { fade: 'out', dur: 1.2 },
    ], { reel });
    G.chapterComplete();
  });

  // templates out of sight
  for (const t of [tCrab, tAnt, tGull]) if (t) t.visible = false;
}
