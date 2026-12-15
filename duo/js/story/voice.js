// Voice recordings: duo/voice/<line id>.mp3. Which files exist is listed in voice/manifest.json
// (written by tools/voice-manifest.mjs, and by the Pages deploy), so missing ones never cause 404s.
// A line without a recording simply shows its subtitle.
import { LINES } from './lines.js';

const BASE = new URL('../../voice/', import.meta.url);
let have = new Set();

export const Voice = {
  ready: fetch(new URL('manifest.json', BASE))
    .then((r) => (r.ok ? r.json() : []))
    .then((list) => (have = new Set(list)))
    .catch(() => {}),
  url(id) {
    return have.has(id) ? new URL(id + '.mp3', BASE).href : null;
  },
  volume: 1,
  /** Fire-and-forget playback for barks (subtitled lines go through Dialogue). */
  play(id) {
    const u = this.url(id);
    if (!u) return;
    try {
      const a = new Audio(u);
      a.volume = this.volume;
      a.play().catch(() => {});
    } catch (_) {}
  },
};

/** Turn { line: 'id' } steps into { say: [speaker, text], audio } (recursively). */
export function expandLines(steps) {
  return steps.map((s) => {
    if (!s) return s;
    if (s.line) {
      const l = LINES[s.line] || { s: 'narrator', t: `[${s.line}]` };
      return { ...s, say: [l.s, l.t], audio: Voice.url(s.line) || undefined };
    }
    if (s.parallel) return { ...s, parallel: expandLines(s.parallel) };
    if (s.steps) return { ...s, steps: expandLines(s.steps) };
    return s;
  });
}
