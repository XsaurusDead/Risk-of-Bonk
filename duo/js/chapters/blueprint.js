// FINALE "Blueprint": the house of their future grows out of a giant blueprint sheet, room by room.
// Map: tools/blender/blueprint.py -> assets/maps/blueprint.glb. The path runs towards -z.
//   B1 the plan       Nico bonks the paper ball, Eileen notices the hidden LIBRARY width; Eileen crawls under the propped-up
//                     fence panel and unlatches the gate
//   B2 scaffolding    stair tower, screwbugs, the hoist, swinging buckets; Eileen boosts to the top deck and drops the
//                     folding stair for Nico; photo on the wall top; the crane cable is a zipline to the site office
//   B3 site office    code 7436 (room widths on the plan: living 7, kitchen 4, library 3 — hidden —, studio 6);
//                     Nico bonks the dented locker: the fuse; Eileen boosts to the high shelf: photo; the hanging brick
//                     load (moving platform) carries you over the wet-concrete pit
//   B4 brickyard      the spinning mixing pan; Sokoban: push a brick pallet to the timber stack so Nico reaches the heavy
//                     button (timed: the roller door stays up 6 s); Eileen runs in and pulls the hold lever; fuse ->
//                     generator powers the hoist
//   B5 the house      the hoist up to the first-floor door
//   B6 memory lane    every door opens onto a little room of a chapter; photo in a taped box (Nico); both doormats open
//                     the living room
//   B7 living room    thread the last reel into the projector together (QTE) -> the final cutscene
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x2d2858, bottom: 0xf2a07c, fog: 0xc7a2b8, sun: 0xffd2a8 },
  env: { fogNear: 70, fogFar: 330, sunDir: [-30, 26, -40], sun: 2.4, hemi: 1.25, ground: 0x4a5a8a, exposure: 1.05, reflections: 0.55, shadow: 30 },
  camScale: 1,
};

