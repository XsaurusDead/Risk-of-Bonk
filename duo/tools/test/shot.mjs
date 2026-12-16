// In-game screenshots of a chapter (solo, headless Chromium).
//   node duo/tools/test/shot.mjs <chapter> [out-prefix] [x,y,z,yaw,pitch ...]
// Needs a static server on :8200 from the repo root: (python3 -m http.server 8200 &)
// With no positions it shoots from the spawn. Prints console errors. yaw/pitch in radians:
// the camera looks along yaw (0 = towards -z) from behind the player standing at x,y,z.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const [chapter, prefix = `/tmp/shot-${process.argv[2]}`, ...spots] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader'] });
const p = await b.newPage({ viewport: { width: 960, height: 540 } });
const errs = [];
p.on('pageerror', (e) => errs.push('PAGEERR ' + e.message));
p.on('console', (m) => m.type() === 'error' && errs.push(m.text().slice(0, 300)));
p.on('response', (r) => r.status() >= 400 && errs.push(r.status() + ' ' + r.url()));
await p.goto(`http://localhost:8200/duo/?dev=${chapter}`);
await p.waitForFunction(() => window.game && window.game.running, null, { timeout: 120000 });
await p.waitForTimeout(1500);
await p.evaluate(() => { game.cutscene.skip?.(); document.getElementById('title-card').classList.add('hidden'); });
const list = spots.length ? spots : [null];
let i = 0;
for (const s of list) {
  if (s) {
    const [x, y, z, yaw = 0, pitch = 0.3] = s.split(',').map(Number);
    await p.evaluate(([x, y, z, yaw, pitch]) => {
      const P = game.local;
      P.spawn(new P.pos.constructor(x, y, z), yaw + Math.PI);
      game.camYaw = yaw;
      game.camPitch = pitch;
      game.camTarget.copy(P.pos);
    }, [x, y, z, yaw, pitch]);
  }
  await p.waitForTimeout(2500);
  const f = `${prefix}_${i++}.png`;
  await p.screenshot({ path: f });
  console.log('saved', f);
}
console.log(errs.length ? 'ERRORS:\n' + errs.join('\n') : 'no errors');
await b.close();
