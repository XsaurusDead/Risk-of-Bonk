// Quizmos rules. Runs only on the host. The whole match lives in one JSON state; the flow is a chain of
// steps stored in `st.next` ({ f: step name, a: args, d: delay before it runs }). That makes the game
// resumable: if the host leaves, the next player continues from the last state everybody received.
//
// The host loop (session.js) does:   ctx = newCtx(); run(st, ctx); publish(ctx.ev, st); wait st.next.d …
// Two steps wait for players instead of running: 'prompt' (a decision) and 'question' (quiz answers).

import { getBoard, distance, SPACE_COUNTS, switchTarget } from './boards.js';
import {
  ITEMS, ITEM_IDS, START_COINS, PLANET_PRICE, QUIZ_QUESTIONS, QUIZ_TIME, DUEL_TIME, MAX_ITEMS, SPACES, BOT_LEVELS, GACHA, GACHA_COINS, coinText,
} from './data.js';

const GOLD = '#ffc838', RED = '#ff4d40', GREEN = '#59ff73', BLUE = '#66a6ff', PURPLE = '#bf66ff', WHITE = '#f2f2ff', CYAN = '#4de6ff';
const STEP_MS = 360;

// ------------------------------------------------------------------ setup

/**
 * seats: [{ kind: 'human'|'bot', id?, name, char }], opts: { board, rounds, botLevel }
 * rnd: () => [0,1)
 */
export function newGame(seats, opts, rnd) {
  const board = getBoard(opts.board | 0);
  const players = seats.map((s, i) => ({
    i,
    kind: s.kind,
    id: s.id || null,
    name: s.name,
    char: s.char | 0,
    slot: s.slot ?? i,
    coins: START_COINS,
    planets: 0,
    items: [],
    space: board.start,
    skip: 0,
    bonus: 0,
    stats: { correct: 0, earned: 0, walked: 0 },
    q: blankQuiz(false),
    rank: 0,
    skill: Math.min(0.95, Math.max(0.2, BOT_LEVELS[opts.botLevel ?? 1].skill + (rnd() - 0.5) * 0.1)),
  }));
  const order = players.map((p) => p.i);
  shuffle(order, rnd);
  return {
    v: 1,
    seq: 0,
    board: board.id,
    rounds: Math.max(3, Math.min(30, opts.rounds | 0 || 12)),
    round: 0,
    final: false,
    price: PLANET_PRICE,
    players,
    order,
    ti: 0,
    active: -1,
    types: board.nodes.map((n) => n.type),
    traps: {},
    switches: {},
    golden: -1,
    meteors: [],
    prompt: null,
    serial: 0,
    dice: null,
    steps: 0,
    heading: [1, 0],
    turn: { diceN: 1, fixed: 0, used: false, item: null },
    quiz: null,
    used: [],
    recent: [],
    focus: -1,
    awards: [],
    phase: 'intro',
    next: { f: 'intro', a: [], d: 300 },
  };
}

function blankQuiz(inQuiz) {
  return { in: inQuiz, pts: 0, ok: 0, ans: -1, t: 0, gain: 0, hide: 0, gen: false, rank: 0, coins: 0 };
}

export function newCtx(rnd, db) {
  return { rnd, db, ev: [] };
}

/** What clients get: no hidden quiz data. */
export function publicState(st) {
  const s = JSON.parse(JSON.stringify(st));
  if (s.quiz) {
    delete s.quiz.queue;
    delete s.quiz.ci;
    if (s.phase !== 'reveal') s.quiz.fact = '';
  }
  return s;
}

// ------------------------------------------------------------------ helpers

