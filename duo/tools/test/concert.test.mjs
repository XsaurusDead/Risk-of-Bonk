// Scripted playthrough of chapter 8 (concert) with real movement physics.  node duo/tools/test/concert.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('concert');
const r = await page.evaluate(() => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const yaw = (a) => { g.local.yaw = a; };
  const waitFor = (fn, max = 20) => { for (let t = 0; t < max; t += 1 / 30) { if (fn()) return true; B.sim(1 / 30); } return false; };
  const mover = (name) => L.movers.find((m) => m.mesh?.name === name);
  const onTopOf = (name) => g.local.body.ground === mover(name)?.box;
  const hop = (p) => { B.walk(p, { maxSec: 2, tol: 3.0 }); B.jumpTo(p); B.walk(p, { maxSec: 1.2, tol: 0.3 }); return B.pos(); };
  const W = (p, s = 4) => B.walk(p, { tol: 0.1, maxSec: s });
  const M = (n) => L.marker(n).pos.toArray();

  // ---------------------------------------------------------------- A: flight cases on the UV marks
  B.as('eileen'); B.tp([0, 0, -1]); B.sim(0.8, { down: ['ability'] }); out.A_marks = L.hiddens.filter((h) => h.id.startsWith('mark')).map((h) => h.reveal > 0.8);
  B.tp([-20, 0, 30]);
  B.as('nico'); B.tp([-1.5, 0, 1]);
  W([-1.5, 0, -1.2]); yaw(Math.PI); B.bonk(); B.sim(0.4);
  W([-1.5, 0, -4.2]); yaw(Math.PI); B.bonk(); B.sim(0.4);
  W([0.5, 0, -6]); W([0.3, 0, -9]); yaw(-Math.PI / 2); B.bonk(); B.sim(0.4);
  out.A_case1 = L.crates[0].center.toArray().map((v) => +v.toFixed(2));
  W([-0.6, 0, -7.5]); W([-0.6, 0, -0.3]); W([1.5, 0, -0.3]); W([1.5, 0, -1.2]); yaw(Math.PI); B.bonk(); B.sim(0.4);
  W([1.5, 0, -4.2]); yaw(Math.PI); B.bonk(); B.sim(0.4);
  W([-0.5, 0, -6]); W([-0.3, 0, -9]); yaw(Math.PI / 2); B.bonk(); B.sim(0.4);
  out.A_case2 = L.crates[1].center.toArray().map((v) => +v.toFixed(2));
  B.sim(4); out.A_door = B.flag('door:roller');
  B.walk([0, 0, -16], { maxSec: 4 }); out.A_through = B.pos();

  // ---------------------------------------------------------------- B: crowd-surf hands, subwoofer
  const H = [mover('HANDS_1'), mover('HANDS_2'), mover('HANDS_3')];
  B.tp([-3, 0, -17.6]); B.sim(0.2);
  waitFor(() => H[0].box.cz > -20.0);
  B.jumpTo([-3, 1.6, -19.8]); out.B_h1 = onTopOf('HANDS_1');
  waitFor(() => H[0].box.cz < -27.2, 10); B.jumpTo([2.4, 1.6, -28.4]); out.B_h2 = onTopOf('HANDS_2');
  waitFor(() => H[1].box.cz < -37.4, 10); B.jumpTo([-2.4, 1.6, -38.4]); out.B_h3 = onTopOf('HANDS_3');
  waitFor(() => H[2].box.cz < -47.2, 10); B.jumpTo([-2.0, 2.6, -51.5]); out.B_barricade = B.pos();
  L.setFlag('en:bouncer1'); L.setFlag('en:bouncer2');
  B.walk([0, 2.6, -51.6], { maxSec: 2 }); B.jumpTo([0, 3.85, -53.8]);
  for (let i = 0; i < 80; i++) { B.face([0, 0, -60]); B.sim(1 / 60, { move: { x: 0, y: i > 10 ? 1 : 0 } }); }
  B.walk([0, 6, -59], { maxSec: 2 }); out.B_stage = B.pos();
  // photo 1 (eileen): far-left sub → speaker stack
  B.as('eileen'); B.tp([-21, 2.6, -51.5]); B.jumpTo([-24, 3.85, -53.8]);
  for (let i = 0; i < 150; i++) { B.face([-30, 0, -53.5]); B.sim(1 / 60, { move: { x: 0, y: i > 15 ? 1 : 0 } }); }
  B.walk([-30, 15.2, -53.5], { maxSec: 1 }); B.sim(0.3); out.B_photo1 = B.flag('col:photo1'); out.B_stack = B.pos();

  // ---------------------------------------------------------------- C: pedals + light bridge
  B.as('nico'); B.tp([5, 6, -64.5]); B.jumpTo([5, 6.9, -67], { double: false }); B.sim(0.2); out.C_pedal1 = L.active('pedal1');
  B.as('eileen'); B.tp([0, 6, -68.5]); B.walk([0, 6, -82], { maxSec: 4 }); out.C_eileenCross = B.pos();
  B.tp([5, 6.9, -83]); B.sim(0.3); out.C_pedal2 = L.active('pedal2');
  B.as('nico'); B.tp([0, 6, -68.5]); B.walk([0, 6, -86], { maxSec: 4 }); out.C_nicoCross = B.pos();
  // photo 2: riser stairs → boost onto tom 1 → bass drum → ride cymbal
  B.tp([-6, 6, -91.5]); for (const p of [[-6, 7, -93.0], [-6, 8, -93.8], [-6, 9, -94.6], [-5.5, 9, -96.2]]) B.jumpTo(p, { double: false });
  out.C_riser = B.pos();
  const n = B.pos();
  B.as('eileen'); B.tp([n[0], n[1] + 1.9, n[2]]); B.sim(0.4); out.C_onHead = g.local.body.ground?.tag;
  B.jumpTo([-5.5, 12.6, -98.5], { doubleAt: 0.45 });
  let top = 0; for (let i = 0; i < 120; i++) { B.face([0, 0, -102]); B.sim(1 / 60, { move: { x: 0, y: 1 } }); top = Math.max(top, B.pos()[1]); if (g.local.body.grounded && B.pos()[1] > 15) break; }
  out.C_bass = B.pos(); out.C_top1 = top;
  top = 0; for (let i = 0; i < 160; i++) { B.face([-2, 0, -106]); B.sim(1 / 60, { move: { x: 0, y: B.pos()[1] > 19 ? 1 : 0.15 } }); top = Math.max(top, B.pos()[1]); }
  B.sim(0.5); out.C_cymbal = B.pos(); out.C_photo2 = B.flag('col:photo2');

  // ---------------------------------------------------------------- D: backstage escape room
  B.as('nico'); B.tp([17, 6, -108]); B.walk([17, 6, -118], { maxSec: 4 }); out.D_backstage = B.pos();
  B.walk([7.2, 6, -124], { maxSec: 4, tol: 0.1 }); yaw(-Math.PI / 2); B.bonk(); out.D_door = B.flag('brk:door');
  B.as('eileen'); B.tp([7.5, 6, -124]); B.walk([0, 6, -124]); B.walk([-20, 6, -133], { maxSec: 6 }); B.sim(0.8, { down: ['ability'] });
  out.D_stars = L.hiddens.filter((h) => h.id.startsWith('star')).map((h) => h.reveal > 0.8);
  out.D_code = L.locks.find((l) => l.id === 'locker').code; L.setFlag('code:locker'); B.sim(1.5);
  B.as('nico'); B.walk([0, 6, -124]); B.walk([2, 6, -138.6], { maxSec: 5 }); out.D_take = B.use(); B.sim(0.2); out.D_carry = g.local.carrying?.id;
  B.walk([0, 6, -124]); B.walk([8, 6, -124]); B.walk([12, 6, -144.2], { maxSec: 6 }); out.D_swipe = B.use(); B.sim(3); out.D_gate = B.flag('door:riggate');
  const lift = mover('RIG_LIFT');
  waitFor(() => lift.box.max.y < 6.4, 16); B.walk([18, 6.2, -148.2], { maxSec: 2 }); out.D_onLift = onTopOf('RIG_LIFT');
  waitFor(() => lift.box.max.y > 25.9, 16); B.walk([18, 26, -140], { maxSec: 3 }); out.D_rig = B.pos();

  // ---------------------------------------------------------------- E: rig, zips, light bar, zip to the mic
  L.setFlag('en:drone1'); L.setFlag('en:drone2');
  B.walk([18, 26, -116.7], { maxSec: 6 }); out.E_zip1 = B.use(); B.sim(2.5); out.E_seg2 = B.pos();
  B.walk([11, 26, -96.7], { maxSec: 5 }); out.E_zip2 = B.use(); B.sim(2.5); out.E_seg3 = B.pos();
  const bar = mover('LIGHT_BAR');
  B.walk([-2, 26, -84.3], { maxSec: 3, tol: 0.15 });
  waitFor(() => bar.box.max.z > -81.0, 10); B.walk([-2, 26, -82.4], { maxSec: 1 }); out.E_onBar = onTopOf('LIGHT_BAR');
  waitFor(() => bar.box.min.z > -78.0, 10); B.walk([0, 26, -76], { maxSec: 2 }); out.E_seg4 = B.pos();
  B.walk([0, 26, -78.1], { maxSec: 1, tol: 0.15 }); out.E_zipMic = B.use(); B.sim(3); out.E_mic = B.pos();
  // photo 3 (eileen): hidden catwalk from rig segment 2
  B.as('eileen'); B.tp([12.5, 26, -102]); B.sim(0.4, { down: ['ability'] }); B.walk([21.5, 26, -102], { maxSec: 4, down: ['ability'] }); B.sim(0.3); out.E_photo3 = B.flag('col:photo3');
  B.tp(M('zip_mic').map((v, i) => (i === 1 ? 26 : v))); B.sim(0.2); B.use(); B.sim(3); out.E_eileenMic = B.pos();
  B.sim(0.5); out.F_qte = g.qte.active;
  return out;
});
console.log(JSON.stringify(r, null, 1));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 60; i++) B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: () => false }); });
await page.waitForTimeout(2500);
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:concert')));
console.log('collectibles:', await page.evaluate(() => window.__bot.g.level.collectibles.map((c) => c.id + ':' + !!c.taken).join(' ')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
