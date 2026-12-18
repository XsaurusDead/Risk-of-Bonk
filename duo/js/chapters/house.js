// Prologue — "The House, Someday": old Nico & Eileen at home — their own apartment, rebuilt from
// Nico's walk-through video (map: tools/blender/house.py; lines: pro_* in story/lines.js). The tutorial.
//
// Nico starts in the kitchen, Eileen in the living room.
//  - Nico: up the step stool, Bonk the box on the fridge marked "DO NOT OPEN — NICO", take the reel.
//  - The Klopsi-proof gate in the kitchen arch is too tall for old knees: Eileen opens its latch from the hall.
//  - Nico bonks the tall shelf by the bed (carefully…) → the projector falls; he carries it to the coffee table.
//  - Eileen notices the projector's plug behind the pellet stove and plugs it in (and can't find her glasses).
//  - Load the reel, press play → Klopsi "stores" the reel in his cheeks → they're pulled into the film, young again.
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x1a1f3a, bottom: 0x2a2440, fog: 0x1c1826, sun: 0x9ab4ff },
  env: { fogNear: 18, fogFar: 60, sunDir: [-6, 10, 14], sun: 0.55, hemi: 0.55, ground: 0x2a1a14, exposure: 1.15, reflections: 0.35, shadow: 10, background: false },
  camScale: 0.82,
};

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/house.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw; // Nico looks into the kitchen, the camera behind him
  L.killY = -10;
  L.scene.background = new THREE.Color(0x0d0a14);

  // ------------------------------------------------------------------ warm lights of a lived-in home
  const lights = [];
  const addLight = (pos, color, intensity, dist, flicker = 0) => {
    const l = new THREE.PointLight(color, intensity, dist, 1.6);
    l.position.copy(pos);
    L.group.add(l);
    lights.push({ l, base: intensity, flicker, seed: Math.random() * 10 });
    return l;
  };
  addLight(M('fire').add(new THREE.Vector3(0, 0.2, 0.5)), 0xff8a3a, 5, 6, 0.35);   // pellet stove
  addLight(new THREE.Vector3(0.45, 1.2, -4.4), 0x4a8aff, 4, 5);                     // the blue LED lamp
  for (const x of [-2.4, -1.4, -0.4]) addLight(new THREE.Vector3(x, 2.2, -4.6), 0xffd8a0, 1.4, 3);  // poster spots
  addLight(new THREE.Vector3(-1.5, 2.3, -1.0), 0xfff0dc, 3, 8);                     // living ceiling
  addLight(new THREE.Vector3(-5.5, 2.3, -2.0), 0xfff0dc, 2.5, 7);
  addLight(new THREE.Vector3(-4.95, 1.55, -4.6), 0xffffff, 1.5, 3);                 // ring light
  addLight(new THREE.Vector3(-7.4, 1.0, -1.9), 0xff8a30, 2, 3);                     // Nanami's heat lamp
  addLight(new THREE.Vector3(8.0, 2.3, -4.0), 0xffe8c8, 4, 8);                      // kitchen
  addLight(new THREE.Vector3(7.5, 2.3, -0.25), 0xffe0b0, 2.5, 6);                   // hallway
  addLight(new THREE.Vector3(8.5, 2.3, 3.0), 0xf0f4ff, 3, 6);                       // bathroom
  addLight(new THREE.Vector3(10.1, 0.7, 4.1), 0x4a8aff, 2, 3);                      // the tub's blue light
  G.onUpdate((dt, t) => {
    for (const x of lights) if (x.flicker) x.l.intensity = x.base * (1 - x.flicker * 0.5 + Math.sin(t * 11 + x.seed) * x.flicker * 0.25 + Math.sin(t * 23 + x.seed * 2) * x.flicker * 0.25);
  });

  // ------------------------------------------------------------------ getting old (and young again)
  const players = G.players;
  let young = false;
  const aged = new Set();
  function applyAge() {
    for (const who of ['nico', 'eileen']) {
      const p = players[who];
      p.speedMul = young ? 1 : 0.72;
      p.jumpMul = young ? 1 : 0.75; // old knees: no jumping over the Klopsi gate
      p.model.traverse((o) => {
        if (!o.isMesh) return;
        for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
          if (!m || !/hair/i.test(m.name || '')) continue;
          if (!m.userData.young) m.userData.young = { color: m.color.clone(), map: m.map };
          if (young) {
            m.color.copy(m.userData.young.color);
            m.map = m.userData.young.map;
          } else {
            m.color.setHex(who === 'nico' ? 0xb9b9bf : 0xc8c4cc);
            m.map = null;
          }
          m.needsUpdate = true;
          aged.add(who);
        }
      });
    }
  }
  G.onUpdate(() => {
    if (aged.size < 2) applyAge(); // the real models arrive a moment after the chapter starts
  });

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:house_intro', [
      { cam: { pos: [9.6, 1.7, -1.9], look: [5.6, 1.6, -3.0], dur: 0 } },
      { fade: 'in', dur: 1.4 },
      {
        parallel: [
          { cam: { pos: [8.8, 1.9, -1.2], look: [5.4, 2.0, -2.8], dur: 7, ease: 'sine' } },
          { steps: [{ line: 'pro_n_01' }, { line: 'pro_e_01' }, { line: 'pro_n_02' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [-1.0, 1.7, 3.5], look: [-1.6, 1.0, -3.5], dur: 9, ease: 'sine' } },
          { steps: [{ line: 'pro_e_02' }, { line: 'pro_n_03' }, { line: 'pro_e_03' }, { line: 'pro_k_01' }, { line: 'pro_e_04' }, { line: 'pro_k_02' }, { line: 'pro_na_01' }, { line: 'pro_k_03' }] },
        ],
      },
    ]);
    G.hint('Move with WASD / left stick / left thumb. Space jumps — press it again in the air for a double jump.');
  });

  // ------------------------------------------------------------------ attic: the box, the reel
  const box = L.dyn('DYN_box_nico');
  box.attach(L.dyn('DYN_box_label1'));
  box.attach(L.dyn('DYN_box_label2'));
  box.attach(L.dyn('DYN_box_tape'));
  L.breakable('nicobox', null, null, { mesh: box, color: 0xa98257 });
  const reel = L.item('reel', L.dyn('DYN_reel').position.clone().add(new THREE.Vector3(0, -0.3, 0)), { mesh: L.dyn('DYN_reel'), kind: 'reel', label: 'Take the reel' });
  reel.holder = 'nobody'; // locked inside the box until it breaks
  reel.mesh.visible = false;
  L.onFlag('brk:nicobox', () => {
    reel.holder = null;
    reel.mesh.visible = true;
    reel.pos.set(6.25, 0.9, -2.85); // it tumbles off the fridge onto the step stool
    G.toast('🎞️ The reel!', 2.5);
  });
  L.zone([6.45, 0, -2.85], 1.6, 3, 'nico', () => G.hint('Nico: climb the step stool. Q / right mouse to Bonk — some boxes are meant to be opened.'));
  L.zone([8.3, 0, -3.6], 1.5, 3, 'nico', () => G.hint('Dash with Shift / B / the Dash button. Old knees still have it.'));
  L.collectible('photo_kitchen', M('photo_kitchen'), 'Photo: our first coffee in this kitchen');

  // ------------------------------------------------------------------ the Klopsi-proof gate in the kitchen arch
  const gate = L.dyn('DYN_gate');
  const latch = L.dyn('DYN_latch');
  L.door('gate', [6.4, 0, -1.62], [7.6, 1.55, -1.5], null, { mesh: gate, slide: [0, 0, 0], speed: 1.4 });
  L.lever('gatelatch', M('gate_latch'), { label: 'Open the Klopsi gate', who: 'eileen', range: 1.5 });
  L.onFlag('lever:gatelatch', () => {
    L.setFlag('door:gate');
    latch.rotation.z = 1.2;
  });
  let gateT = 0;
  L.onFlag('door:gate', () => (gateT = 0.001));
  G.onUpdate((dt) => {
    if (gateT <= 0 || gateT >= 1) return;
    gateT = Math.min(1, gateT + dt * 1.5);
    // swings open into the kitchen around its west post
    gate.rotation.y = -gateT * 1.45;
  });
  L.zone([7.0, 0, -2.2], 1.0, 2.5, 'nico', () => {
    if (!L.has('door:gate')) G.hint("Nico: the gate is too tall for old knees. Eileen can open the latch from the hallway.");
  });
  L.zone(M('gate_latch'), 2.0, 2.5, 'eileen', () => G.hint('Eileen: press E / X / the Use button to open the latch.'));
  L.collectible('photo_bath', M('photo_bath'), 'Photo: bubbles and blue light');

  // ------------------------------------------------------------------ the bookshelf & the projector
  const shelf = L.dyn('DYN_shelf');
  L.block(null, null, { mesh: shelf });
  const hit = new THREE.Group();
  L.group.add(hit);
  L.breakable('shelf', [5.95, 0.4, -3.2], [6.15, 2.5, -1.2], { mesh: hit, color: 0x5a1a22 });
  L.zone(M('shelf_front'), 1.8, 2.5, 'any', () => {
    if (L.has('brk:shelf')) return;
    G.bark('pro_e_05');
    setTimeout(() => G.bark('pro_n_04'), 3000);
    setTimeout(() => G.bark('pro_k_04'), 5200);
  });
  const projMesh = L.dyn('DYN_projector');
  const proj = L.item('projector', projMesh.position.clone(), { mesh: projMesh, kind: 'projector', who: 'nico', label: 'Lift the projector' });
  proj.holder = 'nobody';
  const books = [0, 1, 2, 3].map((i) => L.dyn('DYN_books' + i));
  const bookBase = books.map((b) => b.position.clone());
  let fallT = 0;
  const projFrom = projMesh.position.clone();
  const projTo = new THREE.Vector3(1.3, 0, -3.7);
  L.onFlag('brk:shelf', () => {
    fallT = 0.001;
    setTimeout(() => G.bark('pro_n_05'), 1200);
    setTimeout(() => G.bark('pro_e_06'), 3200);
    setTimeout(() => G.bark('pro_n_06'), 6600);
  });
  G.onUpdate((dt, t) => {
    if (fallT <= 0 || fallT >= 1) return;
    fallT = Math.min(1, fallT + dt * 0.8);
    shelf.rotation.z = Math.sin(fallT * Math.PI * 4) * 0.05 * (1 - fallT);
    books.forEach((b, i) => {
      const k = Math.min(1, Math.max(0, fallT * 1.6 - i * 0.12));
      b.position.set(bookBase[i].x - k * 0.7, bookBase[i].y - k * (0.35 + i * 0.55), bookBase[i].z);
      b.rotation.x = k * 0.4 * (i % 2 ? 1 : -1);
    });
    const k = Math.min(1, fallT * 1.4);
    proj.pos.lerpVectors(projFrom, projTo, k);
    proj.pos.y = projFrom.y * (1 - k * k) + Math.sin(k * Math.PI) * 0.6;
    if (fallT >= 1) {
      proj.holder = null;
      L.burst(projTo.clone().add(new THREE.Vector3(0, 0.3, 0)), 0x5a1a22, 14, 2);
      G.hint('Nico: pick up the projector (E) and put it on the coffee table.');
    }
  });
  L.socket('projector', M('projector_spot'), 'projector', { label: 'Put the projector down' });
  L.onFlag('sock:projector', () => {
    const p = M('projector_spot');
    L.socket('reel', [p.x, p.y + 0.4, p.z], 'reel', { label: 'Load the reel', snap: [p.x + 0.13, p.y + 0.38, p.z] });
  });

  // ------------------------------------------------------------------ the plug (Eileen notices it) + glasses joke
  const plugMesh = new THREE.Group();
  const plugBody = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.05, 0.1), new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.4 }));
  for (const s of [-1, 1]) {
    const prong = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.05, 6), new THREE.MeshStandardMaterial({ color: 0xc8a24a, metalness: 1, roughness: 0.3 }));
    prong.rotation.x = Math.PI / 2;
    prong.position.set(s * 0.02, 0, 0.07);
    plugMesh.add(prong);
  }
  plugMesh.add(plugBody);
  const glint = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 8), new THREE.MeshBasicMaterial({ color: 0xd9c2ff, transparent: true, opacity: 0.0, depthWrite: false }));
  plugMesh.add(glint);
  L.group.add(plugMesh);
  const plug = L.item('plug', M('plug_spot'), { mesh: plugMesh, kind: 'plug', label: 'Take the plug' });
  plug.holder = 'nobody';
  plugMesh.visible = false;
  let noticedOnce = false;
  G.onUpdate((dt, t) => {
    const e = players.eileen;
    if (e.noticing && !noticedOnce) {
      noticedOnce = true;
      G.bark('pro_e_07');
      setTimeout(() => G.bark('pro_n_07'), 2600);
      setTimeout(() => G.bark('pro_e_08'), 4800);
      setTimeout(() => G.bark('pro_n_08'), 6800);
    }
    if (!L.has('seen:plug') && e.noticing && e.pos.distanceTo(plug.pos) < 4) L.setFlag('seen:plug');
    glint.material.opacity = plug.holder || plug.placed ? 0 : 0.25 + Math.sin(t * 5) * 0.15;
  });
  L.onFlag('seen:plug', () => {
    plug.holder = null;
    plugMesh.visible = true;
    G.toast('Eileen found the projector plug', 2.5);
  });
  L.zone([2.0, 0, -3.6], 1.8, 2.5, 'eileen', () => G.hint('Eileen: hold Q / right mouse / Notice to spot what others overlook.'));
  L.socket('outlet', M('outlet'), 'plug', { label: 'Plug it in', snap: [3.8, 0.34, 0.55] });
  L.collectible('photo_stove', [2.3, 0.3, -4.75], 'Photo: Nico asleep by the stove', { requires: 'seen:plug' });
  L.collectible('photo_terra', M('photo_terra'), "Photo: Nanami's first day");

  // ------------------------------------------------------------------ press play
  const ready = () => L.has('sock:projector') && L.has('sock:reel') && L.has('sock:outlet');
  const playLever = L.lever('play', [M('projector_spot').x + 0.6, 0, M('projector_spot').z + 0.6], { label: 'Press play', range: 1.5 });
  playLever.used = true; // not before everything is set up
  G.onUpdate(() => {
    if (ready() && playLever.used && !L.has('lever:play')) {
      playLever.used = false;
      G.toast('Everything is ready. Press play together!', 3);
    }
  });
  // the beam of light from the projector to the screen
  const beam = new THREE.Mesh(new THREE.ConeGeometry(1.4, 1, 32, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff1d0, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
  L.deco(beam);
  const white = document.createElement('div');
  white.style.cssText = 'position:fixed;inset:0;background:#fff;opacity:0;pointer-events:none;z-index:24;transition:opacity 1.2s';
  document.body.appendChild(white);

  L.onFlag('lever:play', async () => {
    const from = M('projector_spot').add(new THREE.Vector3(0, 0.3, 0));
    const to = M('screen');
    const mid = from.clone().lerp(to, 0.5);
    beam.position.copy(mid);
    beam.scale.set(1, from.distanceTo(to), 1);
    beam.lookAt(to);
    beam.rotateX(-Math.PI / 2);
    beam.material.opacity = 0.18;
    const p = M('projector_spot');
    await G.cutscene('cut:house_play', [
      { cam: { pos: [0.8, 1.3, 0.6], look: [-1.2, 0.5, -1.4], dur: 0 } },
      { move: { actor: 'klopsi', to: [p.x + 0.5, 0.5, p.z + 0.2], dur: 1.2, face: true } },
      { line: 'pro_k_05' },
      { line: 'pro_e_09' },
      { call: () => (reel.mesh.visible = false) },
      { line: 'pro_k_06' },
      { line: 'pro_na_02' },
      { call: () => (beam.material.color.setHex(0xffd27a), (beam.material.opacity = 0.5)) },
      { parallel: [{ cam: { pos: [0.1, 1.0, -0.4], look: [-1.2, 0.6, -1.4], dur: 3 } }, { steps: [{ line: 'pro_n_09' }, { line: 'pro_k_07' }] }] },
      { line: 'pro_e_10' },
      { line: 'pro_n_10' },
      { call: () => (white.style.opacity = '1') },
      { wait: 1.6 },
      {
        call: () => {
          young = true;
          applyAge();
          beam.material.opacity = 0;
        },
      },
      { cam: { pos: [-0.6, 1.5, 2.4], look: [-1.4, 1.0, -1.0], dur: 0 } },
      { call: () => (white.style.opacity = '0') },
      { wait: 1.4 },
      { line: 'pro_n_11' },
      { line: 'pro_e_11' },
      { line: 'pro_n_12' },
      { line: 'pro_e_12' },
      { line: 'pro_k_08' },
      { line: 'pro_n_13' },
      { line: 'pro_k_09' },
      { line: 'pro_na_03' },
      { line: 'pro_e_13' },
      { line: 'pro_k_10' },
      { line: 'pro_e_14' },
      { line: 'pro_n_14' },
      { line: 'pro_na_04' },
      { fade: 'out', dur: 1.5 },
    ]);
    G.chapterComplete();
  });
  L.trigger([-2.6, 0, -2.6], [0.2, 2, -0.2], 'both', () => {
    if (ready() && !L.has('lever:play')) G.hint('Press play on the projector (E).');
  }, { once: false });
}
