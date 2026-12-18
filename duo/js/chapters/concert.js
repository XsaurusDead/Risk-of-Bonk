// Chapter 8 — "Mosh Pit": tiny Nico & Eileen at their first punk/goth concert (map: tools/blender/concert.py).
//
// Route and solutions (the path runs towards -z):
//  A Foyer + merch: the loading door opens when both flight cases stand on the roadies' marks. The marks
//    are UV tape — only Eileen's Notice shows them (two crosses in front of the door, x ±4.5).
//    Case 1: south ×2, west ×1. Case 2: south ×2, east ×1. A bouncer patrols the merch stand.
//  B Mosh pit: the crowd is a kill zone (it carries you back); ride three pairs of crowd-surfing hands to
//    the barricade, past the bouncers; subwoofers bounce you onto the stage. Photo 1: the far-left sub
//    throws you onto the tall speaker stack.
//  C Stage (timed): the stage lift is open. Nico holds the FUZZ pedal (light bridge for 8 s), Eileen
//    runs across and holds the DELAY pedal for him. Photo 2: up the riser stairs, Eileen boosts off Nico
//    onto the tom (bounce) → bass drum (bigger bounce) → the spinning ride cymbal.
//  D Backstage (escape room): Nico bonks the jammed dressing-room door. The setlist says "code =
//    starred songs"; the stars only show with Notice: 2, 5, 7 → locker code 257 → all-access pass →
//    swipe it at the rig-lift reader → the lift runs.
//  E Lighting rig: catwalks, roadie drones, a zipline, a ferrying light bar, a zip down to the mic.
//    Photo 3: a hidden catwalk (Notice) to a moving head off the side of the rig.
//  F The microphone: both at the mic → QTE (sing together) → the reel piece → outro with confetti.
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x0a0812, bottom: 0x1a1024, fog: 0x1a1028, sun: 0xd8c0ff },
  env: { fogNear: 30, fogFar: 150, sunDir: [-10, 30, 12], sun: 0.7, hemi: 0.55, ground: 0x2a1a30, exposure: 1.15, reflections: 0.7, shadow: 26, background: false },
  camScale: 1.05,
};

