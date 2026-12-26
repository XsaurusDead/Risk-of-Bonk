// Horizontstufe je Körper: Aus jedem Ziegel, Stein oder Brett werden die ein bis zwei Flächen, die man von außen sieht, als Vieleck mit möglichst wenigen Ecken; große Körper gehen durch
// den Vereinfacher. Es bleiben Dreieckslisten auf denselben Ecken, jede Fläche behält ihr Stück der Bildtafel.
//   MESHOPT=… node koerperfern.mjs <kit.glb> <alte_horizont.bin> <neue_horizont.bin> <Muster> [Verlust 0.14] [winzig 0.2] [Fehler großer Körper 0.12]
// Kopfzeilen (Eckenzahl, Zahl der nahen Liste) kommen aus der alten Datei; fehlt dort ein Eintrag, zählt das Netz ohne Rückseiten.
import { lesen } from '../rw_d/tools/assets/packen.mjs'; import fs from 'fs'; import { lies, netzteil, vereinfache, klumpen } from '../rw_d/tools/assets/glb_lesen.mjs';
const [,, kit, alt, neu, mu, ve = 0.14, wi = 0.2, fe = 0.12] = process.argv, G = lies(kit), { J } = G, R = new RegExp(mu), V = +ve, W = +wi, FE = +fe;
const b = lesen(alt), kl = b.readUInt32LE(0), I0 = new Uint16Array(new Uint8Array(b.subarray(4 + kl)).buffer), K0 = JSON.parse(b.subarray(4, 4 + kl)), M = new Map(K0.map(k => [k[0] + '|' + k[1], [...k.slice(0, 4), I0.subarray(k[4], k[4] + k[5])]]));
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], kr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a), nor = (a) => { const l = len(a) || 1; return a.map(x => x / l); };
export function koerper(T, I) {
  const u = Int32Array.from({ length: T.n }, (_, i) => i), f = (i) => { while (u[i] !== i) i = u[i] = u[u[i]]; return i; }, ort = new Map(); for (const v of new Set(I)) { const k = T.Q[v * 3] + ',' + T.Q[v * 3 + 1] + ',' + T.Q[v * 3 + 2]; if (ort.has(k)) u[f(v)] = f(ort.get(k)); else ort.set(k, v); }
  for (let t = 0; t < I.length; t += 3) { u[f(I[t])] = f(I[t + 1]); u[f(I[t + 2])] = f(I[t + 1]); } const K = new Map(); for (let t = 0; t < I.length; t += 3) { const k = f(I[t]); if (!K.has(k)) K.set(k, []); K.get(k).push(I[t], I[t + 1], I[t + 2]); } return [...K.values()];
}
function vieleck(T, tris, n) {   // sichtbare Fläche als Vieleck: konvexe Hülle in der Ebene, dann die Ecken weglassen, die am wenigsten Fläche kosten
  const p = (v) => [T.P[v * 3], T.P[v * 3 + 1], T.P[v * 3 + 2]], a = nor(kr(Math.abs(n[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0], n)), c = kr(n, a), da = new Map(); for (const v of tris) { const q = p(v), x = dot(q, a), y = dot(q, c), k = Math.round(x * 500) + ',' + Math.round(y * 500); if (!da.has(k)) da.set(k, [x, y, v]); }
  const P = [...da.values()].sort((s, t) => s[0] - t[0] || s[1] - t[1]), dr = (o, s, t) => (s[0] - o[0]) * (t[1] - o[1]) - (s[1] - o[1]) * (t[0] - o[0]), H = []; for (const [L, s] of [[P, 0], [[...P].reverse(), 0]]) { const st = H.length; for (const q of L) { while (H.length - st >= 2 && dr(H.at(-2), H.at(-1), q) <= 1e-9) H.pop(); H.push(q); } H.pop(); }
  if (H.length < 3) return [[], 0]; const fl = (h) => { let s = 0; for (let i = 0; i < h.length; i++) { const q = h[i], r = h[(i + 1) % h.length]; s += q[0] * r[1] - r[0] * q[1]; } return s / 2; }, voll0 = fl(H), voll = voll0;
  while (H.length > 11) { let bi = 0, bv = 1e9; for (let i = 0; i < H.length; i++) { const l = dr(H[(i + H.length - 1) % H.length], H[i], H[(i + 1) % H.length]) / 2; if (l < bv) { bv = l; bi = i; } } H.splice(bi, 1); }
  for (let k = 3; k <= H.length; k++) { let bestA = 0, bestI = null; const w = []; (function geh(ab) { if (w.length === k) { const a = fl(w.map(i => H[i])); if (a > bestA) { bestA = a; bestI = [...w]; } return; } for (let i = ab; i <= H.length - (k - w.length); i++) { w.push(i); geh(i + 1); w.pop(); } })(0); if (bestA >= voll * (1 - V) || k === H.length) { const N = bestI.map(i => H[i]); H.length = 0; H.push(...N); break; } }
  const aus = []; for (let i = 1; i + 1 < H.length; i++) aus.push(H[0][2], H[i][2], H[i + 1][2]); return [aus, voll0];
}
export function fern(T, I) {
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const v of I) for (let c = 0; c < 3; c++) { const x = T.P[v * 3 + c]; lo[c] = Math.min(lo[c], x); hi[c] = Math.max(hi[c], x); } const mitte = lo.map((x, c) => (x + hi[c]) / 2), aus = []; let gross = 0;
  for (const B of koerper(T, I)) {
    const l = [1e9, 1e9, 1e9], h = [-1e9, -1e9, -1e9]; for (const v of B) for (let c = 0; c < 3; c++) { const x = T.P[v * 3 + c]; l[c] = Math.min(l[c], x); h[c] = Math.max(h[c], x); } const d = len(sub(h, l)); if (d < W) continue;
    const cl = []; let ganz = 0; for (let t = 0; t < B.length; t += 3) { const [q, r, s] = [B[t], B[t + 1], B[t + 2]].map(v => [T.P[v * 3], T.P[v * 3 + 1], T.P[v * 3 + 2]]), n = kr(sub(r, q), sub(s, q)), a = len(n) / 2; if (a < 1e-7) continue; ganz += a; const e = nor(n); let z = cl.find(z => dot(nor(z.n), e) > 0.86); if (!z) cl.push(z = { n: [0, 0, 0], a: 0, t: [] }); z.n = z.n.map((x, c) => x + e[c] * a); z.a += a; z.t.push(B[t], B[t + 1], B[t + 2]); }
    const m = l.map((x, c) => (x + h[c]) / 2), raus = nor([m[0] - mitte[0], (m[1] - mitte[1]) * 0.5 + 0.25 * (hi[1] - lo[1]), m[2] - mitte[2]]);
    const klein = d < (+process.env.GROSS || 1.7) || cl.reduce((m, z) => Math.max(m, z.a), 0) > ganz * 0.42;
    if (d > 3 && B.length < 3 * 400) { const N = vereinfache({ ...T, I: Uint32Array.from(B) }, 6, 0.07, 0.01, 0.03); if (N.length >= 6) { gross += N.length / 3; for (const v of N) aus.push(v); continue; } }
    if (!klein || B.length > 3 * 260) { let N = vereinfache({ ...T, I: Uint32Array.from(B) }, Math.max(4, B.length / 3 * 0.12), FE, 0.01, 0.1); gross += N.length / 3; for (const v of N) aus.push(v); continue; }
    const masse = h.map((x, c) => x - l[c]).sort((x, y) => y - x), schlank = masse[0] > masse[1] * 3.2 && masse[1] > 0.045 && d > (+process.env.SCHLD || 0.9) && masse[0] / d > 0.9;
    if (h[1] > hi[1] - 0.05 && d > 0.4 || schlank && B.length > 3 * 40) { let N = vereinfache({ ...T, I: Uint32Array.from(B) }, h[1] > hi[1] - 0.05 ? 24 : 10, h[1] > hi[1] - 0.05 ? 0.05 : Math.max(0.03, masse[1] * 0.35), 0.01, 0.05); if (N.length >= 12) { gross += N.length / 3; for (const v of N) aus.push(v); continue; } }
    const S = cl.map(z => ({ z, w: z.a * Math.max(0, 0.35 + dot(nor(z.n), raus)) })).sort((x, y) => y.w - x.w), weg = new Set(); let n1 = 0, w1 = 0;
    for (const q of S.slice(0, 6)) { if (n1 >= (n1 ? (schlank ? (+process.env.SCHL || 3) : d > (+process.env.ZWEI || 0.45) ? (+process.env.MAXF || 3) : 1) : 1) || n1 && q.w < w1 * 0.42) break;
      const nn = nor(q.z.n), da = new Set(), L = []; for (let t = 0; t < q.z.t.length; t += 3) if (!weg.has(q.z.t[t] + ',' + q.z.t[t + 1] + ',' + q.z.t[t + 2])) { for (let e = 0; e < 3; e++) { da.add(q.z.t[t + e]); L.push(q.z.t[t + e]); } weg.add(q.z.t[t] + ',' + q.z.t[t + 1] + ',' + q.z.t[t + 2]); } if (!L.length) continue;
      for (let mehr = true; mehr;) { mehr = false; for (let t = 0; t < B.length; t += 3) { const k = B[t] + ',' + B[t + 1] + ',' + B[t + 2]; if (weg.has(k) || !(da.has(B[t]) || da.has(B[t + 1]) || da.has(B[t + 2]))) continue; const [o, r, s] = [B[t], B[t + 1], B[t + 2]].map(v => [T.P[v * 3], T.P[v * 3 + 1], T.P[v * 3 + 2]]); if (dot(nor(kr(sub(r, o), sub(s, o))), nn) < 0.25) continue; weg.add(k); for (let e = 0; e < 3; e++) { da.add(B[t + e]); L.push(B[t + e]); } mehr = true; } }
      const [N, hf] = vieleck(T, L, nn); let lf = 0; for (let t = 0; t < L.length; t += 3) { const [o, r, s] = [L[t], L[t + 1], L[t + 2]].map(v => [T.P[v * 3], T.P[v * 3 + 1], T.P[v * 3 + 2]]); lf += Math.max(0, dot(kr(sub(r, o), sub(s, o)), nn)) / 2; }
      if (lf < hf * (d > 2 ? 0.96 : 0.72)) { const N = vereinfache({ ...T, I: Uint32Array.from(B) }, 6, d > 2 ? 0.08 : d * 0.12, 0.01, 0.05); for (const v of N) aus.push(v); n1 = 9; continue; }
      for (const v of N) aus.push(v); n1++; w1 ||= q.w; }
  }
  return [aus, gross];
}
if (neu) {
  for (const top of J.scenes[0].nodes) { const name = J.nodes[top].name; if (!R.test(name)) continue; const L = []; (function geh(i) { const q = J.nodes[i]; if (q.mesh !== undefined) for (const p of J.meshes[q.mesh].primitives) L.push(netzteil(G, p)); (q.children || []).forEach(geh); })(top);
    L.forEach((T, i) => { const [N, gr] = fern(T, T.I), a = M.get(name + '|' + i); console.log(name, i, 'voll', T.I.length / 3, 'bisher', a ? a[4].length / 3 : '-', 'neu', N.length / 3, 'davon große Körper', gr); if (!N.length || a && N.length >= a[4].length) return; M.set(name + '|' + i, [name, i, a ? a[2] : T.n, a ? a[3] : T.I.length, Uint16Array.from(N)]); }); }
  const kopf = [], daten = []; let ab = 0; for (const [n, i, e, z, L] of M.values()) { kopf.push([n, i, e, z, ab, L.length]); daten.push(Buffer.from(L.buffer, L.byteOffset, L.byteLength)); ab += L.length; }
  const K = Buffer.from(JSON.stringify(kopf)), pad = (4 - K.length % 4) % 4, H = Buffer.alloc(4); H.writeUInt32LE(K.length + pad); fs.writeFileSync(neu, Buffer.concat([H, K, Buffer.alloc(pad, 32), ...daten])); console.log(neu, kopf.length, 'Teile', fs.statSync(neu).size, 'Byte');
}
