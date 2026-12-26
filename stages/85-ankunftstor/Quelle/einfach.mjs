// Netz vereinfachen und Merkmale je Ecke (Abstand zum Riss, Tiefe) achten: node einfach.mjs <Ordner> <Dreiecke> <Merkmale> <Gewicht>
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const { MeshoptSimplifier: M } = await import(pathToFileURL(path.resolve(process.env.MESHOPT, 'meshopt_simplifier.module.js')).href); await M.ready; M.useExperimentalFeatures = true;
const [d, z, k, g] = process.argv.slice(2), r = (n) => { const b = fs.readFileSync(d + '/' + n); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); }, P = new Float32Array(r('p')), A = new Float32Array(r('a')), I = new Uint32Array(r('i'));
const [o, e] = M.simplifyWithAttributes(I, P, 3, A, +k, g.split(',').map(Number), null, z * 3, 1, ['Prune']); fs.writeFileSync(d + '/o', new Uint8Array(o.buffer, o.byteOffset, o.byteLength)); console.log(I.length / 3, '→', o.length / 3, 'Fehler', e.toFixed(4));
