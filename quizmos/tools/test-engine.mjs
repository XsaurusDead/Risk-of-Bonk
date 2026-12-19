// Plays thousands of bot-only matches on every board and checks the rules never break.
//   node quizmos/tools/test-engine.mjs [games]
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import * as E from '../js/engine.js';
import { getBoard, BOARD_COUNT } from '../js/boards.js';
import { ITEMS } from '../js/data.js';
import { generatedCategories } from '../js/quizgen.js';

const here = fileURLToPath(new URL('.', import.meta.url));
const db = [...JSON.parse(readFileSync(here + '../assets/data/questions.json', 'utf8')).categories, ...generatedCategories()];
const GAMES = +(process.argv[2] || 400);

function mulberry(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

let fail = 0;
const stats = { steps: 0, prompts: {}, events: {}, planets: 0, quizzes: 0, duels: 0, blitz: 0 };
function check(cond, msg, st) {
  if (!cond) {
    fail++;
    if (fail < 10) console.error('FAIL:', msg, 'phase', st?.phase, 'next', JSON.stringify(st?.next));
  }
}

for (let g = 0; g < GAMES; g++) {
  const rnd = mulberry(1000 + g);
  const n = 2 + (g % 3);
  const seats = [...Array(n)].map((_, i) => ({ kind: 'bot', name: 'Bot' + i, char: i % 4 }));
  const st = E.newGame(seats, { board: g % BOARD_COUNT, rounds: 6 + (g % 10), botLevel: g % 3 }, rnd);
  const board = getBoard(st.board);
  let guard = 0;
  while (st.phase !== 'over' && guard++ < 50000) {
    // simulate a client reading the public state every time
    JSON.stringify(E.publicState(st));
    const ctx = E.newCtx(rnd, db);
    const n = st.next;
    check(n, 'no next step', st);
    if (!n) break;
    if (n.f === 'prompt') {
      const pr = st.prompt;
      check(pr && pr.choices.some((c) => c.on), 'prompt without enabled choice', st);
      stats.prompts[pr.kind] = (stats.prompts[pr.kind] || 0) + 1;
      if (pr.kind === 'duel') stats.duels++;
      // sometimes take the default (AFK), sometimes the bot choice
      const idx = rnd() < 0.1 ? pr.def : E.botChoice(st, ctx);
      const ok = E.choose(st, ctx, pr.p, rnd() < 0.1 ? null : pr.serial, idx);
      check(ok, 'choice refused ' + pr.kind + ' ' + idx, st);
      if (!ok) E.choose(st, ctx, pr.p, null, pr.def);
    } else if (n.f === 'question') {
      const q = st.quiz;
      check(q.q && q.a.length === 4 && q.ci >= 0 && q.ci < 4, 'bad question', st);
      for (const i of q.parts) {
        for (const it of E.botQuizItems(st, ctx, i)) E.useQuizItem(st, ctx, i, it);
        if (rnd() < 0.05) continue; // no answer
        const a = E.botAnswer(st, ctx, i);
        check(!(st.players[i].q.hide & (1 << a.idx)), 'bot picked a hidden answer', st);
        E.answer(st, i, q.num, a.idx, a.ms);
      }
      if (q.mode === 'blitz') stats.blitz++;
      E.closeQuestion(st);
    } else {
      E.run(st, ctx);
      stats.steps++;
    }
    for (const e of ctx.ev) stats.events[e.t] = (stats.events[e.t] || 0) + 1;
    for (const e of ctx.ev) if (e.t === 'say' && /Maut/.test(e.text)) stats.tolls = (stats.tolls || 0) + 1;
    for (const e of ctx.ev) if (e.t === 'say' && /Weiche schickt/.test(e.text)) stats.switched = (stats.switched || 0) + 1;
    for (const e of ctx.ev) if (e.t === 'slot') stats[e.win ? 'gachaWins' : 'gachaBlanks'] = (stats[e.win ? 'gachaWins' : 'gachaBlanks'] || 0) + 1;
    for (const e of ctx.ev) if (e.t === 'wheel') check(e.result >= 0 && e.result < e.segs.length, 'wheel result out of range', st);
    if (st.phase === 'results' && st.quiz?.mode === 'full') stats.quizzes++;
    for (const p of st.players) {
      check(p.coins >= 0 && p.coins <= 999, 'coins out of range', st);
      check(p.planets >= 0, 'negative planets', st);
      check(p.items.length <= 3, 'too many items', st);
      check(p.items.every((it) => ITEMS[it]), 'unknown item', st);
      check(p.space >= 0 && p.space < board.nodes.length, 'bad space', st);
    }
    check(st.golden < board.nodes.length, 'bad golden', st);
  }
  check(st.phase === 'over', 'game did not finish', st);
  check(st.round === st.rounds, 'wrong round count', st);
  stats.planets += st.players.reduce((s, p) => s + p.planets, 0);
}
console.log(JSON.stringify(stats, null, 0));
console.log(`${GAMES} games, avg planets per game ${(stats.planets / GAMES).toFixed(1)}, failures: ${fail}`);
process.exit(fail ? 1 : 0);
