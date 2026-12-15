// Writes voice/RECORDING.md: every line to record, grouped by speaker, with its file name.
//   node duo/tools/recording-script.mjs
import { writeFileSync, existsSync } from 'node:fs';
import { LINES } from '../js/story/lines.js';

const NAMES = { nico: 'Nico', eileen: 'Eileen', klopsi: 'Klopsi', nanami: 'Nanami', both: 'Nico & Eileen', narrator: 'Erzähler' };
const SCENES = { pro: 'Prolog: Das Haus, irgendwann', rt: 'Übungs-Rolle (Testkapitel)', c1: 'Kapitel 1 (Entwurf): Subway', c2: 'Kapitel 2 (Entwurf): Kölner Zoo', c3: 'Kapitel 3 (Entwurf): Phantasialand', b: 'Banter (zufällige Sprüche)' };
const voice = new URL('../voice/', import.meta.url);

let md = `# Aufnahme-Skript — Reel of Us\n\n`;
md += `Automatisch erzeugt aus \`js/story/lines.js\` (nicht von Hand ändern: \`node duo/tools/recording-script.mjs\`).\n\n`;
md += `**So geht's:** Jede Zeile als eigene MP3 aufnehmen und genau so benennen wie in der Spalte *Datei*, in \`duo/voice/\` legen, dann \`node duo/tools/voice-manifest.mjs\` ausführen (macht der Deploy auch automatisch). Fehlende Dateien sind kein Problem: dann gibt es nur den Untertitel.\n\n`;
md += `Tipps: ruhiger Raum, ca. 20 cm Abstand zum Mikro, vorne und hinten ~0,2 s Stille, keine Musik. Lieber zwei Varianten aufnehmen und die bessere behalten.\n\n`;

for (const sp of Object.keys(NAMES)) {
  const ids = Object.keys(LINES).filter((id) => LINES[id].s === sp);
  if (!ids.length) continue;
  const done = ids.filter((id) => existsSync(new URL(id + '.mp3', voice))).length;
  md += `## ${NAMES[sp]} (${ids.length} Zeilen, ${done} aufgenommen)\n\n`;
  let scene = '';
  for (const id of ids) {
    const sc = id.split('_')[0];
    if (sc !== scene) {
      scene = sc;
      md += `\n**${SCENES[sc] || sc}**\n\n| ✓ | Datei | Text | Regie |\n|---|---|---|---|\n`;
    }
    const l = LINES[id];
    const ok = existsSync(new URL(id + '.mp3', voice)) ? '✅' : '';
    md += `| ${ok} | \`${id}.mp3\` | ${l.t.replace(/\|/g, '\\|')} | ${l.d || ''} |\n`;
  }
  md += '\n';
}
writeFileSync(new URL('RECORDING.md', voice), md);
console.log('voice/RECORDING.md written,', Object.keys(LINES).length, 'lines');
