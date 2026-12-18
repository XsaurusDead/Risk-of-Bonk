// Rauswurf! — the rules (pure functions, no DOM, no 3D: the host runs them, every client replays them,
// and tools/test-rules.mjs checks them under Node).
//
// The classic cross-and-circle race game:
//  • 4 seats (colours). Seat s enters the 40-field ring at field s*10 and runs once around it clockwise,
//    then into its own 4-field goal lane.
//  • A piece's position is its PROGRESS: -1 = in the house, 0..39 = on the ring (0 = own start field),
//    40..43 = goal lane (43 = the innermost field).
//  • Roll a 6 to bring a piece out onto your start field. A 6 always earns another roll.
//  • With nothing on the ring (and the goal pieces packed in at the end) you get three tries for a 6.
//  • With a 6 and pieces at home you must come out (unless your own piece blocks the start field);
//    your start field must be cleared while pieces wait at home.
//  • Land on an opponent: it goes back to its house. You can't land on your own piece.
//  • The goal lane needs an exact roll; pieces in it can't be jumped over.
//  • Optional "Schlagzwang": if you can capture, you must.
//  • First with all four pieces in the goal wins; the others play on for the places.

export const TRACK = 40;
export const GOAL = 4;
export const PIECES = 4;
export const HOME = -1;
export const LAST = TRACK + GOAL - 1; // 43

export const COLORS = [
  { key: 'red', name: 'Rot', hex: 0xd93a32, css: '#e2453c' },
  { key: 'blue', name: 'Blau', hex: 0x2f6fd8, css: '#3d7de6' },
  { key: 'green', name: 'Grün', hex: 0x2fa84f, css: '#36b85a' },
  { key: 'yellow', name: 'Gelb', hex: 0xf2c12e, css: '#f5c838' },
];

/** Absolute ring field (0..39) of a seat's progress (only for progress 0..39). */
export const ringField = (seat, p) => (seat * 10 + p) % TRACK;

export const defaultOpts = () => ({ forceCapture: false, turnTime: 45 });

/**
 * A fresh game. `seats`: 4 entries { kind: 'human' | 'bot' | 'empty', id, name, avatar }.
 * `first`: the seat that starts (the host draws it).
 */
export function newGame(seats, opts = {}, first = null) {
  const st = {
    seats: seats.map((s) => ({ ...s })),
    pieces: seats.map(() => [HOME, HOME, HOME, HOME]),
    opts: { ...defaultOpts(), ...opts },
    turn: 0,
    phase: 'roll', // 'roll' | 'move' | 'over'
    dice: 0,
    tries: 0,
    places: [], // seats in finishing order
    seq: 0,
    turnNo: 0,
  };
  const order = playing(st);
  st.count = order.length;
  st.turn = first != null && order.includes(first) ? first : order[0];
  st.tries = triesFor(st, st.turn);
  return st;
}

export const clone = (st) => JSON.parse(JSON.stringify(st));

/** Seats that take part (not empty), in turn order. */
export function playing(st) {
  const out = [];
  for (let s = 0; s < st.seats.length; s++) if (st.seats[s].kind !== 'empty') out.push(s);
  return out;
}

export const isFinished = (st, seat) => st.pieces[seat].every((p) => p >= TRACK);

/** Who sits on a ring field (absolute 0..39): { seat, piece } or null. */
export function occupant(st, field) {
  for (const s of playing(st)) {
    const ps = st.pieces[s];
    for (let i = 0; i < PIECES; i++) if (ps[i] >= 0 && ps[i] < TRACK && ringField(s, ps[i]) === field) return { seat: s, piece: i };
  }
  return null;
}

/** Goal pieces packed in at the far end (nothing left that could still move inside the lane). */
export function goalSettled(st, seat) {
  const g = st.pieces[seat].filter((p) => p >= TRACK).sort((a, b) => b - a);
  return g.every((p, i) => p === LAST - i);
}

export const onRing = (st, seat) => st.pieces[seat].some((p) => p >= 0 && p < TRACK);

/** How many rolls a seat gets for its turn: three while it has nothing to move, else one. */
export const triesFor = (st, seat) => (!onRing(st, seat) && goalSettled(st, seat) ? 3 : 1);

/**
 * Every legal move for `seat` with `die`: [{ piece, from, to, cap: { seat, piece } | null }].
 * The "must" rules (come out with a 6, clear the start field, optional forced capture) are applied.
 */
