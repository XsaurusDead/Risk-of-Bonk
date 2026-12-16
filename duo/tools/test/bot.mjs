// A tiny "bot" for scripted playthroughs: loads a chapter solo (?dev=<id>&nocut), stops the real-time
// loop and drives both characters with simulated input. Import it from a chapter test:
//   import { open } from './bot.mjs';  const { page, close } = await open('subway');
//   const r = await page.evaluate(async () => { const B = window.__bot; … });
// In the page, window.__bot offers:
//   B.as('nico'|'eileen')         control that character (the other one stands still)
//   B.tp([x,y,z])                 teleport the controlled character
//   B.sim(sec, {press:[…], down:[…], move:{x,y}})   step the game
//   B.walk([x,y,z], {jumpEvery, maxSec, dash})       steer towards a point (returns distance left)
//   B.jumpTo([x,y,z], {double:true, dash})           jump (and double jump) towards a point
//   B.use()                       press Interact once        B.bonk()  press ability once
//   B.flag(f)  B.pos()  B.g (the game)
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

export async function open(chapter, { as = 'nico', port = 8200 } = {}) {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 640, height: 360 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push('PAGEERR ' + e.message));
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text().slice(0, 300)));
  await page.goto(`http://localhost:${port}/duo/?dev=${chapter}&nocut&as=${as}`);
  await page.waitForFunction(() => window.game && window.game.running, null, { timeout: 180000 });
  await page.waitForTimeout(500);
  await page.evaluate(() => {
    const g = window.game;
    g.running = false;
    g.fixedTime = 1000; // the bot drives the shared clock
    const mk = (o = {}) => ({ move: o.move || { x: 0, y: 0 }, look: { x: 0, y: 0 }, down: (a) => (o.down || []).includes(a) || (o.press || []).includes(a), pressed: (a) => (o.press || []).includes(a) });
    const B = {
      g,
      as(w) { if (g.me !== w) g.swap(); },
      pos() { return g.local.pos.toArray().map((v) => +v.toFixed(2)); },
      flag(f) { return g.level.has(f); },
      tp(p) { g.local.spawn(new g.local.pos.constructor(...p), g.local.yaw); g.local.checkpoint.set(...p); },
      sim(sec, o = {}) {
        const n = Math.max(1, Math.round(sec * 120));
        for (let i = 0; i < n; i++) {
          g.fixedTime += 1 / 120;
          g.step(1 / 120, true, i === 0 ? mk(o) : mk({ move: o.move, down: o.down }));
          if (i % 2 === 0) g.frame(1 / 60);
        }
      },
      face(p) {
        const dx = p[0] - g.local.pos.x, dz = p[2] - g.local.pos.z;
        g.camYaw = Math.atan2(-dx, -dz);
      },
      walk(p, o = {}) {
        const max = o.maxSec ?? 12;
        for (let t = 0; t < max; t += 1 / 30) {
          const dx = p[0] - g.local.pos.x, dz = p[2] - g.local.pos.z;
          const d = Math.hypot(dx, dz);
          if (d < (o.tol ?? 0.35)) return d;
          B.face(p);
          const press = [];
          if (o.jumpEvery && Math.abs(t % o.jumpEvery) < 1 / 30) press.push('jump');
          B.sim(1 / 30, { move: { x: 0, y: d < 1 ? Math.max(0.3, d) : 1 }, press, down: o.down });
        }
        return +Math.hypot(p[0] - g.local.pos.x, p[2] - g.local.pos.z).toFixed(2);
      },
      jumpTo(p, o = {}) {
        B.face(p);
        B.sim(1 / 60, { press: ['jump'], move: { x: 0, y: 1 } });
        for (let t = 0; t < 2.5; t += 1 / 60) {
          const dx = p[0] - g.local.pos.x, dz = p[2] - g.local.pos.z;
          const d = Math.hypot(dx, dz);
          B.face(p);
          const press = [];
          if (o.double !== false && Math.abs(t - (o.doubleAt ?? 0.3)) < 1 / 120) press.push('jump');
          if (o.dash && Math.abs(t - (o.dashAt ?? 0.35)) < 1 / 120) press.push('dash');
          B.sim(1 / 60, { move: { x: 0, y: d < 0.4 ? 0 : 1 }, press, down: ['jump'] });
          if (g.local.body.grounded && t > 0.2) break;
        }
        return B.pos();
      },
      use() { const it = g.level.interactable(g.local); if (it) it.use(); return it ? it.label : null; },
      bonk() { B.sim(0.5, { press: ['ability'] }); },
    };
    window.__bot = B;
  });
  return { page, browser, errors, close: () => browser.close() };
}
