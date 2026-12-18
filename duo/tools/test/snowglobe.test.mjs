// Scripted playthrough of "Snow Globe" with real movement physics.  node duo/tools/test/snowglobe.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('snowglobe');
const run = (fn) => page.evaluate(fn);
await run(() => {
  const B = window.__bot, g = B.g, L = g.level;
  B.until = (fn, max = 30) => { for (let t = 0; t < max; t += 1 / 30) { if (fn()) return true; B.sim(1 / 30); } return false; };
  B.push = (dir) => { g.local.yaw = { e: Math.PI / 2, w: -Math.PI / 2, s: Math.PI, n: 0 }[dir]; B.bonk(); B.sim(0.4); };
  B.mover = (name) => L.movers.find((m) => m.mesh?.name === name);
  // jump onto a moving platform, steering at it every frame
  B.hop = (box, dbl = 20, dash = -1) => {
    B.face([box.cx, 0, box.cz]); B.sim(1 / 60, { press: ['jump'], move: { x: 0, y: 1 } });
    for (let k = 0; k < 150; k++) {
      const press = k === dbl ? ['jump'] : k === dash ? ['dash'] : [];
      const d = Math.hypot(box.cx - g.local.pos.x, box.cz - g.local.pos.z);
      B.face([box.cx, 0, box.cz]);
      B.sim(1 / 60, { press, down: ['jump'], move: { x: 0, y: d < 0.5 ? 0 : 1 } });
      if (k > 10 && g.local.body.grounded) break;
    }
    return g.local.body.ground === box;
  };
  B.r = (v) => v.map((x) => +x.toFixed(2));
  B.clear = (ids) => ids.forEach((id) => L.setFlag('en:' + id));
  // ride an updraft: stand at `from`, steer towards `to` once above `to.y + 1.5`
  B.lift = (from, to) => {
    B.tp(from); B.sim(0.2); let peak = 0;
    for (let t = 0; t < 5; t += 1 / 30) { peak = Math.max(peak, g.local.pos.y); if (g.local.pos.y > to[1] + 1.8) break; B.sim(1 / 30); }
    B.walk(to, { maxSec: 3 }); B.sim(0.6); return { peak: +peak.toFixed(1), end: B.pos() };
  };
});
const out = {};
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.sim(0.2);
  // enemies: nico bonks a nutcracker, eileen stomps a gingerbread man
  const nut = L.enemies.find((e) => e.id === 'nut1');
  B.as('nico'); B.tp([nut.pos.x + 1.0, 0, nut.pos.z]); g.local.yaw = -Math.PI / 2; B.bonk(); o.bonkNut = B.flag('en:nut1');
  const gi = L.enemies.find((e) => e.id === 'gin1');
  B.as('eileen'); B.tp([gi.pos.x, 2.2, gi.pos.z]); B.sim(0.25); o.stompGinger = B.flag('en:gin1');
  B.clear(['gin2', 'gin3', 'nut2']);
  // Sokoban
  const gxz = (i, j) => [-10 + 2.5 * i + 1.25, 22 - 2.5 * j - 1.25];
  const A = L.crates.find((c) => c.id === 'giftA'), Bg = L.crates.find((c) => c.id === 'giftB');
  const push = (c, dir) => { const off = { s: [0, 1.5], n: [0, -1.5], e: [-1.5, 0], w: [1.5, 0] }[dir]; const left = B.walk([c.center.x + off[0], 0, c.center.z + off[1]], { maxSec: 10 }); B.push(dir); return dir + ':' + left.toFixed(2) + '>' + B.r([c.center.x, c.center.z]).join('/'); };
  B.as('nico'); o.logA = [];
  B.tp([gxz(1, 0)[0], 0, gxz(1, 0)[1]]);
  o.logA.push(push(A, 's'));
  B.walk([gxz(0, 1)[0], 0, gxz(0, 1)[1]], { maxSec: 4 }); B.walk([gxz(0, 2)[0], 0, gxz(0, 2)[1]], { maxSec: 4 });
  for (const d of ['e', 'e', 'e']) o.logA.push(push(A, d));
  B.walk([gxz(4, 1)[0], 0, gxz(4, 1)[1]], { maxSec: 6 });
  o.logA.push(push(A, 's'));
  B.walk([gxz(3, 2)[0], 0, gxz(3, 2)[1]], { maxSec: 6 }); B.walk([gxz(3, 3)[0], 0, gxz(3, 3)[1]], { maxSec: 6 });
  for (const d of ['e', 'e']) o.logA.push(push(A, d));
  B.walk([gxz(6, 2)[0], 0, gxz(6, 2)[1]], { maxSec: 6 });
  o.logA.push(push(A, 's'));
  o.GA = L.plates.find((p) => p.id === 'GA').pressed;
  o.logB = [];
  B.tp([gxz(7, 1)[0] + 0.5, 0, gxz(7, 1)[1]]);
  for (const d of ['w', 'w', 'w', 'w']) o.logB.push(push(Bg, d));
  B.walk([gxz(2, 0)[0], 0, gxz(2, 0)[1]], { maxSec: 6 });
  for (const d of ['s', 's', 's']) o.logB.push(push(Bg, d));
  o.GB = L.plates.find((p) => p.id === 'GB').pressed;
  B.sim(3); o.ribbon = B.flag('door:ribbon');
  B.walk([0, 0, 4], { maxSec: 6 }); o.square = B.pos();
  // photo 1: boost onto the tall present
  B.as('nico'); B.tp([-8.6, 0, 22.8]); B.sim(0.3);
  B.as('eileen'); B.tp([-8.6, 2.0, 22.8]); B.sim(0.4); B.jumpTo([-10.6, 4.1, 22.8], { doubleAt: 0.5 }); B.sim(0.4); o.photo1 = B.flag('col:photo1');
  // photo 2: boost onto the carousel canopy from the snow beside it
  B.as('nico'); B.tp([22 + 9.0, 0, 6]); B.sim(0.3);
  B.as('eileen'); B.tp([22 + 9.0, 2.0, 6]); B.sim(0.4); B.jumpTo([22 + 6.5, 5.2, 6], { doubleAt: 0.55 }); o.canopy = B.pos(); B.walk([27.5, 5.2, 6], { maxSec: 2 }); B.sim(0.3); o.photo2 = B.flag('col:photo2');
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico');
  o.lift1 = B.lift([0, 0, -21.4], [0, 9.4, -29.5]);
  o.lift2 = B.lift([2.0, 9.4, -36], [4.5, 19, -36]);
  // hearts: wait until each heart is near the middle, then jump
  const hs = [0, 1, 2].map((k) => L.movers.find((m) => m.mesh?.name === 'HEART_' + k));
  B.walk([-4, 19, -44.6], { maxSec: 4 }); o.roofEdge = B.pos(); o.hearts = [];
  B.until(() => hs[0].box.cx > -3.6, 12); B.until(() => hs[0].box.cx < -3.9, 12);
  for (const h of hs) {
    const on = B.hop(h.box, 20, -1); o.hearts.push(B.pos().join('/') + (on ? ' on' : ''));
    B.until(() => Math.abs(Math.abs(h.box.cx) - 4) < 0.15, 8);
  }
  B.jumpTo([g.local.pos.x * 0.5, 17.5, -65.0], { doubleAt: 0.35 }); o.deck = B.pos();
  B.walk([0, 17.5, -66.3], { maxSec: 3 }); o.zip = B.use(); B.sim(4); B.walk([0, 0.1, -79.5], { maxSec: 3 }); o.rinkShore = B.pos();
  // floes
  const fl = [0, 1, 2].map((k) => L.movers.find((m) => m.mesh?.name === 'FLOE_' + k));
  o.floes = [];
  for (const f of fl) {
    B.until(() => Math.abs(f.box.cx - g.local.pos.x) < 1.2, 15);
    const on = B.hop(f.box, 18, 26); o.floes.push(B.pos().join('/') + (on ? ' on' : ''));
  }
  B.until(() => Math.abs(g.local.pos.x) < 1.5, 10); B.jumpTo([g.local.pos.x, 0.1, -100.5], { dash: true, dashAt: 0.15 }); o.north = B.pos();
  // photo 3: eileen on floe 2 (middle) at its east end, noticing; hidden floes to the island
  B.as('eileen'); const f1 = fl[1];
  B.until(() => f1.box.cx > 5.9, 15); B.tp([f1.box.cx, 0.3, -90]); B.sim(0.4, { down: ['ability'] });
  o.hidden = L.hiddens.filter((h) => h.id.startsWith('hf')).map((h) => h.box.solid);
  for (const x of [12.5, 17.5, 22.0]) B.jumpTo([x, 0.2, -90], { dash: true, dashAt: 0.15, down: ['ability'] });
  B.sim(0.4); o.island = B.pos(); B.walk([22.5, 0.2, -89], { maxSec: 2 }); B.sim(0.3); o.photo3 = B.flag('col:photo3');
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico'); B.tp([0, 0.1, -102]); B.walk([0, 0.1, -110], { maxSec: 5 }); o.inHut = B.pos();
  B.as('eileen'); B.tp([-1, 0.1, -113]); B.sim(0.6, { down: ['ability'] }); o.wish = L.hiddens.find((h) => h.id === 'wish').reveal > 0.8;
  B.tp([0, 0.1, -125.6]); B.sim(0.2); o.lockPrompt = L.interactable(g.local)?.label; o.code = L.locks.find((l) => l.id === 'hut').code;
  // timed shutter: eileen boosts onto the ledge (off nico), presses the cuckoo button; nico runs into the storeroom
  B.as('nico'); B.tp([-8, 0.1, -110.4]); B.sim(0.3);
  B.as('eileen'); B.tp([-8, 2.0, -110.4]); B.sim(0.4); B.jumpTo([-8, 4.8, -107.8], { doubleAt: 0.5 }); B.sim(0.3); o.btn = L.active('cuckoo');
  B.as('nico'); B.tp([4.5, 0.1, -122]); B.sim(0.1); o.btn2 = L.active('cuckoo'); B.walk([9, 0.1, -122], { maxSec: 3 }); o.inStore = B.pos();
  B.walk([12.2, 0.1, -123.8], { maxSec: 3 }); o.lever = B.use(); B.sim(0.6); o.leverFlag = B.flag('lever:store');
  B.walk([11.6, 0.1, -121.9], { maxSec: 2 }); g.local.yaw = 0; B.bonk(); o.crate = B.flag('brk:crate');
  B.walk([9, 0.1, -122.6], { maxSec: 3 }); o.take = B.use(); B.sim(0.2); o.carry = g.local.carrying?.id;
  L.setFlag('code:hut'); B.sim(3);
  B.walk([0, 0.1, -126], { maxSec: 6 }); B.walk([0, 0.1, -129.4], { maxSec: 4 }); o.out = B.pos();
  B.walk([12, 0, -129.15], { maxSec: 6 }); B.walk([17.5, 0, -129.3], { maxSec: 4 }); B.walk([17.0, 0, -131.5], { maxSec: 4 }); B.walk([7.5, 8, -131.5], { maxSec: 6 }); o.platform = B.pos();
  B.walk([6.5, 8, -131.1], { maxSec: 2 }); o.put = B.use(); B.sim(0.5); o.loco = B.flag('sock:loco');
  // ride: hop onto wagon 2 while waiting, then off at the terrace
  const w2 = L.boxes.find((b) => b.meshOff && false);
  void w2;
  B.sim(1.0);
  const car = L.boxes.filter((b) => !b.shape || true).find((b) => Math.abs(b.cx - Math.sin(0.0) * 74) < 0.3 && Math.abs(b.cz - (-134)) < 0.4 && b.max.y > 8.5);
  o.car = !!car;
  B.as('nico'); B.tp([car.cx - 0.6, car.max.y + 0.3, car.cz]); B.sim(0.3); o.onCar = g.local.body.ground === car;
  B.as('eileen'); B.tp([car.cx + 0.6, car.max.y + 0.3, car.cz]); B.sim(0.3); o.eOnCar = g.local.body.ground === car;
  B.until(() => Math.abs(car.cz + 63.7) < 0.02, 60); B.sim(0.5);
  o.carAtTerrace = B.r([car.cx, car.cz]);
  B.as('nico'); B.jumpTo([68.5, 8.15, car.cz], { dash: true, dashAt: 0.15 }); o.nTerrace = B.pos();
  B.as('eileen'); B.jumpTo([68.5, 8.15, car.cz], { dash: true, dashAt: 0.15 }); o.eTerrace = B.pos();
  B.sim(0.5); o.storm = B.flag('storm');
  return o;
}));
Object.assign(out, await run(() => {
  const B = window.__bot, g = B.g, L = g.level, o = {};
  B.as('nico'); B.walk([62, 8.15, -55.0], { maxSec: 6 }); o.nPyr = B.pos();
  B.as('eileen'); B.tp([66.6, 8.3, -60]); B.sim(0.2); o.ePyr = B.pos();
  B.sim(0.4); o.qte = g.qte.active;
  return o;
}));
console.log(JSON.stringify(out, null, 1));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 60; i++) B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: (a) => a === 'interact' }); });
await page.waitForTimeout(800);
await page.evaluate(() => window.__bot.sim(1));
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:snowglobe')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
