// Online RANKED 1v1 (on top of js/core/net.js and the Supabase functions in supabase/ranked.sql).
//
// Matchmaking: everyone searching announces themselves (Elo, how long they've been waiting) on one
// shared channel. The search window starts at ±100 Elo and widens by 50 every 5 s. When two players
// fit each other's window the one with the smaller id proposes, the other accepts, the proposer
// confirms ('go') — so nobody ends up in two matches — and both enter a private room; the proposer
// hosts it.
//
// Once both are in the room: a READY check (the match only goes on when both clicked Ready — 60 s, else
// it's called off and nothing counts), then a SURVIVOR DRAFT: both get the same 5 random survivors and
// pick one each (20 s, else a random one of the five; they don't have to match).
// A match is a BEST OF 3 ROUNDS. In every round both players are in ONE shared world (the co-op engine
// in versus mode, js/game/coop.js: same seed, the host runs it) for 10 minutes: whoever has more KILLS
// when the clock hits 10:00 wins the point (only the killer gets a kill — steal them!; chests, shrines
// and pillars one player uses are gone for the other; a dead player respawns after a few seconds).
// The host counts the kills (live score tracker) and awards the point; first to 2 points wins. All
// items are unlocked for both players in ranked so neither has an edge from their save.
//
// At the end both players report the result to the server, which moves Elo and hands out trophies
// once both reports agree (a lone report counts after a few minutes — e.g. when the opponent left).
// Leaving a match forfeits it.
import { G } from '../core/state.js';
import { Net } from '../core/net.js';
import { Input } from '../core/input.js';
import { ONLINE } from '../config/online.js';
import { CHARACTERS, CHARACTER_ORDER } from '../data/characters.js';
import { selectedCostume, track } from '../core/save.js';
import { Coop } from './coop.js';
import { Music } from '../core/music.js';
import { sfx } from '../core/audio.js';
import { onlineId, rankedStart, rankedReport, rankedMatch, rankedProfile, RankedNotSetUp, playerName } from '../core/online.js';

export const ROUND_TIME = 600; // seconds per round (the shared clock)
export const GAME_TIME = ROUND_TIME;
export const WINS_NEEDED = 2;
export const READY_TIME = 60000; // both must click Ready within this, or the match is called off
export const DRAFT_TIME = 20000; // survivor pick (a random one of the five when it runs out)
export const DRAFT_SIZE = 5;
const Q_TOPIC = 'realtime:rob-rq';
const Q_EVERY = 1500, Q_TTL = 4500;
const now = () => performance.now();

