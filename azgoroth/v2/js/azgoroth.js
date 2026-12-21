// Azgoroth · Endboss von Ebene 5 (Der Höllenschlund) in zwei Formen: Lavadrache (Schlüssel azgor) und Phönixdrache (Schlüssel phoenix).
// Enthält Dateien, Looks für registerLooks(), alle Effekte (RuneFX), die Anbindungen an Ausholen, Zuschlagen und Ende, die
// Wiedergeburt mit Formwechsel und den Absturz des Phönix. Ändert keine Spielwerte: Schaden, Reichweiten und Zeiten bleiben in level5.js.
import { RunePlayer } from './rune-player.js';

export const AZGOR_FILES = { azgor: 'Azgoroth', phoenix: 'AzgorothPhoenix' };                   // volle Auflösung
export const AZGOR_FILES_LIGHT = { azgor: 'AzgorothQuest', phoenix: 'AzgorothPhoenixQuest' };   // Brille: gleiche Knochen und Clips
export const AZGOR_FX_IDS = ['drachenhieb', 'drachensturz', 'hoellenglut', 'hoellenatem', 'lavaeruption', 'hoellenmeteor', 'drachengebruell', 'atembann',
  'schwanzfeger', 'fluegelsturm', 'erdriss', 'glutspur', 'wiedergeburt', 'phoenixaura', 'glutfeder', 'sturzfeuer', 'feuerkranz', 'feuerrad', 'feuertornado',
  'sonnennova', 'aschetod', 'phoenixglut'];

