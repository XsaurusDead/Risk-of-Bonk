// Scripted playthrough of chapter 2 (zoo) with real movement physics.  node duo/tools/test/zoo.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('zoo');
const r = await page.evaluate(() => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const P = g.players;
  const yaw = (a) => { g.local.yaw = a; };       // 0 faces +z, PI faces -z, PI/2 faces +x
  const waitFor = (fn, max = 20) => { for (let t = 0; t < max; t += 1 / 30) { if (fn()) return true; B.sim(1 / 30); } return false; };
  const mover = (name) => L.movers.find((m) => m.mesh?.name === name);
  const onTopOf = (name) => g.local.body.ground === mover(name)?.box;

  // ---------------------------------------------------------------- A
  B.as('nico'); B.tp([-12.5, 0, -9]); B.walk([-18, 0.3, -9], { maxSec: 2 }); out.A_nicoHoleX = B.pos()[0];
  B.as('eileen'); B.tp([-12.5, 0, -9]); B.walk([-17, 0.3, -9], { maxSec: 3 }); out.A_eileenHoleX = B.pos()[0];
  B.walk([-21, 0.3, -9.5]); B.walk([-22, 0.3, -14]); B.walk([-25, 0.3, -15.6]); out.A_power = B.use(); B.sim(0.5); out.A_lever = B.flag('lever:power');
  B.as('nico'); B.tp([10.2, 0, -10]); B.walk([10.2, 0, -20], { maxSec: 3 }); yaw(Math.PI); B.bonk(); out.A_icecream = B.flag('brk:icecream');
  B.sim(1.5); out.A_turnstile = B.flag('door:turnstile');
  B.tp([5, 0, -17]); B.walk([5, 0, -28]); out.A_throughZ = B.pos()[2];
  // photo 1: eileen boosts off nico onto the bench seat
  B.tp([-12.7, 0, 14]); B.sim(0.3);
  B.as('eileen'); B.tp([-12.7, 1.9, 14]); B.sim(0.4); out.A_onHead = g.local.body.ground?.tag;
  B.jumpTo([-15.5, 4.6, 14], { doubleAt: 0.5 }); B.walk([-16, 4.6, 14], { maxSec: 1 }); B.sim(0.2); out.A_photo1 = B.flag('col:photo1');

  // ---------------------------------------------------------------- B
  B.as('nico'); B.tp([-12, 0, -73]); B.walk([-6, 0, -73], { maxSec: 3 }); out.B_nicoHoleX = B.pos()[0];
  B.as('eileen'); B.tp([-12, 0, -73]); B.walk([-6, 0, -73], { maxSec: 3 }); out.B_eileenHoleX = B.pos()[0];
  B.walk([-6.3, 0, -71.2]); out.B_bolt = B.use(); B.sim(2.5); out.B_pengate = B.flag('door:pengate');
  B.tp([-20, 0, -60]);
  B.as('nico');
  const push = (from, dir) => { B.tp(from); B.sim(0.2); yaw(dir); B.bonk(); B.sim(0.4); };
  // bale 1: south ×3, west ×2
  B.tp([-1.5, 0, -64]); B.walk([-1.5, 0, -70.2], { maxSec: 4, tol: 0.1 }); out.B_reachPen = B.pos();
  yaw(Math.PI); B.bonk(); B.sim(0.4);
  B.walk([-1.5, 0, -73.2], { tol: 0.1 }); yaw(Math.PI); B.bonk(); B.sim(0.4);
  B.walk([-1.5, 0, -76.2], { tol: 0.1 }); yaw(Math.PI); B.bonk(); B.sim(0.4);
  B.walk([1.5, 0, -79]); B.walk([0.2, 0, -82], { tol: 0.1 }); yaw(-Math.PI / 2); B.bonk(); B.sim(0.4);
  B.walk([-2.8, 0, -82], { tol: 0.1 }); yaw(-Math.PI / 2); B.bonk(); B.sim(0.4);
  out.B_bale1 = L.crates[0].center.toArray().map((v) => +v.toFixed(2));
  // bale 2: south ×3, east ×1
  B.walk([1.5, 0, -82]); B.walk([4.5, 0, -79]); B.walk([7.5, 0, -76]); B.walk([7.5, 0, -70]); B.walk([4.5, 0, -70.2], { tol: 0.1 }); yaw(Math.PI); B.bonk(); B.sim(0.4);
  B.walk([4.5, 0, -73.2], { tol: 0.1 }); yaw(Math.PI); B.bonk(); B.sim(0.4);
  B.walk([4.5, 0, -76.2], { tol: 0.1 }); yaw(Math.PI); B.bonk(); B.sim(0.4);
  B.walk([1.5, 0, -79]); B.walk([3.2, 0, -82], { tol: 0.1 }); yaw(Math.PI / 2); B.bonk(); B.sim(0.4);
  out.B_bale2 = L.crates[1].center.toArray().map((v) => +v.toFixed(2));
  B.sim(1); out.B_gate = B.flag('door:hippogate');
  B.sim(3); B.tp([0, 0, -88]); B.walk([0, 0, -100]); out.B_inHippoHouse = B.pos();

  // ---------------------------------------------------------------- C
  const hip = mover('HIPPO_1'), log = mover('LOG_1');
  B.tp([-4, 0.3, -109.2]); B.sim(0.2);
  waitFor(() => ((L.time / 10) % 1) > 0.84 && ((L.time / 10) % 1) < 0.86);
  B.jumpTo([0, 0.3, -113.5]); out.C_onHippo = onTopOf('HIPPO_1');
  B.walk([1.2, 0.3, -115.6], { maxSec: 1 }); B.jumpTo([4.2, 0.5, -118.2]); out.C_stone1 = B.pos();
  waitFor(() => Math.abs(log.box.cx - 4.2) < 0.3);
  B.jumpTo([log.box.cx, 0.25, -122.3]); out.C_onLog = onTopOf('LOG_1');
  waitFor(() => log.box.cx < -1.8, 8);
  B.jumpTo([-3, 0.4, -126.4]); out.C_stone2 = B.pos();
  B.jumpTo([-3, 0.6, -130]); out.C_island = B.pos();
  // keeper's rock: eileen boosts off nico
  B.tp([7.6, 0.6, -136]); B.sim(0.3);
  B.as('eileen'); B.tp([7.6, 2.5, -136]); B.sim(0.4); B.jumpTo([10.2, 4.6, -136], { doubleAt: 0.5 }); out.C_eileenRock = B.pos();
  B.walk([12, 4.62, -136]); B.sim(0.2); out.C_button = L.active('bridge');
  B.as('nico'); B.tp([0, 0.6, -138.5]); B.sim(0.8); B.walk([0, 0.6, -154], { maxSec: 6 }); out.C_nicoCross = B.pos();
  B.walk([5.5, 0.6, -153.4]); out.C_lockLever = B.use(); B.sim(1); out.C_locked = B.flag('lever:bridgelock');
  // photo 2: hidden leaf steps (eileen notices)
  B.as('eileen'); B.tp([10.5, 4.6, -139]);
  for (const p of [[10.5, 6.2, -142.5], [7, 7.5, -145.5], [3.5, 8.8, -147.5], [0.5, 9.7, -150]]) { B.sim(0.4, { down: ['ability'] }); B.jumpTo(p); }
  B.sim(0.3); out.C_photo2 = B.flag('col:photo2');
  B.tp([0, 0.6, -150]); B.walk([0, 0.6, -150.5]); B.walk([0, 0.6, -142], { maxSec: 4 }); out.C_eileenOverBridge = B.pos();

  // ---------------------------------------------------------------- D
  B.as('nico'); B.tp([0, 0.6, -176]); B.walk([0, 0.6, -186]); out.D_enter = B.pos();
  B.tp([-12, 0.6, -238]); B.walk([-12, 0.6, -245.5], { maxSec: 3 }); out.D_shelfBlock = B.pos(); yaw(Math.PI); B.bonk(); out.D_shelf = B.flag('brk:shelf');
  B.as('eileen'); B.tp([20, 0.6, -189.4]); B.sim(0.8, { down: ['ability'] }); out.D_numClown = L.hiddens.find((h) => h.id === 'num_clown').reveal > 0.8;
  out.D_code = L.locks.find((l) => l.id === 'staff').code; L.setFlag('code:staff'); B.sim(3); out.D_door = B.flag('door:staff');
  B.as('nico'); B.tp([0, 0.6, -246]); B.walk([0, 0.6, -256], { maxSec: 4 }); out.D_exitZ = B.pos()[2];

  // ---------------------------------------------------------------- E
  B.tp([0, 0.6, -260.5]); B.jumpTo([0, 1.4, -264]); B.walk([0, 1.4, -272.5]); out.E_trunk = B.pos();
  for (const p of [[-3.4, 2.6, -276.4], [-8.6, 3.8, -280.5], [-6.5, 5.0, -285.0], [-1.6, 6.2, -287.5], [4.2, 6.2, -288]]) { B.walk(p, { maxSec: 2, tol: 3.0 }); B.jumpTo(p); B.walk(p, { maxSec: 1.5, tol: 0.3 }); }
  out.E_mistRock = B.pos();
  B.walk([5.5, 6.2, -288]); B.sim(2.2); out.E_lifted = B.pos()[1];
  B.walk([6, 14, -294], { maxSec: 3 }); B.sim(0.3); out.E_canopy = B.pos();
  // monkey 1: bonk it as it comes
  const m1 = L.enemies.find((e) => e.id === 'monkey1');
  waitFor(() => m1.pos.z > -296 && m1.pos.z < -295);
  B.tp([6, 14, m1.pos.z + 1.6]); yaw(Math.PI); B.bonk(); out.E_monkey1 = B.flag('en:monkey1');
  const bk = mover('BASKET');
  B.tp([6, 14, -303.2]); B.sim(0.2);
  waitFor(() => bk.box.cz > -306.1, 12); B.walk([6, 14, -306], { maxSec: 1.5 }); out.E_onBasket = onTopOf('BASKET');
  waitFor(() => bk.box.cz < -308.9, 8); B.walk([6, 14, -312.5], { maxSec: 2 }); out.E_w2 = B.pos();
  const m2 = L.enemies.find((e) => e.id === 'monkey2'); L.setFlag('en:monkey2');
  B.tp([6, 14, -323.2]); B.sim(0.2); out.E_zip = B.use(); B.sim(4); out.E_afterZip = B.pos();
  // photo 3 (eileen): leaf → mist column → flower
  B.as('eileen'); B.tp([3.6, 14, -299.5]); B.jumpTo([-0.5, 14, -299.5]); out.E_leaf = B.pos();
  B.walk([-6.5, 14, -299], { maxSec: 2 }); B.sim(2.5); out.E_flowerLift = B.pos()[1]; B.walk([-6.5, 21, -292], { maxSec: 3 }); B.sim(0.5); out.E_photo3 = B.flag('col:photo3');

  // ---------------------------------------------------------------- F
  B.as('nico'); B.tp([0, 0.6, -337]); B.walk([0, 0.6, -349]); out.F_bay = B.pos();
  const f1 = mover('FLOE_1'), f2 = mover('FLOE_2');
  B.tp([-4, 0.6, -351]);
  const vel = (m) => { const a = m.box.cx, b = m.box.cz; B.sim(0.05); return [(m.box.cx - a) / 0.05, (m.box.cz - b) / 0.05]; };
  waitFor(() => { const v = vel(f1); return Math.abs(f1.box.cx + 4 - v[0] * 0.5) < 0.6 && v[0] > 0.5; });
  { const v = vel(f1); B.jumpTo([f1.box.cx + v[0] * 0.55, 0.6, -355.5]); }
  out.F_onFloe1 = onTopOf('FLOE_1');
  waitFor(() => f1.box.cx > 1.5 || f1.box.cx < -9.5, 12);
  waitFor(() => f1.box.cx < -9.3, 14); B.jumpTo([-10, 1.0, -360.5]); out.F_island1 = B.pos();
  L.setFlag('en:chick1'); B.walk([-10, 1.0, -365.4]);
  waitFor(() => f2.box.cz > -368.5, 14); B.jumpTo([-10, 0.6, -368.6]); out.F_onFloe2 = onTopOf('FLOE_2');
  waitFor(() => f2.box.cz < -376.1, 14); B.jumpTo([-10, 1.0, -380.0]); out.F_island2 = B.pos();
  L.setFlag('en:chick2');
  B.tp([-7.5, 1.0, -380.2]); B.jumpTo([-7.5, 3.1, -382.5]);
  let maxY = 0; for (let i = 0; i < 90; i++) { B.face([-7.5, 0, -392]); B.sim(1 / 60, { move: { x: 0, y: i > 20 ? 1 : 0 } }); maxY = Math.max(maxY, B.pos()[1]); }
  B.sim(0.6); out.F_bounceMax = +maxY.toFixed(2); out.F_shore = B.pos();
  // shed: eileen through the cat flap, unbolts
  B.as('nico'); B.tp([-12, 4.9, -396.6]); B.walk([-18, 4.9, -396.6], { maxSec: 2 }); out.F_nicoFlapX = B.pos()[0];
  B.as('eileen'); B.tp([-12, 4.9, -396.6]); B.walk([-17, 4.9, -396.6], { maxSec: 3 }); out.F_eileenFlapX = B.pos()[0];
  B.walk([-16.6, 4.9, -398]); out.F_unbolt = B.use(); B.sim(2); out.F_shedDoor = B.flag('door:shed');
  B.walk([-23, 4.9, -409]); B.sim(0.8, { down: ['ability'] }); out.F_times = L.hiddens.filter((h) => h.id.startsWith('HID_time')).map((h) => h.reveal > 0.8);
  out.F_code = L.locks.find((l) => l.id === 'cabinet').code; L.setFlag('code:cabinet'); B.sim(1.5);
  B.as('nico'); B.tp([-12, 4.9, -403]); B.walk([-20, 4.9, -403], { maxSec: 3 }); out.F_nicoInShed = B.pos();
  B.walk([-26.2, 4.9, -400.4]); out.F_take = B.use(); B.sim(0.3); out.F_carry = g.local.carrying?.id;
  B.walk([-16, 4.9, -403]); B.walk([10, 4.6, -415]); B.walk([12, 4.6, -420.6], { maxSec: 3 }); B.sim(0.2);
  // bonk while carrying? put it down first
  out.F_drop = B.use(); B.sim(0.2); B.walk([12, 4.6, -422.5], { maxSec: 2, tol: 0.1 }); yaw(Math.PI); B.bonk(); out.F_ivy = B.flag('brk:ivy');
  B.walk([12, 4.6, -419.6], { maxSec: 1 }); B.sim(0.5); out.F_retake = B.use(); B.sim(0.2); B.walk([12, 4.6, -421], { maxSec: 1 }); out.F_place = B.use(); B.sim(3); out.F_doors = B.flag('door:elephantdoor1');
  B.walk([0, 4.6, -420]); B.walk([0, 4.6, -434], { maxSec: 4 }); out.G_in = B.pos();

  // ---------------------------------------------------------------- G
  const hays = [0, 1, 2, 3, 4].map((k) => L.marker('hay_' + k).pos.toArray());
  B.tp([-14, 4.6, -442]);
  for (const h of hays) B.jumpTo(h);
  B.jumpTo([-1.5, 10.6, -462]); out.G_loftNico = B.pos();
  B.as('eileen'); B.tp([-14, 4.6, -442]); for (const h of hays) B.jumpTo(h); B.jumpTo([1.5, 10.6, -462]); out.G_loftEileen = B.pos();
  B.sim(0.5); out.G_qte = g.qte.active;
  return out;
});
console.log(JSON.stringify(r, null, 1));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 60; i++) B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: () => false }); });
await page.waitForTimeout(2500);
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:zoo')));
console.log('collectibles:', await page.evaluate(() => window.__bot.g.level.collectibles.map((c) => c.id + ':' + !!c.taken).join(' ')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
