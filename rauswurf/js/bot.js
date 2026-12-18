// Computer players: score every legal move with a few rules of thumb (capture, come out, reach the
// goal, run from danger, don't stop right in front of an opponent) and take the best one.
import { legalMoves, playing, ringField, PIECES, TRACK, HOME } from './rules.js';

/** How many opponent pieces could hit the ring field `field` with their next roll. */
export function threats(st, seat, field) {
  let n = 0;
  for (const s of playing(st)) {
    if (s === seat) continue;
    const ps = st.pieces[s];
    for (let i = 0; i < PIECES; i++) {
      const q = ps[i];
      if (q >= 0 && q < TRACK) {
        for (let d = 1; d <= 6; d++) if (q + d < TRACK && ringField(s, q + d) === field) n++;
      }
    }
    // a waiting opponent comes out onto its start field with a 6
    if (ps.includes(HOME) && ringField(s, 0) === field) n++;
  }
  return n;
}

export function scoreMove(st, seat, m) {
  let sc = 0;
  if (m.cap) sc += 100 + Math.max(0, st.pieces[m.cap.seat][m.cap.piece]) * 1.2;
  if (m.from === HOME) sc += 80;
  if (m.to >= TRACK) sc += 60 + (m.to - TRACK) * 3;
  if (m.from >= 0 && m.from < TRACK) {
    const t = threats(st, seat, ringField(seat, m.from));
    sc += t * 22;
    if (m.from === 0 && st.pieces[seat].includes(HOME)) sc += 15;
  }
  if (m.to < TRACK) {
    const field = ringField(seat, m.to);
    sc -= threats(st, seat, field) * 28;
    sc += m.to * 0.35;
  }
  return sc;
}

/** The piece a bot moves (or null if there's nothing to move). */
export function chooseMove(st, seat, die, rnd = Math.random) {
  const moves = legalMoves(st, seat, die);
  if (!moves.length) return null;
  let best = null, bestSc = -Infinity;
  for (const m of moves) {
    const sc = scoreMove(st, seat, m) + rnd() * 4;
    if (sc > bestSc) {
      bestSc = sc;
      best = m;
    }
  }
  return best.piece;
}

const NAMES = ['Kalle', 'Uschi', 'Bodo', 'Hilde', 'Detlef', 'Gisela', 'Waldi', 'Trude', 'Horst', 'Elke'];
export const botName = (i) => NAMES[i % NAMES.length] + ' (Bot)';
