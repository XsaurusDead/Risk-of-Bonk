// Scripted playthrough of "The Enchanted Academy" with real movement physics.  node duo/tools/test/academy.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('academy');
const run = (fn, arg) => page.evaluate(fn, arg);

// helpers inside the page
await run(() => {
  const B = window.__bot, g = B.g, L = g.level;
  B.until = (fn, max = 30) => { for (let t = 0; t < max; t += 1 / 30) { if (fn()) return true; B.sim(1 / 30); } return false; };
  B.both = (fn) => { B.as('nico'); fn('nico'); B.as('eileen'); fn('eileen'); };
  B.push = (dir) => { const yaw = { e: Math.PI / 2, w: -Math.PI / 2, s: Math.PI, n: 0 }[dir]; g.local.yaw = yaw; B.bonk(); B.sim(0.4); };
  B.mover = (name) => L.movers.find((m) => m.mesh?.name === name);
  B.r = (v) => v.map((x) => +x.toFixed(2));
  B.ride = (name, onAt, offAt, offTo, max = 60) => {
    const m = B.mover(name);
    B.sim(0.1);
    const at = (p, tol = 0.004) => Math.hypot(m.box.cx - p[0], m.box.cz - p[2]) < tol;
    B.until(() => at(onAt), max);
    B.walk([m.box.cx, 0, m.box.cz], { maxSec: 3, tol: 0.5 });
    B.dbg = (B.dbg || []).concat([name + ' on ' + B.pos().join('/') + ' cz ' + m.box.cz.toFixed(2) + ' g ' + (g.local.body.ground === m.box)]);
    B.until(() => at(offAt), max);
    B.dbg.push(name + ' end ' + B.pos().join('/') + ' cz ' + m.box.cz.toFixed(2));
    return B.walk(offTo, { maxSec: 5 });
  };
});

