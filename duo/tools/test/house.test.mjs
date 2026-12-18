// Scripted playthrough of the prologue (their apartment).  node duo/tools/test/house.test.mjs
import { open } from './bot.mjs';
const { page, errors, close } = await open('house');
const r = await page.evaluate(async () => {
  const B = window.__bot, g = B.g, L = g.level, out = {};
  const M = (n) => { const p = L.marker(n).pos; return [p.x, p.y, p.z]; };
  B.sim(1);
  out.old = [g.players.nico.speedMul, g.players.nico.jumpMul];
  // Nico in the kitchen: stool -> fridge, bonk the box, take the reel
  B.as('nico'); out.start = B.pos();
  B.walk([7.2, 0, -2.85], { maxSec: 6 }); B.jumpTo([6.65, 0.45, -2.85], { double: false }); B.jumpTo([6.25, 0.9, -2.85], { double: false }); out.onStool = B.pos()[1];
  B.walk([6.15, 0.9, -2.85], { maxSec: 1 }); g.local.yaw = -Math.PI / 2; B.face([5.0, 1.9, -2.85]); g.local.yaw = -Math.PI / 2; B.bonk(); out.box = B.flag('brk:nicobox'); B.sim(1.0);
  out.take = B.use(); B.sim(0.2); out.carry = g.local.carrying?.id;
  // down, and the gate stops him
  B.walk([6.6, 0, -2.6], { maxSec: 3 }); B.walk([7.0, 0, -2.1], { maxSec: 3 });
  B.jumpTo([7.0, 0, -0.5]); out.blockedByGate = B.pos()[2] < -1.6;
  // Eileen: through the arch into the hall, open the latch
  B.as('eileen'); B.walk([3.0, 0, -0.4], { maxSec: 8 }); B.walk([5.5, 0, -0.4], { maxSec: 4 }); B.walk(M('gate_latch'), { maxSec: 6 });
  out.latch = B.use(); B.sim(1.2); out.gate = B.flag('door:gate');
  // Nico walks through with the reel, into the living room, drops it, bonks the shelf
  B.as('nico'); B.walk([7.0, 0, -0.6], { maxSec: 4 }); B.walk([5.0, 0, -0.4], { maxSec: 4 }); B.walk([2.0, 0, -0.4], { maxSec: 4 }); B.walk([1.3, 0, -3.6], { maxSec: 5 });
  out.drop = B.use(); B.sim(0.3);
  B.walk(M('shelf_front'), { maxSec: 3 }); g.local.yaw = Math.PI; B.face([1.3, 0, -5]); g.local.yaw = Math.PI; B.bonk(); out.shelf = B.flag('brk:shelf'); B.sim(2.5);
  out.liftProj = B.use(); B.sim(0.2); out.carryProj = g.local.carrying?.id;
  B.walk([-1.2, 0, -0.6], { maxSec: 6 }); out.placeProj = B.use(); out.projector = B.flag('sock:projector');
  const reel = L.items.find((i) => i.id === 'reel'); B.walk([reel.pos.x, 0, reel.pos.z + 0.6], { maxSec: 6 }); out.takeReel = B.use();
  B.walk([-1.2, 0, -0.6], { maxSec: 6 }); out.loadReel = B.use(); out.reel = B.flag('sock:reel');
  // Eileen notices the plug behind the stove and plugs it in by the sideboard
  B.as('eileen'); B.walk([2.0, 0, -0.6], { maxSec: 6 }); B.walk([2.1, 0, -3.9], { maxSec: 6 }); B.sim(0.6, { down: ['ability'] }); out.seen = B.flag('seen:plug');
  out.takePlug = B.use(); B.walk([2.6, 0, -1.6], { maxSec: 4 }); B.walk([3.2, 0, 0.55], { maxSec: 6 }); out.plugIn = B.use(); out.outlet = B.flag('sock:outlet');
  B.sim(0.3); B.walk([-0.6, 0, -0.8], { maxSec: 8 }); out.play = B.use(); out.played = B.flag('lever:play');
  return out;
});
console.log(JSON.stringify(r));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
