// Chapter — "Player Two": their gaming nights. Tiny on a giant gaming desk, then downloaded into the PC.
// Map: tools/blender/pc.py (all spots are markers / dyn objects in the .glb).
//
// Route and solutions:
//  1 Desk B   Mousepad start (glitch bugs). Up the mouse's back, over the spinning scroll wheel, jump to the
//             energy can lying in front of it; Nico bonks the chip bag → USB stick (Nico carries it).
//             Photo 1: the chip mountain in the snack bowl (Eileen boosts off Nico onto the rim).
//  2 Bridge   Walk the headphones' headband over the cable gap to desk A.
//  3 Keyboard Ctrl+Alt+Del Sokoban: the loose ALT cap (3,4) west twice, then south twice → falls into the Alt
//             hole (5,2). The loose CTRL cap (2,6): south once, west four times, south twice (lands on ALT),
//             west twice → Ctrl hole (5,0). Someone stands on DEL → the PC wakes. ESC resets the caps.
//             Password: the sticky note on the monitor ends in a word only Eileen notices ("hamster ♥") →
//             jump on K L O P S I in order (the keys sink). Photo 2: on top of the game-case stack (boost).
//  4 Hub      Plug the USB stick into the hub → downloaded into Motherboard City.
//  5 City     Capacitor plaza (bugs; Eileen notices the digits 4 and 7 on two chips) → climb the capacitor
//             bank and the RAM skyscrapers → slide the cable from the top stick to the GPU.
//  6 GPU      The three fans blow upwards: ride fan 3 up to the 24-pin cable highway (fan 1 holds photo 3),
//             walk it to the PSU and drop through its lid.
//  7 PSU      Timed light bridges over the spark pit: the button on each ledge holds the bridge(s) for 8 s —
//             one holds, the other runs. Far ledge: flip the antivirus switch (the virus loses its shield,
//             the lift starts) → ride the lift out.
//  8 BIOS     Nico bonks the virus. Code = desk clock date 13.12 + chip digits 4, 7 = 131247 → the door opens.
//             Both step in → boot GAME_NIGHT.EXE → back on the desk, on the controller: Nico on A, Eileen on B,
//             mash together (QTE) → reel piece → outro.
import * as THREE from 'three';

export const chapter = {
  sky: { top: 0x07040f, bottom: 0x22103a, fog: 0x120a1e, sun: 0xb8a8ff },
  env: { fogNear: 70, fogFar: 300, sunDir: [10, 30, 16], sun: 1.0, hemi: 0.95, ground: 0x1a1024, exposure: 1.2, reflections: 0.7, shadow: 30 },
  camScale: 1.05,
};

const X0 = 400;

