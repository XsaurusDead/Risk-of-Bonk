// Scripted playthrough of chapter 1 with real movement physics.  node duo/tools/test/subway.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('subway');
const r = await page.evaluate(() => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const both = (fn) => { B.as('nico'); fn('nico'); B.as('eileen'); fn('eileen'); };
  // 1: push the napkin pack west twice
  B.as('nico'); B.tp([2.2, 0, 28]); B.face([-10, 0, 28]); g.local.yaw = -Math.PI / 2;
  B.walk([0.6, 0, 28]); B.face([-10, 0, 28]); g.local.yaw = -Math.PI / 2; B.bonk(); B.sim(0.4);
  B.walk([-2.0, 0, 28]); B.face([-10, 0, 28]); g.local.yaw = -Math.PI / 2; B.bonk(); B.sim(0.4);
  const crate = L.crates[0];
  out.crateX = +crate.center.x.toFixed(2);
  // climb: floor -> crate -> seat (both)
  both(() => { B.tp([-3.2, 0, 28]); B.jumpTo([-6.7, 1.8, 28]); out['onCrate_' + g.me] = B.pos()[1]; B.jumpTo([-10, 4, 28.5]); out['onSeat_' + g.me] = B.pos()[1]; });
  // boost: eileen on nico's head on the seat -> table
  B.as('nico'); B.tp([-10, 4.0, 27.5]); B.sim(0.3);
  B.as('eileen'); B.tp([-10, 6.2, 27.5]); B.sim(0.4); out.eileenOnHead = B.g.local.body.ground?.tag;
  B.jumpTo([-10, 7.4, 21], { doubleAt: 0.45 }); out.eileenTable = B.pos();
  // pull the napkin -> ramp; nico walks up the ramp
  B.walk([-8, 7.4, 17.6]); out.napkinPrompt = B.use(); B.sim(1); out.ramp = B.flag('lever:napkin');
  B.as('nico'); B.tp([-10, 4.0, 27.5]); B.walk([-10, 7.4, 20.5], { maxSec: 5 }); out.nicoTable = B.pos();
  // salt shaker -> dispenser -> zipline (both)
  both(() => { B.tp([-12.6, 7.4, 18.6]); B.jumpTo([-12.6, 9.4, 16.0]); out['shaker_' + g.me] = B.pos()[1]; B.jumpTo([-8.0, 11.4, 15.6]); out['dispenser_' + g.me] = B.pos()[1];
    out['zip_' + g.me] = B.use(); B.sim(7); out['afterZip_' + g.me] = B.pos(); });
  // 2: fizz — eileen on button A, nico floats up at the nozzle
  B.as('eileen'); B.tp([-46, 9.8, 3.2]); B.sim(0.3); out.fizzA = L.active('fizzA');
  B.as('nico'); B.tp([-40.3, 9.8, 3.0]); B.sim(1.6); out.nicoFizzY = B.pos()[1];
  B.walk([-40.3, 19.5, 0.0], { maxSec: 2 }); B.sim(1); out.nicoOnMachine = B.pos();
  B.walk([-36, 19.5, -0.5]); B.sim(0.3); out.fizzB = L.active('fizzB');
  B.as('eileen'); B.tp([-40.3, 9.8, 3.0]); B.sim(1.6); B.walk([-40.3, 19.5, 0.0], { maxSec: 2 }); B.sim(0.5); out.eileenOnMachine = B.pos(); B.as('nico');
  B.walk([-38, 19.5, 0.8]); out.strawPrompt = B.use(); B.sim(1.5); out.bridge = L.boxes.filter((b) => b.solid).length;
  // walk the straw to the counter
  B.tp([-32, 9.5, 1.5]); B.jumpTo([-32, 10.6, -0.5]); B.walk([-32, 10.6, -6.8]); B.walk([-31.3, 9.9, -8.0]); B.sim(0.5); out.onCounter = B.pos();
  // 3: knife — wait until it lifts, run under
  for (let i = 0; i < 400 && !(((L.time / 3.4) % 1) > 0.56 && ((L.time / 3.4) % 1) < 0.6); i++) B.sim(1 / 60);
  B.tp([-31.3, 9.9, -8.0]); B.face([-29, 9.5, -8]); out.knifeLog = []; for (let i = 0; i < 12; i++) { B.sim(0.05, { move: { x: 0, y: 1 } }); out.knifeLog.push(B.pos()[0] + ':' + ((L.time / 3.4) % 1).toFixed(2) + ':' + g.local.events.join('|') + ':' + g.me); } out.pastKnife = B.pos();
  B.walk([-28.9, 9.5, -11]); g.local.yaw = Math.PI / 2; B.bonk(); out.gloves = B.flag('brk:gloves');
  B.walk([-21, 9.8, -10.8]); out.cheese = B.use(); B.sim(0.2); out.carry = g.local.carrying?.id;
  // carry to the socket
  B.tp([11, 10.7, -12.5]); B.sim(0.2); out.place = B.use();
  for (const [k, p] of [['lettuce', [-16.35, 8.2, -12.4]], ['tomato', [-13.35, 8.2, -10.5]], ['olive', [-1.35, 8.2, -10.0]]]) {
    B.tp([p[0], 8.2, p[2] + 0.6]); B.sim(0.2); out['take_' + k] = B.use();
    const s = L.sockets.find((x) => x.id === k); B.tp([s.pos.x, 10.7, s.pos.z - 1.2]); B.sim(0.2); out['put_' + k] = B.use();
  }
  B.sim(0.2); out.sandwich = B.flag('sandwich');
  // 4: hidden onion platforms (eileen notices)
  B.as('eileen'); B.tp([-8.4, 8.2, -13.9]); B.sim(0.8, { down: ['ability'] }); out.onionSolid = L.hiddens.filter((h) => h.id.startsWith('onion')).map((h) => h.box.solid);
  // 5: tray ride
  B.as('nico'); B.tp([14, 9.5, -14.2]);
  for (let i = 0; i < 900; i++) { const tr = L.movers[0].box; if (tr.cz > -16.8) break; B.sim(1 / 60); }
  B.walk([14, 9.45, -16.6], { maxSec: 2 }); B.sim(0.2); out.onTray = g.local.body.ground === L.movers[0].box;
  B.sim(4.2); out.trayEnd = B.pos();
  // oven run (wait for a cycle start), conveyor helps
  B.tp([14.8, 10.2, -35]); const deathsBefore = g.local.events.length;
  for (let i = 0; i < 600; i++) { const u = (L.time * 0.42) % 1; if (u > 0.42 && u < 0.45) break; B.sim(1 / 60); }
  const start = B.pos();
  { const coils = [19.5, 23.0, 26.5, 30.0]; let i = 0;
    for (let k = 0; k < 2400 && g.local.pos.x < 35; k++) {
      const x = g.local.pos.x, next = coils[i]; let mv = 1;
      if (next !== undefined && x > next - 2.2 && x < next - 0.6) { const u = (L.time * 0.42 + i * 0.27) % 1; if (!(u > 0.36 && u < 0.86)) mv = -0.55; }
      if (next !== undefined && x > next + 0.8) i++;
      B.face([40, 10.2, -35]); B.sim(1 / 60, { move: { x: 0, y: mv } });
    } }
  B.walk([37, 9.5, -35], { maxSec: 4 }); out.oven = { start, end: B.pos() };
  // cups up, zipline to the register
  B.tp([37, 9.5, -40]); for (const [x, z, h] of [[38.5, -40, 1.8], [40.1, -38.5, 3.6], [41.7, -40, 5.4], [43.3, -38.5, 7.2], [44.9, -40, 9.0], [46.5, -38.5, 10.8], [47, -38.5, 10.8]]) { B.jumpTo([x, 9.5 + h, z]); }
  out.cupsTop = B.pos(); out.zip2 = B.use(); B.sim(6); out.afterZip2 = B.pos();
  // 6: code + QTE
  L.setFlag('code:till'); B.as('eileen'); B.tp([27, 9.5, -11]); B.as('nico'); B.tp([28, 9.5, -10]); B.sim(0.5);
  out.qte = g.qte.active;
  return out;
});
console.log(JSON.stringify(r, null, 1));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 40; i++) B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: () => false }); });
await page.waitForTimeout(500);
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:subway')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
