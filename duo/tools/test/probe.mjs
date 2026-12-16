// Debug helper: node duo/tools/test/probe.mjs <chapter> <file.js>  — evaluates the file's body in the page
// with B (bot), g, L, P, out in scope and prints `out`.
import { open } from './bot.mjs';
import fs from 'node:fs';
const [chapter, file] = process.argv.slice(2);
const body = fs.readFileSync(file, 'utf8');
const { page, errors, close } = await open(chapter);
const r = await page.evaluate((body) => {
  const B = window.__bot, g = B.g, L = g.level, P = g.players, out = {};
  const yaw = (a) => { g.local.yaw = a; };
  const waitFor = (fn, max = 20) => { for (let t = 0; t < max; t += 1 / 30) { if (fn()) return true; B.sim(1 / 30); } return false; };
  const mover = (name) => L.movers.find((m) => m.mesh?.name === name);
  const onTopOf = (name) => g.local.body.ground === mover(name)?.box;
  const boxAt = (x, y, z) => L.boxes.filter((b) => b.solid && x > b.min.x && x < b.max.x && y > b.min.y && y < b.max.y && z > b.min.z && z < b.max.z).map((b) => [b.name, b.min.toArray().map((v) => +v.toFixed(2)), b.max.toArray().map((v) => +v.toFixed(2))]);
  try { new Function('B', 'g', 'L', 'P', 'out', 'yaw', 'waitFor', 'mover', 'onTopOf', 'boxAt', body)(B, g, L, P, out, yaw, waitFor, mover, onTopOf, boxAt); } catch (e) { out.ERR = e.message + e.stack; }
  return out;
}, body);
console.log(JSON.stringify(r, null, 0).replace(/,"/g, ',\n"'));
console.log(errors.length ? errors.join('\n') : 'no errors');
await close();
