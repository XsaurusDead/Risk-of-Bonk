// Prologue — "The House, Someday": old Nico & Eileen at home, many years from now. The tutorial.
// (map: tools/blender/house.py; lines: pro_* in story/lines.js)
//
// Nico starts in the attic, Eileen in the living room.
//  - Nico: jump over boxes, Bonk the box marked "DO NOT OPEN — NICO", pick up the reel.
//  - Eileen: pull the attic cord → trapdoor opens, ladder unfolds; Nico climbs down with the reel.
//  - Nico bonks the bookshelf (carefully…) → the projector falls; he carries it to the coffee table.
//  - Eileen notices the projector's plug behind the armchair and plugs it in (and can't find her glasses).
//  - Load the reel, press play → Klopsi "stores" the reel in his cheeks → the reel glows → they're
//    pulled into the film, young again.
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
  L.spawnYaw = Math.PI / 2; // Nico faces along the attic, the camera sits behind him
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
  addLight(M('fire').add(new THREE.Vector3(0, 0.2, 0.6)), 0xff8a3a, 9, 9, 0.35);
  addLight(new THREE.Vector3(2.6, 1.7, -4.0), 0xffb070, 4, 7);
  addLight(new THREE.Vector3(-1.5, 2.1, -4.4), 0xffc070, 1.2, 4, 0.2);
  addLight(new THREE.Vector3(1.5, 2.1, -4.4), 0xffc070, 1.2, 4, 0.2);
  addLight(new THREE.Vector3(0.5, 5.3, 0), 0xffd090, 6, 9, 0.05);
  addLight(new THREE.Vector3(6.1, 1.4, 3.9), 0xff9a40, 0.8, 2.5);
  G.onUpdate((dt, t) => {
    for (const x of lights) if (x.flicker) x.l.intensity = x.base * (1 - x.flicker * 0.5 + Math.sin(t * 11 + x.seed) * x.flicker * 0.25 + Math.sin(t * 23 + x.seed * 2) * x.flicker * 0.25);
  });
  // the grandfather clock ticks
  L.animate(L.dyn('DYN_pendulum'), 'sway', { axis: 'x', amp: 0.25, speed: 3.1 });

  // ------------------------------------------------------------------ getting old (and young again)
  const players = G.players;
  let young = false;
  const aged = new Set();
  function applyAge() {
    for (const who of ['nico', 'eileen']) {
      const p = players[who];
      p.speedMul = young ? 1 : 0.72;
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
      { cam: { pos: [0.5, 1.7, 7.5], look: [0, 1.2, -1.5], dur: 0 } },
      { fade: 'in', dur: 1.4 },
      {
        parallel: [
          { cam: { pos: [-1.5, 5.2, 6.5], look: [-4.5, 4.0, -0.5], dur: 7, ease: 'sine' } },
          { steps: [{ line: 'pro_n_01' }, { line: 'pro_e_01' }, { line: 'pro_n_02' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [-0.5, 1.6, 5.5], look: [-3.0, 1.0, 0.5], dur: 9, ease: 'sine' } },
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
  L.breakable('nicobox', null, null, { mesh: box, color: 0xa98257 });
  const reel = L.item('reel', L.dyn('DYN_reel').position.clone().add(new THREE.Vector3(0, -0.3, 0)), { mesh: L.dyn('DYN_reel'), kind: 'reel', label: 'Take the reel' });
  reel.holder = 'nobody'; // locked inside the box until it breaks
  reel.mesh.visible = false;
  L.onFlag('brk:nicobox', () => {
    reel.holder = null;
    reel.mesh.visible = true;
    G.toast('🎞️ The reel!', 2.5);
  });
  L.zone([-3.2, 3.6, 3.6], 2.2, 3, 'nico', () => G.hint('Nico: press Q / right mouse to Bonk. Some things are meant to be opened.'));
  L.zone([-3.8, 3.6, -1.2], 1.8, 3, 'nico', () => G.hint('Dash with Shift / B / the Dash button. Old knees still have it.'));
  L.collectible('photo_attic', [-5.7, 4.85, 3.1], 'Photo: the attic, years ago');

  // ------------------------------------------------------------------ the attic cord, trapdoor, ladder
  const trap = L.dyn('DYN_trapdoor');
  const trapBlock = L.block(null, null, { mesh: trap });
  const ladder = L.dyn('DYN_ladder');
  const ladderRamp = L.block([3.4, 0, 1.0], [4.6, 3.6, 5.2], { shape: 'ramp', axis: 'z', up: -1, invisible: true });
  ladderRamp.box.solid = false;
  ladder.visible = false;
  L.lever('cord', M('cord'), { label: 'Pull the attic cord', range: 1.4 });
  L.zone(M('cord'), 2.5, 2.5, 'eileen', () => G.hint('Eileen: press E / X / the Use button to pull the attic cord.'));
  let ladderT = 0;
  L.onFlag('lever:cord', () => {
    trapBlock.box.solid = false;
    ladderT = 0.001;
  });
  G.onUpdate((dt) => {
    if (ladderT <= 0 || ladderT >= 1) return;
    ladderT = Math.min(1, ladderT + dt * 0.9);
    const k = 1 - Math.pow(1 - ladderT, 3);
    trap.rotation.x = -k * 1.5;
    trap.position.y = 3.55 - k * 0.6;
    ladder.visible = k > 0.6;
    if (ladderT >= 1) {
      ladderRamp.box.solid = true;
      trap.visible = false;
    }
  });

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
  const projTo = new THREE.Vector3(4.6, 0, -1.6);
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
  L.zone([-2.5, 0, -2.5], 2.5, 2.5, 'eileen', () => G.hint('Eileen: hold Q / right mouse / Notice to spot what others overlook.'));
  L.socket('outlet', M('outlet'), 'plug', { label: 'Plug it in', snap: [-6.85, 0.36, 3.7] });
  L.collectible('photo_chair', [-3.4, 0.25, -3.75], 'Photo: Nico asleep in the armchair', { requires: 'seen:plug' });
  L.collectible('photo_clock', [-6.7, 2.55, 1.95], 'Photo: our clock, our time');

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
      { cam: { pos: [1.5, 1.4, 2.8], look: [-1.0, 0.6, 0.0], dur: 0 } },
      { move: { actor: 'klopsi', to: [p.x + 0.5, 0.5, p.z + 0.2], dur: 1.2, face: true } },
      { line: 'pro_k_05' },
      { line: 'pro_e_09' },
      { call: () => (reel.mesh.visible = false) },
      { line: 'pro_k_06' },
      { line: 'pro_na_02' },
      { call: () => (beam.material.color.setHex(0xffd27a), (beam.material.opacity = 0.5)) },
      { parallel: [{ cam: { pos: [0.6, 1.1, 1.6], look: [-1.0, 0.7, 0.0], dur: 3 } }, { steps: [{ line: 'pro_n_09' }, { line: 'pro_k_07' }] }] },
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
      { cam: { pos: [-0.5, 1.5, 3.8], look: [-2.0, 1.1, 0.5], dur: 0 } },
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
  L.trigger([-2.5, 0, -1.5], [0.5, 2, 1.5], 'both', () => {
    if (ready() && !L.has('lever:play')) G.hint('Press play on the projector (E).');
  }, { once: false });
}