const ATMOS = [
  { z: 50, fog: 0x1c1230, near: 40, far: 170, hemi: 0.7, sun: 0.8 }, // foyer
  { z: -12, fog: 0x22102e, near: 30, far: 150, hemi: 0.6, sun: 0.7 }, // pit
  { z: -56, fog: 0x2a0e30, near: 28, far: 130, hemi: 0.6, sun: 0.75 }, // stage
  { z: -112, fog: 0x140e18, near: 20, far: 90, hemi: 0.45, sun: 0.4 }, // backstage
];

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/concert.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  const A = (n) => M(n).toArray();
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -12;
  L.scene.background = new THREE.Color(0x0c0812);

  const T = { bouncer: L.dyn('EN_bouncer'), drone: L.dyn('EN_drone') };
  for (const t of Object.values(T)) t.visible = false;
  const cps = [['start', 'cp_A'], ['door', 'cp_A2'], ['pit', 'cp_B'], ['barricade', 'cp_B2'], ['stage', 'cp_C'], ['lift', 'cp_C2'], ['backstage', 'cp_D'], ['reader', 'cp_D2'], ['rig', 'cp_E'], ['rigend', 'cp_E2']];
  for (const [id, m] of cps) L.checkpoint(id, M(m), 3.0, { noLamp: id === 'start' });

  // ------------------------------------------------------------------ atmosphere: fog + colour-cycling stage lights
  const hemi = L.scene.children.find((o) => o.isHemisphereLight);
  const sun = L.scene.children.find((o) => o.isDirectionalLight);
  const spots = [0xff3aa8, 0x30d8ff, 0x9050ff].map((c, i) => {
    const p = new THREE.PointLight(c, 0, 60, 1.4);
    L.deco(p);
    return p;
  });
  const fogC = new THREE.Color(), cA = new THREE.Color(), cB = new THREE.Color();
  let party = 0; // 0 … 1 once the reel is won (the crowd goes wild)
  G.onUpdate((dt, t) => {
    const P = G.players;
    const z = ((P.nico?.pos.z ?? 0) + (P.eileen?.pos.z ?? 0)) / 2;
    const y = Math.max(P.nico?.pos.y ?? 0, P.eileen?.pos.y ?? 0);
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
    if (hemi) hemi.intensity += (a.hemi + (b.hemi - a.hemi) * k + party * 0.3 - hemi.intensity) * s;
    if (sun) sun.intensity += (a.sun + (b.sun - a.sun) * k - sun.intensity) * s;
    // three coloured lights sweep with the beat around wherever you are (the rig is in the backstage z range but high up)
    const cz = z > -112 || y > 20 ? Math.max(-110, Math.min(30, z)) : z;
    spots.forEach((p, j) => {
      const ph = t * (0.7 + j * 0.23) + j * 2.1;
      p.position.set(Math.sin(ph) * 18, (y > 20 ? 34 : 22) + Math.sin(ph * 1.7) * 3, cz - 6 + Math.cos(ph) * 10);
      const beat = 0.75 + 0.25 * Math.max(0, Math.sin(t * Math.PI * 2 * 2));
      p.intensity += ((cz < -112 && y < 20 ? 25 : 140) * beat * (1 + party) - p.intensity) * s;
    });
  });

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:concert_intro', [
      { cam: { pos: [0, 30, 40], look: [0, 14, -40], dur: 0 } },
      { fade: 'in', dur: 1.2 },
      {
        parallel: [
          { cam: { pos: [-14, 14, 10], look: [0, 10, -60], dur: 10, ease: 'sine' } },
          { steps: [{ line: 'concert_k_01' }, { line: 'concert_e_01' }, { line: 'concert_n_01' }] },
        ],
      },
      {
        parallel: [
          { cam: { pos: [4, 2.4, 41], look: [0, 1.3, 35.5], dur: 9, ease: 'inOut' } },
          { steps: [{ line: 'concert_e_02' }, { line: 'concert_n_02' }, { line: 'concert_na_01' }, { line: 'concert_k_02' }] },
        ],
      },
    ]);
    G.hint('The loading door needs both flight cases on the roadies\u2019 marks. Eileen: Notice shows glow tape.');
  });

  // ================================================================== A: flight cases on UV marks
  const cases = [[-1.5, -3], [1.5, -3]].map(([x, z], k) => L.crate('case' + (k + 1), [x - 1.5, 0, z - 1.5], [x + 1.5, 2.4, z + 1.5], { mesh: L.dyn('CASE_' + (k + 1)), step: 3 }));
  const caseHome = cases.map((c) => c.center.clone());
  const marks = [M('mark_1'), M('mark_2')];
  for (let k = 1; k <= 2; k++) L.hidden('mark' + k, null, null, { mesh: L.dyn('HID_mark' + k), solid: false, range: 13 });
  const onMark = (m) => cases.some((c) => Math.abs(c.center.x - m.x) < 0.6 && Math.abs(c.center.z - m.z) < 0.6 && c.t >= 1);
  L.door('roller', [-6, 0, -14], [6, 12, -12], () => marks.every(onMark), { mesh: L.dyn('ROLLER_DOOR'), slide: [0, 11.6, 0], speed: 0.35 });
  L.zone(M('cp_A2'), 6, 4, 'any', () => {
    G.bark('concert_k_03');
    setTimeout(() => G.bark('concert_na_02'), 4200);
  });
  let markBark = false;
  G.onUpdate(() => {
    if (!markBark && L.hiddens.some((h) => h.id.startsWith('mark') && h.reveal > 0.8)) {
      markBark = true;
      G.bark('concert_e_03');
      setTimeout(() => G.bark('concert_n_03'), 3400);
      setTimeout(() => G.bark('concert_k_04'), 7000);
    }
  });
  // a stuck case can be wheeled back: the roadie whistle next to the merch stand
  L.zone([-12, 0, 2], 1.4, 3, 'any', () => {
    if (L.has('door:roller')) return;
    cases.forEach((c, i) => c.center.distanceTo(caseHome[i]) > 0.1 && !marks.some((m) => Math.abs(c.center.x - m.x) < 0.6 && Math.abs(c.center.z - m.z) < 0.6) && L.slideCrate(c, caseHome[i]));
    G.toast('A roadie wheels the cases back. Try again!');
  }, { once: false });
  const whistle = new THREE.Group();
  const wb = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.6, 1.2, 16), new THREE.MeshStandardMaterial({ color: 0x2a2a30, metalness: 0.6, roughness: 0.3 }));
  wb.position.y = 0.6;
  const wt = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.08, 8, 20), new THREE.MeshStandardMaterial({ color: 0xe8d040, emissive: 0x554400 }));
  wt.position.y = 1.3;
  wt.rotation.x = Math.PI / 2;
  whistle.add(wb, wt);
  whistle.position.set(-12, 0, 2);
  L.deco(whistle);
  L.animate(wt, 'spin', { axis: 'z', speed: 1.5 });
  L.enemy('bouncer0', { mesh: T.bouncer, path: [[-30, 0, 0], [-14, 0, 0], [-14, 0, 24]], period: 12, radius: 0.55, height: 2.0 });

  // ================================================================== B: the mosh pit
  L.zone(M('cp_B'), 5, 4, 'any', () => {
    G.bark('concert_k_05');
    setTimeout(() => G.bark('concert_e_04'), 4200);
    setTimeout(() => G.bark('concert_n_04'), 8200);
  });
  const hands = [
    ['HANDS_1', -3, -19.8, -27.4, 0],
    ['HANDS_2', 3, -28.6, -37.6, 3.5],
    ['HANDS_3', -3, -38.4, -47.4, 0],
  ];
  for (const [n, x, za, zb, ph] of hands) {
    const mesh = L.dyn(n);
    mesh.position.set(x, 1.5, za);
    L.moving([x - 1.8, 1.3, za - 1.4], [x + 1.8, 1.6, za + 1.4], [[x, 1.45, za], [x, 1.45, zb]], 7, { mesh, phase: ph });
  }
  for (const x of [-12, 0, 12]) {
    const sub = L.dyn('SUB_' + ([-12, 0, 12].indexOf(x) + 1));
    L.block([x - 1.7, 2.6, -55.4], [x + 1.7, 3.85, -52.2], { invisible: true, bounce: 13 });
    L.animate(sub, 'pulse', { amp: 0.08, speed: Math.PI * 4 });
  }
  L.block([-25.7, 2.6, -55.4], [-22.3, 3.85, -52.2], { invisible: true, bounce: 25 });
  L.animate(L.dyn('SUB_4'), 'pulse', { amp: 0.1, speed: Math.PI * 4 });
  L.collectible('photo1', A('photo1'), 'Front row');
  L.enemy('bouncer1', { mesh: T.bouncer, path: [[-18, 2.6, -52.6], [-5, 2.6, -52.6]], period: 6, radius: 0.55, height: 2.0 });
  L.enemy('bouncer2', { mesh: T.bouncer, path: [[5, 2.6, -52.6], [18, 2.6, -52.6]], period: 7, radius: 0.55, height: 2.0, phase: 2 });
  L.zone(M('cp_B2'), 6, 4, 'any', () => {
    G.bark('concert_k_06');
    setTimeout(() => G.bark('concert_k_07'), 3600);
    setTimeout(() => G.bark('concert_n_05'), 7400);
  });

  // ================================================================== C: the stage (timed light bridge)
  L.zone(M('cp_C'), 6, 4, 'any', () => {
    G.bark('concert_e_05');
    setTimeout(() => G.bark('concert_k_08'), 3000);
    setTimeout(() => G.bark('concert_n_06'), 7600);
    G.hint('Stand on a pedal: the light bridge holds for 8 seconds.');
  });
  L.button('pedal1', [5, 6.9, -67], 8, { size: 0.9, color: 0xff3a5a });
  L.button('pedal2', [5, 6.9, -83], 8, { size: 0.9, color: 0x9050ff });
  const bridgeMesh = L.dyn('LIGHT_BRIDGE');
  const bridge = L.block([-2, 5.7, -80.2], [2, 6.0, -69.8], { invisible: true });
  bridgeMesh.traverse((o) => o.isMesh && (o.material = o.material.clone(), (o.material.transparent = true)));
  let bridgeOn = 0, bridgeBark = false;
  G.onUpdate((dt, t) => {
    const on = L.active('pedal1') || L.active('pedal2');
    bridge.box.solid = on;
    bridgeOn += ((on ? 1 : 0) - bridgeOn) * Math.min(1, dt * 8);
    const left = Math.max(L.buttons.find((b) => b.id === 'pedal1').until, L.buttons.find((b) => b.id === 'pedal2').until) - t;
    const flick = on && left < 2 && Math.sin(t * 30) > 0 ? 0.4 : 1;
    bridgeMesh.traverse((o) => o.isMesh && (o.material.opacity = 0.08 + 0.8 * bridgeOn * flick));
    if (on && !bridgeBark) {
      bridgeBark = true;
      G.bark('concert_e_06');
    }
  });
  // drums: tom → bass drum → ride cymbal (photo 2); both cymbals spin
  const tom1 = M('tom_1');
  L.block([tom1.x - 1.6, tom1.y - 3.6, tom1.z - 1.6], [tom1.x + 1.6, tom1.y, tom1.z + 1.6], { invisible: true, shape: 'cyl', bounce: 15 });
  const tom2 = M('tom_2');
  L.block([tom2.x - 1.6, tom2.y - 3.6, tom2.z - 1.6], [tom2.x + 1.6, tom2.y, tom2.z + 1.6], { invisible: true, shape: 'cyl', bounce: 15 });
  L.block([-3.2, 15.35, -103.8], [3.2, 15.5, -100.2], { invisible: true, bounce: 18 });
  for (let k = 1; k <= 2; k++) {
    const c = M('cymbal_' + k);
    L.block([c.x - 2.8, c.y - 0.3, c.z - 2.8], [c.x + 2.8, c.y, c.z + 2.8], { invisible: true, shape: 'cyl', spin: k === 1 ? 0.9 : 0.6 });
    L.animate(L.dyn('CYMBAL_' + k), 'spin', { axis: 'y', speed: -(k === 1 ? 0.9 : 0.6) });
  }
  L.zone([-6, 9, -94], 3, 3, 'any', () => {
    G.bark('concert_k_09');
    setTimeout(() => G.bark('concert_na_03'), 3600);
  });
  L.collectible('photo2', A('photo2'), 'Drumsticks');

  // ================================================================== D: backstage + dressing room
  L.zone(M('cp_D'), 5, 4, 'any', () => {
    G.bark('concert_k_10');
    setTimeout(() => G.bark('concert_n_07'), 3600);
  });
  L.breakable('door', null, null, { mesh: L.dyn('BRK_door'), color: 0x222228 });
  L.zone(M('setlist'), 4, 4, 'any', () => {
    G.bark('concert_e_07');
    setTimeout(() => G.bark('concert_na_04'), 4400);
  });
  for (const k of [2, 5, 7]) L.hidden('star' + k, null, null, { mesh: L.dyn('HID_star' + k), solid: false, range: 9 });
  let starBark = false;
  G.onUpdate(() => {
    if (!starBark && L.hiddens.filter((h) => h.id.startsWith('star') && h.reveal > 0.8).length >= 3) {
      starBark = true;
      G.bark('concert_e_08');
    }
  });
  L.codeLock('locker', A('lock_locker'), '257', { title: 'Band locker', hint: 'code = starred songs', label: 'Try the locker' });
  L.door('locker', null, null, () => L.has('code:locker'), { mesh: L.dyn('LOCKER_door'), slide: [3.8, 0, 0], speed: 0.8 });
  const passMesh = L.dyn('PASS');
  passMesh.visible = false;
  L.onFlag('code:locker', () => {
    passMesh.visible = true;
    L.item('pass', [2, 6, -139.6], { mesh: passMesh, kind: 'pass', label: 'Take the pass' });
    G.bark('concert_n_08');
    setTimeout(() => G.bark('concert_k_11'), 3600);
  });
  L.socket('reader', M('reader'), 'pass', { label: 'Swipe the pass', snap: [12, 8.6, -146.3] });
  L.door('riggate', [14, 6, -146.6], [22, 15, -146.2], () => L.has('sock:reader'), { mesh: L.dyn('GATE_rig'), slide: [0, 9.2, 0], speed: 0.6 });
  const liftMesh = L.dyn('RIG_LIFT');
  L.moving([15.5, 5.8, -150], [20.5, 6.2, -146.4], [[18, 6.0, -148.2], [18, 6.0, -148.2], [18, 25.8, -148.2], [18, 25.8, -148.2]], 14, { mesh: liftMesh, active: () => L.has('sock:reader') });

  // ================================================================== E: the lighting rig
  L.zone(M('cp_E'), 4, 4, 'any', () => {
    G.bark('concert_e_09');
    setTimeout(() => G.bark('concert_n_09'), 3600);
    setTimeout(() => G.bark('concert_k_12'), 7000);
  });
  L.enemy('drone1', { mesh: T.drone, path: [[18, 26, -142], [18, 26, -120]], period: 8, radius: 0.6, height: 1.2, hop: 0.3 });
  L.enemy('drone2', { mesh: T.drone, path: [[11, 26, -110], [11, 26, -98]], period: 6, radius: 0.6, height: 1.2, hop: 0.3, phase: 1 });
  const zp = (n) => M(n).toArray();
  L.rail('zip1', [zp('zip1'), [15, 28.6, -114], [11, 28.2, -110.6]], { speed: 9, label: 'Grab the cable', color: 0x222222 });
  L.rail('zip2', [[11, 28.3, -96.6], [6, 28.6, -94.5], [0, 28.2, -91.2]], { speed: 9, label: 'Grab the cable', color: 0x222222 });
  L.moving([-4, 25.6, -82.5], [0, 26.0, -79.5], [[-2, 25.8, -82.4], [-2, 25.8, -82.4], [-2, 25.8, -76.4], [-2, 25.8, -76.4]], 8, { mesh: L.dyn('LIGHT_BAR') });
  L.hidden('rigplank', null, null, { mesh: L.dyn('HID_rigplank'), range: 12 });
  L.zone([14, 26, -102], 3, 3, 'eileen', () => G.bark('concert_e_10'));
  L.collectible('photo3', A('photo3'), 'Glow sticks');
  const mic = M('mic');
  L.rail('zipmic', [zp('zip_mic'), [0, 20, -68], [mic.x, 8.3, mic.z - 2.2]], { speed: 11, label: 'Zip to the mic', color: 0x222222 });
  L.zone(M('cp_E2'), 4, 4, 'any', () => G.bark('concert_k_13'));

  // ================================================================== F: the microphone
  const reel = L.dyn('REEL');
  L.animate(reel, 'spin', { axis: 'y', speed: 1.4 });
  L.animate(reel, 'bob', { amp: 0.4, speed: 1.8 });
  L.trigger([mic.x - 4, 5.5, mic.z - 4.5], [mic.x + 4, 9, mic.z + 2.5], 'both', () => {
    if (L.has('reel:concert')) return;
    G.bark('concert_e_11');
    setTimeout(() => G.bark('concert_n_10'), 2200);
    setTimeout(() => G.bark('concert_e_12'), 4200);
    setTimeout(() => G.bark('concert_k_14'), 6400);
    G.startQTE('qte:concert_sing', { type: 'mash', action: 'interact', label: 'Sing together!', duration: 5, target: 16 }, () => L.setFlag('reel:concert'));
  }, { once: false });
  L.zone([mic.x, 6, mic.z], 4, 3, 'any', () => !L.has('reel:concert') && G.hint('Both of you at the microphone!'));

  // confetti + sparkle shells once the reel is won
  const shells = [];
  const launch = (pos, color) => {
    const n = 70;
    const dirs = Array.from({ length: n }, (_, i) => {
      const y = 1 - (2 * (i + 0.5)) / n, r = Math.sqrt(1 - y * y), a = i * 2.39996;
      return new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r);
    });
    const pts = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)), new THREE.PointsMaterial({ color, size: 0.45, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    pts.frustumCulled = false;
    pts.position.copy(pos);
    L.deco(pts);
    shells.push({ pts, dirs, t: 0 });
  };
  let next = 0;
  G.onUpdate((dt, t) => {
    if (L.has('reel:concert')) {
      party = Math.min(1, party + dt * 0.5);
      if (t > next) {
        next = t + 0.35;
        const k = Math.floor(t * 9) % 4;
        launch(new THREE.Vector3(-20 + ((t * 17) % 40), 18 + (k % 2) * 6, -70 + ((t * 5) % 16)), [0xff3aa8, 0x30d8ff, 0xffd060, 0x9050ff][k]);
      }
    }
    for (let i = shells.length - 1; i >= 0; i--) {
      const s = shells[i];
      s.t += dt;
      const r = 7 * (1 - Math.exp(-s.t * 2.4));
      const a = s.pts.geometry.attributes.position;
      s.dirs.forEach((d, j) => a.setXYZ(j, d.x * r, d.y * r - s.t * s.t * 2.2, d.z * r));
      a.needsUpdate = true;
      s.pts.material.opacity = Math.max(0, 1 - s.t / 2);
      if (s.t > 2) {
        L.group.remove(s.pts);
        shells.splice(i, 1);
      }
    }
  });
  L.onFlag('reel:concert', async () => {
    const from = reel.position.clone();
    L.burst(from, 0xffe08a, 40, 6);
    await G.cutscene('cut:concert_outro', [
      { cam: { pos: [mic.x + 7, 9.5, mic.z + 6], look: [mic.x, 9, mic.z], dur: 0 } },
      {
        parallel: [
          { cam: { pos: [mic.x - 8, 11, mic.z + 14], look: [0, 6, -30], dur: 18, ease: 'sine' } },
          { steps: [{ line: 'concert_k_15' }, { line: 'concert_e_13' }, { line: 'concert_n_11' }, { line: 'concert_e_14' }, { line: 'concert_n_12' }, { line: 'concert_na_05' }] },
        ],
      },
      { fade: 'out', dur: 1.4 },
    ], { reel });
    G.chapterComplete();
  });
}
