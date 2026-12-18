// Scripted playthrough of the finale 'blueprint' with real movement physics.
//   node duo/tools/test/blueprint.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('blueprint');
const r = await page.evaluate(() => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const yaw = (a) => { g.local.yaw = a; };
  const S = Math.PI, W = -Math.PI / 2, E = Math.PI / 2, Nz = 0;
  const M = (n) => L.marker(n).pos.toArray();
  const deaths = { n: 0, list: [] };
  for (const p of Object.values(g.players)) { const o = p.respawn.bind(p); p.respawn = () => { deaths.n++; deaths.list.push(p.who + '@' + p.pos.toArray().map((v) => v.toFixed(1))); o(); }; }
  const sec = (n) => { out['§' + n] = deaths.n; };
  const jump = (p, o = {}) => {
    B.face(p);
    B.sim(1 / 60, { press: ['jump'], move: { x: 0, y: 1 } });
    for (let t = 0; t < 2.5; t += 1 / 60) {
      const d = Math.hypot(p[0] - g.local.pos.x, p[2] - g.local.pos.z);
      B.face(p);
      B.sim(1 / 60, { move: { x: 0, y: d < 0.4 ? 0 : 1 }, press: Math.abs(t - (o.doubleAt ?? 0.3)) < 1 / 120 && o.double !== false ? ['jump'] : [], down: ['jump'] });
      if (g.local.body.grounded && t > 0.2) break;
    }
    return B.pos();
  };
  const both = (fn) => { for (const w of ['nico', 'eileen']) { B.as(w); fn(w); } };
  const boost = (nicoAt, target, o = {}) => {
    B.as('nico'); B.tp(nicoAt); B.sim(0.4);
    B.as('eileen'); B.tp([nicoAt[0], nicoAt[1] + 1.85, nicoAt[2]]); B.sim(0.4);
    out.onHead = g.local.body.ground?.tag;
    return jump(target, { doubleAt: o.doubleAt ?? 0.45 });
  };
  for (const id of ['s1', 's2', 's3', 'p1', 'p2']) L.setFlag('en:' + id); // enemies: bonk/stomp are tested in the beach run

  // ---------------- B1 the plan
  B.as('nico'); B.tp([-18, 0, -7.2]); yaw(S); B.bonk(); out.paperball = B.flag('brk:paperball');
  B.as('eileen'); B.tp([-18, 0, -5]); B.sim(0.6, { down: ['ability'] }); out.libraryReveal = +L.hiddens.find((h) => h.id === 'library').reveal.toFixed(2);
  B.tp([16, 0, -18.5]); B.walk([16, 0, -24.3], { maxSec: 4 }); out.eileenUnder = B.pos(); out.gatePrompt = B.use(); B.sim(2);
  out.gate = B.flag('door:gateL');
  B.as('nico'); B.tp([16, 0, -18.5]); B.walk([16, 0, -24.3], { maxSec: 3 }); out.nicoUnder = B.pos()[2];
  B.tp([0, 0, -18.5]); B.walk([0, 0, -28], { maxSec: 5 }); out.nicoThroughGate = B.pos();
  sec('B2');
  // ---------------- B2 scaffold
  both(() => {
    B.tp([24.5, 0, -49]); B.walk([24.5, 0, -59.6], { maxSec: 5 }); B.walk([26.0, 2.5, -61.2], { maxSec: 2 }); B.walk([27.5, 2.5, -60.2], { maxSec: 2 }); B.walk([27.5, 5, -52.4], { maxSec: 4 });
    B.walk([23, 5, -52.4], { maxSec: 3 }); B.walk([18, 5, -58.5], { maxSec: 4 });
  });
  out.onL1 = B.pos();
  both(() => { B.tp([1.6, 5, -58.5]); jump([-2.8, 5, -58.5]); });
  out.pastGap = B.pos();
  const hoist = L.movers[0];
  for (let i = 0; i < 2000 && !(hoist.box.max.y < 5.05); i++) B.sim(1 / 60);
  both(() => { B.tp([-21, 5, -58.5]); B.walk([-24.9, 5, -58.5], { maxSec: 2 }); });
  B.as('nico'); out.onHoist = g.local.body.ground === hoist.box;
  for (let i = 0; i < 2000 && !(hoist.box.max.y > 9.95); i++) B.sim(1 / 60);
  both(() => { B.walk([-18, 10, -58.5], { maxSec: 3 }); });
  out.onL2 = B.pos();
  const buckets = L.pendulums;
  B.as('nico');
  for (const [i, x] of [[0, -10], [1, 4]]) {
    B.walk([x - 2.5, 10, -58.5], { maxSec: 6 });
    let pz = -99; for (let k = 0; k < 600; k++) { const tp = buckets[i].tip; if (tp && pz <= -58.5 && tp.z > -58.5) break; pz = tp ? tp.z : -99; B.sim(1 / 60); }
    B.walk([x + 2.5, 10, -56.2], { maxSec: 3 });
  }
  out.pastBuckets = B.pos(); out.deathsBuckets = deaths.n;
  out.eileenL3 = boost([14.0, 10, -60.0], [14.0, 15, -57.4], { doubleAt: 0.5 });
  B.walk([20, 15, -56.0], { maxSec: 4 }); out.foldPrompt = B.use(); B.sim(1.5); out.fold = B.flag('lever:fold');
  B.as('nico'); B.tp([16.5, 10, -59.9]);
  for (const m of L.markers('fstep')) jump(m.pos.toArray(), { double: false });
  B.walk([12.0, 15, -57.0], { maxSec: 3 }); out.nicoL3 = B.pos();
  out.photo1Wall = boost([-19.0, 15, -61.0], [-19.0, 18.4, -63.6]); B.walk([-19, 18.4, -64], { maxSec: 1 }); out.photo1 = B.flag('col:photo1');
  both(() => { B.tp([-14, 15, -58.2]); B.walk([-17, 15, -58.2], { maxSec: 3 }); out['zip_' + g.me] = B.use(); B.sim(9); out['roof_' + g.me] = B.pos(); });
  sec('B3');
  // ---------------- B3 site office
  both(() => { B.walk([12, 10.5, -97.5], { maxSec: 4 }); B.sim(1.5); });
  out.ground = B.pos();
  L.setFlag('code:office'); B.sim(3); out.officeOpen = B.flag('door:office');
  B.as('nico'); B.tp([10.5, 0, -95]); B.walk([10.5, 1, -101], { maxSec: 5 }); B.walk([9.1, 1, -105.3], { maxSec: 4 }); yaw(W); B.bonk(); out.locker = B.flag('brk:locker');
  B.walk([8.4, 1, -105.3], { maxSec: 2 }); out.fusePrompt = B.use(); B.sim(0.2); out.carry = g.local.carrying?.id;
  out.photo2Shelf = boost([27.8, 1, -103.6], [29.0, 6.3, -103.6]); out.photo2 = B.flag('col:photo2');
  // carry the fuse across on the hanging bricks
  B.as('eileen'); B.tp([4, 0, -114]);
  B.as('nico'); B.tp([10.5, 1, -101]); B.walk([10.5, 0, -95.5], { maxSec: 5 }); B.walk([0, 0, -112], { maxSec: 8 });
  jump([0, 0.78, -115.0], { double: false }); jump([0, 1.55, -116.0], { double: false }); jump([0, 2.3, -117.1], { double: false }); out.onStack = B.pos();
  const load = L.movers[1];
  for (let i = 0; i < 3000; i++) { if (load.box.cz < -121) break; B.sim(1 / 60); }
  for (let i = 0; i < 3000; i++) { if (load.box.cz > -119.7) break; B.sim(1 / 60); }
  B.walk([0, 2.45, -119.6], { maxSec: 1.5 }); out.onLoad = g.local.body.ground === load.box;
  B.as('eileen'); B.tp([0, 2.3, -117.0]); B.walk([0.8, 2.45, -119.0], { maxSec: 1.2 });
  for (let i = 0; i < 3000; i++) { if (load.box.cz < -138.5) break; B.sim(1 / 60); }
  both(() => { B.walk([0, 2.3, -141.4], { maxSec: 2 }); B.walk([0, 0, -145.5], { maxSec: 3 }); });
  out.acrossPit = [B.pos(), g.players.nico.pos.toArray().map((v) => +v.toFixed(2)), g.players.nico.carrying?.id];
  sec('B4');
  // ---------------- B4 brickyard: spinning pan to the island (Eileen), Sokoban + heavy button (Nico)
  B.as('eileen'); B.tp([-1.3, 0, -145.2]); jump([-5.6, 0.8, -144.2]); jump([-10.5, 1.0, -144]); B.walk([-14.0, 1.0, -147.6], { maxSec: 2 }); jump([-14.5, 0.12, -151.2]); out.eileenIsland = B.pos();
  B.as('nico'); B.tp([8.0, 0, -151.0]);
  const push = (to, dir) => { B.walk(to, { maxSec: 4 }); yaw(dir); B.bonk(); B.sim(0.35); };
  push([9.0, 0, -151], E); push([11.0, 0, -151], E); push([13.0, 0, -151], E); push([15.0, 0, -151], E);
  B.walk([15.0, 0, -149.0], { maxSec: 3 }); push([19.0, 0, -149.0], S); push([19.0, 0, -151.0], S); push([19.0, 0, -153.0], S); push([19.0, 0, -155.0], S);
  out.crateA = L.crates[0].center.toArray().map((v) => +v.toFixed(2));
  B.walk([19.0, 0, -156.6], { maxSec: 2 }); jump([19.0, 2.0, -158.8]); jump([20.5, 3.4, -161.5]); B.walk([21.0, 3.4, -163.0], { maxSec: 2 }); B.sim(0.2);
  out.onStack = B.pos(); out.rollActive = L.active('roll');
  B.as('eileen'); B.walk([-16.0, 0.12, -157.0], { maxSec: 3 }); B.walk([-22.0, 0.12, -153.0], { maxSec: 3 }); out.holdPrompt = B.use(); B.sim(0.5); out.hold = B.flag('lever:hold');
  B.as('nico'); B.tp([-1.3, 0, -145.2]); jump([-5.6, 0.8, -144.2]); jump([-10.5, 1.0, -144]); B.walk([-14.0, 1.0, -147.6], { maxSec: 2 }); jump([-14.5, 0.12, -151.2]);
  B.walk([-14.0, 0.12, -158.6], { maxSec: 4 }); out.genPrompt = B.use(); B.sim(0.5); out.gen = B.flag('sock:gen');
  sec('B5');
  // ---------------- B5 the hoist up to the house
  const hoist2 = L.movers[2];
  for (let i = 0; i < 3000; i++) { if (hoist2.box.max.y > 1.0) break; B.sim(1 / 60); }
  for (let i = 0; i < 3000; i++) { if (hoist2.box.max.y < 0.4) break; B.sim(1 / 60); }
  both(() => { B.tp([0, 0, -162]); B.walk([0, 0.3, -165.8], { maxSec: 2 }); });
  for (let i = 0; i < 3000; i++) { if (hoist2.box.max.y > 7.95) break; B.sim(1 / 60); }
  both(() => { B.walk([0, 8, -170.5], { maxSec: 3 }); B.walk([0, 8, -177], { maxSec: 3 }); });
  out.inHouse = B.pos();
  sec('B6');
  // ---------------- B6 memory lane
  B.as('nico'); B.walk([0, 8, -231], { maxSec: 14 }); out.doors = ['door_L1', 'door_R1', 'door_L3', 'door_R5'].map((d) => B.flag('door:' + d));
  B.tp([0, 8, -204]); B.walk([-3.0, 8, -204], { maxSec: 3 }); B.walk([-5.5, 8, -206], { maxSec: 3 }); yaw(W); B.bonk(); out.giftbox = B.flag('brk:giftbox'); B.walk([-7, 8, -206], { maxSec: 2 }); out.photo3 = B.flag('col:photo3');
  B.as('eileen'); B.tp(M('mk_mat_R')); B.as('nico'); B.tp(M('mk_mat_L')); B.sim(2.5); out.livingDoor = B.flag('door:ldoorL');
  both(() => { B.walk([0, 8, -238.5], { maxSec: 3 }); B.walk([0.6 * (g.me === 'nico' ? -1 : 1), 8, -241.2], { maxSec: 3 }); });
  B.sim(0.3); out.qte = g.qte.active;
  out.deaths = { n: deaths.n, last: deaths.list.slice(-10) };
  return out;
});
console.log(JSON.stringify(r, null, 1));
for (let k = 0; k < 4; k++) {
  await page.evaluate(() => window.__bot.sim(0.3));
  console.log('qte active:', await page.evaluate(() => window.__bot.g.qte.active));
  await page.evaluate(() => { const B = window.__bot; for (let i = 0; i < 60; i++) B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: (a) => a === 'interact' }); });
  await page.waitForTimeout(1800);
  await page.evaluate(() => window.__bot.sim(0.2));
}
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:blueprint')));
await page.waitForTimeout(800);
console.log('complete shown:', await page.evaluate(() => !document.getElementById('complete').classList.contains('hidden')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
