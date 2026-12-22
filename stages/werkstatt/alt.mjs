// Skelett und Bewegungen einer vorhandenen Kreatur auslesen (auch meshopt-gepackt): node alt.mjs ziel-ordner datei.glb …
// MESHOPT = Ordner node_modules/meshoptimizer
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const { MeshoptDecoder: D } = await import(pathToFileURL(path.resolve(process.env.MESHOPT || 'node_modules/meshoptimizer', 'meshopt_decoder.module.js')).href); await D.ready;
const CT = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, MX = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };
const [ziel, ...files] = process.argv.slice(2); fs.mkdirSync(ziel, { recursive: true }); const r = (x) => +x.toFixed(5);
for (const f of files) {
  const src = fs.readFileSync(f), jl = src.readUInt32LE(12), J = JSON.parse(src.subarray(20, 20 + jl).toString('utf8')), BIN = src.subarray(28 + jl), V = new Map();
  const view = (i) => { if (V.has(i)) return V.get(i); const v = J.bufferViews[i], x = v.extensions?.EXT_meshopt_compression; let o; if (x) { const u = new Uint8Array(x.count * x.byteStride); D.decodeGltfBuffer(u, x.count, x.byteStride, BIN.subarray(x.byteOffset || 0, (x.byteOffset || 0) + x.byteLength), x.mode, x.filter); o = [u, x.byteStride]; } else o = [new Uint8Array(BIN.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength)), v.byteStride]; V.set(i, o); return o; };
  const read = (i) => { const a = J.accessors[i], [u, st0] = view(a.bufferView), T = CT[a.componentType], c = NC[a.type], st = st0 || c * T.BYTES_PER_ELEMENT, dv = new DataView(u.buffer, u.byteOffset), get = 'get' + T.name.replace('Array', ''), o = []; for (let k = 0; k < a.count; k++) for (let e = 0; e < c; e++) o.push(r(dv[get]((a.byteOffset || 0) + k * st + e * T.BYTES_PER_ELEMENT, true) / (a.normalized ? MX[a.componentType] : 1))); return o; };
  const par = {}; J.nodes.forEach((n, i) => (n.children || []).forEach(c => par[c] = i)); const s = J.skins[0], N = J.nodes;
  const out = { knochen: s.joints.map(i => ({ name: N[i].name, eltern: s.joints.includes(par[i]) ? N[par[i]].name : null, t: (N[i].translation || [0, 0, 0]).map(r), r: (N[i].rotation || [0, 0, 0, 1]).map(r), s: (N[i].scale || [1, 1, 1]).map(r) })), clips: {} };
  for (const a of J.animations || []) out.clips[a.name] = a.channels.map(c => ({ k: N[c.target.node].name, p: c.target.path, i: a.samplers[c.sampler].interpolation || 'LINEAR', t: read(a.samplers[c.sampler].input), v: read(a.samplers[c.sampler].output) }));
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const m of J.meshes) for (const p of m.primitives) { const P = read(p.attributes.POSITION); for (let i = 0; i < P.length; i++) { lo[i % 3] = Math.min(lo[i % 3], P[i]); hi[i % 3] = Math.max(hi[i % 3], P[i]); } } out.box = [lo, hi];
  fs.writeFileSync(path.join(ziel, path.basename(f, '.glb') + '.json'), JSON.stringify(out)); console.log(path.basename(f), out.knochen.length, Object.entries(out.clips).map(([k, v]) => k + ':' + v.length + '/' + v[0].t.length + v[0].i).join(' '), JSON.stringify(out.box.map(v => v.map(x => +x.toFixed(3)))));
}