function shuffle(a, rnd) {
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
const pick = (a, rnd) => a[Math.floor(rnd() * a.length)];
const B = (st) => getBoard(st.board);
const P = (st, i) => st.players[i];
const others = (st, i) => st.players.filter((p) => p.i !== i);
const dist = (st, a, b) => distance(B(st), st.types, a, b, st.switches);
const distToGolden = (st, p) => (st.golden >= 0 ? dist(st, P(st, p).space, st.golden) : 9999);

function go(st, f, d = 0, ...a) {
  st.next = { f, a, d };
}
function say(ctx, title, text, color = WHITE, dur = 3000) {
  ctx.ev.push({ t: 'say', title, text, color, dur });
}
function log(ctx, text, color = WHITE) {
  ctx.ev.push({ t: 'say', title: '', text, color, dur: 0 });
}
function sfx(ctx, s) {
  ctx.ev.push({ t: 'sfx', s });
}
function pop(ctx, p, text, color) {
  ctx.ev.push({ t: 'pop', p, text, color });
}
function coins(st, ctx, p, delta) {
  const pl = P(st, p);
  const before = pl.coins;
  pl.coins = Math.max(0, Math.min(999, pl.coins + delta));
  const real = pl.coins - before;
  if (real > 0) pl.stats.earned += real;
  if (real) pop(ctx, p, (real > 0 ? '+' : '') + real, real > 0 ? GOLD : RED);
  return real;
}
function removeItem(pl, item) {
  const k = pl.items.indexOf(item);
  if (k < 0) return false;
  pl.items.splice(k, 1);
  return true;
}
function shield(st, ctx, p, what) {
  const pl = P(st, p);
  if (!removeItem(pl, 'shield')) return false;
  say(ctx, 'Plasma-Schild!', `${pl.name} blockt ${what}.`, CYAN, 2500);
  pop(ctx, p, 'Schild!', CYAN);
  sfx(ctx, 'item');
  return true;
}
function tele(st, ctx, p, space) {
  if (space < 0) return;
  P(st, p).space = space;
  ctx.ev.push({ t: 'tele', p, to: space });
}
function swap(st, ctx, a, b) {
  const sa = P(st, a).space, sb = P(st, b).space;
  tele(st, ctx, a, sb);
  tele(st, ctx, b, sa);
}
function randItem(rnd, rare) {
  const pool = ITEM_IDS.map((id) => [id, rare ? (ITEMS[id].price >= 8 ? 10 : 0) : ITEMS[id].weight]).filter((x) => x[1] > 0);
  let r = rnd() * pool.reduce((s, x) => s + x[1], 0);
  for (const [id, w] of pool) {
    if (r < w) return id;
    r -= w;
  }
  return 'double';
}
function giveItem(st, ctx, p, rare) {
  const pl = P(st, p);
  if (pl.items.length >= MAX_ITEMS) {
    coins(st, ctx, p, 5);
    say(ctx, 'Frachtraum voll!', `${pl.name} verkauft die Fracht für 5 Münzen.`, GOLD, 2500);
    sfx(ctx, 'coin');
    return;
  }
  const it = randItem(ctx.rnd, rare);
  pl.items.push(it);
  pop(ctx, p, ITEMS[it].name, GOLD);
  say(ctx, `${pl.name}: ${ITEMS[it].icon} ${ITEMS[it].name}`, ITEMS[it].desc, GOLD, 3000);
  sfx(ctx, 'item');
}
function placeGolden(st, ctx, awayFrom) {
  const board = B(st);
  const occupied = new Set(st.players.map((p) => p.space));
  const from = awayFrom >= 0 ? P(st, awayFrom).space : -1;
  const good = [], all = [];
  st.types.forEach((t, i) => {
    if (!['blue', 'red', 'event', 'item', 'duel'].includes(t) || i === st.golden) return;
    all.push(i);
    if ((from < 0 || distance(board, st.types, from, i) >= 8) && !occupied.has(i)) good.push(i);
  });
  const pool = good.length ? good : all;
  if (pool.length) st.golden = pick(pool, ctx.rnd);
  ctx.ev.push({ t: 'golden', to: st.golden });
}
function spaceBeforeGolden(st) {
  if (st.golden < 0) return -1;
  const board = B(st);
  let prev = board.prev[st.golden];
  for (let g = 0; g < 4 && prev.length; g++) {
    for (const q of prev) if (SPACE_COUNTS(st.types[q]) && st.types[q] !== 'worm') return q;
    prev = board.prev[prev[0]];
  }
  return -1;
}
function joinNames(list) {
  const n = list.map((p) => p.name);
  return n.length <= 1 ? n.join('') : n.slice(0, -1).join(', ') + ' und ' + n[n.length - 1];
}
function setPhase(st, phase) {
  st.phase = phase;
  if (phase !== 'prompt') st.prompt = null;
}
function ask(st, p, kind, title, text, choices, def = 0) {
  setPhase(st, 'prompt');
  st.serial++;
  st.prompt = { serial: st.serial, kind, p, title, text, choices, def: Math.max(0, Math.min(def, choices.length - 1)) };
  go(st, 'prompt');
}
const choice = (label, detail, value, on = true, color = '#2a57e0') => ({ label, detail, value, on, color });

/** Ranking: planets, then coins. Equal players share a rank. */
export function ranking(st) {
  return [...st.players].sort((a, b) => b.planets - a.planets || b.coins - a.coins || a.i - b.i);
}
export function rankOf(st, p) {
  const me = P(st, p);
  return 1 + st.players.filter((o) => o.planets > me.planets || (o.planets === me.planets && o.coins > me.coins)).length;
}

// ------------------------------------------------------------------ steps

const STEPS = {
  intro(st, ctx) {
    setPhase(st, 'intro');
    const b = B(st);
    const order = st.order.map((i) => P(st, i));
    say(ctx, b.name, `${b.desc}\nReihenfolge: ${joinNames(order)}\nBrett-Ereignis „${b.event}“: ${b.eventDesc}`, b.accent, 6000);
    sfx(ctx, 'event');
    go(st, 'reveal1', 6200);
  },
  reveal1(st, ctx) {
    placeGolden(st, ctx, -1);
    st.focus = st.golden;
    say(ctx, 'Der goldene Planet ist erschienen!', `Lauf hin und kauf ihn für ${st.price} Münzen. Wer am Ende die meisten Planeten hat, gewinnt!`, GOLD, 4000);
    sfx(ctx, 'fanfare');
    go(st, 'beginRound', 4200);
  },
  beginRound(st, ctx) {
    st.focus = -1;
    st.active = -1;
    setPhase(st, 'resolve');
    st.round++;
    if (st.round > st.rounds) {
      st.round = st.rounds;
      return go(st, 'finale', 0);
    }
    st.ti = 0;
    const sw = B(st).switches;
    if (sw.length && st.round > 1) {
      for (const i of sw) st.switches[i] = ((st.switches[i] || 0) + 1) % B(st).nodes[i].next.length;
      ctx.ev.push({ t: 'switches' });
      log(ctx, '🔀 Die Weichen haben sich umgestellt!', CYAN);
      sfx(ctx, 'whoosh');
    }
    if (!st.final && st.rounds >= 6 && st.round === st.rounds - 2) {
      st.final = true;
      say(ctx, 'ENDSPURT!', 'Die letzten 3 Runden: Blaue und rote Felder zählen doppelt!', RED, 4000);
      sfx(ctx, 'event');
      return go(st, 'beginTurn', 4200);
    }
    say(ctx, `Runde ${st.round} von ${st.rounds}`, '', WHITE, 2000);
    go(st, 'beginTurn', 2100);
  },
  beginTurn(st, ctx) {
    if (st.ti >= st.order.length) return go(st, 'startQuiz', 0);
    const p = st.order[st.ti];
    st.active = p;
    st.dice = null;
    st.steps = 0;
    st.focus = -1;
    st.turn = { diceN: 1, fixed: 0, used: false, item: null };
    const b = B(st);
    const prev = b.prev[P(st, p).space];
    if (prev.length) {
      const a = b.nodes[prev[0]].pos, c = b.nodes[P(st, p).space].pos;
      st.heading = norm2(c[0] - a[0], c[2] - a[2]);
    }
    const pl = P(st, p);
    if (pl.skip > 0) {
      pl.skip--;
      setPhase(st, 'resolve');
      say(ctx, `${pl.name} setzt aus`, 'Noch im Sog des Schwarzen Lochs gefangen …', PURPLE, 2500);
      return go(st, 'endTurn', 2800);
    }
    offerTurn(st);
  },
  roll(st, ctx) {
    setPhase(st, 'roll');
    const pl = P(st, st.active);
    const vals = [];
    if (st.turn.fixed > 0) vals.push(st.turn.fixed);
    else for (let k = 0; k < st.turn.diceN; k++) vals.push(1 + Math.floor(ctx.rnd() * 10));
    const bonus = pl.bonus;
    pl.bonus = 0;
    const total = Math.max(1, vals.reduce((a, b) => a + b, 0) + bonus);
    let text = vals.join(' + ');
    if (bonus) text += ` + ${bonus} Bonus`;
    if (vals.length > 1 || bonus) text += ` = ${total}`;
    st.dice = { n: vals.length, vals, bonus, total, text, shown: false };
    ctx.ev.push({ t: 'roll', p: st.active, n: vals.length });
    sfx(ctx, 'dice');
    go(st, 'rolled', 1700);
  },
  rolled(st, ctx) {
    st.dice.shown = true;
    st.steps = st.dice.total;
    pop(ctx, st.active, String(st.dice.total), WHITE);
    ctx.ev.push({ t: 'rolled', p: st.active, total: st.dice.total });
    sfx(ctx, 'click');
    go(st, 'move', 1100);
  },
  move(st, ctx) {
    st.focus = -1;
    setPhase(st, 'move');
    if (st.steps <= 0) return land(st, ctx);
    const b = B(st);
    const cur = P(st, st.active).space;
    const next = b.nodes[cur].next;
    if (!next.length) return land(st, ctx);
    if (next.length > 1 && b.nodes[cur].switch) {
      const to = switchTarget(b, st.switches, cur);
      log(ctx, `🔀 Die Weiche schickt ${P(st, st.active).name} ${b.nodes[to].zone === 1 ? 'auf den Abenteuerpfad' : 'weiter geradeaus'}.`, CYAN);
      return stepTo(st, ctx, to);
    }
    if (next.length > 1) return askPath(st, cur, next);
    stepTo(st, ctx, next[0]);
  },
  arrive(st, ctx, to) {
    const pl = P(st, st.active);
    pl.space = to;
    if (!SPACE_COUNTS(st.types[to])) return offerShop(st, ctx);
    st.steps = Math.max(0, st.steps - 1);
    pl.stats.walked++;
    if (to === st.golden) return offerPlanet(st, ctx);
    go(st, 'move', 0);
  },
  relocate(st, ctx) {
    placeGolden(st, ctx, st.active);
    st.focus = st.golden;
    go(st, 'move', 2800);
  },
  resolve(st, ctx) {
    resolveSpace(st, ctx);
  },
  endTurn(st, ctx) {
    setPhase(st, 'resolve');
    st.focus = -1;
    st.steps = 0;
    st.dice = null;
    st.ti++;
    go(st, 'beginTurn', 900);
  },
  afterEvent(st, ctx) {
    st.focus = -1;
    go(st, 'endTurn', 0);
  },
  blitz(st, ctx) {
    startMiniQuiz(st, ctx, 'blitz', [st.active]);
  },
  // ---- quiz ----
  startQuiz(st, ctx) {
    st.active = -1;
    st.focus = -1;
    for (const p of st.players) p.q = blankQuiz(true);
    startQuizWith(st, ctx, 'full', st.players.map((p) => p.i), QUIZ_QUESTIONS, 14);
    go(st, 'nextQ', 5500);
  },
  nextQ(st, ctx) {
    const q = st.quiz;
    if (!q.queue) q.queue = buildQueue(st, ctx, q.cat, q.count - q.num);
    if (q.num >= q.count || !q.queue.length) return finishQuiz(st, ctx);
    const item = q.queue.shift();
    const order = shuffle([0, 1, 2, 3], ctx.rnd);
    q.num++;
    q.q = item.q;
    q.a = order.map((k) => item.a[k]);
    q.ci = order.indexOf(0);
    q.correct = -1;
    q.fact = item.f || '';
    q.diff = item.d || 2;
    q.dur = (q.mode === 'full' ? QUIZ_TIME : DUEL_TIME) * 1000;
    for (const i of q.parts) Object.assign(P(st, i).q, { ans: -1, t: 0, gain: 0, hide: 0 });
    setPhase(st, 'question');
    go(st, 'question');
  },
  reveal(st, ctx) {
    const q = st.quiz;
    if (q.ci == null) q.ci = -1;
    q.correct = q.ci;
    for (const i of q.parts) {
      const pq = P(st, i).q;
      if (pq.ans === q.ci && q.ci >= 0) {
        const speed = Math.max(0, Math.min(1, 1 - pq.t / q.dur));
        let gain = 10 + Math.round(5 * speed);
        if (pq.gen) gain *= 2;
        pq.pts += gain;
        pq.ok++;
        pq.gain = gain;
        P(st, i).stats.correct++;
      } else pq.gain = 0;
    }
    setPhase(st, 'reveal');
    go(st, 'nextQ', q.fact ? 5200 : 3400);
  },
  afterQuiz(st, ctx) {
    for (const p of st.players) p.q.in = false;
    const b = B(st);
    if (st.round < st.rounds && b.every > 0 && st.round % b.every === 0) return boardEvent(st, ctx);
    go(st, 'beginRound', 0);
  },
  endMini(st, ctx) {
    for (const p of st.players) p.q.in = false;
    st.quiz = null;
    go(st, 'endTurn', 0);
  },
  // ---- finale ----
  finale(st, ctx) {
    setPhase(st, 'resolve');
    st.active = -1;
    st.awards = [];
    say(ctx, 'Das Spiel ist vorbei!', 'Zeit für die Bonus-Planeten …', GOLD, 3500);
    sfx(ctx, 'event');
    go(st, 'award', 3800, 0);
  },
  award(st, ctx, k) {
    if (k >= 3) return finalRanking(st, ctx);
    const A = [
      ['Quiz-Genie', 'richtige Antworten', (p) => p.stats.correct],
      ['Münzmagnet', 'gesammelte Münzen', (p) => p.stats.earned],
      ['Sternenwanderer', 'gelaufene Felder', (p) => p.stats.walked],
    ][k];
    const best = Math.max(0, ...st.players.map(A[2]));
    const winners = best > 0 ? st.players.filter((p) => A[2](p) === best) : [];
    for (const p of winners) {
      p.planets++;
      pop(ctx, p.i, '+1 Planet', GOLD);
      ctx.ev.push({ t: 'cheer', p: p.i });
    }
    st.awards.push(winners.length ? `${A[0]}: ${joinNames(winners)} (${best} ${A[1]})` : `${A[0]}: niemand`);
    say(ctx, `Bonus-Planet: ${A[0]}`, winners.length ? `${joinNames(winners)} – ${best} ${A[1]}` : 'Diesmal geht der Preis an niemanden.', GOLD, 3600);
    sfx(ctx, 'fanfare');
    go(st, 'award', 4000, k + 1);
  },
};

function norm2(x, z) {
  const l = Math.hypot(x, z) || 1;
  return [x / l, z / l];
}

// ------------------------------------------------------------------ turn pieces

function canUse(st, item) {
  const me = st.active;
  switch (item) {
    case 'double':
    case 'triple':
    case 'navi':
      return [true, ''];
    case 'tractor':
      return others(st, me).some((p) => p.coins > 0) ? [true, ''] : [false, 'Niemand hat Münzen.'];
    case 'claw':
      return others(st, me).some((p) => p.planets > 0) ? [true, ''] : [false, 'Niemand hat einen Planeten.'];
    case 'warp':
      return [others(st, me).length > 0, ''];
    case 'trap': {
      const s = P(st, me).space;
      const t = st.types[s];
      return st.traps[s] != null || ['start', 'worm', 'shop', 'gacha'].includes(t) ? [false, 'Hier kann keine Falle hin.'] : [true, ''];
    }
    case 'compass': {
      const b4 = spaceBeforeGolden(st);
      return b4 < 0 || b4 === P(st, me).space ? [false, 'Du stehst schon davor!'] : [true, ''];
    }
    default:
      return [false, 'Nur im Quiz einsetzbar.'];
  }
}

function offerTurn(st) {
  const pl = P(st, st.active);
  let detail = st.turn.diceN > 1 ? `${st.turn.diceN} Würfel (je 1–10)` : '1 – 10';
  if (pl.bonus) detail += ` +${pl.bonus} Bonus`;
  const choices = [choice('🎲 Würfeln', detail, -1, true, '#f07a12')];
  if (!st.turn.used) {
    pl.items.forEach((it, k) => {
      if (ITEMS[it].use !== 'board') return;
      const [ok, why] = canUse(st, it);
      choices.push(choice(`${ITEMS[it].icon} ${ITEMS[it].name}`, ok ? ITEMS[it].desc : why, k, ok, '#5a3aa8'));
    });
  }
  const text = st.turn.used ? 'Jetzt würfeln!' : choices.length > 1 ? 'Würfeln – oder vorher einen Gegenstand einsetzen?' : 'Wirf den Würfel!';
  ask(st, st.active, 'turn', `${pl.name} ist am Zug`, text, choices, 0);
}

function useItem(st, ctx, k) {
  const pl = P(st, st.active);
  const it = pl.items[k];
  if (!it || !canUse(st, it)[0]) return offerTurn(st);
  if (ITEMS[it].target) {
    st.turn.item = it;
    let def = 0, bestScore = -1;
    const choices = others(st, st.active).map((o, n) => {
      let ok = true, detail = '', score = 0;
      if (it === 'tractor') (ok = o.coins > 0), (detail = coinText(o.coins)), (score = o.coins);
      else if (it === 'claw') (ok = o.planets > 0), (detail = `${o.planets} Planeten`), (score = o.planets);
      else {
        const d = distToGolden(st, o.i);
        detail = d < 999 ? `${d} Felder vor dem Planeten` : '';
        score = 1000 - d;
      }
      if (ok && score > bestScore) (bestScore = score), (def = n);
      return choice(o.name, detail, o.i, ok, '#3a3f6a');
    });
    return ask(st, st.active, 'target', `${ITEMS[it].icon} ${ITEMS[it].name}`, 'Wen nimmst du ins Visier?', choices, def);
  }
  pl.items.splice(k, 1);
  st.turn.used = true;
  sfx(ctx, 'item');
  pop(ctx, st.active, ITEMS[it].name, GOLD);
  switch (it) {
    case 'double':
    case 'triple':
      st.turn.diceN = it === 'double' ? 2 : 3;
      say(ctx, `${pl.name} zündet: ${ITEMS[it].icon} ${ITEMS[it].name}`, ITEMS[it].desc, GOLD, 2000);
      return go(st, 'offer', 1200);
    case 'navi': {
      const d = distToGolden(st, st.active);
      const choices = [];
      for (let n = 1; n <= 10; n++) choices.push(choice(String(n), n === d ? 'Genau zum Planeten!' : '', n, true, n === d ? '#b8860b' : '#2a57e0'));
      return ask(st, st.active, 'number', '🎯 Navi-Würfel', d < 999 ? `Der goldene Planet ist ${d} Felder entfernt (kürzester Weg).` : 'Wähle deine Augenzahl.', choices, Math.min(10, Math.max(1, d)) - 1);
    }
    case 'trap':
      st.traps[pl.space] = pl.i;
      ctx.ev.push({ t: 'traps' });
      say(ctx, `${pl.name} legt eine Meteor-Falle!`, 'Wer hier landet, zahlt 10 Münzen.', RED, 2500);
      return go(st, 'offer', 1600);
    case 'compass':
      tele(st, ctx, st.active, spaceBeforeGolden(st));
      say(ctx, `${pl.name} folgt dem Sternen-Kompass!`, 'Direkt vor den goldenen Planeten!', GOLD, 2500);
      return go(st, 'offer', 1600);
  }
  offerTurn(st);
}
STEPS.offer = (st) => offerTurn(st);

function applyTarget(st, ctx, target) {
  const it = st.turn.item;
  st.turn.item = null;
  const me = P(st, st.active), them = P(st, target);
  if (!them || them.i === me.i || !removeItem(me, it)) return offerTurn(st);
  st.turn.used = true;
  pop(ctx, me.i, ITEMS[it].name, GOLD);
  sfx(ctx, 'item');
  if (it === 'tractor') {
    if (!shield(st, ctx, them.i, 'den Traktorstrahl')) {
      const amount = -coins(st, ctx, them.i, -10);
      coins(st, ctx, me.i, amount);
      say(ctx, 'Traktorstrahl!', `${me.name} saugt ${them.name} ${coinText(amount)} ab!`, GREEN, 3000);
      sfx(ctx, 'coinloss');
    }
  } else if (it === 'claw') {
    if (!shield(st, ctx, them.i, 'die Gravitations-Kralle') && them.planets > 0) {
      them.planets--;
      me.planets++;
      pop(ctx, them.i, '-1 Planet', RED);
      pop(ctx, me.i, '+1 Planet', GOLD);
      say(ctx, 'Gravitations-Kralle!', `${me.name} schnappt sich einen goldenen Planeten von ${them.name}!`, GOLD, 3500);
      sfx(ctx, 'fanfare');
    }
  } else if (it === 'warp') {
    swap(st, ctx, me.i, them.i);
    say(ctx, 'Warp-Tausch!', `${me.name} und ${them.name} tauschen die Plätze.`, PURPLE, 3000);
  }
  go(st, 'offer', 3000);
}

function askPath(st, cur, next) {
  const b = B(st);
  const here = b.nodes[cur].pos;
  const [hx, hz] = st.heading;
  let best = 0, bestD = Infinity;
  const choices = [];
  for (const n of next) {
    const q = b.nodes[n].pos;
    const [dx, dz] = norm2(q[0] - here[0], q[2] - here[2]);
    const side = -hz * dx + hx * dz; // > 0: right
    let label = side > 0.3 ? '➡️ Rechts' : side < -0.3 ? '⬅️ Links' : '⬆️ Geradeaus';
    if (choices.some((c) => c.label === label)) label += ' (2)';
    let detail = '';
    if (st.golden >= 0) {
      const d = dist(st, n, st.golden) + (SPACE_COUNTS(st.types[n]) ? 1 : 0);
      if (d < 999) {
        detail = `Goldener Planet in ${d} Feldern`;
        if (d < bestD) (bestD = d), (best = choices.length);
      }
    }
    if (b.nodes[n].zone === 1) detail += detail ? ' · Abenteuerpfad' : 'Abenteuerpfad';
    const toll = b.nodes[n].toll || 0;
    if (toll) {
      label = '🚧 ' + label;
      detail = `Maut: ${coinText(toll)}` + (detail ? ' · ' + detail : '');
    }
    const affordable = !toll || P(st, st.active).coins >= toll;
    if (!affordable && best === choices.length) (best = 0), (bestD = Infinity);
    choices.push(choice(label, detail, n, affordable, toll ? '#8a6a12' : '#2667d9'));
  }
  if (!choices[best]?.on) best = Math.max(0, choices.findIndex((c) => c.on));
  ask(st, st.active, 'path', 'Abzweigung!', `Noch ${st.steps} Schritte. Welcher Weg?`, choices, best);
}

function stepTo(st, ctx, to) {
  setPhase(st, 'move');
  const b = B(st);
  const a = b.nodes[P(st, st.active).space].pos, c = b.nodes[to].pos;
  st.heading = norm2(c[0] - a[0], c[2] - a[2]);
  P(st, st.active).space = to;
  ctx.ev.push({ t: 'step', p: st.active, to, ms: STEP_MS });
  go(st, 'arrive', STEP_MS, to);
}

function offerPlanet(st, ctx) {
  const pl = P(st, st.active);
  if (pl.coins >= st.price) {
    return ask(st, st.active, 'planet', '🪐 Der goldene Planet!', `Für ${st.price} Münzen kaufen? Du hast ${pl.coins}.`, [
      choice('Kaufen!', `−${st.price} Münzen, +1 Planet`, 1, true, '#b8860b'),
      choice('Weiterfliegen', '', 0, true, '#3a3f55'),
    ], 0);
  }
  setPhase(st, 'resolve');
  say(ctx, 'Zu wenig Münzen …', `${pl.name} bräuchte ${st.price} Münzen für den goldenen Planeten.`, RED, 2200);
  sfx(ctx, 'bad');
  go(st, 'move', 2300);
}

function buyPlanet(st, ctx) {
  const pl = P(st, st.active);
  if (pl.coins < st.price) return go(st, 'move', 0);
  coins(st, ctx, pl.i, -st.price);
  pl.planets++;
  st.price = PLANET_PRICE;
  pop(ctx, pl.i, '+1 Planet', GOLD);
  ctx.ev.push({ t: 'cheer', p: pl.i });
  sfx(ctx, 'fanfare');
  say(ctx, `${pl.name} holt den goldenen Planeten!`, 'Ein neuer Planet erscheint woanders …', GOLD, 3000);
  setPhase(st, 'resolve');
  go(st, 'relocate', 2400);
}

function offerShop(st, ctx) {
  const pl = P(st, st.active);
  if (pl.items.length >= MAX_ITEMS) {
    setPhase(st, 'resolve');
    say(ctx, '🛰️ Raumstation', 'Dein Frachtraum ist voll – weiter geht’s!', CYAN, 1500);
    return go(st, 'move', 1400);
  }
  const offer = [];
  for (let g = 0; g < 40 && offer.length < 4; g++) {
    const it = randItem(ctx.rnd, false);
    if (!offer.includes(it)) offer.push(it);
  }
  offer.sort((a, b) => ITEMS[a].price - ITEMS[b].price);
  const choices = offer.map((it) => choice(`${ITEMS[it].icon} ${ITEMS[it].name} (${ITEMS[it].price})`, ITEMS[it].desc, it, pl.coins >= ITEMS[it].price, '#1d6f7a'));
  choices.push(choice('Weiterfliegen', '', '-', true, '#3a3f55'));
  ask(st, st.active, 'shop', '🛰️ Raumstation', `Du hast ${coinText(pl.coins)}. Was darf’s sein?`, choices, choices.length - 1);
}

function buyShop(st, ctx, it) {
  const pl = P(st, st.active);
  if (it === '-' || !ITEMS[it] || pl.coins < ITEMS[it].price || pl.items.length >= MAX_ITEMS) return go(st, 'move', 0);
  coins(st, ctx, pl.i, -ITEMS[it].price);
  pl.items.push(it);
  sfx(ctx, 'item');
  say(ctx, `${pl.name} kauft: ${ITEMS[it].icon} ${ITEMS[it].name}`, ITEMS[it].desc, CYAN, 2000);
  go(st, 'move', 1500);
}

function land(st, ctx) {
  setPhase(st, 'resolve');
  const pl = P(st, st.active);
  const owner = st.traps[pl.space];
  if (owner != null && owner !== pl.i) {
    delete st.traps[pl.space];
    ctx.ev.push({ t: 'traps' });
    if (!shield(st, ctx, pl.i, 'die Meteor-Falle')) {
      const amount = -coins(st, ctx, pl.i, -10);
      coins(st, ctx, owner, amount);
      say(ctx, 'Meteor-Falle!', `${pl.name} zahlt ${coinText(amount)} an ${P(st, owner).name}.`, RED, 2600);
      sfx(ctx, 'bad');
    }
    return go(st, 'resolve', 2800);
  }
  resolveSpace(st, ctx);
}

function resolveSpace(st, ctx) {
  setPhase(st, 'resolve');
  const pl = P(st, st.active);
  const type = st.types[pl.space];
  const mult = st.final ? 2 : 1;
  switch (type) {
    case 'blue':
    case 'start':
      coins(st, ctx, pl.i, 3 * mult);
      log(ctx, `${pl.name} sammelt Sternenstaub: +${3 * mult} Münzen`, BLUE);
      sfx(ctx, 'coin');
      return go(st, 'endTurn', 1600);
    case 'red': {
      const lost = -coins(st, ctx, pl.i, -3 * mult);
      log(ctx, `${pl.name} wird von einem Meteor getroffen: −${lost} Münzen`, RED);
      sfx(ctx, 'coinloss');
      return go(st, 'endTurn', 1600);
    }
    case 'item':
      giveItem(st, ctx, pl.i, false);
      return go(st, 'endTurn', 2400);
    case 'event':
      return doEvent(st, ctx);
    case 'lucky':
      return doLucky(st, ctx);
    case 'hole':
      return doHole(st, ctx);
    case 'duel':
      return askDuel(st, ctx);
    case 'gacha':
      return offerGacha(st, ctx);
    case 'worm': {
      const partner = B(st).nodes[pl.space].partner;
      if (partner >= 0) {
        tele(st, ctx, pl.i, partner);
        say(ctx, '🌀 Wurmloch!', `${pl.name} wird quer durch die Galaxie geschleudert.`, PURPLE, 2400);
      }
      return go(st, 'endTurn', 2400);
    }
    default:
      return go(st, 'endTurn', 600);
  }
}

/** A spinning wheel in the UI: segs = [{ icon, label, good }], it stops on segs[result]. */
function wheel(ctx, p, kind, segs, result) {
  ctx.ev.push({ t: 'wheel', p, kind, segs, result });
}

const EVENT_SEGS = [
  ['🚀', 'Boost', 1], ['🎁', 'Spendengala', 1], ['🛠️', 'Schrott', 1], ['🎟️', 'Lotterie', 1], ['🏹', 'Robin Hood', 0], ['🪐', 'Planet flieht', 0],
  ['🔁', 'Anomalie', 0], ['☄️', 'Meteoriten', -1], ['⚡', 'Quiz-Blitz', 1], ['🌀', 'Wurmloch-Sturm', 0], ['📉', 'Preissturz', 1], ['📈', 'Inflation', -1],
].map(([icon, label, good]) => ({ icon, label, good }));

function doEvent(st, ctx) {
  const pl = P(st, st.active);
  const C = SPACES.event.color;
  sfx(ctx, 'event');
  const pool = [0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 9, 10, 11];
  let wait = 3200;
  const which = pick(pool, ctx.rnd);
  wheel(ctx, pl.i, 'event', EVENT_SEGS, which);
  switch (which) {
    case 0:
      pl.bonus += 3;
      say(ctx, 'Ereignis: Raketen-Boost', `${pl.name} bekommt +3 auf den nächsten Wurf.`, C);
      break;
    case 1: {
      let sum = 0;
      for (const o of others(st, pl.i)) sum += -coins(st, ctx, o.i, -2);
      coins(st, ctx, pl.i, sum);
      say(ctx, 'Ereignis: Intergalaktische Spendengala', `Alle spenden ${pl.name} je 2 Münzen – insgesamt ${sum}.`, C);
      break;
    }
    case 2:
      say(ctx, 'Ereignis: Weltraumschrott', `${pl.name} fischt etwas Nützliches aus dem Schrott.`, C, 2000);
      giveItem(st, ctx, pl.i, false);
      break;
    case 3: {
      const win = 1 + Math.floor(ctx.rnd() * 10);
      coins(st, ctx, pl.i, win);
      say(ctx, 'Ereignis: Kometen-Lotterie', `${pl.name} gewinnt ${coinText(win)}!`, C);
      sfx(ctx, 'coin');
      break;
    }
    case 4: {
      const all = [...st.players].sort((a, b) => b.coins - a.coins);
      const rich = all[0], poor = all[all.length - 1];
      if (rich.coins === poor.coins) say(ctx, 'Ereignis: Robin Hood der Galaxis', 'Alle sind gleich reich – Robin Hood fliegt enttäuscht weiter.', C);
      else {
        const amount = -coins(st, ctx, rich.i, -5);
        coins(st, ctx, poor.i, amount);
        say(ctx, 'Ereignis: Robin Hood der Galaxis', `${rich.name} gibt ${coinText(amount)} an ${poor.name}.`, C);
      }
      break;
    }
    case 5:
      placeGolden(st, ctx, -1);
      st.focus = st.golden;
      say(ctx, 'Ereignis: Der Planet flieht!', 'Der goldene Planet hat sich einen neuen Platz gesucht.', GOLD);
      wait = 3600;
      break;
    case 6: {
      const other = pick(others(st, pl.i), ctx.rnd);
      swap(st, ctx, pl.i, other.i);
      say(ctx, 'Ereignis: Gravitationsanomalie', `${pl.name} und ${other.name} tauschen die Plätze!`, C);
      break;
    }
    case 7:
      if (!shield(st, ctx, pl.i, 'den Meteoritenhagel')) {
        const lost = -coins(st, ctx, pl.i, -5);
        say(ctx, 'Ereignis: Meteoritenhagel', `${pl.name} verliert ${coinText(lost)}.`, RED);
        sfx(ctx, 'bad');
      }
      break;
    case 8:
      say(ctx, 'Ereignis: Quiz-Blitz!', `Eine Bonusfrage nur für ${pl.name} – richtig = 5 Münzen.`, C, 3000);
      return go(st, 'blitz', 3200);
    case 9: {
      const spaces = st.types.map((t, i) => i).filter((i) => SPACE_COUNTS(st.types[i]) && st.types[i] !== 'worm' && i !== pl.space);
      if (spaces.length) tele(st, ctx, pl.i, pick(spaces, ctx.rnd));
      say(ctx, 'Ereignis: Wurmloch-Sturm', `${pl.name} wird an einen zufälligen Ort gewirbelt.`, C);
      break;
    }
    case 10:
      st.price = Math.max(10, st.price - 5);
      say(ctx, 'Ereignis: Preissturz', `Der nächste goldene Planet kostet nur ${st.price} Münzen!`, GOLD);
      break;
    default:
      st.price = Math.min(35, st.price + 5);
      say(ctx, 'Ereignis: Galaktische Inflation', `Der nächste goldene Planet kostet ${st.price} Münzen.`, RED);
      break;
  }
  go(st, 'afterEvent', wait);
}

function doLucky(st, ctx) {
  const pl = P(st, st.active);
  const C = SPACES.lucky.color;
  sfx(ctx, 'fanfare');
  let k = Math.floor(ctx.rnd() * 5);
  const b4 = spaceBeforeGolden(st);
  if (k === 2 && (b4 < 0 || b4 === pl.space)) k = 0;
  wheel(ctx, pl.i, 'lucky', [['🪙', '+10 Münzen'], ['💎', 'Seltener Gegenstand'], ['🌠', 'Zum Planeten'], ['🧲', 'Je 3 von allen'], ['🚀', 'Turbo +5']].map(([icon, label]) => ({ icon, label, good: 1 })), k);
  if (k === 0) {
    coins(st, ctx, pl.i, 10);
    say(ctx, '☄️ Kometen-Glück!', `${pl.name} fängt 10 Münzen aus dem Kometenschweif.`, C);
  } else if (k === 1) {
    say(ctx, '☄️ Kometen-Glück!', `${pl.name} findet einen seltenen Gegenstand.`, C, 2000);
    giveItem(st, ctx, pl.i, true);
  } else if (k === 2) {
    tele(st, ctx, pl.i, b4);
    say(ctx, '☄️ Kometen-Glück: Sternschnuppen-Sprung!', `${pl.name} landet direkt vor dem goldenen Planeten.`, C);
  } else if (k === 3) {
    let sum = 0;
    for (const o of others(st, pl.i)) sum += -coins(st, ctx, o.i, -3);
    coins(st, ctx, pl.i, sum);
    say(ctx, '☄️ Kometen-Glück: Kometenschweif!', `${pl.name} sammelt von allen je 3 Münzen ein (${sum}).`, C);
  } else {
    pl.bonus += 5;
    say(ctx, '☄️ Kometen-Glück: Turbo!', `${pl.name} bekommt +5 auf den nächsten Wurf.`, C);
  }
  go(st, 'endTurn', 3200);
}

function doHole(st, ctx) {
  const pl = P(st, st.active);
  if (shield(st, ctx, pl.i, 'das Schwarze Loch')) return go(st, 'endTurn', 2600);
  sfx(ctx, 'bad');
  const os = others(st, pl.i);
  const poorest = os.reduce((m, o) => (!m || o.coins < m.coins ? o : m), null);
  const opts = [[0, 30], [2, 14], [3, 20], [6, 10]];
  if (pl.items.length) opts.push([1, 15]);
  if (poorest && poorest.coins < pl.coins) opts.push([4, 10]);
  if (pl.planets > 0) opts.push([5, 6]);
  let r = ctx.rnd() * opts.reduce((s, o) => s + o[1], 0);
  let k = 0;
  for (const [id, w] of opts) {
    if (r < w) {
      k = id;
      break;
    }
    r -= w;
  }
  const HOLE_SEGS = [['💸', '−10 Münzen'], ['📦', 'Gegenstand weg'], ['⏸️', 'Aussetzen'], ['🎁', 'Je 3 an alle'], ['🔄', 'Münztausch'], ['🪐', 'Planet weg'], ['📈', 'Planet teurer']];
  wheel(ctx, pl.i, 'hole', opts.map(([id]) => ({ icon: HOLE_SEGS[id][0], label: HOLE_SEGS[id][1], good: -1 })), opts.findIndex(([id]) => id === k));
  const T = '🕳️ Schwarzes Loch!';
  if (k === 0) say(ctx, T, `${pl.name} verliert ${coinText(-coins(st, ctx, pl.i, -10))} im Ereignishorizont.`, PURPLE);
  else if (k === 1) {
    const lost = pl.items.splice(Math.floor(ctx.rnd() * pl.items.length), 1)[0];
    say(ctx, T, `${pl.name} verliert: ${ITEMS[lost].icon} ${ITEMS[lost].name}.`, PURPLE);
  } else if (k === 2) {
    pl.skip = 1;
    say(ctx, T, `${pl.name} steckt fest und setzt nächste Runde aus.`, PURPLE);
  } else if (k === 3) {
    let sum = 0;
    for (const o of os) {
      const given = -coins(st, ctx, pl.i, -3);
      coins(st, ctx, o.i, given);
      sum += given;
    }
    say(ctx, T, `${pl.name} verteilt ${sum} Münzen an alle anderen.`, PURPLE);
  } else if (k === 4) {
    const mine = pl.coins, theirs = poorest.coins;
    pl.coins = theirs;
    poorest.coins = mine;
    pop(ctx, pl.i, String(theirs - mine), RED);
    pop(ctx, poorest.i, '+' + (mine - theirs), GOLD);
    say(ctx, '🕳️ Schwarzes Loch: Münztausch!', `${pl.name} tauscht alle Münzen mit ${poorest.name}.`, PURPLE);
  } else if (k === 5) {
    pl.planets--;
    pop(ctx, pl.i, '-1 Planet', RED);
    say(ctx, T, `Oh nein! Das Schwarze Loch verschluckt einen Planeten von ${pl.name}!`, PURPLE, 3500);
  } else {
    st.price = Math.min(35, st.price + 5);
    say(ctx, T, `Die Raumzeit verzerrt sich: Der goldene Planet kostet jetzt ${st.price}.`, PURPLE);
  }
  go(st, 'endTurn', 3400);
}

// ------------------------------------------------------------------ Glücksautomat

function offerGacha(st, ctx) {
  const pl = P(st, st.active);
  sfx(ctx, 'event');
  const choices = Object.entries(GACHA).map(([key, g]) => {
    const odds = Object.fromEntries(g.outcomes);
    const total = g.outcomes.reduce((s, o) => s + o[1], 0);
    const detail = `${g.price} Münzen · Niete ${Math.round((odds.blank / total) * 100)} %${key === 'big' ? ' · Jackpot möglich' : ''}`;
    return choice(`🎰 ${g.name}`, detail, key, pl.coins >= g.price, key === 'big' ? '#0d8f6a' : '#15a88a');
  });
  choices.push(choice('Weiterfliegen', '', '-', true, '#3a3f55'));
  const def = choices.findIndex((c) => c.on && c.value !== '-');
  ask(st, st.active, 'gacha', '🎰 Glücksautomat', `Du hast ${coinText(pl.coins)}. Einsatz wählen und am Hebel ziehen!`, choices, def < 0 ? choices.length - 1 : def);
}

function pullGacha(st, ctx, tier) {
  const pl = P(st, st.active);
  const g = GACHA[tier];
  if (!g || pl.coins < g.price) return go(st, 'endTurn', 0);
  coins(st, ctx, pl.i, -g.price);
  sfx(ctx, 'coinloss');
  let r = ctx.rnd() * g.outcomes.reduce((s, o) => s + o[1], 0);
  let kind = 'blank';
  for (const [k, w] of g.outcomes) {
    if (r < w) {
      kind = k;
      break;
    }
    r -= w;
  }
  const item = kind === 'item' || kind === 'rare' ? randItem(ctx.rnd, kind === 'rare') : null;
  // the three reels: the result on all three (a win) or two matching and one odd (a blank)
  const icons = ITEM_IDS.map((id) => ITEMS[id].icon).concat(['🪙', '💰']);
  const resultIcon = item ? ITEMS[item].icon : kind === 'jackpot' ? '💰' : kind === 'coins' ? '🪙' : null;
  const odd = pick(icons.filter((x) => x !== resultIcon), ctx.rnd);
  const near = pick(icons.filter((x) => x !== odd), ctx.rnd);
  const reels = resultIcon ? [resultIcon, resultIcon, resultIcon] : [near, near, odd];
  ctx.ev.push({ t: 'slot', p: pl.i, reels, win: !!resultIcon, tier });
  const T = '🎰 Glücksautomat';
  const C = SPACES.gacha.color;
  if (kind === 'blank') {
    say(ctx, T + ': Niete!', `${pl.name} geht leer aus.`, '#9aa0b8', 2200);
    sfx(ctx, 'wrong');
  } else if (kind === 'coins' || kind === 'jackpot') {
    const win = GACHA_COINS[kind];
    coins(st, ctx, pl.i, win);
    say(ctx, kind === 'jackpot' ? '🎰 JACKPOT!' : T + ': Münzregen!', `${pl.name} gewinnt ${coinText(win)}!`, GOLD, kind === 'jackpot' ? 3200 : 2400);
    sfx(ctx, kind === 'jackpot' ? 'fanfare' : 'coin');
  } else if (pl.items.length >= MAX_ITEMS) {
    coins(st, ctx, pl.i, 6);
    say(ctx, T + ': Gewinn!', `${pl.name} hat keinen Platz für ${ITEMS[item].name} und bekommt 6 Münzen.`, GOLD, 2600);
    sfx(ctx, 'coin');
  } else {
    pl.items.push(item);
    pop(ctx, pl.i, ITEMS[item].name, GOLD);
    say(ctx, `${T}: ${ITEMS[item].icon} ${ITEMS[item].name}!`, ITEMS[item].desc, C, 3000);
    sfx(ctx, 'item');
  }
  go(st, 'endTurn', 2800);
}

function askDuel(st, ctx) {
  let def = 0, rich = -1;
  const choices = others(st, st.active).map((o, n) => {
    if (o.coins > rich) (rich = o.coins), (def = n);
    return choice(o.name, coinText(o.coins), o.i, true, '#7a2a6e');
  });
  sfx(ctx, 'event');
  ask(st, st.active, 'duel', '⚔️ Quiz-Duell!', 'Wähle deinen Gegner. Eine Frage – wer schneller richtig liegt, kassiert bis zu 5 Münzen vom anderen.', choices, def);
}

function boardEvent(st, ctx) {
  setPhase(st, 'event');
  st.active = -1;
  const b = B(st);
  let text = '';
  if (b.theme === 'moon') {
    placeGolden(st, ctx, -1);
    st.focus = st.golden;
    const pool = shuffle(
      st.types.map((t, i) => i).filter((i) => ['blue', 'red', 'event', 'item', 'duel'].includes(st.types[i]) && !b.nodes[i].fixed && i !== st.golden),
      ctx.rnd,
    );
    for (const i of pool.slice(0, 6)) st.types[i] = pick(['blue', 'red', 'event', 'item', 'duel', 'lucky'], ctx.rnd);
    text = 'Der Mond bebt! Der goldene Planet springt weiter und sechs Felder verwandeln sich.';
  } else if (b.theme === 'asteroids') {
    for (const i of st.meteors) if (st.types[i] === 'red') st.types[i] = 'blue';
    const pool = shuffle(st.types.map((t, i) => i).filter((i) => st.types[i] === 'blue' && i !== st.golden && i !== b.start), ctx.rnd).slice(0, 5);
    for (const i of pool) st.types[i] = 'red';
    st.meteors = pool;
    if (pool.length) st.focus = pool[0];
    text = 'Meteoriten schlagen ein! Fünf blaue Felder sind jetzt rot – bis zum nächsten Schauer.';
  } else if (b.theme === 'blackhole') {
    const r = ranking(st);
    const lead = r[0], last = r[r.length - 1];
    if (lead && last && lead !== last && lead.space !== last.space && (lead.planets !== last.planets || lead.coins !== last.coins)) {
      swap(st, ctx, lead.i, last.i);
      st.focus = last.space;
      text = `Die Raumzeit reißt: ${lead.name} (Platz 1) und ${last.name} (letzter Platz) tauschen die Positionen!`;
    } else text = 'Die Raumzeit flackert … bleibt aber diesmal ruhig.';
  } else {
    const hit = [];
    for (const p of st.players) {
      if (b.nodes[p.space].sun && !shield(st, ctx, p.i, 'die Sonneneruption')) {
        coins(st, ctx, p.i, -5);
        hit.push(p);
      }
    }
    text = hit.length ? `Die Sonne bricht aus! ${joinNames(hit)} ${hit.length === 1 ? 'verliert' : 'verlieren'} je 5 Münzen.` : 'Die Sonne bricht aus – aber niemand steht auf einer Korona-Abkürzung.';
  }
  ctx.ev.push({ t: 'quake' });
  say(ctx, `Brett-Ereignis: ${b.event}`, text, b.accent, 4500);
  sfx(ctx, 'event');
  go(st, 'beginRound', 5000);
}

function finalRanking(st, ctx) {
  for (const p of st.players) p.rank = rankOf(st, p.i);
  setPhase(st, 'over');
  const w = ranking(st)[0];
  st.focus = w.space;
  ctx.ev.push({ t: 'cheer', p: w.i });
  say(ctx, `${w.name} gewinnt!`, `${w.planets} goldene Planeten und ${coinText(w.coins)}.`, GOLD, 6000);
  sfx(ctx, 'fanfare');
  st.next = null;
}

// ------------------------------------------------------------------ quiz

function pickCategory(st, ctx) {
  const n = ctx.db.length;
  let pool = [...Array(n).keys()].filter((i) => !st.recent.includes(i));
  if (!pool.length) {
    st.recent = [];
    pool = [...Array(n).keys()];
  }
  const c = pick(pool, ctx.rnd);
  st.recent.push(c);
  while (st.recent.length > Math.min(5, n - 1)) st.recent.shift();
  return c;
}

function buildQueue(st, ctx, cat, count) {
  const c = ctx.db[cat];
  // never twice in a game; questions the host saw in earlier games (db.seen) come last
  const seen = ctx.db.seen;
  const fresh = [], known = [], old = [];
  c.questions.forEach((q, i) => {
    const key = `${c.id}:${i}`;
    (st.used.includes(key) ? old : seen?.has(key) ? known : fresh).push(i);
  });
  const list = [...shuffle(fresh, ctx.rnd), ...shuffle(known, ctx.rnd), ...shuffle(old, ctx.rnd)].slice(0, Math.max(0, count));
  for (const i of list) {
    const key = `${c.id}:${i}`;
    if (!st.used.includes(key)) st.used.push(key);
    ctx.db.onAsk?.(key);
  }
  return list.map((i) => c.questions[i]);
}

function startQuizWith(st, ctx, mode, parts, count, rouletteLen) {
  const cat = pickCategory(st, ctx);
  const c = ctx.db[cat];
  const roulette = [];
  for (let i = 0; i < rouletteLen; i++) roulette.push(pick(ctx.db, ctx.rnd).name);
  roulette.push(c.name);
  st.quiz = { mode, cat, name: c.name, tagline: c.tagline, color: c.color, roulette, num: 0, count, q: '', a: [], correct: -1, fact: '', dur: 0, parts, queue: null };
  st.quiz.queue = buildQueue(st, ctx, cat, count);
  st.quiz.count = Math.min(count, st.quiz.queue.length);
  setPhase(st, 'quizintro');
  sfx(ctx, 'event');
}

function startMiniQuiz(st, ctx, mode, parts) {
  for (const p of st.players) p.q = blankQuiz(parts.includes(p.i));
  startQuizWith(st, ctx, mode, parts, 1, 8);
  go(st, 'nextQ', 3800);
}

function finishQuiz(st, ctx) {
  const q = st.quiz;
  setPhase(st, 'results');
  if (q.mode === 'full') {
    const R = [10, 6, 3, 1];
    for (const i of q.parts) {
      const pq = P(st, i).q;
      const rank = 1 + q.parts.filter((j) => P(st, j).q.pts > pq.pts).length;
      let c = pq.pts > 0 ? R[Math.min(3, rank - 1)] : 0;
      if (pq.ok === q.count && q.count > 0) c += 5;
      pq.rank = rank;
      pq.coins = c;
      coins(st, ctx, i, c);
    }
    sfx(ctx, 'fanfare');
    return go(st, 'afterQuiz', 7500);
  }
  if (q.mode === 'duel') {
    const [a, b] = q.parts.map((i) => P(st, i));
    const okA = a.q.ans === q.correct, okB = b.q.ans === q.correct;
    let win = null, lose = null;
    if (okA && (!okB || a.q.t <= b.q.t)) (win = a), (lose = b);
    else if (okB) (win = b), (lose = a);
    a.q.rank = win === a ? 1 : 2;
    b.q.rank = win === b ? 1 : 2;
    if (win) {
      const amount = -coins(st, ctx, lose.i, -5);
      coins(st, ctx, win.i, amount);
      win.q.coins = amount;
      lose.q.coins = -amount;
      say(ctx, 'Duell entschieden!', `${win.name} gewinnt und kassiert ${coinText(amount)} von ${lose.name}.`, GOLD, 3500);
      sfx(ctx, 'fanfare');
    } else say(ctx, 'Unentschieden!', 'Beide lagen daneben – die Münzen bleiben, wo sie sind.', WHITE, 3000);
    return go(st, 'endMini', 4200);
  }
  const p = P(st, q.parts[0]);
  if (p.q.ans === q.correct) {
    coins(st, ctx, p.i, 5);
    p.q.coins = 5;
    say(ctx, 'Richtig!', `${p.name} kassiert 5 Münzen.`, GREEN, 2500);
    sfx(ctx, 'coin');
  } else say(ctx, 'Leider falsch!', 'Beim nächsten Mal klappt’s.', RED, 2500);
  go(st, 'endMini', 3200);
}

// ------------------------------------------------------------------ public actions

/** Executes st.next (not 'prompt' / 'question', those wait for players). */
export function run(st, ctx) {
  const n = st.next;
  if (!n || n.f === 'prompt' || n.f === 'question') return false;
  const fn = STEPS[n.f];
  if (!fn) throw new Error('unknown step ' + n.f);
  fn(st, ctx, ...(n.a || []));
  return true;
}

/** Player p picks choice idx of the open prompt. Returns false if not allowed. */
export function choose(st, ctx, p, serial, idx) {
  const pr = st.prompt;
  if (!pr || st.phase !== 'prompt' || pr.p !== p || (serial != null && pr.serial !== serial)) return false;
  let c = pr.choices[idx];
  if (!c || !c.on) {
    if (serial != null) return false;
    c = pr.choices.find((x) => x.on);
    if (!c) return false;
  }
  const v = c.value;
  setPhase(st, 'resolve');
  switch (pr.kind) {
    case 'turn':
      if (v < 0) go(st, 'roll', 0);
      else useItem(st, ctx, v);
      break;
    case 'path': {
      const toll = B(st).nodes[v].toll || 0;
      if (toll) {
        coins(st, ctx, st.active, -toll);
        log(ctx, `🚧 ${P(st, st.active).name} zahlt ${coinText(toll)} Maut.`, GOLD);
        sfx(ctx, 'coinloss');
      }
      stepTo(st, ctx, v);
      break;
    }
    case 'shop':
      buyShop(st, ctx, v);
      break;
    case 'planet':
      if (v === 1) buyPlanet(st, ctx);
      else go(st, 'move', 0);
      break;
    case 'target':
      applyTarget(st, ctx, v);
      break;
    case 'number':
      st.turn.fixed = Math.max(1, Math.min(10, v));
      go(st, 'roll', 0);
      break;
    case 'duel':
      startMiniQuiz(st, ctx, 'duel', [st.active, v]);
      break;
    case 'gacha':
      pullGacha(st, ctx, v);
      break;
    default:
      go(st, 'endTurn', 0);
  }
  return true;
}

/** Quiz answer of player p for question `num` after `ms` milliseconds. */
export function answer(st, p, num, idx, ms) {
  const q = st.quiz;
  if (st.phase !== 'question' || !q || q.num !== num) return false;
  const pq = P(st, p)?.q;
  if (!pq || !pq.in || pq.ans >= 0 || idx < 0 || idx > 3 || pq.hide & (1 << idx)) return false;
  pq.ans = idx;
  pq.t = Math.max(0, Math.min(ms, q.dur));
  return true;
}
export function allAnswered(st) {
  return st.quiz ? st.quiz.parts.every((i) => P(st, i).q.ans >= 0) : true;
}
/** The question time is up (or everyone answered). */
export function closeQuestion(st) {
  if (st.phase === 'question') go(st, 'reveal', 600);
}

export function useQuizItem(st, ctx, p, item) {
  const q = st.quiz;
  const pl = P(st, p);
  if (st.phase !== 'question' || !q || !pl.q.in || pl.q.ans >= 0) return false;
  if (item === 'fifty') {
    if (pl.q.hide || q.ci == null || q.ci < 0 || !removeItem(pl, 'fifty')) return false;
    const wrong = shuffle([0, 1, 2, 3].filter((k) => k !== q.ci), ctx.rnd);
    pl.q.hide = (1 << wrong[0]) | (1 << wrong[1]);
    return true;
  }
  if (item === 'genius') {
    if (q.mode !== 'full' || pl.q.gen || !removeItem(pl, 'genius')) return false;
    pl.q.gen = true;
    log(ctx, `${pl.name} trinkt das Genie-Serum: doppelte Punkte!`, '#d94dff');
    return true;
  }
  return false;
}

// ------------------------------------------------------------------ bots

/** Which choice a bot takes for the open prompt. */
export function botChoice(st, ctx) {
  const pr = st.prompt;
  const me = P(st, pr.p);
  const d = distToGolden(st, me.i);
  switch (pr.kind) {
    case 'turn':
      for (let k = 1; k < pr.choices.length; k++) {
        const c = pr.choices[k];
        if (!c.on) continue;
        const it = me.items[c.value];
        const os = others(st, me.i);
        const use = {
          double: d > 6 && d < 40,
          triple: d > 10,
          navi: d >= 1 && d <= 10 && me.coins >= st.price,
          tractor: os.some((o) => o.coins >= 8),
          claw: true,
          warp: os.some((o) => distToGolden(st, o.i) + 6 < d),
          trap: ctx.rnd() < 0.5,
          compass: me.coins >= st.price,
        }[it];
        if (use) return k;
      }
      return 0;
    case 'path': {
      let best = pr.def, bd = Infinity;
      pr.choices.forEach((c, k) => {
        if (!c.on) return;
        const toll = B(st).nodes[c.value].toll || 0;
        // a toll is worth it if it saves steps and still leaves enough for the planet
        const dd = dist(st, c.value, st.golden) + (toll ? (me.coins - toll >= st.price ? toll * 0.35 : toll * 1.5) : 0);
        if (dd < bd) (bd = dd), (best = k);
      });
      if (ctx.rnd() < 0.15) {
        const on = pr.choices.map((c, k) => (c.on ? k : -1)).filter((k) => k >= 0);
        return on[Math.floor(ctx.rnd() * on.length)];
      }
      return best;
    }
    case 'shop': {
      const leave = pr.choices.length - 1;
      const reserve = d < 15 ? st.price : 0;
      for (const want of ['claw', 'compass', 'triple', 'shield', 'double', 'fifty', 'genius', 'navi', 'tractor', 'trap', 'warp']) {
        const k = pr.choices.findIndex((c) => c.value === want && c.on);
        if (k >= 0 && me.coins - ITEMS[want].price >= reserve && !me.items.includes(want)) return k;
      }
      return leave;
    }
    case 'gacha': {
      const leave = pr.choices.length - 1;
      const reserve = d < 15 ? st.price : 0;
      const big = pr.choices.findIndex((c) => c.value === 'big' && c.on);
      const small = pr.choices.findIndex((c) => c.value === 'small' && c.on);
      if (big >= 0 && me.coins - GACHA.big.price >= reserve && ctx.rnd() < 0.65) return big;
      if (small >= 0 && me.coins - GACHA.small.price >= reserve && ctx.rnd() < 0.75) return small;
      return leave;
    }
    case 'planet':
      return 0;
    case 'number':
      return Math.min(10, Math.max(1, d)) - 1;
    default:
      return pr.def;
  }
}

/** Quiz items a bot uses at the start of a question. */
export function botQuizItems(st, ctx, p) {
  const q = st.quiz;
  const pl = P(st, p);
  const items = [];
  if (q.mode === 'full' && pl.items.includes('genius') && !pl.q.gen && q.num <= 2) items.push('genius');
  if (pl.items.includes('fifty') && !pl.q.hide && ctx.rnd() < 0.35) items.push('fifty');
  return items;
}

/** A bot's answer for the open question: { idx, ms }. */
export function botAnswer(st, ctx, p) {
  const q = st.quiz;
  const pl = P(st, p);
  let skill = pl.skill - ((q.diff || 2) - 2) * 0.1;
  if (pl.q.hide) skill += (1 - skill) * 0.5;
  skill = Math.max(0.1, Math.min(0.97, skill));
  let idx = q.ci;
  if (ctx.rnd() > skill) {
    const wrong = [0, 1, 2, 3].filter((k) => k !== q.ci && !(pl.q.hide & (1 << k)));
    if (wrong.length) idx = pick(wrong, ctx.rnd);
  }
  const ms = Math.max(1200, Math.min(q.dur - 600, (q.dur * 0.7 + (2000 - q.dur * 0.7) * skill) * (0.6 + ctx.rnd() * 0.7)));
  return { idx, ms };
}
