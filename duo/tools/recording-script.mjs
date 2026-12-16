// Writes voice/RECORDING.md: every line to record, grouped by speaker and by chapter, with its file name.
//   node duo/tools/recording-script.mjs
import { writeFileSync, existsSync } from 'node:fs';
import { LINES, CHAPTER_LINES } from '../js/story/lines.js';
import { CHAPTERS } from '../js/chapters/index.js';

const NAMES = { nico: 'Nico', eileen: 'Eileen', klopsi: 'Klopsi', nanami: 'Nanami', both: 'Nico & Eileen', narrator: 'Erzähler' };
const voice = new URL('../voice/', import.meta.url);

// which scene a line belongs to: chapter files first, then the prefixes of the shared lines
const sceneOf = {};
for (const [ch, lines] of Object.entries(CHAPTER_LINES)) {
  const c = CHAPTERS.find((x) => x.id === ch);
  for (const id of Object.keys(lines)) sceneOf[id] = c ? `${c.title} (${c.subtitle})` : ch;
}
const PREFIX = { pro: 'Prolog: The House, Someday', rt: 'Übungs-Rolle (Testkapitel)', c1: 'Alter Entwurf: Subway', c2: 'Alter Entwurf: Kölner Zoo', c3: 'Alter Entwurf: Phantasialand', b: 'Banter (zufällige Sprüche, alle Kapitel)' };
const scene = (id) => sceneOf[id] || PREFIX[id.split('_')[0]] || 'Sonstiges';

let md = `# Aufnahme-Skript — Reel of Us\n\n`;
md += `Automatisch erzeugt aus \`js/story/lines.js\` und \`js/story/lines/*.js\` (nicht von Hand ändern: \`node duo/tools/recording-script.mjs\`).\n\n`;
md += `**So geht's:** Jede Zeile als eigene MP3 aufnehmen und genau so benennen wie in der Spalte *Datei*, in \`duo/voice/\` legen, dann \`node duo/tools/voice-manifest.mjs\` ausführen (macht der Deploy auch automatisch). Fehlende Dateien sind kein Problem: dann gibt es nur den Untertitel.\n\n`;
md += `Tipps: ruhiger Raum, ca. 20 cm Abstand zum Mikro, vorne und hinten ~0,2 s Stille, keine Musik. Lieber zwei Varianten aufnehmen und die bessere behalten.\n\n`;

const total = {};
for (const sp of Object.keys(NAMES)) {
  const ids = Object.keys(LINES).filter((id) => LINES[id].s === sp);
  if (!ids.length) continue;
  total[sp] = ids.length;
  const done = ids.filter((id) => existsSync(new URL(id + '.mp3', voice))).length;
  md += `## ${NAMES[sp]} (${ids.length} Zeilen, ${done} aufgenommen)\n\n`;
  const byScene = new Map();
  for (const id of ids) {
    const s = scene(id);
    if (!byScene.has(s)) byScene.set(s, []);
    byScene.get(s).push(id);
  }
  for (const [s, list] of byScene) {
    md += `\n**${s}**\n\n| ✓ | Datei | Text | Regie |\n|---|---|---|---|\n`;
    for (const id of list) {
      const l = LINES[id];
      const ok = existsSync(new URL(id + '.mp3', voice)) ? '✅' : '';
      md += `| ${ok} | \`${id}.mp3\` | ${l.t.replace(/\|/g, '\\|')} | ${l.d || ''} |\n`;
    }
  }
  md += '\n';
}
writeFileSync(new URL('RECORDING.md', voice), md);
console.log('voice/RECORDING.md written:', Object.entries(total).map(([k, v]) => `${NAMES[k]} ${v}`).join(', '));