export const Ranked = {
  // (G.ranked: lets core modules ask without importing the game side)
  state: 'idle', // idle | searching | matched | ready | draft | countdown | playing | round | done
  me: null, // { pid, name, elo, char, costume }
  opp: null, // { id (net), pid, name, elo, char, costume }
  match: null, // match id
  game: 0,
  wins: { me: 0, opp: 0 },
  results: [], // per game { me, opp, won }
  live: { k: 0, t: 0, dead: false, done: false }, // the opponent's live score
  final: null, // our finished game { g, k, dmg, t }
  oppFinal: null,
  offline: false, // server functions missing: the match plays but doesn't count
  error: '',
  listeners: new Set(),

  get active() {
    return this.state !== 'idle' && this.state !== 'searching';
  },
  /** Ranked games unlock every item for both players. */
  get fair() {
    return this.active;
  },
  onChange(fn) {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  },
  changed() {
    for (const fn of this.listeners) fn(this);
    G.ui?.renderRanked?.();
  },

  // ---------------------------------------------------------------- matchmaking
  async search() {
    if (this.state !== 'idle') return;
    this.error = '';
    const pid = await onlineId();
    if (!pid) {
      this.error = 'Ranked needs your online name — pick one first (title screen).';
      return this.changed();
    }
    let prof = null;
    try {
      prof = await rankedProfile(pid);
      this.offline = false;
    } catch (e) {
      if (!(e instanceof RankedNotSetUp)) {
        this.error = e.message || 'Could not reach the server.';
        return this.changed();
      }
      this.offline = true; // matches still play, they just can't count yet
    }
    const char = G.save.lastChar || 'vanguard';
    this.me = { pid, name: playerName() || 'Player', elo: prof?.elo ?? 0, char, costume: selectedCostume(char) };
    this.profile = prof;
    this.state = 'searching';
    this.searchT0 = Date.now();
    this.seen = new Map();
    this.pending = null;
    this.queueOpen();
    this.changed();
  },
  cancelSearch() {
    if (this.state !== 'searching') return;
    this.queueClose();
    this.state = 'idle';
    this.changed();
  },
  /** Rating window: ±300 (three wins), +100 every 5 s of searching. */
  window(sinceMs) {
    return Math.min(3000, 300 + 100 * Math.floor(sinceMs / 5000));
  },
  queueOpen() {
    const url = ONLINE.url.replace(/^http/, 'ws') + '/realtime/v1/websocket?apikey=' + encodeURIComponent(ONLINE.key) + '&vsn=1.0.0';
    const ws = new WebSocket(url);
    this.qws = ws;
    let ref = 1;
    const send = (event, payload) => ws.readyState === 1 && ws.send(JSON.stringify({ topic: Q_TOPIC, event: 'broadcast', ref: String(ref++), payload: { type: 'broadcast', event, payload } }));
    this.qsend = send;
    ws.onopen = () => ws.send(JSON.stringify({ topic: Q_TOPIC, event: 'phx_join', payload: { config: { broadcast: { self: false, ack: false } } }, ref: String(ref++) }));
    ws.onmessage = (ev) => {
      let m;
      try {
        m = JSON.parse(ev.data);
      } catch (_) {
        return;
      }
      if (m.event !== 'broadcast' || this.qws !== ws) return;
      this.onQueue(m.payload?.event, m.payload?.payload || {});
    };
    ws.onclose = () => {
      if (this.qws === ws && this.state === 'searching') setTimeout(() => this.state === 'searching' && this.queueOpen(), 1500); // reconnect
    };
    clearInterval(this.qT);
    this.qT = setInterval(() => {
      if (ws.readyState === 1) ws.send(JSON.stringify({ topic: 'phoenix', event: 'heartbeat', payload: {}, ref: String(ref++) }));
      this.queueTick();
    }, 1000);
  },
  queueClose() {
    clearInterval(this.qT);
    const ws = this.qws;
    this.qws = null;
    if (ws) setTimeout(() => ws.close(), 200);
  },
  queueTick() {
    if (this.state !== 'searching') return;
    const t = now();
    const since = Date.now() - this.searchT0;
    if (!this.lastAd || t - this.lastAd > Q_EVERY) {
      this.lastAd = t;
      this.qsend('q', { id: Net.id, pid: this.me.pid, name: this.me.name, elo: this.me.elo, since });
    }
    for (const [k, c] of this.seen) if (t - c.t > Q_TTL) this.seen.delete(k);
    if (this.pending && t - this.pending.t > 3500) this.pending = null;
    if (this.pending) return;
    // the closest rating that fits both windows; only the smaller id proposes
    let best = null;
    const mine = this.window(since);
    for (const c of this.seen.values()) {
      if (c.pid === this.me.pid) continue; // the same account in another tab
      const d = Math.abs(c.elo - this.me.elo);
      if (d > Math.min(mine, this.window(c.since + (t - c.t)))) continue;
      if (!best || d < Math.abs(best.elo - this.me.elo)) best = c;
    }
    if (best && Net.id < best.id) {
      const code = Math.random().toString(36).slice(2, 10).toUpperCase();
      this.pending = { to: best.id, code, t, propose: true };
      this.qsend('prop', { to: best.id, from: Net.id, code, ...this.card() });
    }
  },
  card() {
    return { pid: this.me.pid, name: this.me.name, elo: this.me.elo, char: this.me.char, costume: this.me.costume };
  },
  onQueue(ev, d) {
    if (this.state !== 'searching') return;
    if (ev === 'q' && d.id && d.id !== Net.id) {
      this.seen.set(d.id, { ...d, t: now() });
      this.changed();
      return;
    }
    if (d.to !== Net.id) return;
    if (ev === 'prop') {
      if (this.pending) return; // busy with another pairing
      this.pending = { to: d.from, code: d.code, t: now(), accept: true, opp: d };
      this.qsend('acc', { to: d.from, from: Net.id, code: d.code, ...this.card() });
    } else if (ev === 'acc') {
      if (!this.pending?.propose || this.pending.to !== d.from || this.pending.code !== d.code) return;
      this.qsend('go', { to: d.from, from: Net.id, code: d.code });
      this.startMatch(d.code, Net.id, { ...d, id: d.from });
    } else if (ev === 'go') {
      if (!this.pending?.accept || this.pending.to !== d.from || this.pending.code !== d.code) return;
      this.startMatch(d.code, d.from, { ...this.pending.opp, id: d.from });
    }
  },

  // ---------------------------------------------------------------- the match
  async startMatch(code, hostId, opp) {
    this.queueClose();
    this.state = 'matched';
    this.opp = { id: opp.id, pid: opp.pid, name: opp.name || 'Opponent', elo: opp.elo ?? 0, char: CHARACTERS[opp.char] ? opp.char : 'vanguard', costume: opp.costume | 0 };
    this.match = `rk-${code}`;
    this.game = 0;
    this.wins = { me: 0, opp: 0 };
    this.results = [];
    this.final = this.oppFinal = null;
    this.outcome = null;
    this.changed();
    sfx('portal');
    this.unsub?.forEach((f) => f());
    this.unsub = [
      Net.on('rg', (d, from) => from === Net.hostId && this.beginGame(d)),
      Net.on('rr', (d, from) => from === Net.hostId && this.onRound(d)),
      // both, ~1.5x a second before the games: am I ready, what did I pick, did I get the draft
      Net.on('rst', (d, from) => this.onStatus(d, from)),
      Net.on('rdraft', (d, from) => from === Net.hostId && this.enterDraft(d)),
      Net.on('rcancel', (d, from) => from === this.opp?.id && this.cancelMatch(d.msg || 'The match was called off.')),
      // guest -> host: "I got game g" / "I got the result of game g"
      Net.on('rack', (d, from) => { if (Net.isHost && from === this.opp?.id) this.acked = Math.max(this.acked || 0, d.g | 0); }),
      Net.on('rrack', (d, from) => { if (Net.isHost && from === this.opp?.id) this.rrAcked = Math.max(this.rrAcked || 0, d.g | 0); }),
      Net.on('peerLeave', (p) => p.id === this.opp?.id && this.oppLeft()),
      Net.on('disconnect', () => this.active && this.state !== 'done' && this.lostConnection()),
    ];
    try {
      await Net.enter(this.match, { name: this.me.name, char: this.me.char, costume: this.me.costume }, hostId);
    } catch (_) {
      this.error = 'Could not open the match room.';
      return this.reset();
    }
    this.state = 'ready';
    this.readyMe = false;
    this.oppSt = {};
    this.draft = null;
    this.myPick = null;
    this.readyT0 = now();
    this.changed();
    this.guestHere = false;
    this.acked = 0;
    this.rrAcked = 0;
    this.lastRg = this.lastRr = null;
    this.matchT0 = now();
    clearInterval(this.tickT);
    this.tickT = setInterval(() => this.tick(), 250);
  },
  /** Click on Ready. */
  setReady() {
    if (this.state !== 'ready' || this.readyMe) return;
    this.readyMe = true;
    sfx('ui');
    this.sendStatus(true);
    this.changed();
  },
  sendStatus(force = false) {
    const t = now();
    if (!force && t - (this.stT || 0) < 650) return;
    this.stT = t;
    Net.send('rst', { ready: this.readyMe ? 1 : 0, pick: this.myPick || 0, draft: this.draft ? 1 : 0 });
  },
  onStatus(d, from) {
    if (from !== this.opp?.id) return;
    const was = this.oppSt || {};
    this.oppSt = d;
    if (Net.isHost) this.guestHere = true;
    if (d.pick && CHARACTERS[d.pick]) this.opp.char = d.pick;
    if (was.ready !== d.ready || was.pick !== d.pick) this.changed();
  },
  /** Host: both are ready — roll the five survivors and the match seed, open the draft. */
  hostStartDraft() {
    const pool = CHARACTER_ORDER.filter((id) => CHARACTERS[id]);
    for (let i = pool.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }
    const d = { opts: pool.slice(0, DRAFT_SIZE), seed: (Math.random() * 1e9) | 0, ms: DRAFT_TIME };
    this.lastDraft = d;
    this.draftT = now();
    Net.send('rdraft', d);
    this.enterDraft(d);
  },
  /** Both: the draft opens (and the match now counts: it's registered on the server). */
  enterDraft(d) {
    if (this.state !== 'ready') return;
    this.state = 'draft';
    this.draft = d;
    this.matchSeed = d.seed >>> 0;
    this.draftEnd = now() + (d.ms || DRAFT_TIME);
    this.myPick = null;
    this.sendStatus(true);
    sfx('portal');
    this.changed();
    if (!this.offline) {
      rankedStart(this.match, this.opp.pid).catch((e) => {
        if (e instanceof RankedNotSetUp) this.offline = true;
        else this.startErr = e.message;
      });
    }
  },
  /** Pick one of the five (locks in). */
  pick(id) {
    if (this.state !== 'draft' || this.myPick || !this.draft.opts.includes(id)) return;
    this.myPick = id;
    this.me.char = id;
    this.me.costume = selectedCostume(id);
    sfx('ui');
    this.sendStatus(true);
    this.changed();
  },
  /** Called off before it counted (someone wasn't ready / never showed up): back to the menu, no Elo. */
  cancelMatch(msg) {
    if (!['matched', 'ready'].includes(this.state)) return;
    if (Net.active) Net.send('rcancel', { msg });
    this.error = msg;
    this.reset();
  },
  hostNextGame() {
    if (!Net.isHost || this.state === 'done' || this.state === 'idle') return;
    const g = this.results.length + 1;
    const d = { g, seed: ((this.matchSeed || 1) * 31 + g * 7919) >>> 0 };
    this.lastRg = d;
    this.rgT = now();
    Net.send('rg', d);
    this.beginGame(d);
  },
  /** Both: a round starts after a 3 s countdown — both players in ONE world (same seed). */
  beginGame(d) {
    if (!Net.isHost) Net.send('rack', { g: d.g });
    if (d.g <= this.game) return;
    if (this.oppSt?.pick && CHARACTERS[this.oppSt.pick]) this.opp.char = this.oppSt.pick;
    this.game = d.g;
    this.roundSeed = d.seed;
    this.state = 'countdown';
    this.countdownEnd = now() + 3200;
    this.changed();
    setTimeout(() => this.launch(), 3200);
  },
  launch() {
    if (this.state !== 'countdown') return;
    const mine = { id: Net.id, name: this.me.name, char: CHARACTERS[this.me.char] ? this.me.char : 'vanguard', costume: this.me.costume | 0 };
    const theirs = { id: this.opp.id, name: this.opp.name, char: this.opp.char, costume: this.opp.costume | 0 };
    // the co-op engine in versus mode: the host runs the world, both fight in it
    Coop.begin({
      seed: this.roundSeed, versus: true, room: 'Ranked',
      players: Net.isHost ? [mine, theirs] : [theirs, mine],
      onStart: () => {
        if (this.state !== 'countdown') return;
        this.state = 'playing';
        this.gameT0 = now();
        Input.requestLock();
        G.ui?.toastText(`Round ${this.game} — most kills in ${ROUND_TIME / 60} minutes wins the point!`);
        this.changed();
      },
    });
  },
  /** (ranked rounds share one world now: the co-op seed builds it) */
  takeSeed() {
    return null;
  },
  /** Our kills this round (the host counts them for both). */
  kills() {
    return Coop.vKills?.[Net.id] | 0;
  },
  oppKills() {
    return Coop.vKills?.[this.opp?.id] | 0;
  },
  /** Called from the game loop: the host ends the round when the shared clock hits 10:00. */
  update() {
    if (this.state !== 'playing' || !G.run || !Net.isHost || !Coop.versus) return;
    if (G.run.time >= ROUND_TIME) this.hostEndRound();
  },
  /** Deaths are handled by the versus world (respawn after a few seconds). */
  onLocalDeath() {
    return false;
  },
  /** Host: the round is over — the point goes to whoever has more kills. */
  hostEndRound() {
    if (this.state !== 'playing') return;
    const km = this.kills(), ko = this.oppKills();
    const tie = km === ko;
    const winMe = tie ? Math.random() < 0.5 : km > ko;
    const r = { g: this.game, w: winMe ? Net.id : this.opp.id, tie: tie ? 1 : 0, k: { [Net.id]: km, [this.opp.id]: ko } };
    this.lastRr = r;
    this.rrT = now();
    Net.send('rr', r);
    this.onRound(r);
  },
  /** Stop the shared world (round over / match over) and freeze the view behind the cards. */
  stopWorld() {
    if (Coop.versus) Coop.endVersus();
    if (G.run && (G.mode === 'playing' || G.mode === 'levelup' || G.mode === 'chest' || G.mode === 'moai' || G.mode === 'paused')) {
      G.ui?.showScreen('none');
      G.mode = 'rankedwait';
    }
    Input.releaseLock();
    Music.stop?.(1.5);
  },
  tick() {
    if (!Net.active) return;
    const t = now();
    if (this.state === 'ready' || this.state === 'draft') this.sendStatus();
    if (this.state === 'ready' && t - this.readyT0 > READY_TIME) {
      return this.cancelMatch(this.readyMe ? `${this.opp.name} wasn't ready — the match was called off.` : 'You weren\'t ready — the match was called off.');
    }
    if (this.state === 'draft' && !this.myPick && t > this.draftEnd) this.pick(this.draft.opts[Math.floor(Math.random() * this.draft.opts.length)]);
    // messages that must arrive are repeated until the other side confirms them
    if (Net.isHost) {
      if (this.state === 'ready' && !this.guestHere && t - this.matchT0 > 15000) return this.cancelMatch(`${this.opp.name} never showed up.`);
      if (this.state === 'ready' && this.readyMe && this.oppSt?.ready) this.hostStartDraft();
      if (this.state === 'draft' && !this.oppSt?.draft && t - (this.draftT || 0) > 1000) {
        this.draftT = t;
        Net.send('rdraft', this.lastDraft);
      }
      // both picked (or the time ran out for both): reveal, then round 1
      if (this.state === 'draft' && this.myPick && this.oppSt?.pick && !this.lastRg && !this.revealT) {
        this.revealT = setTimeout(() => {
          this.revealT = null;
          this.hostNextGame();
        }, 2500);
      }
      if (this.lastRg && this.acked < this.lastRg.g && t - (this.rgT || 0) > 1000) {
        this.rgT = t;
        Net.send('rg', this.lastRg);
      }
      if (this.lastRr && this.rrAcked < this.lastRr.g && t - (this.rrT || 0) > 1000) {
        this.rrT = t;
        Net.send('rr', this.lastRr);
      }
    }
    if (this.state === 'playing') G.ui?.updateRankedHud?.(this);
  },
  onRound(r) {
    if (!Net.isHost) Net.send('rrack', { g: r.g });
    if (this.results.length >= r.g) return;
    const won = r.w === Net.id;
    this.results.push({ g: r.g, me: r.k[Net.id] | 0, opp: r.k[this.opp.id] | 0, won, tie: !!r.tie });
    if (won) this.wins.me++;
    else this.wins.opp++;
    this.stopWorld();
    this.state = 'round';
    this.roundAt = now();
    sfx(won ? 'levelup' : 'deny');
    this.changed();
    if (this.wins.me >= WINS_NEEDED || this.wins.opp >= WINS_NEEDED) setTimeout(() => this.endMatch(false), 7000);
    else if (Net.isHost) setTimeout(() => this.hostNextGame(), 8000);
  },
  oppLeft() {
    if (!this.active || this.state === 'done') return;
    if (this.state === 'matched' || this.state === 'ready') return this.cancelMatch(`${this.opp.name} left before the match began.`);
    this.stopWorld();
    G.ui?.toastText?.(`${this.opp.name} left the match — you win`);
    this.endMatch(true, true);
  },
  lostConnection() {
    this.error = 'Connection lost — the match counts as a loss unless your opponent left first.';
    this.endMatch(true, false);
  },
  /** We leave on purpose (menu / quit): that forfeits the match. */
  forfeit() {
    if (!this.active || this.state === 'done') return;
    if (this.state === 'matched' || this.state === 'ready') return this.cancelMatch('You left before the match began.');
    this.endMatch(true, false);
  },
  async endMatch(forfeit = false, iWin = null) {
    if (this.state === 'done') return;
    const won = iWin !== null ? iWin : this.wins.me > this.wins.opp;
    this.stopWorld();
    this.state = 'done';
    clearInterval(this.tickT);
    const kills = this.results.reduce((a, r) => a + r.me, 0);
    this.outcome = { won, forfeit, games: [this.wins.me, this.wins.opp], status: this.offline ? 'offline' : 'pending', delta: null, trophies: null };
    track('rankedMatches');
    if (won) track('rankedWins');
    this.changed();
    if (forfeit && !won) Net.leave(); // we're out
    if (this.offline) return;
    // report; the server answers with the settled result once both reports agree
    const res = { won, games_won: this.wins.me, games_lost: forfeit && !won ? Math.max(this.wins.opp, 2) : this.wins.opp, forfeit, kills };
    let m = null;
    try {
      m = await rankedReport(this.match, res);
      for (let i = 0; i < 12 && m?.status === 'open' && this.match; i++) {
        await new Promise((r) => setTimeout(r, 1500));
        m = await rankedMatch(this.match);
      }
    } catch (e) {
      this.outcome.status = 'error';
      this.outcome.err = e.message;
      return this.changed();
    }
    if (m?.status === 'done') {
      const a = m.player_a === this.me.pid;
      this.outcome.status = 'done';
      this.outcome.delta = a ? m.delta_a : m.delta_b;
      this.outcome.trophies = a ? m.trophies_a : m.trophies_b;
      this.outcome.eloBefore = a ? m.elo_a : m.elo_b;
      this.me.elo = (this.outcome.eloBefore ?? this.me.elo) + (this.outcome.delta || 0);
    } else this.outcome.status = m?.status === 'void' ? 'void' : 'pending';
    this.changed();
  },
  /** Back to the ranked screen after a match (or a failed start). */
  reset() {
    if (Coop.versus) Coop.endVersus();
    clearInterval(this.tickT);
    clearTimeout(this.revealT);
    this.revealT = null;
    this.lastDraft = null;
    this.queueClose();
    this.unsub?.forEach((f) => f());
    this.unsub = null;
    if (Net.room && Net.room.startsWith('rk-')) Net.leave();
    this.state = 'idle';
    this.opp = null;
    this.match = null;
    this.game = 0;
    this.changed();
  },
};
G.ranked = Ranked;