// ================================================================ Augenschutz
// Glut blendet zwischen 4,5 m und 0,6 m vor der Kamera weich aus, Gestein löst sich unter 1,2 m auf. Sonst wäre das ganze Bild weiß,
// wenn man im Feueratem oder unter einem Meteor steht (in der Brille unangenehm).
function augenschutz(m) {
  if (m.userData.nah) return; m.userData.nah = true; const glut = m.name === 'Glow', vor = m.onBeforeCompile;
  m.onBeforeCompile = (sh, r) => {
    vor?.call(m, sh, r);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vNah;').replace('#include <project_vertex>', '#include <project_vertex>\nvNah = length(mvPosition.xyz);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vNah;').replace('#include <opaque_fragment>', glut ? '#include <opaque_fragment>\ngl_FragColor.a *= smoothstep(0.6, 4.5, vNah);'
      : 'if (vNah < 0.6 + 0.6 * fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(0.0671, 0.00584))))) discard;\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'azgor-nah-' + (glut ? 'glut' : 'stein'); m.needsUpdate = true;
}
function schuetzen() {   // einmal nach dem Laden, bevor die Effekte das erste Mal gezeichnet werden
  const p = new RunePlayer({ add() {} });
  for (const id of AZGOR_FX_IDS) for (const part of ['cast', 'flight', 'impact', 'area']) { if (!p.has(id, part)) continue; const f = p.play(id, part); f.root.traverse((o) => { if (o.isMesh) augenschutz(o.material); }); p.live.delete(f); }
}

// ================================================================ Hilfen
const yaw = (v) => v.root.rotation.y;
const at = (v, d = 0, y = 0) => [v.root.position.x + Math.sin(yaw(v)) * d, v.root.position.y + y, v.root.position.z + Math.cos(yaw(v)) * d];
const boden = (view, x, z) => view.L.heightAt(x, z) + 0.04;
const amBoden = (view, v, d = 0) => { const p = at(v, d); p[1] = boden(view, p[0], p[2]); return p; };
const ahead = (v, dy = 0) => [Math.sin(yaw(v)), dy, Math.cos(yaw(v))];
const play = (view, id, part, o) => (view.runeFX?.has?.(id, part) === false ? null : view.runeFX?.play(id, part, o) ?? null);
const once = (view, id, part, o) => play(view, id, part, { loop: false, ...o });
const loop = (view, id, part, o) => play(view, id, part, { loop: true, ...o });
const groesse = (v) => v.look?.s ?? 1;

function knochen(v, name) { const k = (v.azK ||= {}); if (!k[name]) v.root.traverse((o) => { if (o.name === name) k[name] = o; }); return k[name]; }
function ort(v, name, vor = 0, y = 0) {
  const b = knochen(v, name); if (!b) return at(v, 1, 2); b.updateWorldMatrix(true, false); const m = b.matrixWorld.elements, s = groesse(v);
  return [m[12] + Math.sin(yaw(v)) * vor * s, m[13] + y * s, m[14] + Math.cos(yaw(v)) * vor * s];
}
// Lage des Mauls und Blickrichtung des Kopfs in der Welt, in jeder Pose und Größe (vor = Meter vor dem Rachen)
export const azgorMaul = (v, vor = 0.75) => ort(v, 'Throat', vor, -0.12);
export function azgorBlick(v, dy = 0) { const b = knochen(v, 'Head'); if (!b) return ahead(v, dy); b.updateWorldMatrix(true, false); const m = b.matrixWorld.elements, l = Math.hypot(m[8], m[9], m[10]) || 1; return [m[8] / l, m[9] / l + dy, m[10] / l]; }

const folgen = (v, vor, dir) => (f) => { f.root.position.fromArray(azgorMaul(v, vor)); if (dir) f.aim?.(dir(v)); };
const amRumpf = (v, y = 0, vor = 0, dir) => (f) => { f.root.position.fromArray(ort(v, 'Spine', vor, y)); if (dir) f.aim?.(dir(v)); };
const stoppen = (v) => { for (const f of v.azFx || []) f?.stop?.(); v.azFx = []; };
const spaeter = (v, t, fn) => (v.azQ ||= []).push({ t, fn });   // läuft in tick() ab
function warteschlange(v, dt) { if (!v.azQ?.length) return; const q = v.azQ; v.azQ = []; for (const e of q) { e.t -= dt; if (e.t <= 0) e.fn(); else v.azQ.push(e); } }

// Tod: der Lavadrache rollt sich ein und verglüht erst in der Hülle, der Phönix stürzt aus der Luft auf den Boden
function todAnpassen(view) {
  if (view.azTod) return; view.azTod = true; const sd = view.startDeath, ud = view.updateDeath;
  view.startDeath = function (v) {
    sd.call(this, v); if (!v.die) return;
    if (v.key === 'azgor') { stoppen(v); v.azQ = []; v.die.dis0 = 3.1; v.die.dis = 0.9; }
    if (v.key === 'phoenix') {
      stoppen(v); v.azQ = []; v.azAura?.stop?.(); v.azAura = null; v.die.dis0 = 3.7; v.die.dis = 1.2;
      const x = v.root.position.x, z = v.root.position.z, y = boden(this, x, z); v.die.azFall = Math.max(0, v.root.position.y - y); v.die.azY0 = v.model.position.y;
      once(this, 'aschetod', 'impact', { at: [x, y, z], scale: 4 });
    }
  };
  view.updateDeath = function (v, dt) {
    const d = v.die, r = ud.call(this, v, dt);
    if (d?.azFall != null) {
      const k = Math.min(1, Math.max(0, (d.t - 0.85) / 0.85)); v.model.position.y = d.azY0 - d.azFall * k * k; if (v.model.rotation) v.model.rotation.z *= 1 - Math.min(1, dt * 6);
      if (k >= 1 && !d.azAuf) { d.azAuf = true; const x = v.root.position.x, z = v.root.position.z; once(this, 'sturzfeuer', 'impact', { at: [x, boden(this, x, z), z], scale: 4 }); this.ctx?.shake?.(0.8); }
    }
    return r;
  };
}

// ================================================================ Erste Form: Lavadrache
// atk: 0 Hieb, 1 Sprung, 2 Glutbälle, 3 Ruf/Eruption/Meteore, 4 Feueratem · neu: 5 Biss, 6 Dreierfolge, 7 Schwanzfeger, 8 Flügelsturm,
// 9 Lavaspur (Aufstampfen), 10 Sturmangriff, 11 Feuerwalze. Ausholzeiten, zu denen die Bewegung genau passt (Abspielrate 1,2):
export const AZGOR_ZEITEN = {
  azgor: { 0: 0.65, 1: 0.75, 2: 0.8, 3: 1.0, 4: 1.05, 5: 0.45, 6: 0.55, 7: 0.95, 8: 0.8, 9: 0.7, 10: 1.0, 11: 0.9 },
  // 6: weitere Treffer 0,50 s und 1,05 s nach dem ersten · 8: zweiter Schlag 0,55 s später · 11: danach 1,35 s aktiv, Schwenk von rechts nach links (±0,85 rad)
  phoenix: { 1: 1.15, 2: 0.55, 3: 0.6, 4: 1.25, 6: 0.7, 7: 2.3, 8: 0.7, 9: 0.6, 10: 1.2 },
  // 4, 6, 7 mit Anflug davor (0,8 / 0,9 / 1,0 s als setActive) · 2: Salven alle 0,45 s · 6: Kränze alle 0,55 s · 8: zweiter Schlag 0,6 s später · 9: danach 0,9 s aktiv
};
// Nachlauf in Sekunden: so lange bleibt die Bewegung nach dem Treffer noch zu sehen. view.js würde sonst sofort auf Idle wechseln.
const nachlaufA = (v) => (v.atk === 2 && v.hp < 66 ? 0.85 : [0.5, 0.6, 0.4, 0.6, 0.4, 0.5, 1.5, 0.6, 1.1, 0.6, 0.2, 0.5][v.atk] ?? 0.3);

const hieb = (view, v, sx = 1) => once(view, 'drachenhieb', 'area', { at: at(v, 0, 0.6), yaw: yaw(v) + Math.PI, scale: [4.5 * sx, 4.5, 4.5] });
const treffer = (view, v, d, y, s = 1.2) => once(view, 'drachenhieb', 'impact', { at: at(v, d, y), scale: s });

export const AZGOR_LOOK = {
  s: 1, idle: 'Idle', walk: 'Walk', run: 'Move', attack: 'Attack', hit: 'Hit', death: 'Rebirth', bar: 0, bossBar: 6.4,
  attacks: ['Attack', 'Leap', 'Volley', 'Roar', 'Breath', 'Bite', 'Combo', 'TailSwipe', 'WingGust', 'Stomp', 'ChargeWind', 'BreathSweep'],
  tick(view, v, dt) { todAnpassen(view); warteschlange(v, dt); },
  fx: {
    wind(view, v) {
      stoppen(v);
      if (v.atk === 2) v.azFx = [once(view, 'hoellenglut', 'cast', { at: azgorMaul(v, 0.45), follow: folgen(v, 0.45), scale: 1.2 })];
      else if (v.atk === 3) v.azFx = [once(view, 'drachengebruell', 'cast', { at: azgorMaul(v), follow: folgen(v, 0.75, (w) => ahead(w, 0.15)), dir: ahead(v, 0.15), scale: 1.5 })];
      else if (v.atk === 4 || v.atk === 11) v.azFx = [once(view, 'hoellenatem', 'cast', { at: azgorMaul(v, 0.55), follow: folgen(v, 0.55), scale: 1.4 })];
      else if (v.atk === 7) spaeter(v, 0.66, () => once(view, 'schwanzfeger', 'area', { at: amBoden(view, v), yaw: yaw(v), scale: 6.6 }));
    },
    active(view, v) {
      if (v.atk === 1) once(view, 'drachensturz', 'cast', { at: amBoden(view, v), scale: 3 });
      else if (v.atk === 4 || v.atk === 11) {
        stoppen(v); const dir = v.atk === 4 ? (w) => ahead(w, -0.14) : (w) => azgorBlick(w, -0.12);
        v.azFx = [loop(view, 'hoellenatem', 'area', { at: azgorMaul(v), dir: dir(v), follow: folgen(v, 0.75, dir), scale: v.atk === 4 ? [11, 9, 8.4] : [7, 7, 9], life: 3 })];
      } else if (v.atk === 10) {
        view.play?.(v, 'Charge', 0.12, false, 1); stoppen(v); v.azFx = [loop(view, 'glutspur', 'cast', { at: at(v, 3, 0.4), dir: ahead(v), follow: (f) => { f.root.position.fromArray(at(v, 3, 0.4)); f.aim?.(ahead(v)); }, scale: 2.2, life: 4 })];
        v.azSpur = true; const spur = () => { if (!v.azSpur) return; loop(view, 'glutspur', 'area', { at: amBoden(view, v, -1), scale: [1.4, 1.2, 1.4], life: 2.4 }); spaeter(v, 0.2, spur); }; spur();
      }
    },
    end(view, v, prev) {
      stoppen(v); v.azSpur = false; v.holdT = nachlaufA(v); const a = v.atk;
      if (a === 0) { hieb(view, v); treffer(view, v, 3.4, 1.1); }
      else if (a === 1 && prev === 3) once(view, 'drachensturz', 'area', { at: amBoden(view, v), scale: 4.4 });
      else if (a === 4 && prev === 3) once(view, 'hoellenatem', 'impact', { at: amBoden(view, v, 9), scale: 2.6 });
      else if (a === 5) treffer(view, v, 4.4, 1.6, 1.3);
      else if (a === 6) { hieb(view, v); spaeter(v, 0.5, () => hieb(view, v, -1)); spaeter(v, 1.05, () => { treffer(view, v, 4.4, 1.0, 1.6); once(view, 'drachensturz', 'cast', { at: amBoden(view, v, 4), scale: 2 }); }); }
      else if (a === 7) once(view, 'schwanzfeger', 'impact', { at: at(v, -3, 0.8), scale: 1.4 });
      else if (a === 8) { const w = () => once(view, 'fluegelsturm', 'area', { at: amBoden(view, v, 1), yaw: yaw(v) + Math.PI, scale: 12 }); w(); spaeter(v, 0.55, w); }
      else if (a === 9) { once(view, 'drachensturz', 'cast', { at: amBoden(view, v, 1.6), scale: 2.4 }); once(view, 'erdriss', 'area', { at: amBoden(view, v, 1.4), yaw: yaw(v) + Math.PI, scale: [13, 12, 18] }); }
      else if (a === 10) { treffer(view, v, 3.6, 1.4, 2); once(view, 'drachensturz', 'cast', { at: amBoden(view, v, 2), scale: 3 }); }
    },
  },
};

// ================================================================ Zweite Form: Phönixdrache
// atk: 1 Sturzflug, 2 Feuerspucke, 3 Schrei (Glutbrut, Stufenwechsel), 4 Flammenbahn, 5 Glutsaat, 6 Feuerkranz, 7 Sonnennova
// Zugaben: 8 Federhagel, 9 Feuerrad, 10 Sturzflug mit Einschlag auf der Stelle. Bleibt es bei atk 3 für Kranz und Nova und atk 2 für die
// Glutsaat, läuft alles weiter, nur mit der allgemeineren Bewegung.
const stufe = (v) => (v.hp < 30 ? 2 : v.hp < 62 ? 1 : 0);
const nachlaufP = (v) => { const s = stufe(v); return [0.3, 0.7, 0.55 + 0.45 * s, 0.8, 0.5, 0.1, (3 + s) * 0.55 + 0.2, 1.2, 1.1, 0.35, 1.0][v.atk] ?? 0.3; };
const nachUnten = (w) => ahead(w, -2.6);

export const PHOENIX_LOOK = {
  s: 1.1, idle: 'Fly', walk: 'Fly', run: 'Glide', attack: 'FlyVolley', hit: 'FlyHit', death: 'DeathFinal', spawn: 'Rise', bar: 0, bossBar: 7.4,
  attacks: ['FlyVolley', 'Dive', 'FlyVolley', 'FlyRoar', 'FlyBreath', 'Sow', 'FireRing', 'Nova', 'FeatherStorm', 'Spin', 'DiveSlam'],
  tick(view, v, dt) {
    todAnpassen(view); warteschlange(v, dt);
    if (!v.azAura || !view.runeFX.live.has(v.azAura)) v.azAura = loop(view, 'phoenixaura', 'area', { at: ort(v, 'Spine'), follow: amRumpf(v), scale: 2.7 * groesse(v) });
    // legt sich in die Kurve: Neigung aus Drehung und Seitwärtsflug
    const p = v.root.position, y = yaw(v); if (v.azP) { let dy = y - v.azP[2]; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); const vx = (p.x - v.azP[0]) / dt, vz = (p.z - v.azP[1]) / dt, seit = vx * Math.cos(y) - vz * Math.sin(y); const soll = Math.max(-0.5, Math.min(0.5, -seit * 0.03 - (dy / Math.max(dt, 1e-3)) * 0.12)); v.azN = (v.azN || 0) + (soll - (v.azN || 0)) * Math.min(1, dt * 3); if (v.model?.rotation) v.model.rotation.z = v.azN; } v.azP = [p.x, p.z, y];
  },
  fx: {
    wind(view, v) {
      stoppen(v); v.azHolt = true;
      if (v.atk === 1 || v.atk === 10 || v.atk === 8) v.azFx = [once(view, 'glutfeder', 'cast', { at: ort(v, 'Spine', -1.2, 0.6), dir: ahead(v), follow: amRumpf(v, 0.6, -1.2, ahead), scale: 4.2 })];
      else if (v.atk === 2) v.azFx = [once(view, 'hoellenglut', 'cast', { at: azgorMaul(v, 0.45), follow: folgen(v, 0.45), scale: 1.3 })];
      else if (v.atk === 3) v.azFx = [once(view, 'drachengebruell', 'cast', { at: azgorMaul(v), follow: folgen(v, 0.75, (w) => ahead(w)), dir: ahead(v), scale: 1.8 })];
      else if (v.atk === 4) v.azFx = [once(view, 'hoellenatem', 'cast', { at: azgorMaul(v, 0.55), follow: folgen(v, 0.55), scale: 1.7 })];
      else if (v.atk === 7) spaeter(v, 0.7, () => { if (v.azHolt) v.azFx.push(once(view, 'sonnennova', 'cast', { at: ort(v, 'Spine'), follow: amRumpf(v, 0.2, 0.6), scale: 3 })); });   // Laden dauert 1,6 s, Explosion nach 2,3 s
    },
    active(view, v) {
      if ((v.atk === 4 || v.atk === 6 || v.atk === 7) && !v.azHolt) return;   // nur der Anflug
      stoppen(v);
      if (v.atk === 1 || v.atk === 10) v.azFx = [loop(view, 'sturzfeuer', 'flight', { at: ort(v, 'Chest', 0.6), dir: ahead(v, -0.2), follow: (f) => { f.root.position.fromArray(ort(v, 'Chest', 0.6)); f.aim?.(ahead(v, -0.15)); }, scale: 2.7, life: 3 })];
      else if (v.atk === 4) v.azFx = [loop(view, 'hoellenatem', 'area', { at: azgorMaul(v), dir: nachUnten(v), follow: folgen(v, 0.5, nachUnten), scale: [6, 6, 7.5], life: 3 })];
      else if (v.atk === 9) v.azFx = [loop(view, 'feuerrad', 'area', { at: ort(v, 'Spine'), follow: amRumpf(v), scale: 6.5, life: 3 })];
    },
    end(view, v, prev) {
      stoppen(v); v.azHolt = false; v.holdT = nachlaufP(v); const a = v.atk;
      if ((a === 1 || a === 10) && prev === 3) once(view, 'sturzfeuer', 'impact', { at: amBoden(view, v), scale: a === 10 ? 5 : 3.4 });
      else if (a === 6) { const n = 3 + stufe(v), [x, y, z] = amBoden(view, v); for (let i = 0; i < n; i++) spaeter(v, i * 0.55, () => once(view, 'feuerkranz', 'area', { at: [x, y, z], scale: [14.4, 9, 14.4] })); }
      else if (a === 8) { const w = () => once(view, 'fluegelsturm', 'area', { at: ort(v, 'Chest', 1), dir: ahead(v, -0.35), scale: 11 }); w(); spaeter(v, 0.6, w); }
    },
  },
};

