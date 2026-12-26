// Bausteine eines kleinen Bausatzes an einen vorhandenen anhängen: node anhaengen.mjs <vorhanden.glb> <neu.glb> <Ziel.glb>
// Alles Vorhandene bleibt unverändert: Puffer und Verweise werden nur hinten angefügt, Stoffe nach Namen verbunden. Gleichnamige Bausteine werden ersetzt.
// PACKEN = Pfad zu tools/assets/packen.mjs des Spiels
import fs from 'fs'; import { pathToFileURL } from 'url'; const { lesen } = await import(pathToFileURL(process.env.PACKEN).href);
const [alt, neu, ziel] = process.argv.slice(2);
const auf = (f) => { const b = lesen(f), n = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + n)), o = 20 + n; return [J, b.subarray(o + 8, o + 8 + b.readUInt32LE(o))]; };
const [A, a] = auf(alt), [B, b] = auf(neu), rand = (n) => (n + 15) & ~15, po = rand(a.length);
const namen = new Set(B.scenes[0].nodes.map((i) => B.nodes[i].name)); A.scenes[0].nodes = A.scenes[0].nodes.filter((i) => !namen.has(A.nodes[i].name));
const bild = new Set((B.images ?? []).map((i) => i.bufferView)), V = B.bufferViews.map(() => -1); let hoch = (A.buffers[1]?.byteLength ?? 0), start = hoch = rand(hoch);
B.bufferViews.forEach((v, i) => { if (bild.has(i)) return; const q = structuredClone(v), m = q.extensions?.EXT_meshopt_compression; if (m) { m.byteOffset = (m.byteOffset ?? 0) + po; q.byteOffset = (q.byteOffset ?? 0) + start; hoch = Math.max(hoch, q.byteOffset + q.byteLength); } else q.byteOffset = (q.byteOffset ?? 0) + po; V[i] = A.bufferViews.push(q) - 1; });
const C = B.accessors.map((c) => { const q = structuredClone(c); if (q.bufferView !== undefined) q.bufferView = V[q.bufferView]; return A.accessors.push(q) - 1; });
const S = B.materials.map((m) => { const i = A.materials.findIndex((q) => q.name === m.name); if (i < 0) throw new Error('Stoff fehlt im vorhandenen Bausatz: ' + m.name); return i; });
const M = B.meshes.map((m) => { const q = structuredClone(m); for (const p of q.primitives) { for (const k in p.attributes) p.attributes[k] = C[p.attributes[k]]; if (p.indices !== undefined) p.indices = C[p.indices]; p.material = S[p.material]; } return A.meshes.push(q) - 1; });
const no = A.nodes.length; for (const n of B.nodes) { const q = structuredClone(n); if (q.mesh !== undefined) q.mesh = M[q.mesh]; if (q.children) q.children = q.children.map((c) => c + no); A.nodes.push(q); } A.scenes[0].nodes.push(...B.scenes[0].nodes.map((i) => i + no));
const bin = Buffer.alloc(rand(po + b.length)); a.copy(bin, 0); b.copy(bin, po); A.buffers[0].byteLength = bin.length; if (A.buffers[1]) A.buffers[1].byteLength = hoch;
const j = Buffer.from(JSON.stringify(A)), js = Buffer.concat([j, Buffer.alloc((4 - (j.length % 4)) % 4, 32)]), k = Buffer.alloc(20); k.write('glTF', 0); k.writeUInt32LE(2, 4); k.writeUInt32LE(28 + js.length + bin.length, 8); k.writeUInt32LE(js.length, 12); k.write('JSON', 16); const z = Buffer.alloc(8); z.writeUInt32LE(bin.length, 0); z.write('BIN\0', 4);
fs.writeFileSync(ziel, Buffer.concat([k, js, z, bin])); console.log(ziel, B.scenes[0].nodes.map((i) => B.nodes[i].name).join(' '), fs.statSync(ziel).size);
