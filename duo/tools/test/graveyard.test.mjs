// Scripted playthrough of "Grave Matters" with real movement physics.  node duo/tools/test/graveyard.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('graveyard');
const run = (fn) => page.evaluate(fn);
await run(() => {
  const B = window.__bot, g = B.g, L = g.level;
  B.until = (fn, max = 30) => { for (let t = 0; t < max; t += 1 / 30) { if (fn()) return true; B.sim(1 / 30); } return false; };
  // directions: s = towards -z, n = towards +z
  B.push = (dir) => { g.local.yaw = { e: Math.PI / 2, w: -Math.PI / 2, s: Math.PI, n: 0 }[dir]; B.bonk(); B.sim(0.4); };
  B.mover = (name) => L.movers.find((m) => m.mesh?.name === name);
  B.r = (v) => v.map((x) => +x.toFixed(2));
  B.clear = (ids) => ids.forEach((id) => L.setFlag('en:' + id)); // (players stomp / bonk them; tested separately)
});
const out = {};
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.sim(0.2);
  // enemies: Nico bonks a skeleton, Eileen stomps a ghost
  const sk = L.enemies.find((e) => e.id === 'sk2');
  B.as('nico'); B.tp([sk.pos.x + 1.0, 0, sk.pos.z]); g.local.yaw = -Math.PI / 2; B.bonk(); o.bonkSkeleton = B.flag('en:sk2');
  const gh = L.enemies.find((e) => e.id === 'gh3');
  B.as('eileen'); B.tp([gh.pos.x, 1.9, gh.pos.z]); B.sim(0.25); o.stompGhost = B.flag('en:gh3');
  B.clear(['gh1', 'gh2', 'gh4', 'sk1', 'sk3', 'sk4', 'sk5', 'ft1', 'ft2', 'ft3', 'ft4', 'ft5', 'rv1', 'rv2']);
  // photo 1: boost onto the mausoleum roof
  B.as('nico'); B.tp([24, 0, -7.0]); B.sim(0.3);
  B.as('eileen'); B.tp([24, 2.0, -7.0]); B.sim(0.4); o.onHead = g.local.body.ground?.tag;
  B.jumpTo([24, 4.6, -10.0], { doubleAt: 0.5 }); o.roof = B.pos(); B.walk([24, 4.6, -13.5], { maxSec: 3 }); B.sim(0.3); o.photo1 = B.flag('col:photo1');
  // walk to the pumpkin patch
  B.as('nico'); B.tp([-20, 0, 0]); B.walk([-40, 0, 0], { maxSec: 6 }); o.patch = B.pos();
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  const pxz = (i, j) => [-64 + 2.5 * i + 1.25, 20 - 2.5 * j - 1.25];
  const push = (c, dir) => { const off = { s: [0, 1.5], n: [0, -1.5], e: [-1.5, 0], w: [1.5, 0] }[dir]; const left = B.walk([c.center.x + off[0], 0, c.center.z + off[1]], { maxSec: 10 }); B.push(dir); return dir + ':' + left.toFixed(2) + '>' + B.r([c.center.x, c.center.z]).join('/'); };
  B.as('nico');
  const A = L.crates.find((c) => c.id === 'pumpkinA'), Bp = L.crates.find((c) => c.id === 'pumpkinB');
  o.logA = [];
  B.tp([pxz(4, 2)[0], 0, pxz(4, 2)[1]]);
  for (const d of ['s', 's']) o.logA.push(push(A, d));
  B.walk([pxz(2, 5)[0], 0, pxz(2, 5)[1]], { maxSec: 6 }); // around to the west side
  for (const d of ['e', 'e', 'e', 'e']) o.logA.push(push(A, d));
  B.walk([pxz(9, 5)[0], 0, pxz(9, 5)[1]], { maxSec: 6 });
  for (const d of ['s', 's', 's', 's']) o.logA.push(push(A, d));
  o.PA = L.plates.find((p) => p.id === 'PA').pressed;
  o.logB = [];
  B.tp([pxz(6, 15)[0] + 2.5, 0, pxz(6, 15)[1]]); B.walk([pxz(6, 15)[0] - 0.01, 0, pxz(6, 15)[1] + 0.5], { maxSec: 4 });
  o.logB.push(push(Bp, 'n'));
  B.walk([pxz(8, 11)[0], 0, pxz(8, 11)[1]], { maxSec: 6 });
  for (const d of ['w', 'w', 'w', 'w']) o.logB.push(push(Bp, d));
  B.walk([pxz(2, 10)[0], 0, pxz(2, 10)[1]], { maxSec: 8 });
  o.logB.push(push(Bp, 's'));
  o.PB = L.plates.find((p) => p.id === 'PB').pressed;
  B.sim(2); o.gate = B.flag('door:gate0');
  B.tp([0, 0, -20]); B.walk([0, 0, -31], { maxSec: 6 }); o.chapel = B.pos();
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  // organ: a pedal without air first, then Eileen on the bellows, Nico plays Bat Rose Moon Skull
  B.as('nico'); B.tp([-4.5, 0, -66.6]); B.walk([-4.5, 0, -67.8], { maxSec: 2 }); B.sim(0.3); B.walk([-4.5, 0, -66.3], { maxSec: 2 });
  B.as('eileen'); B.tp([7, 0, -67.5]); B.walk([7, 0, -69.2], { maxSec: 2 }); B.sim(0.3); o.bellows = L.plates.find((p) => p.id === 'bellows').pressed;
  B.sim(0.5, { down: ['ability'] });
  B.as('nico');
  for (const x of [1.5, -4.5, -1.5, 1.5, 4.5]) { B.walk([x, 0, -66.3], { maxSec: 3 }); B.walk([x, 0, -67.8], { maxSec: 2 }); B.sim(0.3); }
  o.organ = B.flag('organ:done');
  B.sim(4); B.tp([0, 0, -50.5]); B.walk([0, -8, -63.0], { maxSec: 6 }); o.crypt = B.pos();
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  const cxz = (i, j) => [-12 + 4 * i, -64 - 4 * j];
  const go = (cells, opt = {}) => { for (const [i, j] of cells) { const [x, z] = cxz(i, j); B.walk([x, -8, z], { maxSec: 6, ...opt }); } return B.pos(); };
  // nico can't crawl
  B.as('nico'); B.tp([0, -8, -65]); o.nicoCrawl = go([[3, 1], [3, 2], [3, 3], [4, 3]]);
  // eileen crawls -> lever v1
  B.as('eileen'); B.tp([0, -8, -65]); o.eileenCrawl = go([[3, 1], [3, 2], [3, 3], [4, 3], [5, 3], [6, 3], [6, 2]]);
  B.walk([12, -8, -72.2], { maxSec: 2 }); o.v1 = B.use(); B.sim(4); o.g1 = B.flag('door:g1');
  // nico through the gate, bonks the wall
  B.as('nico'); B.tp([0, -8, -68]); o.nicoGate = go([[4, 1], [5, 1], [6, 1], [7, 1], [8, 1], [8, 2], [8, 3]]);
  B.walk([20, -8, -79.3], { maxSec: 2 }); g.local.yaw = Math.PI; B.bonk(); o.wall = B.flag('brk:wall');
  o.nicoPast = go([[8, 4], [8, 5]]);
  // eileen across the hidden bridge (noticing) to the button
  B.as('eileen'); B.tp([20, -8, -84]); B.sim(0.6, { down: ['ability'] }); o.bridgeSolid = L.hiddens.filter((h) => h.id.startsWith('hb')).map((h) => h.box.solid);
  for (const x of [15, 10, 6, 2, 0]) B.walk([x, -8, -84], { maxSec: 4, down: ['ability'] });
  o.eileenButton = B.pos(); B.sim(0.2); o.btn = L.active('crypt');
  // nico runs through the timed gate to the lever behind it
  B.as('nico'); o.nicoAtT = B.pos(); go([[8, 6], [8, 7]]); o.nicoPastT = B.pos();
  go([[6, 7], [4, 7], [3, 7]]); B.walk([0, -8, -92.4], { maxSec: 2 }); o.v2 = B.use(); B.sim(1); o.v2flag = B.flag('lever:v2');
  // photo 2: the coffin in the west dead end
  B.tp([-8, -8, -79]); B.walk([-8, -8, -82.6], { maxSec: 2 }); g.local.yaw = Math.PI; B.bonk(); o.coffin = B.flag('brk:coffin'); B.walk([-8, -8, -84.3], { maxSec: 3 }); B.sim(0.3); o.photo2 = B.flag('col:photo2');
  // up the ramp into the mausoleum
  B.tp([-8, -8, -92]); B.walk([-24.5, 0, -92], { maxSec: 8 }); o.maus = B.pos();
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('eileen'); B.tp([-32, 0, -92]); B.sim(0.6, { down: ['ability'] }); o.ghostCandles = L.hiddens.filter((h) => h.id.startsWith('gc')).map((h) => +h.reveal.toFixed(1));
  B.tp([-31, 0, -87.8]); B.sim(0.2); o.lockPrompt = L.interactable(g.local)?.label; o.lockCode = L.locks.find((l) => l.id === 'maus').code;
  L.setFlag('code:maus'); B.sim(2.5);
  B.walk([-32, 0, -84], { maxSec: 4 }); o.out = B.pos();
  B.walk([0, 0, -80], { maxSec: 10 }); B.walk([16, 0, -78], { maxSec: 6 }); B.walk([21, 0, -77.5], { maxSec: 4 }); o.green = B.pos();
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico');
  B.tp([20.66, 0, -77.53]); o.gpath = []; for (const p of [[24.3, 0, -76], [24.3, 0, -66], [24.3, 0, -58]]) { B.walk(p, { maxSec: 5 }); o.gpath.push(B.pos().join('/')); } o.bank = B.pos();
  const ride = (name, a, b, tgt) => {
    const m = B.mover(name);
    B.sim(0.1);
    B.until(() => Math.abs(m.box.cx - a) > 0.5, 20);
    B.until(() => Math.abs(m.box.cx - a) < 0.004, 20);
    B.walk([m.box.cx, 0, -58], { maxSec: 2, tol: 0.4 }); const on = g.local.body.ground === m.box;
    B.until(() => Math.abs(m.box.cx - b) < 0.004, 20);
    B.walk(tgt, { maxSec: 3 });
    return on;
  };
  o.padA = ride('LILY_A', 27.6, 31.8, [34.6, 0.2, -58]); o.island = B.pos();
  B.walk([35.2, 0.2, -58], { maxSec: 1 }); o.take = B.use(); B.sim(0.3); o.carry = g.local.carrying?.id;
  B.walk([36, 0.2, -59.6], { maxSec: 2 }); B.walk([37.9, 0.2, -58.6], { maxSec: 2 });
  o.padB = ride('LILY_B', 40.2, 44.4, [47.5, 0, -58]); o.eastBank = B.pos();
  // photo 3: eileen boosts off nico at the potting shelf
  B.as('nico'); const keep = B.pos();
  B.as('eileen'); B.tp([51, 0, -77.2]); B.as('nico'); B.tp([51, 0, -77.2]); B.sim(0.3);
  B.as('eileen'); B.tp([51, 2.0, -77.2]); B.sim(0.4); B.jumpTo([51, 4.6, -79.1], { doubleAt: 0.5 }); B.sim(0.4); o.photo3 = B.flag('col:photo3');
  B.as('nico'); B.tp(keep); B.sim(0.2); o.stillCarry = g.local.carrying?.id;
  B.walk([50, 0, -50], { maxSec: 6 }); B.walk([57, 0, -50], { maxSec: 4 }); B.walk([60.3, 0, -50], { maxSec: 3 }); o.tower = B.pos();
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico');
  B.walk([60.2, 0, -46.2], { maxSec: 3 });
  for (const p of [[66, 2.6, -46.2], [67.8, 3.2, -46.2], [67.8, 6.0, -52.0], [67.8, 6.4, -53.8], [62, 9.4, -53.8], [60.2, 9.6, -53.8], [60.2, 12.4, -48.0], [60.2, 12.8, -46.2]]) B.walk(p, { maxSec: 5 });
  o.loopTop = B.pos();
  const lift = B.mover('LIFT');
  B.until(() => lift.box.max.y < 12.85, 15); B.jumpTo([63.0, 12.8, -49.0], { double: false }); o.onLift = g.local.body.ground === lift.box;
  B.until(() => lift.box.max.y > 23.95, 15); B.sim(0.3); B.walk([64, 24, -46.6], { maxSec: 3 }); o.belfry = B.pos(); o.carry = g.local.carrying?.id;
  o.put = B.use(); B.sim(0.5); o.bell = B.flag('sock:bell');
  B.walk([60.6, 24, -46.4], { maxSec: 4 });
  B.as('eileen'); B.tp([67.4, 24.2, -53.6]); B.sim(0.5);
  o.qte = g.qte.active;
  return o;
}));
console.log(JSON.stringify(out, null, 1));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 40; i++) B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: () => false }); });
await page.waitForTimeout(800);
await page.evaluate(() => window.__bot.sim(1));
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:graveyard')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
