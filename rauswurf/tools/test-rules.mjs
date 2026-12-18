// Rule checks + thousands of simulated bot games.  Run: node rauswurf/tools/test-rules.mjs
import assert from 'node:assert/strict';
import { newGame, legalMoves, applyRoll, applyMove, triesFor, removeSeat, ringField, HOME, TRACK, LAST, clone } from '../js/rules.js';
import { chooseMove } from '../js/bot.js';

const seats = (n) => [0, 1, 2, 3].map((i) => (i < n ? { kind: 'bot', name: 'B' + i } : { kind: 'empty' }));
const game = (n = 4, opts) => newGame(seats(n), opts, 0);
let checks = 0;
const t = (name, fn) => {
  fn();
  checks++;
  console.log('ok -', name);
};

t('start: everyone at home, three tries', () => {
  const g = game();
  assert.equal(triesFor(g, 0), 3);
  assert.deepEqual(legalMoves(g, 0, 5), []);
  assert.equal(legalMoves(g, 0, 6).length, 4);
});

t('three misses end the turn, a 6 comes out and rolls again', () => {
  const g = game();
  assert.equal(applyRoll(g, 2).then, 'again');
  assert.equal(applyRoll(g, 3).then, 'again');
  assert.equal(applyRoll(g, 1).then, 'next');
  assert.equal(g.turn, 1);
  assert.equal(applyRoll(g, 6).then, 'move');
  const ev = applyMove(g, 2);
  assert.equal(ev.to, 0);
  assert.equal(g.turn, 1);
  assert.equal(g.phase, 'roll');
  assert.equal(g.tries, 1);
});

t('start field must be cleared', () => {
  const g = game();
  g.pieces[0] = [0, 7, HOME, HOME];
  const m = legalMoves(g, 0, 3);
  assert.deepEqual(m.map((x) => x.piece), [0]);
  // blocked: own piece 3 ahead -> any other piece may move
  g.pieces[0] = [0, 3, HOME, HOME];
  assert.deepEqual(legalMoves(g, 0, 3).map((x) => x.piece), [1]);
});

t('a 6 with pieces at home must come out; own piece on start moves instead', () => {
  const g = game();
  g.pieces[0] = [12, HOME, HOME, HOME];
  assert.deepEqual(legalMoves(g, 0, 6).map((x) => x.from), [HOME, HOME, HOME]);
  g.pieces[0] = [0, 12, HOME, HOME];
  assert.deepEqual(legalMoves(g, 0, 6).map((x) => x.piece), [0]);
});

t('capturing sends the piece home; coming out captures on the start field', () => {
  const g = game();
  g.pieces[0] = [5, HOME, HOME, HOME];
  // blue exactly 3 fields ahead of red's piece
  g.pieces[1] = [(ringField(0, 8) - 10 + TRACK) % TRACK, HOME, HOME, HOME];
  const blueFrom = g.pieces[1][0];
  assert.equal(ringField(1, g.pieces[1][0]), ringField(0, 8));
  g.phase = 'roll';
  applyRoll(g, 3);
  const ev = applyMove(g, 0);
  assert.deepEqual(ev.cap, { seat: 1, piece: 0, from: blueFrom });
  assert.equal(g.pieces[1][0], HOME);
  // coming out onto an occupied start field
  const h = game();
  h.pieces[2] = [ (0 - 20 + TRACK) % TRACK, HOME, HOME, HOME ];
  const m = legalMoves(h, 0, 6);
  assert.ok(m.every((x) => x.cap && x.cap.seat === 2));
});

t('own pieces block; goal needs an exact roll and no jumping', () => {
  const g = game();
  g.pieces[0] = [10, 13, HOME, HOME];
  assert.ok(!legalMoves(g, 0, 3).some((x) => x.piece === 0));
  g.pieces[0] = [38, 42, 41, 43];
  assert.deepEqual(legalMoves(g, 0, 2).map((x) => x.to), [40]);
  assert.deepEqual(legalMoves(g, 0, 3), []); // 41 taken
  assert.deepEqual(legalMoves(g, 0, 6), []); // past the end
  g.pieces[0] = [38, 41, HOME, HOME];
  assert.deepEqual(legalMoves(g, 0, 5).map((x) => x.piece).sort(), []); // jump over 41 → no; 41+5 > 43
  g.pieces[0] = [36, 41, 20, 22];
  assert.ok(!legalMoves(g, 0, 6).some((x) => x.piece === 0)); // 36+6=42 jumps over 41
  assert.ok(legalMoves(g, 0, 4).some((x) => x.piece === 0 && x.to === 40));
});

t('three tries only while nothing can move', () => {
  const g = game();
  g.pieces[0] = [43, 42, HOME, HOME];
  assert.equal(triesFor(g, 0), 3);
  g.pieces[0] = [43, 41, HOME, HOME];
  assert.equal(triesFor(g, 0), 1);
});

t('forced capture option', () => {
  const g = game(4, { forceCapture: true });
  g.pieces[0] = [5, 20, HOME, HOME];
  g.pieces[1] = [(ringField(0, 22) - 10 + TRACK) % TRACK, HOME, HOME, HOME];
  assert.deepEqual(legalMoves(g, 0, 2).map((x) => x.piece), [1]);
  g.opts.forceCapture = false;
  assert.deepEqual(legalMoves(g, 0, 2).map((x) => x.piece), [0, 1]);
});

t('winning and the places', () => {
  const g = game(2);
  g.pieces[0] = [39, 43, 42, 41];
  applyRoll(g, 1);
  const ev = applyMove(g, 0);
  assert.ok(ev.finished && ev.over);
  assert.deepEqual(g.places, [0, 1]);
  assert.equal(g.phase, 'over');
});

t('a seat leaving', () => {
  const g = game(3);
  removeSeat(g, 0);
  assert.equal(g.turn, 1);
  removeSeat(g, 2);
  assert.equal(g.phase, 'over');
});

// ------------------------------------------------------------- simulations
let seed = 12345;
const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
let totalTurns = 0, caps = 0;
for (let n = 0; n < 3000; n++) {
  const players = 2 + (n % 3);
  const g = newGame(seats(players), { forceCapture: n % 2 === 1 }, n % players);
  let steps = 0;
  while (g.phase !== 'over') {
    if (++steps > 20000) throw new Error('game did not end');
    const before = clone(g);
    const v = 1 + Math.floor(rnd() * 6);
    const ev = applyRoll(g, v);
    if (ev.then === 'move') {
      const p = chooseMove(g, g.turn, g.dice, rnd);
      assert.ok(ev.moves.includes(p));
      const mv = applyMove(g, p);
      if (mv.cap) caps++;
    }
    // invariants: no two pieces on one ring field, goal lanes unique, ranges
    const seen = new Set();
    for (let s = 0; s < 4; s++) {
      const gl = new Set();
      for (const p of g.pieces[s]) {
        assert.ok(p >= HOME && p <= LAST);
        if (p >= 0 && p < TRACK) {
          const f = ringField(s, p);
          assert.ok(!seen.has(f), 'two pieces on field ' + f + ' ' + JSON.stringify(before.pieces) + ' -> ' + JSON.stringify(g.pieces));
          seen.add(f);
        }
        if (p >= TRACK) {
          assert.ok(!gl.has(p));
          gl.add(p);
        }
      }
    }
  }
  assert.equal(g.places.length, players);
  totalTurns += g.turnNo;
}
console.log(`ok - 3000 simulated games (avg ${(totalTurns / 3000).toFixed(0)} turns, ${(caps / 3000).toFixed(1)} captures per game)`);
console.log(`${checks + 1} checks passed`);