// ================================================================ Ereignisse
export const AZGOR_EVENTS = {
  // Glutfleck nach einer Eruption: Fontäne, dann bleibt der Glutsee ev.d Sekunden stehen (ev.r = Radius)
  l3erupt(view, ev) { const p = [ev.x, boden(view, ev.x, ev.z), ev.z]; once(view, 'lavaeruption', 'impact', { at: p, scale: ev.r }); loop(view, 'lavaeruption', 'area', { at: p, scale: [ev.r, 1, ev.r], life: ev.d }); },
  // Ansage des Feueratems: Keil am Boden
  l3wedge(view, ev) { loop(view, 'atembann', 'area', { at: [ev.x, boden(view, ev.x, ev.z), ev.z], yaw: ev.a + Math.PI, scale: [ev.range, 1, ev.range], life: ev.d + 1.7 }); },
  // Ansage einer Eruption. In eruption() statt 'ring' senden: { t: 'fx', k: 'l5riss', x, z, r, d: delay }
  l5riss(view, ev) { once(view, 'lavaeruption', 'cast', { at: [ev.x, boden(view, ev.x, ev.z), ev.z], scale: [ev.r, 1, ev.r], life: ev.d }); },
  // Meteor mit Ansage. In meteors() statt 'meteor' senden: { t: 'fx', k: 'l5meteor', x, z, r, d: delay }
  l5meteor(view, ev) {
    const y = boden(view, ev.x, ev.z), hoch = 16, dauer = Math.min(ev.d, 0.9), ab = ev.d - dauer; let t = 0;
    loop(view, 'hoellenmeteor', 'area', { at: [ev.x, y, ev.z], scale: [ev.r, 1, ev.r], life: ev.d });
    loop(view, 'hoellenmeteor', 'flight', { at: [ev.x, y + hoch + 40, ev.z], dir: [0.12, -1, 0.06], scale: ev.r * 0.42, life: ev.d,
      follow: (f, dt) => { t += dt; const k = Math.min(1, Math.max(0, (t - ab) / dauer)); f.root.visible = t >= ab; f.root.position.set(ev.x - (1 - k) * hoch * 0.12, y + (1 - k) * hoch, ev.z - (1 - k) * hoch * 0.06); },
      end: (f) => { f.root.visible = true; once(view, 'hoellenmeteor', 'impact', { at: [ev.x, y, ev.z], scale: ev.r }); } });
  },
  // Stufenwechsel beider Formen. Zusätzlich senden: { t: 'fx', k: 'l5phase', x: e.x, z: e.z }
  l5phase(view, ev) { once(view, 'drachengebruell', 'area', { at: [ev.x, boden(view, ev.x, ev.z), ev.z], scale: ev.r || 6 }); },
  // Wiedergeburt (ev.d = REBIRTH, 5,4 s): der Drache rollt sich ein und verglüht, die Hülle schließt sich um ihn und platzt
  l5rebirth(view, ev) {
    todAnpassen(view); const y = boden(view, ev.x, ev.z), p = [ev.x, y, ev.z], D = ev.d, S = 3.5; let t = 0, ei = null;
    once(view, 'wiedergeburt', 'cast', { at: p, scale: 3.2, life: D,
      follow: (f, dt) => { t += dt; if (!ei && t > D - 2.7) ei = loop(view, 'wiedergeburt', 'area', { at: p, scale: 0.01, life: 2.7, follow: (g) => { const k = Math.min(1, (t - (D - 2.7)) / 1.1), e = 1 - (1 - k) ** 3; g.root.scale.set(S * (0.75 + 0.25 * e), S * e + 0.01, S * (0.75 + 0.25 * e)); g.root.rotation.y = Math.sin(t * 38) * 0.02 * Math.max(0, t - D + 1.6); } }); },
      end: () => { ei?.stop?.(); once(view, 'wiedergeburt', 'impact', { at: p, scale: 2.6 }); view.ctx?.shake?.(1); } });
    view.ctx?.shake?.(0.4);
  },
  // brennender Boden hinter dem Phönix
  l5trail(view, ev) { loop(view, 'glutspur', 'area', { at: [ev.x, boden(view, ev.x, ev.z), ev.z], scale: [1.6, 1.3, 1.6], life: ev.d }); },
  // Sonnennova: Sonnenrad mit grüner sicherer Mitte (r0 / r1 = 4 / 14), dann die Explosion
  l5nova(view, ev) { const p = [ev.x, boden(view, ev.x, ev.z), ev.z]; loop(view, 'sonnennova', 'area', { at: p, scale: [ev.r1, ev.r1, ev.r1], life: ev.d, end: () => { once(view, 'sonnennova', 'impact', { at: p, scale: ev.r1 }); view.ctx?.shake?.(0.8); } }); },
  // Feuertornado als Zugabe: wandert mit ev.vx, ev.vz (m/s), Ansage 1 s. { t: 'fx', k: 'l5tornado', x, z, r, d, vx, vz }
  l5tornado(view, ev) { const p = [ev.x, boden(view, ev.x, ev.z), ev.z]; once(view, 'feuertornado', 'cast', { at: p, scale: [ev.r, 1, ev.r], end: () => loop(view, 'feuertornado', 'area', { at: p, scale: ev.r, life: ev.d, follow: (f, dt) => { p[0] += (ev.vx || 0) * dt; p[2] += (ev.vz || 0) * dt; p[1] = boden(view, p[0], p[2]); f.root.position.fromArray(p); }, end: () => once(view, 'feuertornado', 'impact', { at: p, scale: ev.r }) }) }); },
};