const MEMS = [
  ['door_L1', 'blueprint_n_11'], ['door_R1', 'blueprint_e_13'], ['door_L2', 'blueprint_n_12'], ['door_R2', 'blueprint_e_14'],
  ['door_L3', 'blueprint_k_15'], ['door_R3', 'blueprint_e_15'], ['door_L4', 'blueprint_n_13'], ['door_R4', 'blueprint_k_16'],
  ['door_L5', 'blueprint_e_16'], ['door_R5', 'blueprint_n_14'],
];

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/blueprint.glb', import.meta.url).href, G.progress);
  const P = (n) => L.marker(n).pos;
  const A = (n) => L.marker(n).pos.toArray();
  L.spawns.nico.copy(P('spawn_nico'));
  L.spawns.eileen.copy(P('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -18;
  const has = (f) => L.has(f);
  const once = new Set();
  const bark1 = (id) => { if (!once.has(id)) { once.add(id); G.bark(id); } };
  const barks = (ids, gap = 2600) => ids.forEach((id, i) => setTimeout(() => bark1(id), i * gap));
  const hint1 = (k, t) => { if (!once.has('h:' + k)) { once.add('h:' + k); G.hint(t); } };

  // ------------------------------------------------------------------ checkpoint lanterns
  for (const id of ['start', 'site', 'scaff', 'l1', 'l2', 'l3', 'office', 'pit', 'yard', 'stack', 'island', 'house', 'hall', 'living']) {
    const lamp = L.dyn('lamp_' + id);
    const glows = [];
    lamp?.traverse((o) => {
      if (o.isMesh && o.material?.emissive) {
        o.material = o.material.clone();
        if (o.material.emissiveIntensity > 1 || o.material.name?.includes('glow')) { o.material.emissiveIntensity = 0.15; glows.push(o.material); }
      }
    });
    L.checkpoint(id, A('cp_' + id), 2.6, { mesh: lamp });
    L.onFlag('cp:' + id, () => glows.forEach((m) => (m.emissiveIntensity = 4)));
  }
  const tScrew = L.dyn('EN_screw'), tPaint = L.dyn('EN_paint');
  const screw = (id, path, period, phase = 0) => L.enemy(id, { mesh: tScrew, path, period, phase, radius: 0.8, height: 2.1 });

  // ==================================================================== B1 the plan
  G.onStart(async () => {
    await G.cutscene('cut:intro', [
      { cam: { pos: [40, 60, -300], look: [0, 12, -220], dur: 0 } },
      { fade: 'in', dur: 1.2 },
      { parallel: [
        { steps: [
          { cam: { pos: [34, 40, -150], look: [0, 10, -175], dur: 6, ease: 'sine' } },
          { cam: { pos: [30, 24, -40], look: [0, 6, -70], dur: 6, ease: 'sine' } },
          { cam: { pos: [6, 5, 34], look: [0, 1, 20], dur: 6, ease: 'sine' } },
        ] },
        { steps: [{ wait: 2 }, { line: 'blueprint_k_01' }, { line: 'blueprint_e_01' }, { line: 'blueprint_n_01' }] },
      ] },
      { face: { actor: 'eileen', target: 'nico', dur: 0.4 } },
      { line: 'blueprint_e_02' },
      { line: 'blueprint_k_02' },
      { line: 'blueprint_na_01' },
      { face: { actor: 'nico', target: 'eileen', dur: 0.4 } },
      { line: 'blueprint_n_02' },
      { line: 'blueprint_e_03' },
      { line: 'blueprint_n_03' },
      { cam: { pos: [0, 9, 30], look: [0, 2, -10], dur: 3 } },
      { line: 'blueprint_k_03' },
    ]);
    G.hint('Find the last piece of the reel. Somewhere in this plan, a house is waiting to be built.');
  });
  L.breakable('paperball', null, null, { mesh: L.dyn('paperball'), onBreak: () => G.bark('blueprint_n_05') });
  L.hidden('library', null, null, { mesh: L.dyn('hid_library'), solid: false, range: 15 });
  L.hidden('library3', null, null, { mesh: L.dyn('hid_library3'), solid: false, range: 15 });
  L.zone([-18, 0, -10.4], 6, 4, 'any', () => { bark1('blueprint_e_06'); hint1('ball', 'Nico can Bonk the paper ball. Eileen sees what is written underneath.'); });
  L.lever('gate', A('lever_gate'), { mesh: L.dyn('latch_handle'), handle: L.dyn('latch_handle'), label: 'Lift the latch' });
  L.door('gateL', null, null, () => has('lever:gate'), { mesh: L.dyn('gate_L'), slide: [-2.9, 0, 0] });
  L.door('gateR', null, null, () => has('lever:gate'), { mesh: L.dyn('gate_R'), slide: [2.9, 0, 0] });
  L.trigger([-10, 0, -20], [24, 5, -14], 'any', () => {
    barks(['blueprint_k_04', 'blueprint_e_04', 'blueprint_n_04']);
    setTimeout(() => G.hint('Only Eileen fits under the fence panel propped up on blocks.'), 6000);
  });
  L.onFlag('lever:gate', () => G.bark('blueprint_e_05'));

  // ==================================================================== B2 scaffolding
  L.trigger([10, 0, -50], [30, 6, -40], 'any', () => barks(['blueprint_k_05', 'blueprint_n_06']));
  screw('s1', [[-20, 5, -58.5], [-4, 5, -58.5]], 7);
  screw('s2', [[3, 5, -57.2], [20, 5, -59.8]], 8, 2);
  screw('s3', [[-14, 15, -58.5], [8, 15, -58.5]], 9, 1);
  const H1lo = A('hoist1_lo'), H1hi = A('hoist1_hi');
  L.moving([H1lo[0] - 2.5, H1lo[1] - 0.15, H1lo[2] - 2.8], [H1lo[0] + 2.5, H1lo[1] + 0.15, H1lo[2] + 2.8], [H1lo, H1lo, H1hi, H1hi], 12, { mesh: L.dyn('hoist1') });
  L.zone(H1lo, 3, 3, 'any', () => bark1('blueprint_k_06'));
  L.pendulum(A('pivot1'), 3.4, 1.0, 2.8, { mesh: L.dyn('bucket1'), axis: 'x', radius: 0.8 });
  L.pendulum(A('pivot2'), 3.4, 1.0, 3.3, { mesh: L.dyn('bucket2'), axis: 'x', radius: 0.8, phase: 1.1 });
  // the folding stair: invisible steps become solid when Eileen pulls the lever on the top deck
  const fsteps = L.markers('fstep').map((m) => L.block([m.pos.x - 0.4, m.pos.y - 0.25, -61.3], [m.pos.x + 0.4, m.pos.y, -58.5], { invisible: true }));
  fsteps.forEach((s) => (s.box.solid = false));
  const fold = L.dyn('foldstair');
  const foldY = fold.position.y;
  fold.position.y = foldY + 5.2;
  L.lever('fold', A('lever_fold'), { mesh: L.dyn('fold_handle'), handle: L.dyn('fold_handle'), label: 'Release the folding stair' });
  L.onFlag('lever:fold', (net) => { fsteps.forEach((s) => (s.box.solid = true)); if (!net) barks(['blueprint_e_08', 'blueprint_n_07']); });
  G.onUpdate((dt) => { if (has('lever:fold') && fold.position.y > foldY) fold.position.y = Math.max(foldY, fold.position.y - dt * 4); });
  L.zone([18.5, 10, -58.5], 3.5, 3, 'any', () => { if (!has('lever:fold')) { bark1('blueprint_e_07'); hint1('fold', "Eileen: jump off Nico's head up onto the top deck."); } });
  L.collectible('photo1', A('photo1'), 'Brick by brick');
  L.rail('crane', [A('zip0'), A('zip1'), A('zip2')], { visible: false, speed: 10, label: 'Grab the crane hook' });
  L.onFlag('cp:l3', () => bark1('blueprint_k_07'));

  // ==================================================================== B3 the site office
  L.codeLock('office', A('lock_office'), '7436', { title: 'Site Office', hint: 'Room widths from the plan: Living · Kitchen · Library · Studio', label: 'Try the keypad', mesh: L.dyn('keypad') });
  L.door('office', null, null, () => has('code:office'), { mesh: L.dyn('office_door'), slide: [3.1, 0, 0] });
  L.trigger([6, 0, -98], [30, 12, -90], 'any', () => {
    bark1('blueprint_k_08');
    setTimeout(() => { if (!has('code:office')) G.bark('blueprint_na_02'); }, 50000);
  });
  L.onFlag('code:office', () => G.bark('blueprint_e_09'));
  L.breakable('locker', null, null, { mesh: L.dyn('locker') });
  L.zone([8.5, 1, -105.3], 2.4, 3, 'any', () => { if (!has('brk:locker')) { bark1('blueprint_n_08'); hint1('locker', 'Nico: the dented locker needs a Bonk.'); } });
  L.item('fuse', A('mk_fuse'), { mesh: L.dyn('fuse'), kind: 'fuse', label: 'Take the fuse' });
  L.onFlag('brk:locker', () => G.bark('blueprint_k_09'));
  L.collectible('photo2', A('photo2'), 'The site office, after hours');
  const l0 = A('load0'), l1 = A('load1');
  L.moving([l0[0] - 2, l0[1] - 0.15, l0[2] - 2], [l0[0] + 2, l0[1] + 0.15, l0[2] + 2], [l0, l0, l1, l1], 22, { mesh: L.dyn('load') });
  L.onFlag('cp:pit', () => { bark1('blueprint_k_10'); G.hint('Carry the fuse onto the hanging bricks — they swing you over the wet concrete.'); });

  // ==================================================================== B4 brickyard
  L.animate(L.dyn('pan'), 'spin', { axis: 'y', speed: 0.7 });
  L.onFlag('cp:yard', () => bark1('blueprint_k_11'));
  L.enemy('p1', { mesh: tPaint, path: [[8, 0, -141.5], [24, 0, -141.5]], period: 7, hop: 0.9, radius: 0.9, height: 1.8 });
  L.enemy('p2', { mesh: tPaint, path: [[6, 0, -167.4], [17, 0, -167.4]], period: 8, hop: 0.9, phase: 2, radius: 0.9, height: 1.8 });
  L.crate('crateA', null, null, { mesh: L.dyn('crateA'), step: 2 });
  L.crate('crateB', null, null, { mesh: L.dyn('crateB'), step: 2 });
  L.button('roll', A('btn_roll'), 6, { mesh: L.dyn('btn_roll_mesh'), who: 'nico', size: 1.0 });
  const roller = L.dyn('roller');
  const rollY = roller.position.y;
  const rdoor = L.block([-20, 0, -152.4], [-12, 6.2, -152.0], { invisible: true });
  G.onUpdate((dt) => {
    const open = L.active('roll') || has('lever:hold');
    const target = rollY + (open ? 6.0 : 0);
    roller.position.y += Math.sign(target - roller.position.y) * Math.min(Math.abs(target - roller.position.y), dt * (open ? 9 : 2.5));
    rdoor.box.solid = roller.position.y - rollY < 2.2;
  });
  L.lever('hold', A('lever_hold'), { mesh: L.dyn('hold_handle'), handle: L.dyn('hold_handle'), label: 'Lock the door open' });
  L.onFlag('lever:hold', () => G.bark('blueprint_e_11'));
  L.trigger([6, 0, -158], [26, 5, -146], 'any', () => {
    barks(['blueprint_k_12', 'blueprint_n_09', 'blueprint_e_10']);
    setTimeout(() => G.hint('Push a brick pallet next to the timber stack, climb up, and stand on the heavy button. The shed door opens for 6 seconds.'), 8000);
    setTimeout(() => { if (!has('lever:hold')) G.bark('blueprint_na_03'); }, 60000);
  });
  const genLights = L.dyn('gen_lights');
  L.socket('gen', A('sock_gen'), 'fuse', { label: 'Plug the fuse in', snap: [A('sock_gen')[0], 1.2, A('sock_gen')[2] - 0.6] });
  L.onFlag('sock:gen', () => {
    G.bark('blueprint_k_13');
    G.toast('The generator coughs, purrs, and the site lights up.');
    genLights?.traverse((o) => { if (o.isMesh) o.material = new THREE.MeshBasicMaterial({ color: 0x8cff7a }); });
  });

  // ==================================================================== B5 the house + hoist
  const h2lo = A('hoist2_lo'), h2hi = A('hoist2_hi');
  L.moving([h2lo[0] - 2, h2lo[1] - 0.15, h2lo[2] - 1.8], [h2lo[0] + 2, h2lo[1] + 0.15, h2lo[2] + 1.8], [h2lo, h2lo, h2hi, h2hi], 14, { mesh: L.dyn('hoist2'), active: () => has('sock:gen') });
  L.trigger([-6, 0, -170], [6, 4, -160], 'any', () => { if (!has('sock:gen')) hint1('hoist', 'The lift needs power. The generator is in the shed across the yard.'); });
  L.trigger([-5, 7.5, -172], [5, 11, -168], 'any', () => barks(['blueprint_e_12', 'blueprint_n_10'], 3000));

  // warm lights inside the house (no shadows: cheap), the fire flickers
  const lights = [];
  const warm = (pos, color, intensity, dist) => {
    const l = new THREE.PointLight(color, intensity, dist, 1.6);
    l.position.set(...pos);
    L.deco(l);
    lights.push(l);
    return l;
  };
  for (let z = -178; z > -234; z -= 12) warm([0, 11.4, z], 0xffc78a, 9, 14);
  for (const z of [-180, -192, -204, -216, -228]) { warm([-6, 11.0, z], 0xffd2a0, 5, 9); warm([6, 11.0, z], 0xffd2a0, 5, 9); }
  const fire = warm([-10.4, 9.2, -248.5], 0xff8a3a, 14, 14);
  warm([-6.5, 11.0, -244], 0xffc890, 8, 12);
  warm([4, 12.4, -252], 0xffd8b0, 6, 18);
  G.onUpdate((dt, t) => { fire.intensity = 12 + Math.sin(t * 9) * 2 + Math.sin(t * 23) * 1.2; });

  // ==================================================================== B6 memory lane
  L.onFlag('cp:hall', () => barks(['blueprint_k_14'], 1000));
  for (const [id, line] of MEMS) {
    const s = id[5] === 'L' ? 1 : 1;
    L.door(id, null, null, () => false, { mesh: L.dyn(id), slide: [0, 0, 1.7 * s], speed: 0.8 });
    L.zone(A(id + '_m'), 2.6, 3, 'any', () => L.setFlag('door:' + id));
    L.onFlag('door:' + id, () => setTimeout(() => bark1(line), 900));
  }
  L.onFlag('door:door_R5', () => setTimeout(() => bark1('blueprint_e_17'), 4000));
  L.trigger([-1.8, 7.5, -224], [1.8, 11, -220], 'any', () => barks(['blueprint_e_18', 'blueprint_n_15'], 3200));
  L.breakable('giftbox', null, null, { mesh: L.dyn('giftbox') });
  L.collectible('photo3', A('photo3'), 'Fragile: us', { requires: 'brk:giftbox' });
  const mL = L.plate('matL', A('mk_mat_L'), { mesh: L.dyn('mat_L'), size: 0.75 });
  const mR = L.plate('matR', A('mk_mat_R'), { mesh: L.dyn('mat_R'), size: 0.75 });
  L.door('ldoorL', null, null, () => mL.pressed && mR.pressed, { mesh: L.dyn('ldoor_L'), slide: [-1.75, 0, 0] });
  L.door('ldoorR', null, null, () => has('door:ldoorL'), { mesh: L.dyn('ldoor_R'), slide: [1.75, 0, 0] });
  L.trigger([-1.8, 7.5, -234], [1.8, 11, -230], 'any', () => { bark1('blueprint_k_17'); hint1('mats', 'His and hers: stand on both doormats.'); });

  // ==================================================================== B7 the living room
  const reel = L.dyn('lastreel');
  const beam = L.dyn('beam');
  reel.visible = false;
  beam.visible = false;
  L.onFlag('cp:living', () => { bark1('blueprint_k_18'); G.hint('Stand by the projector together and thread the last reel.'); });
  const pj = A('projector');
  L.zone(pj, 2.6, 3, 'both', () => {
    if (has('reel:blueprint')) return;
    G.startQTE('qte:thread', { type: 'press', action: 'interact', label: 'Thread the reel!', duration: 2.5 }, () =>
      G.startQTE('qte:crank', { type: 'mash', action: 'interact', label: 'Crank it together!', duration: 5, target: 12 }, () => L.setFlag('reel:blueprint')));
  }, { once: false });
  G.onUpdate((dt, t) => { if (reel.visible) reel.rotation.x += dt * 2.5; });
  const greyHair = () => {
    for (const p of Object.values(G.players)) {
      p.model?.traverse((o) => {
        if (!o.isMesh) return;
        const ms = Array.isArray(o.material) ? o.material : [o.material];
        o.material = ms.map((m) => {
          if (!m || !/hair/i.test(m.name || '')) return m;
          const c = m.clone();
          c.color?.setHex(0xcfcbd6);
          return c;
        });
        if (o.material.length === 1) o.material = o.material[0];
      });
    }
  };
  L.onFlag('reel:blueprint', async () => {
    reel.visible = true;
    beam.visible = true;
    L.burst(reel.position.clone(), 0xffe08a, 40, 4);
    const sofa = [0, 8, -246.2];
    await G.cutscene('cut:finale', [
      { move: { actor: 'nico', to: [-1.0, 9.0, -246.2], dur: 0 } },
      { move: { actor: 'eileen', to: [1.0, 9.0, -246.2], dur: 0 } },
      { face: { actor: 'nico', target: [0, -262], dur: 0 } },
      { face: { actor: 'eileen', target: [0, -262], dur: 0 } },
      { move: { actor: 'klopsi', to: [3.2, 9.0, -247.0], dur: 0 } },
      { cam: { pos: [0, 11.5, -238.5], look: [0, 10, -260], dur: 0 } },
      { line: 'blueprint_k_19' },
      { cam: { pos: [3.5, 10.2, -251], look: [0, 9.2, -246], dur: 4, ease: 'sine' } },
      { line: 'blueprint_e_19' },
      { line: 'blueprint_n_16' },
      { fade: 'out', dur: 1.6 },
      // many years later: the reel is whole and they are themselves again — silver hair, same sofa
      { call: () => greyHair() },
      { wait: 1.0 },
      { cam: { pos: [0, 10.6, -253], look: [0, 9.3, -246.2], dur: 0 } },
      { fade: 'in', dur: 2.0 },
      { line: 'blueprint_e_20' },
      { line: 'blueprint_n_17' },
      { line: 'blueprint_k_20' },
      { line: 'blueprint_na_04' },
      { face: { actor: 'eileen', target: 'nico', dur: 0.6 } },
      { line: 'blueprint_e_21' },
      { face: { actor: 'nico', target: 'eileen', dur: 0.6 } },
      { line: 'blueprint_n_18' },
      { cam: { pos: [0, 11.0, -238.0], look: [0, 10.4, -261], dur: 5, ease: 'sine' } },
      { line: 'blueprint_k_21' },
      { line: 'blueprint_n_99' },
      { fade: 'out', dur: 2.5 },
    ], { reel });
    void sofa;
    G.chapterComplete();
  });

  for (const t of [tScrew, tPaint]) if (t) t.visible = false;
}
