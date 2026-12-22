// Mondschloss: hochaufgelöste Einrichtung für das Magierschloss (Kits mondschloss.glb und mondschloss_mobil.glb).
// Jeder Baustein heißt wie der bisherige, nur mit MO_ davor, und hat denselben Ursprung, dieselbe Größe und Blickrichtung.
// Fehlt das Kit, bleibt alles beim Alten: hub.js fragt überall mit hat(name) nach und baut sonst wie bisher.
import * as THREE from 'three';
import { lib, buendeln } from './assets.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const hat = (name) => !!lib['MO_' + name];
export const ladeMondschloss = (loadKit, leicht) => loadKit(leicht ? 'assets/mondschloss_mobil.glb' : 'assets/mondschloss.glb').catch(e => console.warn('Mondschloss-Kit fehlt, das Schloss bleibt beim alten Bausatz', e));

// ---- Teile eines Bausteins. Einfärbbarer Stoff (Material MO_Farbstoff) bekommt den Farbton in die Ecken gerechnet: ein Material für alles.
const TINT = new Map();
function getoent(geo, c) {
  const k = geo.uuid + '|' + c; if (TINT.has(k)) return TINT.get(k);
  const g = geo.clone(), A = g.attributes.color, n = A.count, f = new Float32Array(n * 3), q = new THREE.Color(c);
  for (let i = 0; i < n; i++) { f[i * 3] = A.getX(i) * q.r; f[i * 3 + 1] = A.getY(i) * q.g; f[i * 3 + 2] = A.getZ(i) * q.b; }
  g.setAttribute('color', new THREE.BufferAttribute(f, 3)); g.userData.shared = true; TINT.set(k, g); return g;
}
export const teile = (name, ton = null) => lib['MO_' + name].parts.map(p => ({ ...p, geo: ton != null && /MO_Farbstoff/.test(p.mat.name) ? getoent(p.geo, ton) : p.geo }));
export const lichter = (name) => lib['MO_' + name]?.licht || [];
// Baustein in einen StaticBatch legen
export const lege = (batch, name, m, chunk, ton = null) => { for (const p of teile(name, ton)) batch.addGeo(p.geo, p.mat, m, chunk); };
// Farbton aus { Materialname: Farbe }, wie ihn put() im Schloss übergibt
export const tonAus = (tints) => tints ? Object.values(tints)[0] : null;

// ---- Baustein als eigene Gruppe, die das Spiel selbst bewegt (fliegendes Buch, Luftschiff, Lichterkranz, Händler).
// rfmove.js würfelt den Takt sonst aus dem Standort; wandert der Drehpunkt, würde er springen. Ein negativer Maßstab (rfD.w) schaltet das ab.
export function gruppe(name, { ton = null, takt = 0 } = {}) {
  const g = new THREE.Group(); g.name = 'MO_' + name;
  for (const p of teile(name, ton)) {
    let geo = p.geo;
    if (geo.attributes.rfD) { geo = geo.clone(); const A = geo.attributes.rfD, D = new Float32Array(A.count * 4); for (let i = 0; i < A.count; i++) { D[i * 4] = A.getX(i) + takt; D[i * 4 + 1] = A.getY(i); D[i * 4 + 2] = A.getZ(i); D[i * 4 + 3] = -1; } geo.setAttribute('rfD', new THREE.BufferAttribute(D, 4)); geo.userData = {}; }
    const m = new THREE.Mesh(geo, p.mat); m.frustumCulled = !geo.attributes.rfD; g.add(m);
  }
  buendeln(g); for (const m of g.children) if (m.geometry.attributes.rfD) m.frustumCulled = false;
  return g;
}

// ---- Balken zwischen zwei Punkten mit einem Baustein, der in x (Handlauf, 1 m) oder z (Deckenbalken, 2,4 m) liegt; oben bleibt oben
export function zwischen(a, b, laenge, achse = 'x', sy = 1, sq = 1) {
  const d = b.clone().sub(a), l = d.length(); d.normalize(); const q = V(0, 1, 0).cross(d).normalize(), o = d.clone().cross(q);
  const B = achse === 'x' ? new THREE.Matrix4().makeBasis(d, o, q.negate()) : new THREE.Matrix4().makeBasis(q, o, d);
  if (B.determinant() < 0) B.scale(V(1, 1, achse === 'x' ? -1 : 1));
  B.scale(achse === 'x' ? V(l / laenge, sy, sq) : V(sq, sy, l / laenge)); return B.setPosition(a.clone().add(b).multiplyScalar(0.5));
}

// ---- Bilderrahmen: vier Leisten, vier Ecken für ein Bild von w × h Metern (m = Lage der Bildmitte)
export function rahmen(batch, m, w, h, chunk) {
  const setz = (name, x, y, k, sx = 1) => lege(batch, name, new THREE.Matrix4().multiplyMatrices(m, new THREE.Matrix4().compose(V(x, y, 0.014), new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), k * Math.PI / 2), V(sx, 1, 1))), chunk);
  setz('Bilderrahmen_Leiste', 0, -h / 2 - 0.04, 0, w); setz('Bilderrahmen_Leiste', w / 2 + 0.04, 0, 1, h); setz('Bilderrahmen_Leiste', 0, h / 2 + 0.04, 2, w); setz('Bilderrahmen_Leiste', -w / 2 - 0.04, 0, 3, h);
  [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([x, y], k) => setz('Bilderrahmen_Ecke', x * (w / 2 + 0.04), y * (h / 2 + 0.04), k));
}

// ---- Teppich: passender Baustein zum Seitenverhältnis, auf das gewünschte Maß gezogen (w in x, l in z)
const TEPPICHE = [['Teppich_Gross', 3.0, 6.0], ['Teppich_Kamin', 2.7, 3.0], ['Teppich_Laeufer', 2.0, 3.6]];
export function teppich(batch, w, l, m, chunk, ton) {
  const [n, a, b] = TEPPICHE.reduce((x, y) => Math.abs(Math.log(y[2] / y[1] * w / l)) < Math.abs(Math.log(x[2] / x[1] * w / l)) ? y : x);
  lege(batch, n, m.clone().scale(V(w / a, 1, l / b)), chunk, ton);
}

// ---- Händler: Körper und Kopf getrennt, damit er dem Spieler nachschaut (gleiche Schnittstelle wie makeWizard)
export function macheHaendler() {
  const root = new THREE.Group(), body = gruppe('Haendler_Koerper'), head = gruppe('Haendler_Kopf'), tmp = V();
  head.position.y = 1.5; root.add(body, head); root.scale.setScalar(0.98);
  return {
    root, head,
    update(dt, t, ziel) {
      body.rotation.z = Math.sin(t * 1.1) * 0.012; body.scale.y = 1 + Math.sin(t * 1.7) * 0.005; head.position.y = 1.5 * body.scale.y; head.position.x = -Math.sin(body.rotation.z) * 1.5;
      let yaw = Math.sin(t * 0.4) * 0.15, pitch = 0;
      if (ziel) { root.worldToLocal(tmp.copy(ziel)); yaw = THREE.MathUtils.clamp(Math.atan2(tmp.x, tmp.z), -1.0, 1.0); pitch = THREE.MathUtils.clamp(-Math.atan2(tmp.y - 1.63, Math.hypot(tmp.x, tmp.z)), -0.4, 0.4); }
      const k = Math.min(1, dt * 4); head.rotation.y += (yaw - head.rotation.y) * k; head.rotation.x += (pitch - head.rotation.x) * k;
    },
    dispose() { root.removeFromParent(); },
  };
}
