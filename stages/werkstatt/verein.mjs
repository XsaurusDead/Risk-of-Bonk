// Netz vereinfachen und dabei Texturkoordinaten und Normalen achten: node verein.mjs ordner ziel-dreiecke
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const { MeshoptSimplifier: M } = await import(pathToFileURL(path.resolve(process.env.MESHOPT, 'meshopt_simplifier.module.js')).href); await M.ready; M.useExperimentalFeatures = true;
const [d, z, rand] = process.argv.slice(2), r = (n) => { const b = fs.readFileSync(d + '/' + n); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); }, V = new Float32Array(r('v')), I = new Uint32Array(r('i')), n = V.length / 8, P = new Float32Array(n * 3), A = new Float32Array(n * 5);
for (let i = 0; i < n; i++) { for (let e = 0; e < 3; e++) { P[i * 3 + e] = V[i * 8 + e]; A[i * 5 + e] = V[i * 8 + 3 + e]; } A[i * 5 + 3] = V[i * 8 + 6]; A[i * 5 + 4] = V[i * 8 + 7]; }
const fest = fs.existsSync(d + '/f') ? new Uint8Array(r('f')) : null;   // Punkte, die nicht wandern dürfen (Naht zwischen Mund und Haut)
const weite = (I) => { let m = 0; for (let e = 0; e < 3; e++) { let a = 1e9, b = -1e9; for (const i of I) { const x = P[i * 3 + e]; if (x < a) a = x; if (x > b) b = x; } m = Math.max(m, b - a); } return m; };
const formtreu = process.argv[5] ? +process.argv[5] : 0, ganz = formtreu ? weite([...Array(n).keys()]) : 1;   // größter Fehler eines Einzelstücks im Verhältnis zu seiner eigenen Größe (0 = frei)
const mach = (I, z) => {
  if (formtreu) { const e = Math.min(formtreu * weite(I), formtreu * .13) / ganz; return M.simplifyWithAttributes(I, P, 3, A, 5, [0.25, 0.25, 0.25, 0.6, 0.6].map((w) => w * weite(I) / ganz), null, z * 3, e, ['Prune'])[0]; }
  let o = I; for (const e of [0.02, 0.05, 0.12, 0.3]) { o = M.simplifyWithAttributes(I, P, 3, A, 5, [0.25, 0.25, 0.25, +process.env.UVG || 0.6, +process.env.UVG || 0.6], fest, z * 3, e, rand ? ['LockBorder'] : [])[0]; if (o.length <= z * 3.15) break; }
  if (o.length > z * (+process.env.UVG ? 5.4 : 3.5)) o = M.simplifySloppy ? (M.simplify(I, P, 3, z * 3, 0.3, ['Permissive'])?.[0] ?? o) : o;
  return o;
};
// Datei l (Dreiecke, Ziel je Stück): mehrere Teile hintereinander, jedes für sich
let o; if (fs.existsSync(d + '/l')) { const L = new Uint32Array(r('l')), S = []; for (let i = 0, a = 0; i < L.length; a += L[i] * 3, i += 2) { const T = I.slice(a, a + L[i] * 3); S.push(L[i + 1] < L[i] ? mach(T, L[i + 1]) : T); } o = new Uint32Array(S.reduce((s, q) => s + q.length, 0)); let k = 0; for (const q of S) { o.set(q, k); k += q.length; } }
else o = mach(I, +z);
fs.writeFileSync(d + '/o', new Uint8Array(o.buffer, o.byteOffset, o.byteLength));
