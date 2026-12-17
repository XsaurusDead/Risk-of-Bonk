// Scripted playthrough of the 'beach' chapter (Salt & Sand) with real movement physics.
//   node duo/tools/test/beach.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('beach');
const r = await page.evaluate(() => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const V = (x, y, z) => new g.local.pos.constructor(x, y, z);
  const yaw = (a) => { g.local.yaw = a; };
  const N = -Math.PI / 2, S = Math.PI; // facing -x, facing -z
  const M = (n) => L.marker(n).pos.toArray();
  const en = (id) => L.enemies.find((e) => e.id === id);
  // jump towards p holding extra buttons (e.g. Notice while hopping the hidden stones)
  const jump = (p, o = {}) => {
    B.face(p);
    B.sim(1 / 60, { press: ['jump'], move: { x: 0, y: 1 }, down: o.down });
    for (let t = 0; t < 2.5; t += 1 / 60) {
      const d = Math.hypot(p[0] - g.local.pos.x, p[2] - g.local.pos.z);
      B.face(p);
      const press = [];
      if (o.double !== false && Math.abs(t - (o.doubleAt ?? 0.3)) < 1 / 120) press.push('jump');
      if (o.dash && Math.abs(t - (o.dashAt ?? 0.35)) < 1 / 120) press.push('dash');
      B.sim(1 / 60, { move: { x: 0, y: d < 0.4 ? 0 : 1 }, press, down: ['jump', ...(o.down || [])] });
      if (g.local.body.grounded && t > 0.2) break;
    }
    return B.pos();
  };
  // steer through points in the air / over bounce pads
  const hop = (pts, maxSec = 8) => {
    let i = 0;
    for (let t = 0; t < maxSec && i < pts.length; t += 1 / 60) {
      const p = pts[i];
      const d = Math.hypot(p[0] - g.local.pos.x, p[2] - g.local.pos.z);
      if (d < 0.5) { i++; continue; }
      B.face(p);
      B.sim(1 / 60, { move: { x: 0, y: 1 }, press: t === 0 ? ['jump'] : [], down: ['jump'] });
    }
    B.sim(0.6);
    return B.pos();
  };
  const kill = (id) => { // Nico bonks an enemy (teleports next to it on its patrol)
    B.as('nico');
    const ep = en(id).pos; B.tp([ep.x, ep.y + 0.05, ep.z + 1.6]); yaw(S);
    B.sim(0.35, { press: ['ability'] });
    return B.flag('en:' + id);
  };
  const deaths = { n: 0, list: [] };
  // walk to the rim of the rock we stand on (towards the next one), then jump across
  const rockHop = (from, rc, to, o = {}) => {
    const dx = to[0] - from[0], dz = to[2] - from[2], l = Math.hypot(dx, dz);
    B.walk([from[0] + dx / l * (rc - 0.45), from[1], from[2] + dz / l * (rc - 0.45)], { maxSec: 3, down: o.down });
    if (o.down) B.sim(0.3, { down: o.down });
    return jump(to, { ...o, down: undefined });
  };
  const stomp = (id) => {
    const e = en(id); B.as('nico'); B.tp([e.pos.x, e.pos.y + 3.0, e.pos.z]);
    for (let i = 0; i < 90 && !B.flag('en:' + id); i++) { const q = en(id).pos; g.local.pos.x = q.x; g.local.pos.z = q.z; B.sim(1 / 60); }
    return B.flag('en:' + id);
  };
  const sec = (name) => { out['§' + name] = deaths.n; };
  const P = g.players;
  for (const p of Object.values(P)) { const o = p.respawn.bind(p); p.respawn = () => { deaths.n++; deaths.list.push(p.who + '@' + p.pos.toArray().map((v) => v.toFixed(1))); o(); }; }

  // ---------------- A1
  B.as('nico'); B.tp([-25, 0, -2.85]); yaw(S); B.bonk(); out.bucket = B.flag('brk:bucket');
  B.walk([-25, 0, -6]); B.sim(0.2); out.photo1 = B.flag('col:photo1');
  B.tp([17.6, 5.2, -19.6]); B.sim(0.5); out.nicoRampTop = B.pos();
  B.as('eileen'); B.tp([17.6, out.nicoRampTop[1] + 1.85, -19.6]); B.sim(0.4); out.eileenOnHead = g.local.body.ground?.tag;
  out.eileenLid = jump([17.6, 8.7, -21.6], { doubleAt: 0.45 });
  B.walk([15, 8.7, -20.5]); out.latchPrompt = B.use(); B.sim(1.5); out.lid = B.flag('door:lid');
  B.as('nico'); out.nicoHandle = jump([20.2, 6.2, -19.45]); out.nicoRim = jump([21.5, 8.0, -20.45]);
  B.walk([21, 1.6, -22.8]); B.sim(0.8); out.nicoInCooler = B.pos();
  sec('A2');
  // ---------------- A2 Sokoban
  const iceA = L.crates[0], iceB = L.crates[1];
  B.tp([12.4, 1.6, -21.55]); yaw(S); B.bonk(); B.sim(0.4);
  B.walk([12.4, 1.6, -23.15]); yaw(S); B.bonk(); B.sim(0.6); out.iceA = iceA.center.toArray().map((v) => +v.toFixed(2));
  B.tp([19.05, 1.6, -23.2]); yaw(N); B.bonk(); B.sim(0.4);
  for (const x of [17.45, 15.85]) { B.walk([x, 1.6, -23.2]); yaw(N); B.bonk(); B.sim(0.4); }
  B.walk([14.3, 1.6, -21.55]); B.walk([12.4, 1.6, -21.55]); yaw(S); B.bonk(); B.sim(0.4);
  B.walk([12.4, 1.6, -23.15]); yaw(S); B.bonk(); B.sim(0.4);
  B.walk([12.4, 1.6, -24.75]); yaw(S); B.bonk(); B.sim(0.6);
  out.iceB = iceB.center.toArray().map((v) => +v.toFixed(2)); out.bridge = B.flag('bridge:ice');
  const climbOut = () => {
    B.walk([12.4, 1.6, -28.4]); jump([12.4, 1.6, -33.2]);
    B.walk([19.5, 1.6, -35.4]); jump([19.5, 2.9, -36.6]); jump([22.2, 4.2, -36.6]); jump([22.05, 5.5, -34.1]); jump([19.2, 6.8, -37.7], { doubleAt: 0.35 }); jump([19.2, 8.0, -38.6]);
    const top = B.pos(); B.walk([19.2, 0, -41.5], { maxSec: 4 }); B.sim(1); return [top, B.pos()];
  };
  out.nicoOut = climbOut();
  B.as('eileen'); B.tp([12.4, 1.6, -24.6]); out.eileenOut = climbOut();
  sec('A3');
  // ---------------- A3 tide pools
  out.crab0 = kill('crab0'); out.crab1 = stomp('crab1'); out.crab2 = stomp('crab2');
  const R = { R1: [22, 0.7, -49, 2.35], R2: [16, 1.1, -53.5, 2.0], R2b: [12, 1.2, -56.5, 1.5], P1: [7, 1.4, -62, 5.0], R4: [-1, 1.2, -69.5, 1.9], H1: [0.5, 0.9, -73.6, 1.0], H2: [3.0, 0.9, -77.8, 1.0], H3: [5.8, 0.9, -82.0, 1.0], R5: [8.5, 1.4, -87.0, 2.5] };
  const toR4 = () => { B.tp([22, 0, -43.8]); jump(R.R1); rockHop(R.R1, R.R1[3], R.R2); rockHop(R.R2, R.R2[3], R.R2b); rockHop(R.R2b, R.R2b[3], R.P1); rockHop(R.P1, R.P1[3], R.R4); return B.pos(); };
  B.as('eileen'); out.eileenR4 = toR4();
  const notice = ['ability'];
  B.sim(0.6, { down: notice });
  out.stonesSolid = L.hiddens.filter((h) => h.id.startsWith('stone')).map((h) => h.box.solid);
  rockHop(R.R4, R.R4[3], R.H1, { down: notice }); rockHop(R.H1, R.H1[3], R.H2, { down: notice }); rockHop(R.H2, R.H2[3], R.H3, { down: notice }); out.eileenR5 = rockHop(R.H3, R.H3[3], R.R5, { down: notice });
  B.as('nico'); out.nicoR4 = toR4();
  for (const h of L.hiddens) if (h.id.startsWith('stone')) h.always = true; // Eileen keeps noticing behind him
  rockHop(R.R4, R.R4[3], R.H1); rockHop(R.H1, R.H1[3], R.H2); rockHop(R.H2, R.H2[3], R.H3); out.nicoR5 = rockHop(R.H3, R.H3[3], R.R5);
  for (const h of L.hiddens) if (h.id.startsWith('stone')) h.always = false;
  // starfish trampoline -> the shelf (both)
  for (const w of ['nico', 'eileen']) {
    B.as(w); B.tp([8.5, 1.5, -85.6]); B.sim(0.2);
    B.face([8.5, 0, -95]); let my = 0;
    for (let t = 0; t < 2.2; t += 1 / 60) { B.sim(1 / 60, { move: { x: 0, y: 1 }, down: ['jump'], press: Math.abs(t - 0.75) < 0.01 ? ['jump'] : [] }); my = Math.max(my, g.local.pos.y); }
    out['bounceY_' + w] = +my.toFixed(2); B.sim(0.5);
    out['shelf_' + w] = B.pos();
  }
  // photo #2 on the sea stack: hidden plank + boost
  B.as('eileen'); B.tp([10.5, 1.4, -62.4]); B.sim(0.5, { down: notice }); out.plank = L.hiddens.find((h) => h.id === 'plank').box.solid;
  B.walk([21.5, 1.6, -62.6], { down: notice, maxSec: 6 }); out.onLedge = B.pos();
  B.as('nico'); B.tp([22.4, 1.7, -63.2]); B.sim(0.4);
  B.as('eileen'); B.tp([22.4, 1.7 + 1.85, -63.2]); B.sim(0.4); jump([26.5, 7.0, -66], { doubleAt: 0.45 }); out.stack = B.pos();
  B.walk([26.5, 7.0, -66]); B.sim(0.3); out.photo2 = B.flag('col:photo2');
  sec('A4');
  // ---------------- A4 sandcastle
  B.as('nico'); B.tp([14, 5.6, -96]); B.walk([14, 0, -110], { maxSec: 6 }); out.downRamp = B.pos();
  B.as('eileen'); B.tp([14, 0, -110]); B.as('nico');
  B.tp(M('mk_plate_L')); B.as('eileen'); B.tp(M('mk_plate_R')); B.sim(0.5); out.drawbridge = B.flag('door:bridge'); B.sim(2.5);
  B.walk([16, 0.3, -114], { maxSec: 8 }); B.walk([16, 0, -127]); out.eileenCourt = B.pos();
  B.tp([26.5, 0, -138]); B.sim(0.8, { down: notice }); out.snailsSeen = L.hiddens.filter((h) => h.id.startsWith('snail')).map((h) => +h.reveal.toFixed(2));
  out.lockCode = L.locks.find((l) => l.id === 'keep').code;
  L.setFlag('code:keep'); B.sim(2); out.keepOpen = B.flag('door:keep');
  B.as('nico'); B.tp([16, 0, -112]); B.walk([16, 0.3, -114], { maxSec: 8 }); B.walk([16, 0, -130]); B.walk([16, 0, -135.6]); out.nicoInKeep = B.pos();
  const stairsA = [[18.4, 0, -134.4], [20, 0, -134.6], [20, 0, -141.6], [18.85, 0, -142]];
  for (const p of stairsA) B.walk(p, { maxSec: 6 });
  out.atPile = B.pos(); yaw(N); B.bonk(); out.pile = B.flag('brk:sandpile');
  for (const p of [[12.2, 0, -142], [12, 0, -134.2], [19.6, 0, -134.0], [18, 0, -138]]) B.walk(p, { maxSec: 8 });
  out.keepRoof = B.pos();
  B.walk([16, 14, -142.4]); out.kite = B.use(); B.sim(7); out.afterKite = B.pos();
  sec('A5');
  // ---------------- A5 ice cream stand
  for (const id of ['ant1', 'ant2', 'ant3']) L.setFlag('en:' + id);
  B.as('nico'); B.tp([11.2, 11, -188.2]); B.sim(0.3);
  out.wellHop = hop([[13.9, 0, -188.2], [16.6, 0, -189.8], [18.8, 0, -187.9], [21.2, 0, -188.2]], 8);
  B.tp([21.5, 11, -191.6]); B.walk([21.5, 9.4, -193.6], { maxSec: 3 }); out.onFreezer = B.pos();
  B.tp([30.9, 9.4, -194.0]); yaw(S); B.bonk(); out.debris = B.flag('brk:debris');
  B.as('eileen'); B.tp([25, 9.4, -197.5]); B.sim(0.8, { down: notice }); out.numsSeen = L.hiddens.filter((h) => h.id.startsWith('num')).map((h) => +h.reveal.toFixed(2));
  B.as('nico');
  for (const t of ['vanilla', 'cherry', 'lemon', 'pistachio']) { B.tp(M('mk_tub_' + t)); B.sim(0.3); B.tp([M('mk_tub_' + t)[0], 9.4, -193.5]); B.sim(1.2); }
  out.trio = B.flag('trio'); B.sim(5); out.staffDoor = B.flag('door:staff');
  // photo #3: Eileen boosts off Nico onto the high scoop, bounces up to the shelf
  B.tp([25.5, 9.4, -197.6]); B.sim(0.3);
  B.as('eileen'); B.tp([25.5, 9.4 + 1.85, -197.6]); B.sim(0.4);
  B.face([25.5, 0, -199.3]); B.sim(1 / 60, { press: ['jump'], move: { x: 0, y: 1 } });
  for (let t = 0; t < 3; t += 1 / 60) { const p = t < 0.9 ? [25.5, 0, -199.3] : [27.5, 0, -205]; B.face(p); B.sim(1 / 60, { move: { x: 0, y: Math.hypot(p[0] - g.local.pos.x, p[2] - g.local.pos.z) > 0.3 ? 1 : 0 }, down: ['jump'], press: Math.abs(t - 1.45) < 0.01 ? ['jump'] : [] }); }
  B.sim(0.5); out.shelf3 = B.pos(); B.walk([28.5, 18, -205], { maxSec: 2 }); out.photo3 = B.flag('col:photo3');
  sec('A6');
  // ---------------- A6 pier
  for (const w of ['nico', 'eileen']) { B.as(w); B.tp([17, 0, -202.5]); B.walk([17, 0, -208], { maxSec: 4 }); B.walk([17, 3, -219.5], { maxSec: 6 }); out['pier_' + w] = B.pos(); }
  B.as('nico'); B.tp([17, 3, -217.5]); B.face([17, 3, -230]); let jumped = false; for (let t = 0; t < 1.6; t += 1 / 60) { const pr = !jumped && g.local.pos.z < -220.4 ? ['jump'] : []; if (pr.length) jumped = true; B.sim(1 / 60, { move: { x: 0, y: 1 }, down: ['jump'], press: pr }); } B.sim(0.4); B.walk([19.3, 3, -228]); B.walk([19.3, 3, -233]); out.pastHoles = B.pos();
  out.gull1 = stomp('gull1'); B.tp([17, 3, -233]);
  const hooks = L.pendulums;
  for (const [i, z] of [[0, -240], [1, -246], [2, -252]]) {
    B.walk([19.5, 3, z + 2.6]);
    let px = 99; for (let k = 0; k < 600; k++) { const h = hooks[i]; if (h.tip && px >= 17 && h.tip.x < 17) break; px = h.tip ? h.tip.x : 99; B.sim(1 / 60); }
    B.walk([19.5, 3, z - 2.6], { maxSec: 3 });
  }
  out.pastHooks = B.pos(); out.deathsHooks = deaths.n;
  // timed gangway: Eileen holds lid A, Nico crosses; Nico holds lid B, Eileen crosses
  B.as('eileen'); B.tp(M('mk_btnA')); B.sim(0.2); out.btnA = L.active('btnA');
  B.as('nico'); B.tp([17, 3, -258.5]); B.sim(0.4); B.walk([17, 3, -270], { maxSec: 3 }); out.nicoAcross = B.pos();
  L.setFlag('en:gull2'); B.walk(M('mk_btnB'), { maxSec: 6 }); B.sim(0.2); out.btnB = L.active('btnB');
  B.as('eileen'); B.tp([17, 3, -258.5]); B.sim(0.2); B.walk([17, 3, -270], { maxSec: 3 }); out.eileenAcross = B.pos();
  out.gull2 = kill('gull2');
  // up the bait crates to the shed roof, fishing line down to the jetty (both)
  for (const w of ['nico', 'eileen']) {
    B.as(w); B.tp([15.8, 3, -289.5]);
    for (const [z, h] of [[-292, 1.3], [-294, 2.5], [-296, 3.7], [-298, 4.9]]) jump([15.8, 3 + h, z]);
    jump([13.5, 9.2, -297.6]); B.walk([11.8, 9.2, -297.4]); out['roof_' + w] = B.pos();
    out['zip_' + w] = B.use(); B.sim(5); out['jetty_' + w] = B.pos();
  }
  // the boat
  for (const w of ['nico', 'eileen']) { B.as(w); B.tp([16 + (w === 'nico' ? -1 : 1), 0.8, -316]); }
  const boat = L.movers[0];
  for (let i = 0; i < 2400; i++) { if (boat.box.cz < -326) break; B.sim(1 / 60); }
  for (let i = 0; i < 2400; i++) { if (boat.box.cz > -324.6) break; B.sim(1 / 60); }
  for (const w of ['nico', 'eileen']) { B.as(w); B.tp([16 + (w === 'nico' ? -0.6 : 0.6), 0.8, -319.6]); B.walk([16 + (w === 'nico' ? -0.6 : 0.6), 1, -322.6], { maxSec: 1.2 }); }
  B.as('nico'); B.sim(0.2); out.onBoat = g.local.body.ground === boat.box;
  for (let i = 0; i < 1800; i++) { if (boat.box.cz < -340.2) break; B.sim(1 / 60); }
  out.boatEnd = [B.pos(), P.eileen.pos.toArray().map((v) => +v.toFixed(2))];
  for (const w of ['nico', 'eileen']) { B.as(w); B.walk([16 + (w === 'nico' ? -0.6 : 0.6), 0.8, -347.5], { maxSec: 3 }); out['dock_' + w] = B.pos(); }
  sec('A7');
  // ---------------- A7 lighthouse
  for (const w of ['nico', 'eileen']) { B.as(w); B.tp([16 + (w === 'nico' ? -1 : 1), 0.8, -348]); }
  out.crab4 = kill('crab4');
  B.tp([27, 0.8, -355.6]); B.sim(0.2); out.bottlePrompt = B.use(); B.sim(0.2); out.carry = g.local.carrying?.id;
  const climb = () => {
    B.walk([16, 0.8, -350.5]); B.walk([16, 2.5, -357.5], { maxSec: 5 }); B.walk([16, 2.5, -362.5], { maxSec: 4 });
    const steps = L.markers('lstep');
    B.walk([steps[0].pos.x, 2.5, steps[0].pos.z], { maxSec: 6 });
    for (const s of steps) B.walk(s.pos.toArray(), { maxSec: 3, tol: 0.5 });
    B.sim(0.3); return B.pos();
  };
  B.as('nico'); B.tp([16, 0.8, -348]); out.nicoLanding = climb();
  const vmin = M('vent_min'), vmax = M('vent_max'), vcx = (vmin[0] + vmax[0]) / 2, vcz = (vmin[2] + vmax[2]) / 2;
  B.tp([vmax[0] + 1.15, 17, vcz - 0.9]); yaw(N); B.sim(0.2); B.bonk(); out.grate = B.flag('brk:grate');
  B.as('eileen'); B.tp(M('cp_island')); out.eileenLanding = climb();
  const lv = M('vent_lever');
  B.tp([lv[0], 17, lv[2] - 2.6]); B.walk(lv, { maxSec: 4 }); out.ventPrompt = B.use(); B.sim(0.5); out.vent = B.flag('lever:vent');
  // ride the updraft (both), step off onto the lamp-room floor, out to the gallery
  const sock = M('sock_bottle');
  for (const w of ['nico', 'eileen']) {
    B.as(w); B.tp([vcx + 1.9, 17, vcz - 0.9]); B.walk([vcx, 17, vcz - 0.3], { maxSec: 3 });
    for (let t = 0; t < 6 && g.local.pos.y < 33.5; t += 1 / 60) B.sim(1 / 60);
    out['updraftY_' + w] = B.pos()[1];
    B.face([16, 0, -366]); B.sim(0.9, { move: { x: 0, y: 1 } }); B.sim(0.8); out['lamp_' + w] = B.pos();
    const gx = 16 + Math.cos(-2.2) * 4.0, gz = -366 + Math.sin(-2.2) * 4.0;
    B.walk([gx, 31.5, gz], { maxSec: 4 }); B.walk([sock[0] + (w === 'nico' ? 0.6 : -0.6), 31.5, sock[2] + 1.2], { maxSec: 4 }); out['gallery_' + w] = B.pos();
  }
  B.as('nico'); out.placePrompt = B.use(); B.sim(0.5); out.placed = B.flag('sock:cradle');
  B.sim(0.5); out.qte = g.qte.active;
  out.deaths = { n: deaths.n, last: deaths.list.slice(-12) };
  return out;
});
console.log(JSON.stringify(r, null, 1));
for (let k = 0; k < 4; k++) {
  await page.evaluate(() => window.__bot.sim(0.3));
  console.log('qte active:', await page.evaluate(() => window.__bot.g.qte.active));
  await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 60; i++) { B.g.qte.update(0.1, { pressed: (a) => a === 'interact', down: (a) => a === 'interact' }); } });
  await page.waitForTimeout(1800);
  await page.evaluate(() => window.__bot.sim(0.2));
}
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:beach')));
await page.waitForTimeout(500);
console.log('complete shown:', await page.evaluate(() => !document.getElementById('complete').classList.contains('hidden')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