// Aufruf in register(), nach registerBossFx(): azgorRegister({ registerLooks, registerFx, registerRuneProj });
export function azgorRegister({ registerLooks, registerFx, registerRuneProj }) {
  registerLooks?.({ azgor: AZGOR_LOOK, phoenix: PHOENIX_LOOK });
  if (registerFx) for (const [k, f] of Object.entries(AZGOR_EVENTS)) registerFx(k, f);
  registerRuneProj?.('hglut', 'hoellenglut', 1.35, 1.6, 0xff6a20);
  registerRuneProj?.('phglut', 'phoenixglut', 1.3, 1.3, 0xffb040);
  registerRuneProj?.('phfeder', 'glutfeder', 1.2, 1.4, 0xffb040);   // für den Federhagel (atk 8), Projektil phfeder dann mit registerProj anlegen
}
// Aufruf in load(): await loadAzgor({ loadCreature }, preloadRunes, { light: istBrille });   (istBrille z. B. lightKits() aus main.js)
export async function loadAzgor({ loadCreature }, preloadRunes, { light = false, base = 'assets' } = {}) {
  const files = light ? AZGOR_FILES_LIGHT : AZGOR_FILES;
  await Promise.all([...Object.entries(files).map(([k, f]) => loadCreature(k, `${base}/creatures/${f}.glb`)), preloadRunes ? preloadRunes(AZGOR_FX_IDS) : null]);
  schuetzen();
}
