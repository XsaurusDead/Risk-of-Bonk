// weitmisch.mjs Ordner Zusatz wahl.json ziel.bin [Buchstabe für nicht Gemessenes] – erste zwei Stufen aus A, dritte je Baustein aus der gewählten Datei
import fs from 'fs'; const [O, z, wahl, ziel, sonst = 'A'] = process.argv.slice(2), W = JSON.parse(fs.readFileSync(wahl)), V = {};
for (const v of 'ABCDE') { const r = fs.readFileSync(`${O}/${v}${z}.bin`), n = r.readUInt32LE(0), M = new Map(); for (const e of JSON.parse(r.subarray(4, 4 + n))) M.set(e[0] + '|' + e[1], e); V[v] = { M, I: new Uint16Array(new Uint8Array(r.subarray(4 + n)).buffer) }; }
const kopf = [], daten = []; let ab = 0, w0 = 0, w1 = 0; const leg = (N) => { const o = ab; daten.push(Buffer.from(Uint16Array.from(N).buffer)); ab += N.length; return [o, N.length]; }, st = (q, o, l) => q.I.subarray(o, o + l);
const alle = new Map(V.A.M); for (const v of 'BCDE') for (const [k, e] of V[v].M) if (!alle.has(k)) alle.set(k, [...e.slice(0, 4), -1, 0, -1, 0]);
for (const [k, a] of alle) { const v = W[a[0]] || sonst, q = V[v].M.get(k), e = a.slice(0, 4); if (a[4] >= 0) { e.push(...leg(st(V.A, a[4], a[5]))); if (a[6] === a[4]) e.push(e[4], e[5]); else e.push(...leg(st(V.A, a[6], a[7]))); } else e.push(-1, 0, -1, 0);
  let u = null; const alt = a.length > 8 ? st(V.A, a[8], a[9]) : null; if (v !== 'A' && q && q.length > 8) u = st(V[v], q[8], q[9]); else u = v === 'A' ? alt : null; const zwei = a[4] >= 0 ? a[7] : a[3]; if (u && u.length >= zwei) u = null; w0 += alt ? alt.length : zwei; w1 += u ? u.length : zwei;
  if (u) e.push(...leg(u)); else if (e[4] < 0) continue; kopf.push(e); }
const K = Buffer.from(JSON.stringify(kopf)), pad = (4 - K.length % 4) % 4, H = Buffer.alloc(4); H.writeUInt32LE(K.length + pad); fs.writeFileSync(ziel, Buffer.concat([H, K, Buffer.alloc(pad, 32), ...daten]));
console.log(ziel.split('/').pop(), kopf.length, 'Einträge, dritte Stufe', Math.round(w0 / 3), '→', Math.round(w1 / 3), fs.statSync(ziel).size, 'Byte');
