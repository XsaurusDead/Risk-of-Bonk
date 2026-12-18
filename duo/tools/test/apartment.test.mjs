// Scripted playthrough of 'apartment' (Home Sweet Box) with real movement physics.
//   node duo/tools/test/apartment.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('apartment');
const r = await page.evaluate(() => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const P = (n) => { const p = L.marker(n).pos; return [p.x, p.y, p.z]; };
  const cx = (c) => 11.25 - 2.5 * c, cz = (r) => 46 - 2.5 * r - 1.25;
  const yawOf = { w: -Math.PI / 2, e: Math.PI / 2, s: 0, n: Math.PI };
  const push = (r, c, dir) => { B.tp([cx(c), 5.05, cz(r)]); B.sim(0.1); g.local.yaw = yawOf[dir]; B.bonk(); B.sim(0.4); };
  const crateAt = (r, c) => L.crates.find((k) => Math.abs(k.center.x - cx(c)) < 0.3 && Math.abs(k.center.z - cz(r)) < 0.3);
  const both = (fn) => { B.as('nico'); fn('nico'); B.as('eileen'); fn('eileen'); };
  // ---------------- 1 hallway: shoebox stairs
  both(() => { B.tp([18.5, 0, 36]); B.jumpTo([16.5, 1.25, 36]); B.jumpTo([14.7, 2.5, 36]); B.jumpTo([13.2, 3.75, 36]); B.jumpTo([11, 5, 36]); out['plateau_' + g.me] = B.pos()[1]; });
  // sokoban: A (5,2) west twice; C (7,3) south->north twice then west twice; B (2,1) three times to row 5 then west four times
  B.as('nico');
  push(5, 1, 'w'); push(5, 2, 'w');
  out.A = crateAt(5, 4)?.center.y;
  push(8, 3, 's'); push(7, 3, 's'); push(5, 2, 'w'); push(5, 3, 'w');
  out.C = crateAt(5, 5)?.center.y;
  push(1, 1, 'n'); push(2, 1, 'n'); push(3, 1, 'n');
  push(5, 0, 'w'); push(5, 1, 'w'); push(5, 2, 'w'); push(5, 3, 'w'); push(5, 4, 'w');
  out.B = crateAt(5, 6)?.center.y;
  out.crates = L.crates.map((k) => k.center.toArray().map((v) => +v.toFixed(2)));
  // walk the bridge and jump the last gap (both)
  both(() => { B.tp([cx(3), 5.05, cz(5)]); B.walk([cx(6), 5, cz(5)]); out['bridge_' + g.me] = B.pos(); B.jumpTo([cx(8) - 0.5, 5, cz(5)]); out['across_' + g.me] = B.pos(); });
  // photo 1: climb the VINYL box, bonk the fragile box (south of it)
  B.as('nico'); B.tp([cx(8), 5.05, cz(3)]); B.jumpTo([cx(9), 7, cz(3)]); out.onVinyl = B.pos(); g.local.yaw = 0; B.bonk(); out.fragile = B.flag('brk:fragile');
  B.walk([cx(9), 7, cz(2)]); B.sim(0.3); out.photo1 = B.flag('col:photo1');
  // down the steps to the floor (both)
  both(() => { B.tp([cx(10), 5.05, 31]); B.walk([-21, 0, 31], { maxSec: 6 }); out['floor_' + g.me] = B.pos(); });
  // gate: Nico on the box, Eileen on his head, boost over
  B.as('nico'); B.tp([-36.5, 2.6, 24.0]); B.sim(0.4);
  B.as('eileen'); B.tp([-36.5, 4.6, 24.0]); B.sim(0.4); out.onHead = g.local.body.ground?.tag;
  B.jumpTo([-36, 0, 18.0], { doubleAt: 0.5 }); out.overGate = B.pos();
  B.walk(P('lever_gate')); out.gateLever = B.use(); B.sim(1.5); out.gate = B.flag('door:gate');
  B.as('nico'); B.tp([-33, 0, 22.8]); B.walk([-33, 0, 15]); out.nicoThroughGate = B.pos();
  // ---------------- 2 living room
  // dowel 1 under the sofa: Nico can't, Eileen can
  B.as('nico'); B.tp([-37, 0, -8]); B.walk([-46.5, 0, -8], { maxSec: 3 }); out.nicoUnderSofa = B.pos()[0];
  B.as('eileen'); B.tp([-37, 0, -8]); B.walk([-46.5, 0, -8], { maxSec: 4 }); out.eileenUnderSofa = B.pos()[0];
  out.takeDowel1 = B.use(); B.walk([-37, 0, -8], { maxSec: 4 });
  B.tp([-12.6, 0.95, 2.6]); B.sim(0.2); out.putDowel1 = B.use();
  // dowel 2: magazines -> pouf -> seat (bounces) -> back
  B.as('nico'); B.tp([-34.2, 1.2, -1.8]); B.jumpTo([-38.6, 2.6, -3]); out.pouf = B.pos()[1]; B.face([-43, 4.6, -3]); B.sim(1 / 60, { press: ['jump'], move: { x: 0, y: 1 } }); { let maxY = 0; for (let i = 0; i < 70; i++) { B.face([-43.5, 4.6, -3]); B.sim(1 / 60, { press: i === 18 ? ['jump'] : [], down: ['jump'], move: { x: 0, y: 1 } }); maxY = Math.max(maxY, g.local.pos.y); if (g.local.body.bounced) break; } out.seatReachY = +maxY.toFixed(2); out.seatX = B.pos()[0]; }
  { let maxY = 0; for (let i = 0; i < 120; i++) { B.face([-48.6, 9, 1.5]); B.sim(1 / 60, { move: { x: 0, y: 0.5 }, press: i === 30 ? ['jump'] : [], down: ['jump'] }); maxY = Math.max(maxY, g.local.pos.y); } out.bounceMax = +maxY.toFixed(2); }
  B.tp([-44.5, 4.7, 1.5]); { let pressed = false; for (let i = 0; i < 160; i++) { B.face([-48.6, 9, 1.5]); const vy = g.local.body.vel.y; const pr = !pressed && i > 10 && vy < 0.5 && g.local.pos.y > 6; if (pr) pressed = true; B.sim(1 / 60, { move: { x: 0, y: i > 8 ? 0.8 : 0 }, press: pr ? ['jump'] : [], down: ['jump'] }); if (g.local.body.grounded && g.local.pos.y > 8.5) break; } } B.sim(0.3); out.sofaBack = B.pos();
  B.walk([-48.6, 9, 1.5], { maxSec: 2 }); out.takeDowel2 = B.use();
  B.tp([-11.0, 0.95, 2.6]); B.sim(0.2); out.putDowel2 = B.use();
  // photo 2: Nico hops from the sofa back onto the window sill and bonks the gift box
  B.as('nico'); B.tp([-48.0, 9.05, -8.5]); B.sim(0.2); B.jumpTo([-49.3, 10, -8.3]); out.sill = B.pos(); g.local.yaw = 0; B.bonk(); out.gift = B.flag('brk:gift');
  B.walk([-49.3, 10, -6], { maxSec: 2 }); B.sim(0.3); out.photo2 = B.flag('col:photo2');
  // screws: books -> table, bonk the bag
  B.as('nico'); B.tp([-26, 0, 7]); B.jumpTo([-26, 1.35, 4.6]); B.jumpTo([-26, 2.82, 2.6]); B.jumpTo([-26, 4.5, -0.5]); out.table = B.pos();
  B.walk([-26, 4.5, -2.4]); g.local.yaw = Math.PI; B.bonk(); out.bag = B.flag('brk:bag');
  B.walk(P('screw1'), { maxSec: 2 }); out.takeScrew1 = B.use();
  B.tp([-9.0, 0.95, 2.6]); B.sim(0.2); out.putScrew1 = B.use();
  B.tp(P('screw2')); B.sim(0.2); out.takeScrew2 = B.use();
  B.tp([-7.4, 0.95, 2.6]); B.sim(0.2); out.putScrew2 = B.use();
  // allen key: boxes -> TV stand (robots: bonk them)
  B.tp([-10.5, 0, -15]); out.box1 = B.jumpTo([-10.5, 2, -19]); out.box2 = B.jumpTo([-10.6, 4, -23.5]); B.jumpTo([-15.2, 5, -24.2]); out.stand = B.pos();
  for (const e of L.enemies.filter((e) => e.id.startsWith('robot') && e.pos.y > 4 && e.pos.y < 6)) L.setFlag('en:' + e.id);
  B.walk(P('allen'), { maxSec: 6 }); out.takeAllen = B.use();
  B.tp([-5.3, 0.95, 2.6]); B.sim(0.2); out.putAllen = B.use();
  B.sim(4); out.shelf = B.flag('shelf');
  // walk up the step shelf onto the bar (both)
  both(() => { B.tp([-17, 0, 11]); for (const [x, y] of [[-13.8, 1.8], [-11.4, 3.6], [-9.0, 5.4], [-6.6, 7.2], [-4.2, 9.0], [0, 9.0]]) B.jumpTo([x, y, 11]); out['bar_' + g.me] = B.pos(); });
  // ---------------- 3 kitchen
  B.as('nico'); B.tp([0, 9, 10]); B.walk([0, 9, -2], { maxSec: 6 }); out.barBowl = B.pos(); B.tp([2.6, 9.05, -9]); B.walk([2.6, 9, -23], { maxSec: 8 }); out.barNorth = B.pos();
  L.setFlag('en:robot3'); L.setFlag('en:robot4');
  B.tp([0, 9.05, -23.5]); B.walk([8.8, 9, -24.0], { maxSec: 4 }); B.walk([8.8, 9, -25], { maxSec: 2 }); out.hobStart = B.pos();
  // the hob: wait for plate 1 to cool, then hop coaster to coaster
  const U = (i) => (((L.time - i * 1.5) % 4.5) + 4.5) % 4.5;
  const waitCold = (i, minLeft) => { for (let k = 0; k < 600; k++) { const u = U(i); if (u >= 2.5 && 4.5 - u > minLeft) return; B.sim(1 / 60); } };
  const hits0 = { n: 0 }; const onHurt = g.level.onHit; g.level.onHit = (p, x) => { hits0.n++; onHurt(p, x); };
  waitCold(0, 1.2); B.walk([13.25, 9.35, -25], { maxSec: 3, tol: 0.25 }); out.coaster1 = B.pos();
  waitCold(1, 1.2); B.walk([17.25, 9.35, -25], { maxSec: 3, tol: 0.25 }); out.coaster2 = B.pos();
  waitCold(2, 1.2); B.walk([21.8, 9.0, -25], { maxSec: 3 }); out.hobEnd = B.pos(); out.hobHits = hits0.n;
  B.walk([23.5, 9, -23.0], { maxSec: 4 }); B.walk([28.7, 9, -23.4], { maxSec: 4 }); B.walk([28.7, 9, -27.4], { maxSec: 3 }); out.counterEnd = B.pos();
  // door handle (locked) -> apron hook -> corner counter
  B.jumpTo([31.8, 10.72, -28.25], { doubleAt: 0.3 }); out.handle = B.pos();
  B.jumpTo([36.4, 10.7, -28.1], { doubleAt: 0.3 }); out.hook = B.pos();
  B.jumpTo([40.5, 9, -25], { double: false }); out.corner = B.pos();
  // sink: ride the sponge
  B.walk([41.8, 9, -20.6]); const sp = L.movers.find((m) => m.mesh.name === 'SPONGE');
  for (let k = 0; k < 900 && sp.box.cz > -18.0; k++) B.sim(1 / 60);
  B.jumpTo([sp.box.cx, 7.9, sp.box.cz], { double: false }); B.sim(0.1); out.onSponge = g.local.body.ground === sp.box;
  for (let k = 0; k < 900 && sp.box.cz < -13.6; k++) B.sim(1 / 60);
  B.jumpTo([41.8, 9, -10.5]); out.pastSink = B.pos();
  // microwave: Eileen holds OPEN, Nico grabs photo 3
  B.as('eileen'); B.tp(P('btn_mw')); B.sim(0.3); out.mwOpen = L.active('mw');
  B.as('nico'); B.tp([39.8, 9.05, -3.4]); B.walk([42.4, 9.5, -3.45], { maxSec: 2 }); B.sim(0.3); out.photo3 = B.flag('col:photo3');
  B.tp([39.6, 9.05, 6]); B.sim(0.2);
  // fridge code
  B.as('eileen'); B.tp([42, 9.05, 10.4]); B.sim(1.0, { down: ['ability'] }); out.batsShown = L.hiddens.filter((h) => h.id.startsWith('HIDE')).map((h) => +h.reveal.toFixed(2));
  out.lockPrompt = g.level.interactable(g.local)?.label; L.setFlag('code:fridge'); B.sim(2.5);
  // into the fridge, jam jar, upper shelf, ice cube
  B.as('nico'); B.tp([41.5, 9.05, 10.2]); B.jumpTo([41.0, 9, 14.6]); out.inFridge = B.pos();
  B.tp([40.6, 11.25, 14.0]); B.sim(0.2); out.onJam = B.pos();
  B.sim(1 / 60, { press: ['jump'] }); for (let i = 0; i < 60; i++) { B.face([40.6, 13, 16]); B.sim(1 / 60, { press: i === 16 ? ['jump'] : [], down: ['jump'], move: { x: 0, y: i > 20 ? 1 : 0 } }); } B.sim(0.4); out.shelfB = B.pos();
  B.walk([42.0, 13, 15.6]); g.local.yaw = 0; B.bonk(); out.ice = B.flag('brk:ice');
  B.walk(P('doorkey'), { maxSec: 2 }); out.takeKey = B.use();
  // back to the door (teleport to the corner, carrying), hook -> handle, key in, both on handle
  // walk back with the key from the fridge along the east counter (no teleport): fridge -> counter end -> microwave -> sink (sponge) -> corner
  B.tp([43.4, 9.05, 15.0]); B.sim(0.3); B.jumpTo([43.4, 9, 10.0], { double: false }); out.backOnCounter = B.pos();
  B.walk([39.6, 9, 2], { maxSec: 4 }); B.walk([39.6, 9, -10.6], { maxSec: 5 }); out.beforeSink = B.pos();
  { const sp2 = L.movers.find((m) => m.mesh.name === 'SPONGE');
    B.walk([41.8, 9, -11.6], { maxSec: 3 });
    for (let k = 0; k < 900 && sp2.box.cz < -13.8; k++) B.sim(1 / 60);
    B.jumpTo([sp2.box.cx, 7.9, sp2.box.cz], { double: false }); out.onSpongeBack = g.local.body.ground === sp2.box;
    for (let k = 0; k < 900 && sp2.box.cz > -18.2; k++) B.sim(1 / 60);
    B.jumpTo([41.8, 9, -21.4]); out.pastSinkBack = B.pos(); }
  B.walk([38.8, 9, -27.5], { maxSec: 4 }); out.cornerBack = B.pos(); out.stillCarrying = g.local.carrying?.id;
  B.jumpTo([36.4, 10.7, -28.1], { doubleAt: 0.25 }); out.hookBack = B.pos();
  B.jumpTo([32.2, 10.72, -28.2], { doubleAt: 0.3 }); out.handleBack = B.pos();
  out.keyhole = B.use(); B.sim(0.3);
  out.keyholeFlagNow = B.flag('sock:keyhole');
  // Eileen comes the same way: corner counter -> hook -> handle
  B.as('eileen'); B.tp([38.8, 9.05, -27.5]); B.sim(0.2); B.jumpTo([36.4, 10.7, -28.1], { doubleAt: 0.25 }); out.eHook = B.pos(); B.jumpTo([32.8, 10.72, -28.2], { doubleAt: 0.3 }); out.eHandle = B.pos(); B.sim(0.3); out.bathdoor = B.flag('bathdoor');
  B.sim(3); out.bathdoorLater = B.flag('bathdoor'); out.keyholeFlag = B.flag('sock:keyhole');
  // ---------------- 4 bathroom: route up to the bath stool, HOT, duck, boost into the vent
  both(() => { B.tp([36.5, 0, -43.5]); B.jumpTo([36.5, 1.2, -45.8]); B.jumpTo([36.5, 2.4, -47.8]); B.jumpTo([36.6, 4.0, -51.8]); B.jumpTo([36.0, 5.6, -56.0]); out['stool_' + g.me] = B.pos(); });
  B.as('nico'); B.walk(P('btn_tap'), { maxSec: 2 }); B.sim(0.2); out.tap = L.active('tap');
  both(() => { B.tp([35.0, 5.65, -56.5]); B.jumpTo([31.6, 5.45, -57.0], { double: false }); out['onDuck_' + g.me] = B.pos(); });
  // ride: keep both on the back (the bot moves them along with the box)
  B.as('nico'); B.tp([31.4, 5.5, -57.0]); B.sim(0.2);
  B.as('eileen'); B.tp([31.4, 7.4, -57.0]); B.sim(0.2);
  B.sim(10); out.duckX = +L.dyn('DUCK').position.x.toFixed(2); out.nicoRide = B.g.players.nico.pos.toArray().map((v) => +v.toFixed(2)); out.eileenRide = B.pos();
  B.jumpTo([21.0, 9.8, -61.9], { doubleAt: 0.5 }); out.vent = B.pos();
  B.walk([21, 9.8, -63.0], { maxSec: 2 }); B.walk([11.0, 9.8, -63.0], { maxSec: 6 }); B.walk([7.5, 9.0, -62.0], { maxSec: 3 }); out.dresser = B.pos();
  B.walk([9.3, 9, -50.9], { maxSec: 4 }); B.jumpTo([10.2, 10.72, -48.4], { doubleAt: 0.3 }); out.bedHandle = B.pos(); out.stomp = B.use(); B.sim(2.5); out.bedDoor = B.flag('lever:bedhandle');
  // ---------------- 5/6 bedroom, pets corner
  L.setFlag('en:robot5');
  both(() => { B.tp([-31.0, 0.05, -46]); B.jumpTo([-35.7, 1.3, -46]); B.sim(0.3); out['plush_' + g.me] = B.pos(); out['bbj_' + g.me] = B.jumpTo([-39.5, 2.4, -46]); let maxY = 0, pressed = false; for (let i = 0; i < 150; i++) { B.face([-47.5, 7.4, -41]); const pr = !pressed && g.local.body.vel.y < 0.5 && g.local.pos.y > 4; if (pr) pressed = true; B.sim(1 / 60, { move: { x: 0, y: g.local.pos.y > 2.6 ? 1 : 0 }, press: pr ? ['jump'] : [], down: ['jump'] }); maxY = Math.max(maxY, g.local.pos.y); if (g.local.body.grounded && g.local.pos.y > 7) break; } B.sim(0.5); out['desk_' + g.me] = B.pos(); out['bbMax_' + g.me] = +maxY.toFixed(2); });
  both(() => { B.tp([-45.5, 7.45, -43.5]); B.jumpTo([-43, 7.0, -48.5]); out['sideboard_' + g.me] = B.pos(); });
  // Eileen through the tube into the cage, latch
  B.as('eileen'); B.tp([-45.2, 7.05, -57.6]); B.walk([-45.2, 7.35, -62.5], { maxSec: 4 }); out.inCage = B.pos();
  B.as('nico'); B.tp([-45.2, 7.05, -57.6]); B.walk([-45.2, 7.35, -62.5], { maxSec: 3 }); out.nicoTube = B.pos();
  B.as('eileen'); B.walk(P('cage_latch'), { maxSec: 4 }); out.latch = B.use(); B.sim(2.5); out.cageOpen = B.flag('door:cage');
  B.as('nico'); B.tp([-42.5, 7.05, -68]); B.walk([-46.5, 7.35, -68], { maxSec: 4 }); out.nicoInCage = B.pos();
  // run in the wheel
  const w = P('wheel'); B.tp([w[0], w[1] + 0.05, w[2] - 0.5]); for (let i = 0; i < 360; i++) { B.face([w[0], w[1], w[2] + 5]); B.sim(1 / 60, { move: { x: 0, y: 1 } }); } out.power = B.flag('cage:power');
  // ride the lift up (Eileen), take the hook
  B.as('eileen'); const lift = L.movers.find((m) => m.mesh.name === 'LIFT');
  for (let k = 0; k < 900 && lift.box.max.y > 7.8; k++) B.sim(1 / 60);
  B.tp([lift.box.cx, lift.box.max.y + 0.05, lift.box.cz]); B.sim(0.1);
  for (let k = 0; k < 900 && lift.box.max.y < 10.95; k++) B.sim(1 / 60); out.liftTop = B.pos();
  B.walk(P('hook'), { maxSec: 4 }); out.takeHook = B.use();
  // terrarium: Nico slides the door, updraft lifts Nico up to the frame
  B.as('nico'); B.tp([-43.2, 7.05, -52]); B.walk(P('terra_handle'), { maxSec: 3 }); out.terraLever = B.use(); B.sim(2.5); out.terraOpen = B.flag('door:terra');
  B.walk([-46.0, 7.4, -53.6], { maxSec: 4 }); out.inTerra = B.pos(); B.walk([-47.3, 7.4, -52.8], { maxSec: 2 }); B.sim(2.2); out.updraftY = B.pos()[1];
  B.walk([-46.3, 13.5, -49.0], { maxSec: 3 }); B.sim(1); out.onLid = B.pos(); B.walk(P('frame'), { maxSec: 2 }); out.takeFrame = B.use();
  // ---------------- 7 bed: duvet ramp, pillows bounce to the headboard
  both(() => { B.tp([-24, 0.05, -60]); B.walk([-24, 6, -73], { maxSec: 5 }); out['onBed_' + g.me] = B.pos(); B.walk([-24, 7, -84.0], { maxSec: 5 }); B.jumpTo([-24, 7, -88.5], { double: false });
    let maxY = 0, pressed = false; for (let i = 0; i < 160; i++) { B.face([-24, 11, -91.5]); const pr = !pressed && g.local.body.vel.y < 0.5 && g.local.pos.y > 8; if (pr) pressed = true; B.sim(1 / 60, { move: { x: 0, y: g.local.pos.y > 8 ? 1 : 0.15 }, press: pr ? ['jump'] : [], down: ['jump'] }); maxY = Math.max(maxY, g.local.pos.y); if (g.local.body.grounded && g.local.pos.y > 10.5) break; }
    B.sim(1); out['headboard_' + g.me] = B.pos(); out['pillowMax_' + g.me] = +maxY.toFixed(2); });
  B.as('eileen'); B.tp([-24, 11.05, -91.4]); B.sim(0.2); out.putHook = B.use();
  B.as('nico'); B.tp([-25, 11.05, -91.4]); B.sim(0.2); out.putFrame = B.use(); B.sim(0.3);
  out.qte = g.qte.active;
  return out;
});
console.log(JSON.stringify(r, null, 1));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 60; i++) B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: (a) => a === 'interact' }); });
await page.waitForTimeout(800);
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:apartment')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
