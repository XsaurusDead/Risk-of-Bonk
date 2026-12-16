// Scripted playthrough of the prologue.  node duo/tools/test/house.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('house');
const r = await page.evaluate(async () => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  B.sim(1);
  out.oldSpeed = g.players.nico.speedMul;
  // Nico in the attic: jump the boxes, bonk the box, take the reel
  B.as('nico'); out.start = B.pos();
  out.toBox = B.walk([-3.2, 3.6, 2.6], { jumpEvery: 0.8, maxSec: 10 });
  B.face([-3.2, 4, 3.6]); g.local.yaw = 0; B.bonk(); out.box = B.flag('brk:nicobox');
  out.take = B.use(); B.sim(0.2); out.carry = g.local.carrying?.id;
  // Eileen pulls the cord
  B.as('eileen'); out.toCord = B.walk([4.0, 0, 4.2], { maxSec: 10 }); out.cord = B.use(); B.sim(1.5); out.ladder = L.has('lever:cord');
  // Nico walks down the ladder with the reel
  B.as('nico'); out.toHole = B.walk([4.0, 3.6, 0.4], { maxSec: 10, jumpEvery: 1.2 }); B.walk([4.0, 3.6, 0.9], { maxSec: 2 }); out.down = B.walk([4.0, 0, 6.0], { maxSec: 6 }); out.downPos = B.pos();
  // bonk the shelf
  B.walk([2.6, 0, 5.0], { maxSec: 4 }); B.walk([2.6, 0, 0.0], { maxSec: 8 }); out.atShelf = B.walk([5.3, 0, -2.2], { maxSec: 8 }); g.local.yaw = Math.PI / 2; B.face([7, 0, -2.2]);
  // drop the reel first (both hands needed)
  out.drop = B.use(); B.sim(0.3); out.preBonk = { pos: B.pos(), carry: g.local.carrying?.id, frozen: g.local.frozen, action: g.local.action };
  g.local.yaw = Math.PI / 2; const evs = []; for (let i = 0; i < 60; i++) { B.sim(1/120, i === 0 ? { press: ['ability'] } : {}); if (g.local.events.length) evs.push(g.local.events.join('|')); } out.evs = evs; out.shelf = B.flag('brk:shelf'); B.sim(2.5);
  out.liftProj = B.use(); B.sim(0.2); out.carryProj = g.local.carrying?.id;
  B.walk([2.0, 0, 0.0], { maxSec: 8 }); B.walk([-1.0, 0, 1.0], { maxSec: 8 }); out.placeProj = B.use(); out.projector = B.flag('sock:projector');
  // pick the reel up again and load it
  const reel = L.items.find((i) => i.id === 'reel'); B.walk([reel.pos.x, 0, reel.pos.z + 0.6], { maxSec: 8 }); out.takeReel = B.use();
  B.walk([-1.0, 0, 0.9], { maxSec: 8 }); out.loadReel = B.use(); out.reel = B.flag('sock:reel');
  // Eileen notices the plug and plugs it in
  B.as('eileen'); B.walk([-4.4, 0, -3.0], { maxSec: 10 }); B.sim(0.6, { down: ['ability'] }); out.seen = B.flag('seen:plug');
  out.takePlug = B.use(); B.walk([-6.4, 0, 3.7], { maxSec: 10 }); out.plugIn = B.use(); out.outlet = B.flag('sock:outlet');
  B.sim(0.3); B.walk([-0.4, 0, 0.6], { maxSec: 8 }); out.play = B.use(); out.played = B.flag('lever:play');
  return out;
});
console.log(JSON.stringify(r));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