const out = {};
// ---- 1 lake
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico');
  B.tp([0, 1.0, 46.6]);
  o.boatA = B.ride('BOAT_A', [0, 0, 43.2], [0, 0, 35.6], [0, 0.9, 32.0]);
  o.onIslandPier = B.pos();
  B.walk([0, 1.1, 25.2], { jumpEvery: 0.8 });
  o.nicoIsland = B.pos();
  B.as('eileen'); B.tp([0, 3.4, 25.2]); B.sim(0.4); o.eileenOnHead = g.local.body.ground?.tag;
  B.jumpTo([0.8, 5.7, 21.5], { doubleAt: 0.55 }); o.eileenRoof = B.pos();
  B.walk([1.6, 5.65, 19.8], { maxSec: 3 }); B.sim(0.3); o.photo1 = B.flag('col:photo1');
  B.as('nico'); B.tp([0, 0.9, 11.5]);
  o.boatB = B.ride('BOAT_B', [0, 0, 6.4], [0, 0, -17.95], [0, 1.0, -21.5], 80);
  o.inCave = B.pos(); o.dbg = B.dbg;
  return o;
}));
// ---- 2 boathouse
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico'); B.tp([-9, 1.0, -36.6]); B.sim(0.3);
  B.as('eileen'); B.tp([-9, 3.0, -36.6]); B.sim(0.4);
  B.jumpTo([-9, 4.6, -40.5], { doubleAt: 0.5 }); o.eileenLoft = B.pos();
  B.walk([-8.5, 4.6, -44.6]); o.hoistLever = B.use(); B.sim(0.5);
  // nico rides the hoist
  B.as('nico'); B.tp([-4.8, 1.0, -38.5]);
  B.until(() => B.mover('HOIST').box.max.y < 1.35, 15); B.walk([-4.8, 1.3, -41.2], { maxSec: 2 });
  B.until(() => B.mover('HOIST').box.max.y > 4.55, 15); B.sim(0.3);
  o.nicoOnHoist = B.pos();
  B.walk([-7.5, 4.6, -41.2], { maxSec: 3 }); o.nicoLoft = B.pos();
  // trunk B: east once (from the west side), then south ×3
  const tb = L.crates.find((c) => c.id === 'trunkB');
  B.walk([-8, 4.6, -45.6]); B.walk([-12.9, 4.6, -45.6]); B.walk([-12.9, 4.6, -43]); B.push('e'); o.tbAfterE = B.r(tb.center.toArray());
  for (let i = 0; i < 3; i++) { B.walk([tb.center.x, 4.6, tb.center.z - 1.95]); B.push('n'); B.sim(0.4); }
  o.tbEnd = B.r(tb.center.toArray()); o.P2 = L.plates.find((p) => p.id === 'P2').pressed;
  // trunk A on the floor: S S S, E, S S S S, E E E
  const ta = L.crates.find((c) => c.id === 'trunkA');
  B.tp([0, 1.0, -26]); B.sim(0.3);
  const pushFrom = (dir) => { const off = { s: [0, 1.95], n: [0, -1.95], e: [-1.95, 0], w: [1.95, 0] }[dir]; const tgt = [ta.center.x + off[0], 1.0, ta.center.z + off[1]]; const d = B.walk(tgt, { maxSec: 8 }); B.push(dir); return d; };
  o.taLog = [];
  for (const d of ['s', 's', 's', 'e', 's', 's', 's', 's', 'e', 'e', 'e']) { const left = pushFrom(d); o.taLog.push(d + ':' + left + '>' + B.r(ta.center.toArray()).join('/')); }
  o.P1 = L.plates.find((p) => p.id === 'P1').pressed;
  B.sim(3); o.doorCave = B.flag('door:cave');
  // ride the lift up
  B.as('nico'); B.tp([7.5, 1.0, -24.5]); B.until(() => B.mover('LIFT').box.max.y < 1.35, 30); B.walk([11, 1.3, -24.5], { maxSec: 3 });
  B.until(() => B.mover('LIFT').box.max.y > 19.9, 30); B.sim(0.5); o.liftTop = B.pos();
  B.walk([5, 20, -24], { maxSec: 4 }); o.court = B.pos();
  return o;
}));
// ---- 3 hall
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico'); B.walk([0, 20, -45], { maxSec: 8 }); B.sim(2); o.hallFront = B.flag('door:hallfront');
  B.walk([0, 20, -53], { maxSec: 8 }); o.inHall = B.pos();
  // dais: both on the lecterns
  B.tp([-5, 21.2, -97.5]); B.walk([-5, 21, -100.6], { maxSec: 4 });
  B.as('eileen'); B.tp([5, 21.2, -97.5]); B.walk([5, 21, -100.6], { maxSec: 4 }); B.sim(0.3);
  o.hallBack = B.flag('door:hallback');
  // hidden candles -> photo 2
  B.tp([-3.5, 21.95, -104.0]); B.sim(0.3); o.onTable = B.pos();
  const steps = [[-3.5, 23.65, -106.5], [-1.0, 25.35, -107.4], [1.6, 27.05, -106.4], [4.0, 28.65, -105.2], [3.0, 30.2, -109]];
  o.climb = [];
  o.hclimb = [];
  for (const s of steps) { B.sim(0.3, { down: ['ability'] }); B.jumpTo(s, { doubleAt: 0.32, down: ['ability'] }); o.hclimb.push(B.pos().join('/')); }
  B.sim(0.5); o.photo2 = B.flag('col:photo2');
  // the stomp: drop onto an armour
  const e = L.enemies.find((x) => x.id === 'arm1');
  B.as('nico'); B.tp([e.pos.x + 1.0, 20, e.pos.z]); B.face([e.pos.x, 20, e.pos.z]); g.local.yaw = -Math.PI / 2; B.bonk(); o.armBonk = B.flag('en:arm1');
  // through the back door
  B.tp([0, 21, -106]); B.walk([0, 20, -114], { maxSec: 6 }); o.towerDoor = B.pos();
  return o;
}));
// ---- 4 stair tower
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico'); B.tp([4.5, 20, -115.5]); B.walk([-6.5, 26.5, -115.5], { maxSec: 6 }); B.walk([-9, 26.5, -118], { maxSec: 3 }); B.walk([-9, 26.5, -120], { maxSec: 3 }); o.W1 = B.pos();
  // S2: board in lane A, ride to lane C, step onto E1
  const s2 = B.mover('STAIR_S2');
  B.until(() => Math.abs(s2.box.cz + 120) < 0.05, 30);
  B.walk([-5, 27.5, -120], { maxSec: 2 }); B.walk([3, 31.2, -120], { maxSec: 3 });
  B.until(() => Math.abs(s2.box.cz + 127.25) < 0.05, 20);
  B.walk([9, 33, g.local.pos.z], { maxSec: 4 }); B.sim(0.3); o.E1 = B.pos();
  // S3: when it's down, walk up to W2
  const s3 = B.mover('STAIR_S3');
  B.until(() => s3.box.min.y > 34, 20); B.until(() => Math.abs(s3.box.min.y - 33) < 0.01, 20);
  B.walk([8.5, 33, -130.6], { maxSec: 3 }); B.walk([-9, 39.5, -130.6], { maxSec: 6 }); B.sim(0.3); o.W2 = B.pos();
  // S4: ride from lane C to lane A, then E2 (as Eileen; Nico stays on the button)
  B.as('eileen'); B.tp([-9, 39.5, -133.6]); B.sim(0.2);
  const s4 = B.mover('STAIR_S4');
  B.until(() => Math.abs(s4.box.cz + 133.6) < 0.05, 30);
  B.walk([-5, 40.5, -133.6], { maxSec: 2 }); B.walk([3, 44.2, -133.6], { maxSec: 3 });
  B.until(() => Math.abs(s4.box.cz + 120) < 0.05, 25);
  B.walk([9, 46, g.local.pos.z], { maxSec: 4 }); B.sim(0.2); o.E2 = B.pos();
  // gate closed, nico on the button, eileen through
  B.walk([11, 46, -119], { maxSec: 3 }); B.walk([14, 46, -119], { maxSec: 2 }); o.blocked = B.pos();
  B.as('nico'); B.tp([-10.5, 39.6, -128]); B.sim(0.5); o.btn = L.active('tower');
  B.as('eileen'); B.sim(0.5); B.walk([15.5, 46, -120], { maxSec: 4 }); o.through = B.pos();
  o.lever = B.use(); B.sim(1); o.gateLever = B.flag('lever:tower');
  B.sim(10); B.walk([19.5, 46, -119], { maxSec: 4 }); B.walk([23, 46, -119], { maxSec: 4 }); o.library = B.pos();
  return o;
}));
// ---- 5 library
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('eileen');
  // up the gallery stair
  B.tp([25, 46, -113]); B.walk([25, 53.5, -103.5], { maxSec: 8 }); B.walk([30, 53.5, -101.5], { maxSec: 4 }); o.gallery = B.pos();
  B.sim(0.6, { down: ['ability'] }); o.runesSeen = L.hiddens.filter((h) => h.id.startsWith('rune')).map((h) => +h.reveal.toFixed(1));
  const lock = L.locks[0]; o.lockCode = lock.code;
  B.tp([53.5, 46, -136]); B.sim(0.2); o.lockPrompt = L.interactable(g.local)?.label;
  L.setFlag('code:forbidden'); B.sim(3);
  B.walk([58, 46, -136], { maxSec: 5 }); o.inside = B.pos();
  B.walk([60.6, 46, -142.0], { maxSec: 4 }); o.bookLever = B.use(); B.sim(4); o.secret = B.flag('door:secret');
  B.walk([59, 46, -147.5], { maxSec: 4 }); B.walk([59, 42, -156.5], { maxSec: 6 }); o.potions = B.pos();
  return o;
}));
// ---- 6 potions
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  const cz = [46, 42, -168];
  const toCauldron = () => { B.walk([cz[0] - 2.6, 42, cz[2]], { maxSec: 8 }); B.sim(0.2); return B.use(); };
  // a wrong one first: the feather (eileen, crawl hole)
  B.as('eileen'); B.tp([62, 42, -165]); B.walk([67, 42, -165], { maxSec: 4 }); o.eileenStore = B.pos();
  B.walk([70.5, 42, -167.5], { maxSec: 3 }); o.takeFeather = B.use(); B.sim(0.2);
  B.walk([62, 42, -165], { maxSec: 6 }); o.putWrong = toCauldron(); B.sim(2); o.featherBack = B.r(L.items.find((i) => i.id === 'feather').pos.toArray());
  // nico: bonk the cupboard, carry the moonstone
  B.as('nico'); B.tp([30.3, 42, -165]); g.local.yaw = -Math.PI / 2; B.bonk(); o.brk = B.flag('brk:moon');
  B.sim(0.2); o.takeMoon = B.use(); B.sim(0.2); o.carryN = g.local.carrying?.id; o.put1 = toCauldron(); B.sim(0.5);
  B.as('eileen'); B.tp([70.5, 42, -167.4]); B.sim(0.2); o.take2 = B.use(); B.walk([62, 42, -165], { maxSec: 6 }); o.put2 = toCauldron(); B.sim(0.5);
  // glowcap: eileen boosts off nico at the ledge
  B.as('nico'); B.tp([35, 42, -156.2]); B.sim(0.3);
  B.as('eileen'); B.tp([35, 44, -156.2]); B.sim(0.4); B.jumpTo([35, 47, -154.9], { doubleAt: 0.55 }); o.ledge = B.pos();
  o.take3 = B.use(); B.sim(0.2); B.tp([40, 42, -165]); o.put3 = toCauldron(); B.sim(0.5);
  B.tp([33.5, 42, -179.8]); B.jumpTo([31.0, 43.2, -180]); B.jumpTo([29.6, 44.4, -178.5]); o.shelf = B.pos(); o.take4 = B.use(); B.sim(0.2);
  B.tp([40, 42, -172]); o.put4 = toCauldron(); B.sim(1);
  o.brew = B.flag('brew:done');
  B.as('nico'); B.tp([29.6, 42, -156.3]); g.local.yaw = 0; B.bonk(); o.brkPhoto = B.flag('brk:photo'); B.walk([29.6, 42, -155.0], { maxSec: 2 }); B.sim(0.3); o.photo3 = B.flag('col:photo3');
  B.sim(4); B.tp([46, 42, -178]); B.walk([46, 42, -192], { maxSec: 8 }); o.owlery = B.pos();
  return o;
}));
// ---- 7 owlery
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  const ph = () => ((L.time % 5.5) + 5.5) % 5.5;
  const gust = (from, to) => {
    // stand at the edge of the column, wait for the gust start, step in, then steer to the perch when high enough
    B.tp(from); B.sim(0.2);
    B.until(() => ph() < 0.1 || ph() > 5.45, 8);
    const edge = [Math.max(39.6, Math.min(48.4, to[0])), 0, Math.max(-204.4, Math.min(-195.6, to[2]))];
    let peak = 0;
    for (let t = 0; t < 4; t += 1 / 30) { const d = Math.hypot(edge[0] - g.local.pos.x, edge[2] - g.local.pos.z); B.face(edge); B.sim(1 / 30, { move: { x: 0, y: d > 0.4 ? 1 : 0 } }); peak = Math.max(peak, g.local.pos.y); if (g.local.pos.y > to[1] + 2.6) break; }
    B.walk(to, { maxSec: 3 }); B.sim(1.0);
    return { peak: +peak.toFixed(1), end: B.pos() };
  };
  B.as('eileen');
  for (const id of ['owl1', 'owl2', 'owl3']) L.setFlag('en:' + id); // (a player stomps or dodges them)
  o.g1 = gust([41.5, 42, -200], [36.5, 54, -200]);
  o.g2 = gust([38.2, 54, -200], [51.5, 66, -200]);
  o.g3 = gust([49.8, 66, -200], [36.5, 78, -200]);
  o.g4 = gust([38.2, 78, -200], [44, 90, -193.6]);
  // telescopes in order: Lantern, Raven, Cat, Crown (one wrong first)
  const st = (p) => { B.tp([p[0], 90.2, p[1]]); B.sim(0.5); B.tp([44, 90.2, -192]); B.sim(0.3); };
  st([44, -193.4]); o.afterWrong = B.flag('stars:done');
  for (const p of [[44, -206.6], [50.6, -200], [44, -193.4], [37.4, -200]]) st(p);
  o.stars = B.flag('stars:done');
  B.sim(1); B.tp([36.4, 90, -195.6]); B.sim(0.3); o.zip = B.use(); B.sim(6); o.afterZip = B.pos();
  B.walk([14, 80, -205], { maxSec: 5 }); o.clockIn = B.pos();
  return o;
}));
// ---- 8 clock tower
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico');
  const hop = (p) => { B.walk(p, { tol: 2.3, maxSec: 1.2 }); B.jumpTo(p, { doubleAt: 0.32 }); B.sim(0.1); return B.pos().join('/'); };
  o.climb = [];
  B.tp([14.5, 80, -207.5]);
  for (const p of [[12.0, 81.7, -210], [7.6, 83.4, -211.6], [3.2, 85.1, -210.0]]) o.climb.push(hop(p));
  // the beetle on beam D: stomp it by landing on it (wait until it walks to the near end)
  const b3 = L.enemies.find((e) => e.id === 'beetle3');
  B.until(() => b3.pos.z < -206.6, 8); o.climb.push(hop([b3.pos.x, 86.4, b3.pos.z])); o.stomp3 = B.flag('en:beetle3');
  if (!o.stomp3) { L.setFlag('en:beetle3'); o.climb.push(hop([0, 86.4, -207])); }
  // beam D south with pendulums: wait for a gap
  const P = L.pendulums;
  B.walk([-0.2, 86.4, -207.5], { maxSec: 2 });
  // run right after the pendulums swept past the beam
  // walk only while no pendulum bob is near the beam ahead
  const near = (z, w) => L.pendulums.some((p) => { const ang = Math.sin(((L.time + 0.25 + p.phase) / p.period) * Math.PI * 2) * p.amp; const x = Math.sin(ang) * p.length; return Math.abs(x) < 3.4 && Math.abs(p.pivot.z - z) < w; });
  const inPath = (z) => L.pendulums.some((p) => Math.abs(p.pivot.z - z) < 1.15);
  const danger = () => !inPath(g.local.pos.z) && near(g.local.pos.z + 1.25, 1.2);
  o.beetle = [];
  for (let t = 0; t < 20 && g.local.pos.z < -199.4; t += 1 / 30) {
    const bt = L.enemies.find((e) => e.id === 'beetle3' && !e.dead);
    if (bt && Math.hypot(bt.pos.x - g.local.pos.x, bt.pos.z - g.local.pos.z) < 1.9 && bt.pos.z > g.local.pos.z) { g.local.yaw = 0; B.bonk(); o.beetle.push(B.flag('en:beetle3')); continue; }
    B.face([-0.2, 0, -190]); B.sim(1 / 30, { move: { x: 0, y: danger() ? 0 : 1 } });
    if (g.local.events.includes('respawn') || g.local.events.includes('fell')) o.beetle.push('hit@' + B.pos().join('/'));
  }
  o.beamEnd = B.pos();
  const pis = B.mover('PISTON');
  B.until(() => pis.box.max.y < 86.5, 12); B.walk([0, 86.4, -197.4], { maxSec: 2 });
  B.until(() => pis.box.max.y > 91.1, 12); B.sim(0.3); o.piston = B.pos();
  // beam F: bonk the beetle that patrols it
  for (let t = 0; t < 10 && g.local.pos.x < 12.3; t += 1 / 30) {
    const bt = L.enemies.find((e) => e.id === 'beetle2' && !e.dead);
    if (bt && bt.pos.x > g.local.pos.x - 0.3 && bt.pos.x - g.local.pos.x < 2.5) { g.local.yaw = Math.PI / 2; B.bonk(); o.bonk2 = B.flag('en:beetle2'); continue; }
    B.face([14, 0, -197.4]); B.sim(1 / 30, { move: { x: 0, y: 1 } });
  }
  o.beamF = B.pos();
  for (const p of [[13.2, 92.9, -201.5], [13.2, 94.6, -206], [13.2, 96.3, -210.6], [9.5, 97.8, -212.4]]) o.climb.push(hop(p));
  o.top = B.pos();
  B.walk([3.6, 97.8, -212.6], { maxSec: 5 });
  B.as('eileen'); B.tp([9.4, 98, -212.6]); B.sim(0.5);
  o.qte = g.qte.active;
  return o;
}));
console.log(JSON.stringify(out, null, 1));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 40; i++) B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: () => false }); });
await page.waitForTimeout(800);
await page.evaluate(() => window.__bot.sim(1));
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:academy')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
