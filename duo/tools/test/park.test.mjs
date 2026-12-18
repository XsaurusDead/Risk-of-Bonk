// Scripted playthrough of chapter 3 (park) with real movement physics.  node duo/tools/test/park.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('park');
const r = await page.evaluate(() => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const yaw = (a) => { g.local.yaw = a; };
  const waitFor = (fn, max = 20) => { for (let t = 0; t < max; t += 1 / 30) { if (fn()) return true; B.sim(1 / 30); } return false; };
  const mover = (name) => L.movers.find((m) => m.mesh?.name === name);
  const onTopOf = (name) => g.local.body.ground === mover(name)?.box;
  const hop = (p) => { B.walk(p, { maxSec: 2, tol: 3.0 }); B.jumpTo(p); B.walk(p, { maxSec: 1.2, tol: 0.3 }); return B.pos(); };
  const M = (n) => L.marker(n).pos.toArray();

  // ---------------------------------------------------------------- A: carousel
  B.as('eileen'); B.tp([10, 0, -36]); B.walk([14.5, 0, -36], { maxSec: 3 }); out.A_eileenBooth = B.pos();
  B.walk([15.5, 0, -36]); out.A_start = B.use(); B.sim(0.4);
  B.as('nico'); B.tp([10, 0, -36]); B.walk([14.5, 0, -36], { maxSec: 2 }); out.A_nicoBoothX = B.pos()[0];
  B.tp([5, 0, -6]); B.walk([5, 0, -9.1], { maxSec: 2, tol: 0.1 }); yaw(Math.PI); B.bonk(); out.A_brake = B.flag('brk:brake');
  const h1 = L.movers.find((m) => m.mesh?.name === 'HORSE_1');
  B.sim(1.0); out.A_spin = L.boxes.find((b) => b.shape === 'cyl' && Math.abs(b.cz + 24) < 0.1 && b.max.y === 1.2)?.spin;
  // ride a horse, jump to the gold ledge
  B.tp([h1.box.cx, h1.box.max.y + 0.05, h1.box.cz]); B.sim(0.2); out.A_onHorse = onTopOf('HORSE_1');
  B.sim(1.5);
  const hx = h1.box.cx, hz = h1.box.cz, d = Math.hypot(hx, hz + 24);
  B.jumpTo([hx * 4.6 / d, 4.4, -24 + (hz + 24) * 4.6 / d]); out.A_ledge = B.pos();
  // eileen onto nico's head, then the drum top
  const n = B.pos();
  B.as('eileen'); B.tp([n[0], n[1] + 1.9, n[2]]); B.sim(0.4); out.A_onHead = g.local.body.ground?.tag;
  B.jumpTo([0, 7.4, -24], { doubleAt: 0.5 }); out.A_drum = B.pos(); out.A_gateLever = B.use(); B.sim(3); out.A_moongate = B.flag('door:moongate');
  B.as('nico'); B.tp([0, 0, -42]); B.walk([0, 0, -55], { maxSec: 4 }); out.A_throughGate = B.pos();
  // photo 1 on the advertising column
  B.tp([-9.7, 0, 12]); B.sim(0.3);
  B.as('eileen'); B.tp([-9.7, 2.0, 12]); B.sim(0.4);
  B.sim(1 / 60, { press: ['jump'], down: ['jump'] }); B.sim(0.35, { down: ['jump'] }); B.face([-12, 0, 12]);
  B.sim(1 / 60, { press: ['jump'], down: ['jump'], move: { x: 0, y: 1 } }); B.sim(0.6, { down: ['jump'], move: { x: 0, y: 1 } }); B.walk([-12, 4.9, 12], { maxSec: 1 }); B.sim(0.3);
  out.A_photo1 = B.flag('col:photo1'); out.A_column = B.pos();

  // ---------------------------------------------------------------- B: temple garden
  B.tp([0, 0, -55]); B.walk([0, 0, -60]); B.walk([0, 0.6, -78.4], { maxSec: 6 }); out.B_island = B.pos();
  B.sim(0.8, { down: ['ability'] }); out.B_scroll = L.hiddens.filter((h) => h.id.startsWith('gongnum')).map((h) => h.reveal > 0.8);
  B.as('nico');
  for (const c of ['red', 'gold']) { B.tp(M('gong_' + c)); B.sim(0.2); yaw(Math.PI); B.bonk(); }
  out.B_wrongReset = !B.flag('gongs');
  for (const c of ['gold', 'blue', 'red', 'jade']) { B.tp(M('gong_' + c)); B.sim(0.2); yaw(Math.PI); B.bonk(); B.sim(0.3); }
  out.B_gongs = B.flag('gongs'); B.sim(3); out.B_towngate = B.flag('door:towngate');
  // koi ferry
  const k1 = mover('KOI_1'), k2 = mover('KOI_2');
  B.tp([0, 0.6, -95]); B.walk([0, 0.6, -96.9], { tol: 0.15 });
  waitFor(() => k1.box.cz > -99.4);
  B.jumpTo([-0.9, 0.45, -99.4]); out.B_onKoi1 = onTopOf('KOI_1');
  waitFor(() => k1.box.cz < -103.0 && k2.box.cz > -103.0, 10); B.walk([1.0, 0.45, -103.0], { maxSec: 1, tol: 0.1 }); B.sim(0.3); out.B_onKoi2 = onTopOf('KOI_2');
  waitFor(() => k2.box.cz < -106.6, 10); B.walk([0, 0.6, -110.5], { maxSec: 2 }); out.B_farBank = B.pos();
  B.walk([0, 0.6, -120]); B.walk([0, 0.6, -128], { maxSec: 3 }); out.B_town = B.pos();
  // photo 2 (eileen): hidden lily pads
  B.as('eileen'); B.tp([7.5, 0, -59.5]);
  for (const p of [[7.5, 0.05, -63.5], [10.5, 0.05, -66.5], [13.5, 0.05, -69.5], [16.4, 0.3, -72.6]]) { B.sim(0.4, { down: ['ability'] }); B.jumpTo(p); }
  B.sim(0.3); out.B_photo2 = B.flag('col:photo2');

  // ---------------------------------------------------------------- C: saloon + mine gate
  B.as('nico'); B.tp([0, 0.6, -153]); B.walk([-20, 0.6, -153], { maxSec: 6 }); out.C_inSaloon = B.pos();
  B.as('eileen'); B.tp([-17.4, 0.6, -160]); B.sim(0.8, { down: ['ability'] }); out.C_mirror = L.hiddens.find((h) => h.id === 'mirror8').reveal > 0.8;
  out.C_code = L.locks.find((l) => l.id === 'back').code; L.setFlag('code:back'); B.sim(2.5); out.C_backDoor = B.flag('door:back');
  B.as('nico'); B.walk([-24.5, 0.6, -150.2]); B.walk([-27.5, 0.6, -150.2]); B.walk([-29.2, 0.6, -151.8], { maxSec: 3 }); out.C_backRoom = B.pos(); out.C_lever = B.use(); B.sim(0.4);
  B.tp([0, 0.6, -195]); B.walk([0, 0.6, -198.6], { maxSec: 2, tol: 0.1 }); yaw(Math.PI); B.bonk(); out.C_boards = B.flag('brk:boards');
  B.sim(3); out.C_minegate = B.flag('door:minegate'); B.walk([0, 0.6, -205], { maxSec: 3 }); out.C_inMine = B.pos();

  // ---------------------------------------------------------------- D: Sokoban trench + carts
  const W = (p) => B.walk(p, { tol: 0.1, maxSec: 4 });
  W([0, 0.6, -206.5]); W([0, 0.6, -207.45]); yaw(Math.PI); B.bonk(); B.sim(0.4);
  W([0, 0.6, -209.95]); yaw(Math.PI); B.bonk(); B.sim(0.5);
  out.D_ore1 = L.crates[0].center.toArray().map((v) => +v.toFixed(2));
  W([-3, 0.6, -204]); W([-5.0, 0.6, -206.5]); yaw(Math.PI / 2); B.bonk(); B.sim(0.4);
  W([-2, 0.6, -204]); W([0, 0.6, -203.95]); yaw(Math.PI); B.bonk(); B.sim(0.4);
  W([0, 0.6, -206.45]); yaw(Math.PI); B.bonk(); B.sim(0.4);
  W([0, 0.6, -208.95]); yaw(Math.PI); B.bonk(); B.sim(0.4);
  W([0, 0.6, -211.45]); yaw(Math.PI); B.bonk(); B.sim(0.5);
  out.D_ore2 = L.crates[1].center.toArray().map((v) => +v.toFixed(2));
  B.walk([0, 0.6, -221], { maxSec: 4 }); out.D_across = B.pos();
  const c1 = mover('CART_1'), c2 = mover('CART_2');
  B.walk([0, 0.6, -223.6], { tol: 0.15 });
  waitFor(() => c1.box.cz > -226.0);
  B.jumpTo([0, 2.06, -225.8]); out.D_onCart1 = onTopOf('CART_1');
  waitFor(() => c1.box.cz < -229.9, 8); B.walk([0, 2.06, -231.2], { maxSec: 1 }); out.D_onCart2 = onTopOf('CART_2');
  waitFor(() => c2.box.cz < -234.0, 8); B.walk([0, 0.6, -240], { maxSec: 3 }); out.D_exit = B.pos();

  // ---------------------------------------------------------------- E: canyon (timed steam)
  B.walk([0, 0.6, -252], { maxSec: 6 }); out.E_canyon = B.pos();
  B.tp(M('btn_steam')); B.sim(0.3); out.E_steam = L.active('steam');
  B.as('eileen'); B.tp([4.6, 0.6, -288]); B.sim(2.4); out.E_lift = B.pos()[1];
  B.walk([10, 12, -288], { maxSec: 2 }); B.sim(0.5); out.E_mesa = B.pos();
  B.walk([12, 12, -280.4], { maxSec: 3 }); out.E_liftLever = B.use(); B.sim(0.5);
  B.as('nico'); const lift = mover('LIFT');
  waitFor(() => lift.box.max.y < 1.2); B.tp([14, 1.05, -273.5]); B.sim(0.2); out.E_onLift = onTopOf('LIFT');
  waitFor(() => lift.box.max.y > 12.1, 14); B.walk([14, 12, -279], { maxSec: 2 }); out.E_nicoMesa = B.pos();
  B.walk([17, 12, -298.6], { maxSec: 4 }); out.E_zip = B.use(); B.sim(5); out.E_afterZip = B.pos();
  // photo 3 (boost onto the low pueblo, hidden plank, tall pueblo roof)
  B.tp([-18.9, 0.6, -284]); B.sim(0.3);
  B.as('eileen'); B.tp([-18.9, 2.6, -284]); B.sim(0.4); B.jumpTo([-21.5, 5.6, -284], { doubleAt: 0.5 }); out.E_pueblo = B.pos();
  B.walk([-21.5, 5.6, -281.5]); B.sim(0.4, { down: ['ability'] }); B.jumpTo([-21.5, 7.6, -278.5]); out.E_plank = B.pos();
  B.walk([-21.5, 7.6, -275.4], { tol: 0.2, down: ['ability'] }); B.sim(0.2, { down: ['ability'] }); B.jumpTo([-22, 9.6, -271]); B.walk([-22, 9.6, -270]); B.sim(0.3); out.E_photo3 = B.flag('col:photo3');

  // ---------------------------------------------------------------- F: haunted mansion
  B.tp([0, 12, -330]); B.walk([0, 12, -342], { maxSec: 4 }); out.F_hall = B.pos();
  B.tp([-14, 12, -358]); B.sim(0.8, { down: ['ability'] }); out.F_candles = L.hiddens.filter((h) => h.id.startsWith('candles')).map((h) => h.reveal > 0.8);
  for (const k of [2, 4, 1, 3]) { B.tp(M('tile_' + k)); B.sim(0.4); B.tp([-12, 12, L.marker('tile_' + k).pos.z]); B.sim(0.2); }
  out.F_portraits = B.flag('portraits');
  B.as('nico'); B.tp([17, 12, -358]); B.walk([19.0, 12, -358], { tol: 0.1 }); yaw(Math.PI / 2); B.bonk(); out.F_bookcase = B.flag('brk:bookcase');
  B.walk([24, 12, -358], { maxSec: 2 }); out.F_nicoPassageX = B.pos()[0];
  B.as('eileen'); B.tp([18, 12, -358]); B.walk([24.6, 12, -358], { maxSec: 3 }); out.F_eileenPassage = B.pos(); out.F_lever = B.use(); B.sim(3); out.F_exit = B.flag('door:exit');
  B.as('nico'); B.tp([0, 12, -384]); B.walk([0, 17, -396], { maxSec: 4 }); B.walk([0, 17, -404], { maxSec: 3 }); out.F_station = B.pos();

  // ---------------------------------------------------------------- G: coaster + summit
  for (const who of ['nico', 'eileen']) {
    B.as(who); B.tp([0, 17, -408.6]); B.sim(0.2); out['G_ride_' + who] = B.use(); B.sim(9); out['G_catwalk_' + who] = B.pos();
    hop([0.6, 43.2, -453.6]); B.jumpTo([2 + (who === 'nico' ? -1 : 1), 44.4, -457.5]); out['G_summit_' + who] = B.pos();
  }
  B.sim(0.5); out.G_qte = g.qte.active;
  return out;
});
console.log(JSON.stringify(r, null, 1));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 60; i++) B.g.qte.update(0.1, { pressed: () => false, down: (a) => a === 'jump' }); });
await page.waitForTimeout(2500);
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:park')));
console.log('collectibles:', await page.evaluate(() => window.__bot.g.level.collectibles.map((c) => c.id + ':' + !!c.taken).join(' ')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
