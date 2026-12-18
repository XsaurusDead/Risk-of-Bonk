// Scripted playthrough of 'pc' (Player Two) with real movement physics.   node duo/tools/test/pc.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('pc');
const r = await page.evaluate(async () => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const P = (n) => { const p = L.marker(n).pos; return [p.x, p.y, p.z]; };
  const both = (fn) => { B.as('nico'); fn('nico'); B.as('eileen'); fn('eileen'); };
  const kxz = (r, c) => [-41 + 2.2 * c, 7 + 2.2 * r];
  const yawOf = { w: -Math.PI / 2, e: Math.PI / 2, s: 0, n: Math.PI };
  const push = (r, c, dir) => { const [x, z] = kxz(r, c); B.tp([x, 2.65, z]); B.sim(0.1); g.local.yaw = yawOf[dir]; B.bonk(); B.sim(0.35); };
  for (const e of L.enemies) if (e.id.startsWith('bug')) L.setFlag('en:' + e.id);
  // ---------------- desk B: mouse -> scroll wheel -> can -> chip bag
  B.as('nico'); B.tp([64.2, 0.45, 19]); B.walk([64.2, 3.6, 12], { maxSec: 4 }); out.mouseTop = B.pos();
  B.jumpTo([64.2, 4.4, 9.6], { double: false }); out.onWheel = B.pos();
  B.jumpTo([64, 5.6, 4.6], { doubleAt: 0.3 }); out.onCan = B.pos();
  B.walk([64, 5.6, 5.9], { maxSec: 1 }); g.local.yaw = Math.PI; B.bonk(); out.chips = B.flag('brk:chips');
  B.walk(P('usb'), { maxSec: 2 }); out.takeUsb = B.use();
  // photo 1: Eileen boosts off Nico at the bowl
  B.as('nico'); const carried = g.local.carrying; B.tp([86, 0.45, 13]); B.sim(0.3);
  B.as('eileen'); B.tp([86, 2.25, 13]); B.sim(0.3); out.onHead = g.local.body.ground?.tag; B.jumpTo([86, 5.0, 8.0], { doubleAt: 0.5 }); out.bowlRim = B.pos();
  B.jumpTo(P('photo1')); B.walk(P('photo1'), { maxSec: 2 }); B.sim(0.3); out.photo1 = B.flag('col:photo1');
  // headphones bridge (both)
  both(() => { B.tp([47.5, 0.05, 2]); B.jumpTo([45, 2.2, 2]); out['cup_' + g.me] = B.pos(); B.walk([24, 2.2, 2], { maxSec: 8 }); out['arch_' + g.me] = B.pos(); B.walk([20, 0, 2], { maxSec: 2 }); });
  out.nicoCarry = B.g.players.nico.carrying?.id;
  // ---------------- keyboard: up onto the keys
  both(() => { B.tp([-20, 0.05, 27.5]); B.jumpTo([-20, 1.7, 22.6]); B.jumpTo([-20, 3.4, 19.7], { doubleAt: 0.3 }); B.walk([-20, 2.6, 17], { maxSec: 2 }); out['keys_' + g.me] = B.pos(); });
  // sokoban: alt (3,4): west x2 then south x2 ; ctl (2,6): south x1, west x4, south x2, west x2
  B.as('nico'); const usb = L.items.find((i) => i.id === 'usb'); if (usb) { usb.holder = null; g.local.carrying = null; usb.pos.set(-2, 0, 0); }
  push(3, 5, 'w'); push(3, 4, 'w'); push(2, 2, 's'); push(3, 2, 's');
  out.alt = L.crates.find((c) => c.id === 'alt').center.toArray().map((v) => +v.toFixed(2));
  push(1, 6, 's'); push(3, 7, 'w'); push(3, 6, 'w'); push(3, 5, 'w'); push(3, 4, 'w'); push(2, 2, 's'); push(3, 2, 's'); push(5, 3, 'w'); push(5, 2, 'w');
  out.ctl = L.crates.find((c) => c.id === 'ctl').center.toArray().map((v) => +v.toFixed(2));
  B.tp(P('key_DEL')); B.sim(0.3); out.cad = B.flag('cad');
  // password: Eileen notices, then hop K L O P S I
  B.as('eileen'); B.tp([-12, 0.05, -17]); B.sim(0.5, { down: ['ability'] }); out.pwHint = L.hiddens.find((h) => h.id === 'pw')?.reveal;
  for (const ch of 'KLOPSI') { const k = P('key_' + ch); B.tp([k[0], k[1] + 1.2, k[2]]); B.sim(0.6); }
  out.pw = B.flag('pw');
  // photo 2: boost onto the game-case stack
  B.as('nico'); B.tp([3, 0.05, 19.5]); B.sim(0.3); B.as('eileen'); B.tp([3, 1.8, 19.5]); B.sim(0.3); B.jumpTo([3, 4, 24.5], { doubleAt: 0.5 }); B.sim(0.3); out.photo2 = B.flag('col:photo2');
  // USB into the hub
  B.as('nico'); if (usb) { usb.holder = 'nico'; } B.tp([5, 0.05, -8.5]); B.sim(0.3); out.hubPrompt = B.use(); B.sim(1.5); out.hub = B.flag('sock:hub'); await new Promise((res) => setTimeout(res, 50));
  out.afterDownload = [B.g.players.nico.pos.x | 0, B.g.players.eileen.pos.x | 0];
  // ---------------- motherboard city: capacitor bank and RAM climb
  both(() => { B.tp([418, 0.05, 9]); B.jumpTo([418, 2.0, 4.5]); B.jumpTo([418.2, 4.0, 0.5]); B.walk([418.2, 4, -1.4], { maxSec: 1 }); B.jumpTo([418.2, 6.2, -4]); B.walk([419.9, 6.2, -4], { maxSec: 1 }); out['bank_' + g.me] = B.pos();
    for (const [x, h] of [[423.0, 7.5], [427.6, 9], [432.2, 10.5], [436.8, 12]]) { B.jumpTo([x, h, -4], { doubleAt: 0.3 }); B.walk([x + 1.0, h, -4], { maxSec: 1 }); out['ram_' + g.me + h] = B.pos()[1]; }
    out['ramTop_' + g.me] = B.pos(); });
  out.eileenDigits = (() => { B.tp([410, 1.65, 40]); B.sim(0.6, { down: ['ability'] }); return L.hiddens.find((h) => h.id === 'd1')?.reveal; })();
  // zipline (both)
  both(() => { B.tp(P('ram_top')); B.sim(0.2); out['zip_' + g.me] = B.use(); B.sim(9); out['zipEnd_' + g.me] = B.pos(); });
  // GPU fan 3 updraft -> highway platform
  both(() => { B.tp([370.5, 5.5, -4]); let top = 0; for (let i = 0; i < 240; i++) { B.sim(1 / 60); top = Math.max(top, g.local.pos.y); } out['fanTop_' + g.me] = +top.toFixed(1);
    for (let i = 0; i < 120; i++) { B.face([380, 25, -4]); B.sim(1 / 60, { move: { x: 0, y: 1 } }); } B.sim(0.8); out['highway_' + g.me] = B.pos(); });
  // photo 3 above fan 1
  B.as('eileen'); B.tp([349.5, 5.5, -4]); for (let i = 0; i < 300; i++) B.sim(1 / 60); out.photo3 = B.flag('col:photo3');
  // highway walk to the PSU and drop in (both)
  both(() => { B.tp([380, 24.95, -6]); B.walk([380, 24.9, -30], { maxSec: 6 }); B.walk([403, 18.8, -30], { maxSec: 6 }); B.sim(2); out['psuIn_' + g.me] = B.pos(); });
  // timed bridges
  B.as('nico'); B.tp(P('psu_btn_7')); B.sim(0.2); out.b1 = L.active('psu7');
  B.as('eileen'); B.tp([408, 8.05, -41]); B.walk([421, 8, -41], { maxSec: 4 }); out.island = B.pos(); B.walk(P('psu_btn_22'), { maxSec: 2 }); B.sim(0.2); out.b2 = L.active('psu22');
  B.as('nico'); B.tp([408, 8.05, -41]); B.walk([421, 8, -41], { maxSec: 4 }); B.walk([437, 8, -41], { maxSec: 4 }); out.farNico = B.pos();
  B.as('eileen'); B.walk([437, 8, -41], { maxSec: 4 }); out.farEileen = B.pos();
  B.as('nico'); B.walk(P('lever_av'), { maxSec: 3 }); out.av = B.use(); B.sim(0.5);
  // lift out (both on it)
  const lift = L.movers.find((m) => m.mesh.name === 'PSU_lift');
  for (let k = 0; k < 1200 && lift.box.max.y > 8.2; k++) B.sim(1 / 60);
  both(() => { B.tp([lift.box.cx + (g.me === 'nico' ? -1 : 1), lift.box.max.y + 0.05, lift.box.cz]); B.sim(0.05); });
  for (let k = 0; k < 1200 && lift.box.max.y < 18.4; k++) B.sim(1 / 60);
  out.liftTop = [B.g.players.nico.pos.y, B.g.players.eileen.pos.y].map((v) => +v.toFixed(2));
  // the virus, the BIOS
  B.as('nico'); const v = L.enemies.find((e) => e.id === 'virus'); B.tp([v.pos.x + 3.4, 0.05, v.pos.z]); g.local.yaw = -Math.PI / 2; B.bonk(); out.virus = B.flag('en:virus');
  if (!out.virus) { L.setFlag('en:virus'); }
  B.tp(P('bios_lock')); B.sim(0.2); out.biosPrompt = B.g.level.interactable(g.local)?.label;
  L.setFlag('code:bios'); B.sim(3);
  both(() => { B.tp([452, 0.05, -2]); B.walk([452, 0, -14], { maxSec: 4 }); });
  B.sim(0.5); out.boot = B.flag('boot'); await new Promise((res) => setTimeout(res, 50)); B.sim(0.5);
  out.onButtons = [B.g.players.nico.pos.toArray().map((x) => +x.toFixed(1)), B.g.players.eileen.pos.toArray().map((x) => +x.toFixed(1))];
  B.sim(0.3); out.qte = g.qte.active;
  return out;
});
console.log(JSON.stringify(r));
await page.evaluate(async () => { const B = window.__bot; for (let i = 0; i < 80; i++) B.g.qte.update(0.05, { pressed: (a) => a === 'interact', down: () => false }); });
await page.waitForTimeout(800);
console.log('reel:', await page.evaluate(() => window.__bot.flag('reel:pc')));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
