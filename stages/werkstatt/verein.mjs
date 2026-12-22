// Netz vereinfachen und dabei Texturkoordinaten und Normalen achten: node verein.mjs ordner ziel-dreiecke
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const { MeshoptSimplifier: M } = await import(pathToFileURL(path.resolve(process.env.MESHOPT, 'meshopt_simplifier.module.js')).href); await M.ready; M.useExperimentalFeatures = true;
const [d, z] = process.argv.slice(2), r = (n) => { const b = fs.readFileSync(d + '/' + n); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); }, V = new Float32Array(r('v')), I = new Uint32Array(r('i')), n = V.length / 8, P = new Float32Array(n * 3), A = new Float32Array(n * 5);
for (let i = 0; i < n; i++) { for (let e = 0; e < 3; e++) { P[i * 3 + e] = V[i * 8 + e]; A[i * 5 + e] = V[i * 8 + 3 + e]; } A[i * 5 + 3] = V[i * 8 + 6]; A[i * 5 + 4] = V[i * 8 + 7]; }
let o = I; for (const e of [0.02, 0.05, 0.12, 0.3]) { o = M.simplifyWithAttributes(I, P, 3, A, 5, [0.25, 0.25, 0.25, 0.6, 0.6], null, z * 3, e, [])[0]; if (o.length <= z * 3.15) break; }
if (o.length > z * 3.5) o = M.simplifySloppy ? (M.simplify(I, P, 3, z * 3, 0.3, ['Permissive'])?.[0] ?? o) : o;
fs.writeFileSync(d + '/o', new Uint8Array(o.buffer, o.byteOffset, o.byteLength));