export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/pc.glb', import.meta.url).href, G.progress);
  const M = (n) => L.marker(n).pos;
  const A = (v) => [v.x, v.y, v.z];
  L.spawns.nico.copy(M('spawn_nico'));
  L.spawns.eileen.copy(M('spawn_eileen'));
  L.spawnYaw = L.marker('spawn_nico').yaw;
  L.killY = -20;
  const later = (ms, fn) => setTimeout(fn, ms);
  const seq = (ids, gap = 2700) => ids.forEach((id, i) => later(i * gap, () => G.bark(id)));
  const dummy = () => new THREE.Object3D();

  const bugT = L.dyn('EN_bug');
  const virusT = L.dyn('EN_virus');
  const lampT = L.dyn('CP_lamp');
  for (const o of [bugT, virusT, lampT]) o.visible = false;

  // ------------------------------------------------------------------ neon lights that follow you
  const spots = [
    [[72, 14, 10], 0xb080ff], [[86, 12, -8], 0xff70c0], [[36, 16, 4], 0xff60c0], [[-24, 12, 14], 0x8a60ff], [[-20, 22, -8], 0x60d0ff], [[18, 12, 22], 0x70ffa0],
    [[X0, 18, 36], 0x60ffd0], [[X0 + 32, 20, -9], 0xb070ff], [[X0 - 40, 14, -4], 0x70ff90], [[X0 - 10, 30, -20], 0x60c0ff], [[X0 + 20, 13, -42], 0x60a0ff], [[X0 + 34, 9, -4], 0xff4080],
  ];
  const lights = [0, 1, 2, 3].map(() => {
    const l = new THREE.PointLight(0xffffff, 700, 55, 1.5);
    L.deco(l);
    return l;
  });
  let lightT = 0;
  G.onUpdate((dt) => {
    lightT -= dt;
    if (lightT > 0) return;
    lightT = 0.4;
    const p = G.players.nico.pos.clone().add(G.players.eileen.pos).multiplyScalar(0.5);
    const near = spots.map((s) => [s, (s[0][0] - p.x) ** 2 + (s[0][2] - p.z) ** 2]).sort((a, b) => a[1] - b[1]);
    lights.forEach((l, i) => {
      l.position.set(...near[i][0][0]);
      l.color.setHex(near[i][0][1]);
    });
  });

  // ------------------------------------------------------------------ checkpoints: pixel-heart lanterns
  const cp = (id, m, size = 3) => {
    const pos = M(m);
    L.checkpoint(id, pos, size, { noLamp: true });
    const lamp = lampT.clone(true);
    lamp.visible = true;
    lamp.position.set(pos.x + size * 0.5, pos.y, pos.z);
    const mats = [];
    lamp.traverse((o) => {
      if (o.isMesh && o.material?.name?.includes('cp_flame')) {
        o.material = o.material.clone();
        mats.push(o.material);
      }
    });
    L.deco(lamp);
    L.onFlag('cp:' + id, () => {
      for (const f of mats) {
        f.color.setHex(0xff4a8a);
        f.emissive.setHex(0xff2a6a);
        f.emissiveIntensity = 3;
      }
    });
    return pos;
  };
  cp('start', 'cp_start');
  cp('keys', 'cp_keys');
  cp('deska', 'cp_desk_a');
  cp('city', 'cp_city');
  cp('gpu', 'cp_gpu');
  cp('psu', 'cp_psu', 2);
  cp('bios', 'cp_bios');

  // ------------------------------------------------------------------ the two monitors: canvas screens
  const screens = {};
  for (const n of ['L', 'R']) {
    const mk = L.marker('screen_' + n);
    const w = mk.data.w || 40, h = mk.data.h || 22;
    const cv = document.createElement('canvas');
    cv.width = 768;
    cv.height = Math.round(768 * h / w);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
    mesh.position.copy(mk.pos).add(new THREE.Vector3(Math.sin(mk.yaw) * 0.12, 0, Math.cos(mk.yaw) * 0.12));
    mesh.rotation.y = mk.yaw;
    L.deco(mesh);
    screens[n] = { cv, ctx: cv.getContext('2d'), tex, state: '' };
  }
  const drawL = (state, t) => {
    const s = screens.L, c = s.ctx, W = s.cv.width, H = s.cv.height;
    const g = c.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#120a26');
    g.addColorStop(1, '#2a1040');
    c.fillStyle = g;
    c.fillRect(0, 0, W, H);
    c.textAlign = 'center';
    c.fillStyle = '#d8c8ff';
    if (state === 'sleep') {
      c.globalAlpha = 0.5 + 0.5 * Math.sin(t * 2);
      c.font = 'bold 54px monospace';
      c.fillText('zzz', W / 2, H * 0.42);
      c.font = '30px monospace';
      c.fillText('press CTRL + ALT + DEL', W / 2, H * 0.62);
      c.globalAlpha = 1;
    } else if (state.startsWith('pw')) {
      const n = +state.slice(2);
      c.font = 'bold 44px monospace';
      c.fillText('WELCOME BACK', W / 2, H * 0.26);
      c.font = '30px monospace';
      c.fillText('password:', W / 2, H * 0.44);
      const word = 'KLOPSI';
      c.font = 'bold 64px monospace';
      c.fillStyle = '#ff7ad8';
      c.fillText(word.split('').map((ch, i) => (i < n ? ch : '_')).join(' '), W / 2, H * 0.64);
      c.fillStyle = '#9a8ac8';
      c.font = '24px monospace';
      c.fillText('hint: my favourite ______', W / 2, H * 0.84);
    } else if (state === 'usb') {
      c.font = 'bold 50px monospace';
      c.fillStyle = '#80ffd0';
      c.fillText('HELLO, PLAYER TWO ♥', W / 2, H * 0.36);
      c.fillStyle = '#d8c8ff';
      c.font = '32px monospace';
      c.fillText(Math.sin(t * 4) > 0 ? '> insert USB key_' : '> insert USB key', W / 2, H * 0.6);
    } else if (state === 'inside') {
      c.font = 'bold 48px monospace';
      c.fillText('DOWNLOADING PLAYERS…', W / 2, H * 0.4);
      c.fillStyle = '#ff7ad8';
      c.fillRect(W * 0.15, H * 0.55, W * 0.7 * ((t * 0.05) % 1), 26);
      c.strokeStyle = '#d8c8ff';
      c.strokeRect(W * 0.15, H * 0.55, W * 0.7, 26);
    } else if (state === 'boss') {
      c.font = 'bold 64px monospace';
      c.fillStyle = '#ff4a6a';
      c.fillText('FINAL BOSS', W / 2, H * 0.4);
      c.font = '34px monospace';
      c.fillStyle = '#d8c8ff';
      c.fillText('P1 on A · P2 on B', W / 2, H * 0.6);
    } else if (state === 'gg') {
      c.font = 'bold 90px monospace';
      c.fillStyle = '#80ffd0';
      c.fillText('G G', W / 2, H * 0.5);
      c.font = '30px monospace';
      c.fillStyle = '#d8c8ff';
      c.fillText('NEW HIGH SCORE: US', W / 2, H * 0.7);
    }
    s.tex.needsUpdate = true;
  };
  // right monitor: a little pixel-art co-op level (two pixel heroes, a castle, coins)
  const drawR = (t, boss) => {
    const s = screens.R, c = s.ctx, W = s.cv.width, H = s.cv.height;
    const px = Math.max(4, Math.round(W / 96));
    c.fillStyle = boss ? '#2a0818' : '#1a1440';
    c.fillRect(0, 0, W, H);
    for (let i = 0; i < 40; i++) {
      c.fillStyle = i % 3 ? '#ffffff' : '#ff9ad8';
      c.fillRect(((i * 97 + t * 8) % W) | 0, ((i * 53) % (H * 0.5)) | 0, px / 2, px / 2);
    }
    c.fillStyle = '#3a2a6a';
    for (let x = 0; x < W; x += px * 6) c.fillRect(x, H * 0.6 - ((x / px) % 5) * px, px * 6, H);
    c.fillStyle = '#5a3aa0';
    c.fillRect(0, H * 0.78, W, H);
    // castle
    c.fillStyle = '#2a1a4a';
    c.fillRect(W * 0.72, H * 0.38, px * 16, H * 0.4);
    for (let k = 0; k < 4; k++) c.fillRect(W * 0.72 + k * px * 5, H * 0.34, px * 3, px * 3);
    // two heroes (tall one with spiky hair, small one with long hair), walking
    const bob = Math.round(Math.sin(t * 6) * px * 0.5);
    const hero = (x, tall, hair) => {
      const y = H * 0.78 - (tall ? 9 : 8) * px + bob;
      c.fillStyle = '#f0c8a0';
      c.fillRect(x + px, y, px * 3, px * 3);
      c.fillStyle = hair;
      c.fillRect(x, y - px, px * 5, px * 2);
      if (tall) for (let k = 0; k < 3; k++) c.fillRect(x + k * px * 2, y - px * 2, px, px);
      else c.fillRect(x, y, px, px * 5);
      c.fillStyle = '#1a1a1e';
      c.fillRect(x + px, y + px * 3, px * 3, px * (tall ? 4 : 3));
      c.fillRect(x + px, y + px * (tall ? 7 : 6), px, px * 2);
      c.fillRect(x + px * 3, y + px * (tall ? 7 : 6), px, px * 2);
    };
    const hx = (W * 0.1 + (t * 30) % (W * 0.5)) | 0;
    hero(hx, true, '#2a1a2a');
    hero(hx + px * 8, false, '#0a0a10');
    c.fillStyle = '#ff4a8a';
    c.fillRect(hx + px * 6, H * 0.78 - px * 14 + bob, px * 2, px * 2);
    // coins
    c.fillStyle = '#ffd040';
    for (let k = 0; k < 5; k++) if (Math.sin(t * 3 + k) > -0.6) c.fillRect(W * 0.2 + k * W * 0.1, H * 0.5, px * 2, px * 2);
    c.fillStyle = '#ffffff';
    c.font = `bold ${px * 4}px monospace`;
    c.textAlign = 'left';
    c.fillText(boss ? 'P1 ♥ P2   LAST LEVEL' : 'P1 ♥ P2   1-1', px * 2, px * 6);
    s.tex.needsUpdate = true;
  };
  let scrT = 0;
  G.onUpdate((dt, t) => {
    scrT -= dt;
    if (scrT > 0) return;
    scrT = 0.12;
    let st = 'sleep';
    if (L.has('cad')) {
      const n = [0, 1, 2, 3, 4, 5].filter((i) => L.has('pw:' + i)).length;
      st = n >= 6 ? 'usb' : 'pw' + n;
    }
    if (L.has('sock:hub')) st = 'inside';
    if (L.has('boot')) st = 'boss';
    if (L.has('reel:pc')) st = 'gg';
    drawL(st, t);
    drawR(t, L.has('boot'));
  });

  // ------------------------------------------------------------------ intro
  G.onStart(async () => {
    await G.cutscene('cut:pc_intro', [
      { cam: { pos: [96, 3, 28], look: [84, 1.4, 22.5], dur: 0 } },
      { fade: 'in', dur: 1.0 },
      { parallel: [{ cam: { pos: [60, 26, 40], look: [0, 12, -10], dur: 11, ease: 'sine' } }, { steps: [{ line: 'pc_k_01' }, { line: 'pc_e_01' }, { line: 'pc_n_01' }, { line: 'pc_e_02' }] }] },
      { parallel: [{ cam: { pos: [92, 4, 30], look: [84, 1.6, 22.5], dur: 7, ease: 'inOut' } }, { steps: [{ line: 'pc_n_02' }, { line: 'pc_k_02' }, { line: 'pc_na_01' }] }] },
    ]);
    G.hint('Up the mouse, across the scroll wheel, onto the can: the USB stick is in the chip bag.');
  });

  // ================================================================== 1 DESK B
  L.enemy('bug1', { mesh: bugT, path: [[58, 0.4, 24], [92, 0.4, 24]], period: 10, radius: 0.8, height: 1.2, hop: 0.1, color: 0x9a40ff });
  L.enemy('bug2', { mesh: bugT, path: [[90, 0.4, 2], [90, 0.4, 20], [56, 0.4, 20], [56, 0.4, 2]], loop: true, period: 22, radius: 0.8, height: 1.2, hop: 0.1, color: 0x9a40ff });
  L.zone(M('spawn_nico'), 12, 4, 'any', () => later(4000, () => G.bark('pc_k_04')));
  // the scroll wheel: a spinning roller on the mouse (pushes you back towards the palm rest)
  const sc = M('scroll');
  const wheel = L.dyn('SCROLL');
  L.block([sc.x - 0.45, sc.y - 0.5, sc.z - 0.95], [sc.x + 0.45, sc.y + 0.95, sc.z + 0.95], { invisible: true, conv: [0, 2.5] });
  G.onUpdate((dt) => (wheel.rotation.x -= dt * 4));
  L.zone(sc, 6, 5, 'any', () => seq(['pc_k_03', 'pc_n_03', 'pc_e_03']));
  // chip bag → USB stick
  const usbMesh = L.dyn('ITEM_usb');
  usbMesh.visible = false;
  L.breakable('chips', null, null, { mesh: L.dyn('BRK_chips'), color: 0xd02a3a });
  L.onFlag('brk:chips', () => {
    usbMesh.visible = true;
    L.item('usb', M('usb'), { mesh: usbMesh, kind: 'usb', who: 'nico', label: 'Take the USB stick' });
    G.bark('pc_n_04');
  });
  L.collectible('photo1', M('photo1'), 'Photo: snacks at 4 a.m.');
  L.zone([86, 0, 4], 10, 4, 'eileen', () => G.bark('pc_e_04'));
  // the cable gap
  L.zone(M('arch_b'), 5, 6, 'any', () => seq(['pc_k_05', 'pc_n_05']));

  // ================================================================== 3 KEYBOARD: Ctrl+Alt+Del, then the password
  const K0 = [-41.0, 7.0], P = 2.2;
  const kxz = (r, c) => [K0[0] + c * P, K0[1] + r * P];
  const crates = ['alt', 'ctl'].map((n) => {
    const p = M('loose_' + n);
    const c = L.crate(n, [p.x - 1.0, 2.6, p.z - 1.0], [p.x + 1.0, 3.6, p.z + 1.0], { mesh: L.dyn('LOOSE_' + n), step: P });
    c.home = c.center.clone();
    return c;
  });
  const holes = ['hole_5_0', 'hole_5_2'].map((n) => M(n));
  const filled = (h) => crates.some((c) => c.t >= 1 && Math.abs(c.center.x - h.x) < 0.3 && Math.abs(c.center.z - h.z) < 0.3 && c.center.y < 2.7);
  const onKey = (p, k, r = 1.05) => Math.abs(p.pos.x - k.x) < r && Math.abs(p.pos.z - k.z) < r && p.pos.y > k.y - 0.6 && p.pos.y < k.y + 0.4;
  const del = M('key_DEL'), esc = M('key_ESC');
  L.zone(M('cp_keys'), 6, 4, 'any', () => {
    seq(['pc_k_06', 'pc_n_06', 'pc_e_05']);
    G.hint('Ctrl+Alt+Del: Nico pushes the loose purple keycaps into the two empty slots (bottom left). Then someone stands on DEL.');
  });
  L.trigger([esc.x - 1, esc.y - 0.6, esc.z - 1], [esc.x + 1, esc.y + 1.5, esc.z + 1], 'any', () => {
    let moved = false;
    for (const c of crates) if (c.center.distanceTo(c.home) > 0.1 && !L.has('cad')) { L.slideCrate(c, c.home); moved = true; }
    if (moved) G.bark('pc_k_07');
  }, { once: false });
  let holeBark = 0;
  G.onUpdate(() => {
    const n = holes.filter(filled).length;
    if (n > holeBark) {
      holeBark = n;
      if (n === 2) G.bark('pc_k_08');
    }
    if (!L.has('cad') && n === 2 && Object.values(G.players).some((p) => onKey(p, del))) {
      L.setFlag('cad');
    }
  });
  L.onFlag('cad', () => {
    G.toast('💻 The PC wakes up', 2.5);
    later(1200, () => seq(['pc_k_09']));
    G.hint('Eileen: hold Notice near the sticky note on the left monitor.');
  });
  L.hidden('pw', null, null, { mesh: L.dyn('HIDE_pw'), solid: false, range: 22 });
  L.zone([-12, 0, -15], 9, 6, 'eileen', () => {
    if (!L.has('cad')) return;
    later(3000, () => seq(['pc_e_06', 'pc_k_10', 'pc_n_07', 'pc_e_07']));
  }, { once: true });
  // the password keys: they sink under your feet; K L O P S I in order
  const word = 'KLOPSI';
  const keys = word.split('').map((ch) => {
    const mesh = L.dyn('KEY_' + ch);
    const kp = M('key_' + ch);
    const b = L.block([kp.x - 1.0, 1.6, kp.z - 1.0], [kp.x + 1.0, 2.6, kp.z + 1.0], { mesh });
    return { ch, mesh, b, top: M('key_' + ch), y0: mesh.position.y, c0: b.box.min.clone().add(b.box.max).multiplyScalar(0.5), dip: 0, was: false };
  });
  G.onUpdate((dt) => {
    for (const k of keys) {
      const on = Object.values(G.players).some((p) => onKey(p, k.top, 1.0));
      k.dip += ((on ? 0.38 : 0) - k.dip) * Math.min(1, dt * 14);
      k.mesh.position.y = k.y0 - k.dip;
      k.b.box.moveTo(k.c0.x, k.c0.y - k.dip, k.c0.z);
      if (on && !k.was && L.has('cad')) {
        const idx = [0, 1, 2, 3, 4, 5].filter((i) => L.has('pw:' + i)).length;
        if (idx < 6 && word[idx] === k.ch) {
          L.setFlag('pw:' + idx);
          G.toast(`⌨ ${word.slice(0, idx + 1)}`, 1.4);
          L.burst(k.top.clone().add(new THREE.Vector3(0, 0.4, 0)), 0xff7ad8, 10, 3);
        } else if (idx < 6 && !word.slice(0, idx).includes(k.ch)) G.toast('✗ wrong key', 1.2);
      }
      k.was = on;
    }
    if (!L.has('pw') && [0, 1, 2, 3, 4, 5].every((i) => L.has('pw:' + i))) L.setFlag('pw');
  });
  L.onFlag('pw', () => {
    G.bark('pc_k_11');
    G.hint('Nico: plug the USB stick into the hub next to the monitors.');
  });
  L.collectible('photo2', M('photo2'), 'Photo: our first co-op win');
  // the USB hub: only accepts the stick once the PC is unlocked
  const hub = L.socket('hub', M('hub'), 'locked', { label: 'Plug in the USB stick', snap: [M('hub').x, 2.6, M('hub').z - 0.6] });
  G.onUpdate(() => (hub.accepts = L.has('pw') ? 'usb' : 'locked'));
  const ar = [M('arrive_nico'), M('arrive_eileen')];
  L.onFlag('sock:hub', async () => {
    await G.cutscene('cut:pc_download', [
      { cam: { pos: [14, 9, 4], look: [5, 3, -12], dur: 0 } },
      { parallel: [{ cam: { pos: [8, 5, -2], look: [5, 2.4, -11], dur: 4.5, ease: 'in' } }, { steps: [{ line: 'pc_n_08' }, { line: 'pc_e_08' }] }] },
      { fade: 'out', dur: 0.5 },
      { move: { actor: 'nico', to: A(ar[0]), dur: 0 } },
      { move: { actor: 'eileen', to: A(ar[1]), dur: 0 } },
      { face: { actor: 'nico', target: [X0, -10], dur: 0 } },
      { face: { actor: 'eileen', target: [X0, -10], dur: 0 } },
      { call: () => L.setFlag('cp:city') },
      { cam: { pos: [X0 + 6, 30, 70], look: [X0, 6, 0], dur: 0 } },
      { fade: 'in', dur: 0.8 },
      { parallel: [{ cam: { pos: [X0 - 10, 10, 56], look: [X0 + 10, 10, 0], dur: 10, ease: 'sine' } }, { steps: [{ line: 'pc_k_12' }, { line: 'pc_e_09' }, { line: 'pc_n_09' }, { line: 'pc_e_10' }] }] },
    ]);
    for (const [w, i] of [['nico', 0], ['eileen', 1]]) {
      const p = G.players[w];
      if (p.pos.x < 300) {
        p.body.pos.copy(ar[i]).add(new THREE.Vector3(0, 0.1, 0));
        p.body.vel.set(0, 0, 0);
      }
    }
    G.hint('Climb the capacitors and the RAM towers. The top one has a cable you can slide down (Interact).');
  });

  // ================================================================== 5 MOTHERBOARD CITY
  const bp = M('bugs_plaza');
  L.enemy('bug3', { mesh: bugT, path: [[bp.x - 14, 0, bp.z], [bp.x + 14, 0, bp.z]], period: 9, radius: 0.8, height: 1.2, hop: 0.1, color: 0x9a40ff });
  L.enemy('bug4', { mesh: bugT, path: [[bp.x - 4, 0, bp.z + 10], [bp.x - 4, 0, bp.z - 12]], period: 7, radius: 0.8, height: 1.2, hop: 0.1, color: 0x9a40ff });
  L.enemy('bug5', { mesh: bugT, path: [[X0 + 14, 0, 18], [X0 + 14, 0, -20]], period: 8, phase: 2, radius: 0.8, height: 1.2, hop: 0.1, color: 0x9a40ff });
  L.hidden('d1', null, null, { mesh: L.dyn('HIDE_d1'), solid: false, range: 10 });
  L.hidden('d2', null, null, { mesh: L.dyn('HIDE_d2'), solid: false, range: 10 });
  L.zone(M('digit1'), 7, 4, 'eileen', () => seq(['pc_e_11', 'pc_na_03']));
  L.zone([X0 + 18, 0, -2], 6, 8, 'any', () => G.bark('pc_k_13'));
  const rt = M('ram_top'), re = M('ram_zip_end');
  L.rail('ramzip', [[rt.x, rt.y + 1.95, rt.z], [X0 + 20, 15.5, 16], [X0 - 8, 13.5, 15], [X0 - 22, 10.0, 6], [re.x + 2, re.y + 2.4, re.z + 6]], { speed: 12, label: 'Slide down the cable', color: 0x1a1a22 });

  // ================================================================== 6 GPU fans → the cable highway
  for (let i = 1; i <= 3; i++) {
    const f = M('gpu_fan' + i);
    L.animate(L.dyn('GPU_fan' + i), 'spin', { axis: 'y', speed: 9 + i });
    L.fan([f.x - 3.8, f.y - 0.2, f.z - 3.8], [f.x + 3.8, 28.5, f.z + 3.8], 38, { particles: 0x90ffb0 });
  }
  L.animate(L.dyn('COOLER_fan'), 'spin', { axis: 'z', speed: 5 });
  L.zone(M('gpu_top'), 8, 4, 'any', () => {
    seq(['pc_k_14', 'pc_n_10']);
    G.hint('Stand over a fan: the wind carries you up. Drift from the third fan onto the cable highway.');
  });
  L.collectible('photo3', M('photo3'), 'Photo: the night we built the PC');
  const hw = M('highway');
  L.enemy('bug6', { mesh: bugT, path: [[hw.x, hw.y, hw.z - 6], [hw.x, hw.y, hw.z - 24]], period: 8, radius: 0.8, height: 1.2, hop: 0.1, color: 0x9a40ff });

  // ================================================================== 7 PSU core: timed light bridges
  L.zone(M('cp_psu'), 5, 4, 'any', () => {
    seq(['pc_k_15', 'pc_e_12']);
    G.hint('Each glowing button holds a light bridge for 8 seconds: one holds, the other runs.');
  });
  const btnMesh = (color) => {
    const g = new THREE.Group();
    const dark = new THREE.MeshStandardMaterial({ color: 0x1a1a22, metalness: 0.7, roughness: 0.35 });
    const glow = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.4, roughness: 0.3 });
    const base = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.3, 0.22, 8), dark);
    base.position.y = 0.11;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.07, 6, 24), glow);
    ring.rotation.x = Math.PI / 2;
    ring.position.y = 0.24;
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.82, 0.18, 24), glow);
    cap.position.y = 0.3;
    const bolt = new THREE.Shape([[-0.12, 0.45], [0.22, 0.05], [0.04, 0.05], [0.14, -0.45], [-0.22, -0.02], [-0.04, -0.02]].map(([x, y]) => new THREE.Vector2(x, y)));
    const bm = new THREE.Mesh(new THREE.ExtrudeGeometry(bolt, { depth: 0.06, bevelEnabled: false }), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    bm.rotation.x = -Math.PI / 2;
    bm.position.y = 0.4;
    g.add(base, ring, cap, bm);
    g.traverse((o) => o.isMesh && (o.castShadow = o.receiveShadow = true));
    return g;
  };
  for (const n of ['7', '22', '37']) {
    const p = M('psu_btn_' + n);
    const m = btnMesh(0x40b0ff);
    m.position.copy(p);
    L.deco(m);
    L.button('psu' + n, p, 8, { mesh: m, size: 1.0 });
  }
  const bridges = [1, 2].map((i) => {
    const mesh = L.dyn('BRIDGE' + i);
    const c = M('bridge' + i);
    const b = L.block([c.x - 5.2, 7.7, c.z - 2], [c.x + 5.2, 8.0, c.z + 2], { mesh });
    return { mesh, b, on: i === 1 ? () => L.active('psu7') || L.active('psu22') : () => L.active('psu22') || L.active('psu37') };
  });
  G.onUpdate((dt, t) => {
    for (const br of bridges) {
      const on = br.on();
      br.b.box.solid = on;
      br.mesh.visible = on && Math.sin(t * 40) > -0.85;
    }
  });
  // sparks arcing between the pit capacitors (pure decoration)
  const sparkMat = new THREE.LineBasicMaterial({ color: 0x9ad8ff, transparent: true, opacity: 0.9 });
  const sparkGeo = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(3 * 12), 3));
  const spark = new THREE.Line(sparkGeo, sparkMat);
  spark.frustumCulled = false;
  L.deco(spark);
  const caps = [[X0 + 12, -52], [X0 + 16, -30], [X0 + 28, -54], [X0 + 31, -30]];
  G.onUpdate((dt, t) => {
    const k = Math.floor(t * 3) % 4;
    const a = caps[k], b = caps[(k + 1) % 4];
    const pos = sparkGeo.attributes.position;
    for (let i = 0; i < 12; i++) {
      const u = i / 11;
      const j = Math.sin(t * 50 + i * 7) * (i % 11 ? 0.8 : 0);
      pos.setXYZ(i, a[0] + (b[0] - a[0]) * u + j, 13 + Math.sin(u * Math.PI) * 2 + Math.cos(t * 40 + i) * 0.5, a[1] + (b[1] - a[1]) * u + j);
    }
    pos.needsUpdate = true;
    spark.visible = Math.sin(t * 13) > -0.2;
  });
  // the antivirus switch (far ledge): drops the virus shield and starts the lift
  const lever = new THREE.Group();
  {
    const dark = new THREE.MeshStandardMaterial({ color: 0x22222a, metalness: 0.7, roughness: 0.35 });
    const red = new THREE.MeshStandardMaterial({ color: 0xff3050, emissive: 0x801020, roughness: 0.3 });
    const base = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.9, 1.0), dark);
    base.position.y = 0.45;
    const plate = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.1, 0.7), new THREE.MeshStandardMaterial({ color: 0xffd040, emissive: 0x403000 }));
    plate.position.set(0, 0.92, 0);
    const stick = new THREE.Group();
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.2, 8), new THREE.MeshStandardMaterial({ color: 0xc8ccd4, metalness: 1, roughness: 0.2 }));
    rod.position.y = 0.6;
    const grip = new THREE.Mesh(new THREE.CapsuleGeometry(0.14, 0.3, 4, 8), red);
    grip.position.y = 1.25;
    stick.add(rod, grip);
    stick.position.y = 0.9;
    stick.rotation.z = 0.6;
    lever.add(base, plate, stick);
    lever.traverse((o) => o.isMesh && (o.castShadow = true));
    lever.position.copy(M('lever_av'));
    L.deco(lever);
    lever.userData.stick = stick;
  }
  L.lever('av', M('lever_av'), { mesh: lever, handle: lever.userData.stick, label: 'Flip the antivirus switch', range: 2.0 });
  L.zone(M('lever_av'), 4, 4, 'any', () => G.bark('pc_k_16'));
  const lo = M('lift_lo'), hi = M('lift_hi');
  L.moving([lo.x - 2.5, 7.6, lo.z - 2.5], [lo.x + 2.5, 8.0, lo.z + 2.5], [[lo.x, 7.8, lo.z], [hi.x, hi.y + 0.0, hi.z]], 9, { mesh: L.dyn('PSU_lift'), active: () => L.has('lever:av') });

  // ================================================================== 8 the virus and the BIOS
  const vp = M('virus');
  const virus = L.enemy('virus', { mesh: virusT, path: [[vp.x - 7, 0, vp.z - 3], [vp.x + 7, 0, vp.z - 3], [vp.x + 7, 0, vp.z + 4], [vp.x - 7, 0, vp.z + 4]], loop: true, period: 12, radius: 2.7, height: 5.0, stomp: false, bonk: false, wobble: 0.4, color: 0xff2040 });
  const shields = [];
  virus.mesh.traverse((o) => o.isMesh && o.material?.name?.includes('virus_shield') && shields.push(o));
  L.zone([vp.x, 0, vp.z], 12, 6, 'any', () => {
    if (!L.has('lever:av')) G.bark('pc_k_17');
  });
  L.onFlag('lever:av', () => {
    virus.bonk = true;
    for (const s of shields) s.visible = false;
    G.toast('🛡 Virus shield down', 2);
  });
  L.onFlag('en:virus', () => {
    G.bark('pc_n_12');
    L.codeLock('bios', M('bios_lock'), '131247', { title: 'BIOS SETUP · password', hint: 'A date and two little numbers…', label: 'Enter the BIOS code', range: 3.0 });
    later(2500, () => seq(['pc_k_18', 'pc_e_13', 'pc_na_04']));
  });
  L.door('bios', null, null, () => L.has('code:bios'), { mesh: L.dyn('BIOS_door'), slide: [0, 6.2, 0], speed: 0.6 });
  const bin = M('bios_in');
  const inBios = (p) => Math.abs(p.pos.x - bin.x) < 6 && p.pos.z > -21 && p.pos.z < -9 && p.pos.y < 3;
  G.onUpdate(() => {
    if (L.has('code:bios') && !L.has('boot') && inBios(G.players.nico) && inBios(G.players.eileen)) L.setFlag('boot');
  });
  L.onFlag('code:bios', () => G.bark('pc_k_19'));

  // ================================================================== 9 the final level on the controller
  const ctl = M('controller');
  const bA = M('btn_A'), bB = M('btn_B');
  L.animate(L.dyn('BTN_A'), 'pulse', { speed: 4, amp: 0.06 });
  L.animate(L.dyn('BTN_B'), 'pulse', { speed: 4, amp: 0.06, phase: 1.5 });
  L.onFlag('boot', async () => {
    await G.cutscene('cut:pc_boot', [
      { cam: { pos: [X0 + 34, 4, -12], look: [X0 + 34, 4, -20], dur: 0 } },
      { parallel: [{ cam: { pos: [X0 + 34, 3.4, -17], look: [X0 + 34, 4, -20], dur: 3, ease: 'in' } }, { steps: [{ wait: 0.5 }] }] },
      { fade: 'out', dur: 0.5 },
      { move: { actor: 'nico', to: [bA.x, bA.y, bA.z], dur: 0 } },
      { move: { actor: 'eileen', to: [bB.x, bB.y, bB.z], dur: 0 } },
      { call: () => L.setFlag('cp:final') },
      { cam: { pos: [ctl.x + 6, 10, ctl.z + 14], look: [ctl.x, 3, ctl.z], dur: 0 } },
      { fade: 'in', dur: 0.8 },
      { parallel: [{ cam: { pos: [ctl.x - 8, 14, ctl.z + 16], look: [-8, 18, -22], dur: 7, ease: 'sine' } }, { steps: [{ line: 'pc_k_20' }, { line: 'pc_e_14' }, { line: 'pc_n_13' }] }] },
    ]);
    for (const [w, b] of [['nico', bA], ['eileen', bB]]) {
      const p = G.players[w];
      if (p.pos.x > 300) {
        p.body.pos.set(b.x, b.y + 0.2, b.z);
        p.body.vel.set(0, 0, 0);
      }
    }
    G.hint('Both stand on a glowing button (A and B) — then mash together!');
  });
  L.checkpoint('final', [ctl.x, ctl.y, ctl.z + 2], 3, { noLamp: true });
  const onBtn = (p, b) => Math.hypot(p.pos.x - b.x, p.pos.z - b.z) < 0.9 && Math.abs(p.pos.y - b.y) < 0.6;
  G.onUpdate(() => {
    if (!L.has('boot') || L.has('reel:pc')) return;
    const n = G.players.nico, e = G.players.eileen;
    if ((onBtn(n, bA) && onBtn(e, bB)) || (onBtn(n, bB) && onBtn(e, bA))) {
      G.startQTE('qte:pc_boss', { type: 'mash', action: 'interact', label: 'Beat the final boss — together!', duration: 6, target: 18 }, () => L.setFlag('reel:pc'));
    }
  });

  const reel = L.dyn('REEL');
  reel.visible = false;
  const reelLight = new THREE.PointLight(0xffd78a, 0, 16, 1.5);
  L.deco(reelLight);
  L.onFlag('reel:pc', async () => {
    reel.visible = true;
    reel.position.set(ctl.x, ctl.y + 6, ctl.z - 2);
    reelLight.position.copy(reel.position);
    reelLight.intensity = 300;
    L.burst(reel.position.clone(), 0xffe08a, 40, 6);
    await G.cutscene('cut:pc_outro', [
      { cam: { pos: [ctl.x + 10, 9, ctl.z + 10], look: [ctl.x, 7, ctl.z - 2], dur: 0 } },
      { parallel: [{ cam: { orbit: 'reel', radius: 9, height: 1.5, lookHeight: -0.5, angleFrom: 20, angleTo: 110, dur: 16 } }, { steps: [{ line: 'pc_k_21' }, { line: 'pc_n_14' }, { line: 'pc_e_15' }] }] },
      { parallel: [{ cam: { pos: [ctl.x - 6, 22, ctl.z + 26], look: [-10, 18, -22], dur: 9, ease: 'sine' } }, { steps: [{ line: 'pc_n_15' }, { line: 'pc_e_16' }, { line: 'pc_na_05' }] }] },
      { fade: 'out', dur: 1.4 },
    ], { reel });
    G.chapterComplete();
  });
  G.onUpdate((dt, t) => {
    if (!reel.visible) return;
    reel.rotation.y = t * 1.2;
    reel.position.y = ctl.y + 6 + Math.sin(t * 2) * 0.25;
  });
}
