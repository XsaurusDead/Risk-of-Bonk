// Azgoroth, der Lavadrache · High-Poly-Endboss für Ebene 5 (Der Höllenschlund). Ersetzt LavaDragon.glb beim Schlüssel azgor.
// Enthält Datei, Look für registerLooks(), alle Angriffseffekte (RuneFX) und fertige Anbindungen an Ausholen, Zuschlagen und Ende.
// Verändert keine Spielwerte: Schaden, Reichweiten und Zeiten bleiben in level5.js.

import { RunePlayer } from './rune-player.js';

export const AZGOR_FILE = 'Azgoroth';             // volle Auflösung
export const AZGOR_FILE_LIGHT = 'AzgorothQuest';  // leichtere Fassung mit denselben Knochen und Clips (Brille)

export const AZGOR_FX_IDS = ['drachenhieb', 'drachensturz', 'hoellenglut', 'hoellenatem', 'lavaeruption', 'hoellenmeteor', 'drachengebruell', 'atembann'];

// Augenschutz: Glut blendet zwischen 4,5 m und 0,6 m vor der Kamera weich aus, Gestein löst sich unter 1,2 m auf. Sonst wäre das
// ganze Bild weiß, wenn man im Feueratem oder unter einem Meteor steht (in der Brille unangenehm).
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
function schuetzen() {   // einmal nach dem Laden: Stoffe aller Effekte anpassen, bevor sie das erste Mal gezeichnet werden
  const p = new RunePlayer({ add() {} }); for (const id of AZGOR_FX_IDS) for (const part of ['cast', 'flight', 'impact', 'area']) { if (!p.has(id, part)) continue; const f = p.play(id, part); f.root.traverse((o) => { if (o.isMesh) augenschutz(o.material); }); p.live.delete(f); }
}

const yaw = (v) => v.root.rotation.y;
const at = (v, d = 0, y = 0) => [v.root.position.x + Math.sin(yaw(v)) * d, v.root.position.y + y, v.root.position.z + Math.cos(yaw(v)) * d];
const boden = (view, x, z) => view.L.heightAt(x, z) + 0.04;
const amBoden = (view, v, d = 0) => { const p = at(v, d); p[1] = boden(view, p[0], p[2]); return p; };   // nach dem Sprung schwebt die Figur noch einen Moment
const ahead = (v, dy = 0) => [Math.sin(yaw(v)), dy, Math.cos(yaw(v))];
const play = (view, id, part, o) => (view.runeFX?.has?.(id, part) === false ? null : view.runeFX?.play(id, part, o) ?? null);
const once = (view, id, part, o) => play(view, id, part, { loop: false, ...o });

// Lage des Mauls in der Welt: folgt dem Knochen 'Throat', stimmt also in jeder Pose und bei jeder Skalierung.
// vor = Meter vor dem Rachen in Blickrichtung
export function azgorMaul(v, vor = 0.75) {
  if (!v.maul) v.root.traverse((o) => { if (o.name === 'Throat') v.maul = o; });
  if (!v.maul) return at(v, 4.1, 2.45);
  v.maul.updateWorldMatrix(true, false); const m = v.maul.matrixWorld.elements, s = v.look?.s ?? 1;
  return [m[12] + Math.sin(yaw(v)) * vor * s, m[13] - 0.12 * s, m[14] + Math.cos(yaw(v)) * vor * s];
}
// Effekt am Maul mitführen
const folgen = (v, vor, dy) => (f) => { f.root.position.fromArray(azgorMaul(v, vor)); if (dy != null) f.aim?.(ahead(v, dy)); };
const stoppen = (v) => { for (const f of v.azgorFx || []) f?.stop?.(); v.azgorFx = []; };

// Nachlauf in Sekunden: so lange bleibt die Angriffsbewegung nach dem Treffer noch zu sehen (Ausschwung, Landung, Aufstampfen).
// view.js würde sonst sofort auf Idle wechseln. Die zweite Glutsalve (unter 66 % Leben) braucht länger.
const nachlauf = (v) => (v.atk === 2 && v.hp < 66 ? 0.85 : [0.5, 0.6, 0.4, 0.6, 0.4][v.atk] ?? 0.3);

