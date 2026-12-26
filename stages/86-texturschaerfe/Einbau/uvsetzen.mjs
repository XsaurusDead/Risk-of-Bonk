// Genaue Bildkoordinaten in die Bausätze einspielen: node uvsetzen.mjs <Ordner des Spiels> [--pruefen]
// Beispiel: node stages/86-texturschaerfe/Einbau/uvsetzen.mjs ~/runenwaechter      (schreibt v2/assets/<Bausatz>.glb roh, danach wie immer packen)
// Jede Datei in uv/ enthält neue Datenströme samt Fingerabdruck des alten. Ersetzt wird nur, was noch genau dem alten Stand entspricht, alles andere bleibt unberührt.
import fs from 'fs'; import path from 'path'; import crypto from 'crypto'; import { fileURLToPath, pathToFileURL } from 'url';
const spiel = path.resolve(process.argv[2] ?? '.'), nur = process.argv.includes('--pruefen'), hier = path.dirname(fileURLToPath(import.meta.url)), X = 'EXT_meshopt_compression', { lesen } = await import(pathToFileURL(path.join(spiel, 'tools/assets/packen.mjs')).href);
let gut = true;
for (const n of fs.readdirSync(path.join(hier, 'uv')).filter((f) => f.endsWith('.uv')).sort()) {
  const u = fs.readFileSync(path.join(hier, 'uv', n)), l = u.readUInt32LE(0), L = JSON.parse(u.subarray(4, 4 + l)), M = new Map(); let o = 4 + l; for (const e of L) { M.set(e.alt, u.subarray(o, o + e.laenge)); o += e.laenge; }
  const ziel = path.join(spiel, 'v2/assets', n.replace(/\.uv$/, '.glb')), b = lesen(ziel), jl = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + jl)), B = b.subarray(28 + jl), teile = [], drin = new Set(); let len = 0;
  const put = (d) => { const p = len; teile.push(d); len += d.length; const r = (4 - len % 4) % 4; if (r) { teile.push(Buffer.alloc(r)); len += r; } return p; };
  for (const v of J.bufferViews) { const x = v.extensions?.[X]; if (!x) { if ((v.buffer ?? 0) === 0) v.byteOffset = put(B.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength)); continue; } let d = B.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength); const k = crypto.createHash('sha1').update(d).digest('hex'), q = M.get(k); if (q) { d = q; drin.add(k); } x.byteOffset = put(d); x.byteLength = d.length; }
  const alle = drin.size === M.size; gut &&= alle; console.log((alle ? 'ok   ' : 'FEHLT') + ' ' + path.basename(ziel) + ': ' + drin.size + ' von ' + M.size + ' Netzen' + (drin.size ? '' : ' (schon eingespielt oder Bausatz geändert)')); if (nur || !drin.size) continue;
  J.buffers[0].byteLength = len; const j0 = Buffer.from(JSON.stringify(J)), j = Buffer.concat([j0, Buffer.alloc((4 - j0.length % 4) % 4, 32)]), h = Buffer.alloc(20), k = Buffer.alloc(8); h.write('glTF', 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + j.length + len, 8); h.writeUInt32LE(j.length, 12); h.write('JSON', 16); k.writeUInt32LE(len, 0); k.write('BIN\0', 4);
  fs.writeFileSync(ziel + '.neu', Buffer.concat([h, j, k, ...teile])); fs.renameSync(ziel + '.neu', ziel);
}
process.exitCode = gut ? 0 : 1;