export function legalMoves(st, seat, die) {
  const ps = st.pieces[seat];
  const own = (p) => ps.indexOf(p);
  const moves = [];
  for (let i = 0; i < PIECES; i++) {
    const p = ps[i];
    if (p === HOME) {
      // all home pieces are the same: offer each (the player may tap any), but they lead to one field
      if (die !== 6 || own(0) >= 0) continue;
      const o = occupant(st, ringField(seat, 0));
      moves.push({ piece: i, from: HOME, to: 0, cap: o && o.seat !== seat ? o : null, exit: true });
      continue;
    }
    if (p >= TRACK && p === LAST) continue;
    const to = p + die;
    if (to > LAST) continue;
    if (to >= TRACK) {
      // can't land on or jump over own pieces in the goal lane
      let blocked = false;
      for (let j = 0; j < PIECES; j++) if (j !== i && ps[j] >= TRACK && ps[j] > p && ps[j] <= to) blocked = true;
      if (blocked) continue;
      moves.push({ piece: i, from: p, to, cap: null });
      continue;
    }
    if (own(to) >= 0) continue;
    const o = occupant(st, ringField(seat, to));
    moves.push({ piece: i, from: p, to, cap: o && o.seat !== seat ? o : null });
  }
  const atHome = ps.filter((p) => p === HOME).length;
  // 1. a 6 with pieces at home: come out
  if (die === 6 && atHome) {
    const exits = moves.filter((m) => m.exit);
    if (exits.length) return exits;
  }
  // 2. the start field has to be cleared while pieces wait at home
  if (atHome) {
    const k = own(0);
    if (k >= 0) {
      const clear = moves.filter((m) => m.piece === k);
      if (clear.length) return clear;
    }
  }
  // 3. optional forced capture
  if (st.opts.forceCapture) {
    const caps = moves.filter((m) => m.cap);
    if (caps.length) return caps;
  }
  return moves;
}

/** The fields a piece passes on its way (progress values, for the hop animation). */
export function pathOf(from, to) {
  if (from === HOME) return [0];
  const out = [];
  for (let p = from + 1; p <= to; p++) out.push(p);
  return out;
}

/** Next seat to play after `seat` (skips empty and finished seats); null if nobody is left. */
export function nextSeat(st, seat) {
  const n = st.seats.length;
  for (let k = 1; k <= n; k++) {
    const s = (seat + k) % n;
    if (st.seats[s].kind !== 'empty' && !isFinished(st, s)) return s;
  }
  return null;
}

function endTurn(st) {
  const nx = nextSeat(st, st.turn);
  st.turn = nx;
  st.dice = 0;
  st.phase = 'roll';
  st.tries = triesFor(st, nx);
  st.turnNo++;
}

function checkOver(st) {
  const left = playing(st).filter((s) => !isFinished(st, s));
  if (left.length <= 1 && (st.count || 0) > 1) {
    for (const s of left) if (!st.places.includes(s)) st.places.push(s);
    st.phase = 'over';
    st.dice = 0;
    return true;
  }
  return false;
}

/**
 * Apply a roll for the seat on turn. Mutates `st`. Returns the event:
 * { kind: 'roll', seat, value, moves, then: 'move' | 'again' | 'next' }.
 */
export function applyRoll(st, value) {
  if (st.phase !== 'roll') throw new Error('not rolling now');
  const seat = st.turn;
  st.dice = value;
  st.tries--;
  const moves = legalMoves(st, seat, value);
  const ev = { kind: 'roll', seat, value, moves: moves.map((m) => m.piece), then: 'move' };
  if (moves.length) {
    st.phase = 'move';
    return ev;
  }
  if (value === 6) {
    st.tries = Math.max(1, triesFor(st, seat));
    st.phase = 'roll';
    ev.then = 'again';
  } else if (st.tries > 0) {
    st.phase = 'roll';
    ev.then = 'again';
  } else {
    endTurn(st);
    ev.then = 'next';
  }
  return ev;
}

/**
 * Move one piece of the seat on turn by the rolled value. Mutates `st`. Returns the event:
 * { kind: 'move', seat, piece, from, to, path, cap: { seat, piece, from } | null, finished, over }.
 */
export function applyMove(st, piece) {
  if (st.phase !== 'move') throw new Error('not moving now');
  const seat = st.turn;
  const value = st.dice;
  const m = legalMoves(st, seat, value).find((x) => x.piece === piece);
  if (!m) throw new Error('illegal move');
  const ev = { kind: 'move', seat, piece, from: m.from, to: m.to, path: pathOf(m.from, m.to), cap: null, finished: false, over: false };
  if (m.cap) {
    ev.cap = { seat: m.cap.seat, piece: m.cap.piece, from: st.pieces[m.cap.seat][m.cap.piece] };
    st.pieces[m.cap.seat][m.cap.piece] = HOME;
  }
  st.pieces[seat][piece] = m.to;
  if (isFinished(st, seat) && !st.places.includes(seat)) {
    st.places.push(seat);
    ev.finished = true;
  }
  if (checkOver(st)) {
    ev.over = true;
    return ev;
  }
  if (value === 6 && !isFinished(st, seat)) {
    st.dice = 0;
    st.phase = 'roll';
    st.tries = Math.max(1, triesFor(st, seat));
  } else {
    endTurn(st);
  }
  return ev;
}

/** A seat leaves the game for good (only used when nobody can take it over): its pieces go home. */
export function removeSeat(st, seat) {
  st.seats[seat] = { kind: 'empty' };
  st.pieces[seat] = [HOME, HOME, HOME, HOME];
  if (st.phase === 'over') return;
  if (checkOver(st)) return;
  if (st.turn === seat) endTurn(st);
}

/** A fair die roll (crypto when available). */
export function rollDie() {
  if (globalThis.crypto?.getRandomValues) {
    const a = new Uint32Array(1);
    // rejection sampling: no modulo bias
    for (;;) {
      globalThis.crypto.getRandomValues(a);
      if (a[0] < 4294967292) return (a[0] % 6) + 1;
    }
  }
  return 1 + Math.floor(Math.random() * 6);
}