// atk 0 Hieb, 1 Sprung, 2 Glutbälle, 3 Ruf (Eruption, Meteore, Phasenwechsel), 4 Feueratem
export const AZGOR_LOOK = {
  s: 1, idle: 'Idle', walk: 'Walk', run: 'Move', attack: 'Attack', hit: 'Hit', death: 'Death',
  attacks: ['Attack', 'Leap', 'Volley', 'Roar', 'Breath', 'Roar'], bar: 0, bossBar: 6.4,
  fx: {
    wind(view, v) {
      stoppen(v);
      if (v.atk === 2) v.azgorFx = [once(view, 'hoellenglut', 'cast', { at: azgorMaul(v, 0.45), follow: folgen(v, 0.45), scale: 1.2 })];
      else if (v.atk === 3) v.azgorFx = [once(view, 'drachengebruell', 'cast', { at: azgorMaul(v), follow: folgen(v, 0.75, 0.15), dir: ahead(v, 0.15), scale: 1.5 })];
      else if (v.atk === 4) v.azgorFx = [once(view, 'hoellenatem', 'cast', { at: azgorMaul(v, 0.55), follow: folgen(v, 0.55), scale: 1.4 })];   // der Keil am Boden kommt über das Ereignis l3wedge
    },
    active(view, v) {
      if (v.atk === 1) once(view, 'drachensturz', 'cast', { at: amBoden(view, v), scale: 3 });
      else if (v.atk === 4) { stoppen(v); v.azgorFx = [play(view, 'hoellenatem', 'area', { at: azgorMaul(v), dir: ahead(v, -0.14), follow: folgen(v, 0.75, -0.14), scale: [11, 9, 8.4], life: 1.7 })]; }
    },
    end(view, v, prev) {
      stoppen(v); v.holdT = nachlauf(v);
      if (v.atk === 0 && prev === 2) { once(view, 'drachenhieb', 'area', { at: at(v, 0, 0.6), yaw: yaw(v) + Math.PI, scale: 4.5 }); once(view, 'drachenhieb', 'impact', { at: at(v, 3.4, 1.1), scale: 1.2 }); }
      else if (v.atk === 1 && prev === 3) once(view, 'drachensturz', 'area', { at: amBoden(view, v), scale: 4.4 });
      else if (v.atk === 4 && prev === 3) once(view, 'hoellenatem', 'impact', { at: amBoden(view, v, 9), scale: 2.6 });
    },
  },
};

// Darstellungen für die Ereignisse aus level5.js. registerFx('l3erupt', AZGOR_EVENTS.l3erupt) usw. ersetzt die bisherigen.
export const AZGOR_EVENTS = {
  // Glutfleck nach einer Eruption: Fontäne, dann bleibt der Glutsee ev.d Sekunden stehen (ev.r = Radius)
  l3erupt(view, ev) { const p = [ev.x, boden(view, ev.x, ev.z), ev.z]; once(view, 'lavaeruption', 'impact', { at: p, scale: ev.r }); play(view, 'lavaeruption', 'area', { at: p, scale: [ev.r, 1, ev.r], life: ev.d }); },
  // Ansage des Feueratems: Keil am Boden
  l3wedge(view, ev) { play(view, 'atembann', 'area', { at: [ev.x, boden(view, ev.x, ev.z), ev.z], yaw: ev.a + Math.PI, scale: [ev.range, 1, ev.range], life: ev.d + 1.7 }); },
  // Ansage einer Eruption. In eruption() statt 'ring' senden: { t: 'fx', k: 'l5riss', x, z, r, d: delay }
  l5riss(view, ev) { play(view, 'lavaeruption', 'cast', { at: [ev.x, boden(view, ev.x, ev.z), ev.z], scale: [ev.r, 1, ev.r], life: ev.d, loop: false }); },
  // Meteor mit Ansage. Im Meteorregen statt 'meteor' senden: { t: 'fx', k: 'l5meteor', x, z, r, d: delay }
  l5meteor(view, ev) {
    const y = boden(view, ev.x, ev.z), hoch = 16, dauer = Math.min(ev.d, 0.9), ab = ev.d - dauer; let t = 0;
    play(view, 'hoellenmeteor', 'area', { at: [ev.x, y, ev.z], scale: [ev.r, 1, ev.r], life: ev.d, loop: true });
    play(view, 'hoellenmeteor', 'flight', { at: [ev.x, y + hoch + 40, ev.z], dir: [0.12, -1, 0.06], scale: ev.r * 0.42, life: ev.d,
      follow: (f, dt) => { t += dt; const k = Math.min(1, Math.max(0, (t - ab) / dauer)); f.root.visible = t >= ab; f.root.position.set(ev.x - (1 - k) * hoch * 0.12, y + (1 - k) * hoch, ev.z - (1 - k) * hoch * 0.06); },
      end: () => once(view, 'hoellenmeteor', 'impact', { at: [ev.x, y, ev.z], scale: ev.r }) });
  },
  // Phasenwechsel. Zusätzlich senden: { t: 'fx', k: 'l5phase', x: e.x, z: e.z }
  l5phase(view, ev) { once(view, 'drachengebruell', 'area', { at: [ev.x, boden(view, ev.x, ev.z), ev.z], scale: ev.r || 6 }); },
};

// Aufruf in register(): azgorRegister({ registerLooks, registerFx, registerRuneProj });
export function azgorRegister({ registerLooks, registerFx, registerRuneProj }) {
  registerLooks?.({ azgor: AZGOR_LOOK });
  if (registerFx) for (const [k, f] of Object.entries(AZGOR_EVENTS)) registerFx(k, f);
  registerRuneProj?.('hglut', 'hoellenglut', 1.35, 1.6, 0xff6a20);
}
// Aufruf in load(): await loadAzgor({ loadCreature }, preloadRunes, { light: istBrille });   (istBrille z. B. lightKits() aus main.js)
export async function loadAzgor({ loadCreature }, preloadRunes, { light = false, base = 'assets' } = {}) {
  await Promise.all([loadCreature('azgor', `${base}/creatures/${light ? AZGOR_FILE_LIGHT : AZGOR_FILE}.glb`), preloadRunes ? preloadRunes(AZGOR_FX_IDS) : null]);
  schuetzen();
}
