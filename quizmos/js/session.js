// The game session: lobby, the host's authority over the rules, bots and the online messages.
// The UI (main.js) listens to Session events and calls Session's actions; the 3D view replays every
// event the host sends ("ev": the effects + the public state after them).
//
// Online: the host runs engine.js and sends everyone the state after each step; the others only send
// wishes ("act": choose, answer, item). If the host leaves, the human in the lowest seat continues from the
// last state. A player who drops out is replaced by a bot and gets the seat back on return.
import { Net, Rooms, newRoomCode, passHash } from './net.js';
import * as E from './engine.js';
import { BOT_NAMES, CHARACTERS, MAX_PLAYERS } from './data.js';

const SPEED = typeof location !== 'undefined' ? +(new URLSearchParams(location.search).get('speed') || 1) : 1;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms / SPEED));
const RESYNC_EVERY = 8000;
const PROMPT_TIMEOUT = 45000;

/** Random numbers for the host: crypto-strength, so nobody can predict dice or questions. */
const rnd = () => {
  const a = new Uint32Array(1);
  crypto.getRandomValues(a);
  return a[0] / 4294967296;
};

export const Session = {
  mode: null, // null | 'offline' | 'online'
  isHost: false,
  hostId: null,
  me: { name: 'Spieler', char: 0 },
  lobby: null, // { code, name, ph, seats: [{ kind: 'open'|'human'|'bot'|'closed', id, name, char }], opts, started }
  game: null, // host: the full state; clients: the last public state
  db: [], // quiz categories (loaded by main.js)
  listeners: new Map(),
  whenIdle: () => Promise.resolve(), // set by the UI: resolves when the view has shown everything
  _offs: [],
  _loop: 0,
  _wake: null,
  _deadline: 0,
  _qStart: 0,
  _resync: 0,
  _botTimers: [],

  on(type, fn) {
    if (!this.listeners.has(type)) this.listeners.set(type, []);
    this.listeners.get(type).push(fn);
  },
  fire(type, data) {
    for (const fn of this.listeners.get(type) || []) {
      try {
        fn(data);
      } catch (err) {
        console.error('[session]', type, err);
      }
    }
  },
  get online() {
    return this.mode === 'online';
  },
  /** Index of the player this device controls in the running game (-1: spectator). */
  myPlayer(st = this.game) {
    if (!st) return -1;
    const p = st.players.find((x) => x.kind === 'human' && x.id === Net.id);
    return p ? p.i : -1;
  },
  timeLeft() {
    return this._deadline ? Math.max(0, this._deadline - performance.now()) : 0;
  },

  // ============================================================ lobby
  /** A local game against bots: opens a lobby only on this device. */
  startOffline(opts) {
    this.leave();
    this.mode = 'offline';
    this.isHost = true;
    this.hostId = Net.id;
    this.lobby = {
      code: null,
      name: 'Solo-Spiel',
      seats: [{ kind: 'human', id: Net.id, name: this.me.name, char: this.me.char }],
      opts: { board: 0, rounds: 12, botLevel: 1, ...opts },
      started: false,
    };
    for (let i = 1; i < MAX_PLAYERS; i++) this.lobby.seats.push(this.newBot(i));
    this.fire('lobby', this.lobby);
  },

  newBot(i) {
    const used = new Set((this.lobby?.seats || []).map((s) => s.name));
    const names = BOT_NAMES.filter((n) => !used.has(n));
    return { kind: 'bot', name: names[Math.floor(Math.random() * names.length)] || 'Bot ' + (i + 1), char: (this.me.char + i) % CHARACTERS.length };
  },

  async host(roomName, password, opts) {
    this.leave();
    const code = newRoomCode();
    await Net.connect(code);
    this.mode = 'online';
    this.isHost = true;
    this.hostId = Net.id;
    this.lobby = {
      code,
      name: roomName || this.me.name + 's Raumschiff',
      ph: await passHash(code, password),
      gen: 0, // host generation: +1 for every host change, the lower one wins if two players claim the host
      seats: [{ kind: 'human', id: Net.id, name: this.me.name, char: this.me.char }, { kind: 'open' }, { kind: 'open' }, { kind: 'open' }],
      opts: { board: 0, rounds: 12, botLevel: 1, ...opts },
      started: false,
    };
    this.bindNet();
    this.lobbyChanged();
    return code;
  },

  /** Host: empty seats cycle open → bot → closed (offline: bot ↔ closed). */
  cycleSeat(i) {
    if (!this.isHost || !this.lobby || this.lobby.started) return;
    const s = this.lobby.seats[i];
    if (s.kind === 'human') return;
    const next = this.online ? { open: 'bot', bot: 'closed', closed: 'open' }[s.kind] : { bot: 'closed', closed: 'bot', open: 'bot' }[s.kind];
    this.lobby.seats[i] = next === 'bot' ? this.newBot(i) : { kind: next };
    this.lobbyChanged();
  },
  setOpt(k, v) {
    if (!this.isHost || !this.lobby || this.lobby.started) return;
    this.lobby.opts[k] = v;
    this.lobbyChanged();
  },
  canStart() {
    return !!this.lobby && this.lobby.seats.filter((s) => s.kind === 'human' || s.kind === 'bot').length >= 2;
  },
  start() {
    if (!this.isHost || !this.canStart()) return;
    const seats = this.lobby.seats
      .map((s, slot) => ({ ...s, slot }))
      .filter((s) => s.kind === 'human' || s.kind === 'bot');
    this.lobby.started = true;
    const st = E.newGame(seats, this.lobby.opts, rnd);
    st.gid = Math.random().toString(36).slice(2, 10); // lets clients notice a new game even if they missed 'start'
    this.game = st;
    this.announce();
    if (this.online) Net.send('start', { s: E.publicState(st), lobby: this.lobbyPublic() });
    this.fire('start', { s: E.publicState(st) });
    this.startResync();
    this.runLoop();
  },
  /** Host, after the game: everyone back to the lobby. */
  backToLobby() {
    if (!this.isHost || !this.lobby) return;
    this.stopLoop();
    if (this.online) this.lobby.seats = this.lobby.seats.map((s) => (s.kind === 'human' && s.id !== Net.id && !Net.peers.has(s.id) ? { kind: 'open' } : s));
    this.lobby.started = false;
    this.game = null;
    this.lobbyChanged();
  },
  lobbyPublic() {
    return { ...this.lobby, seats: this.lobby.seats.map((s) => ({ ...s })) };
  },
  lobbyChanged() {
    if (this.online && this.isHost) Net.send('lobby', this.lobbyPublic());
    this.fire('lobby', this.lobby);
    this.announce();
  },
  announce() {
    if (!this.online || !this.isHost || !this.lobby) return;
    const seats = this.lobby.seats;
    Rooms.setAd({
      code: this.lobby.code,
      name: this.lobby.name,
      host: seats.find((s) => s.id === Net.id)?.name || '?',
      n: seats.filter((s) => s.kind === 'human').length,
      max: seats.filter((s) => s.kind === 'human' || s.kind === 'open').length,
      bots: seats.filter((s) => s.kind === 'bot').length,
      locked: !!this.lobby.ph,
      started: !!this.lobby.started,
    });
  },

  async join(code, password) {
    this.leave();
    code = String(code).toUpperCase().replace(/[^A-Z0-9]/g, '');
    if (!code) return 'Kein Raum-Code.';
    try {
      await Net.connect(code);
    } catch (_) {
      return 'Keine Verbindung zum Server.';
    }
    this.mode = 'online';
    this.isHost = false;
    this.hostId = null;
    const ph = await passHash(code, password);
    const answer = await new Promise((res) => {
      const t0 = performance.now();
      let done = false;
      const off = Net.on('room', (d, from) => {
        if (done) return;
        done = true;
        off();
        res({ ...d, from });
      });
      const ask = () => {
        if (done) return;
        if (performance.now() - t0 > 7000) {
          done = true;
          off();
          return res(null);
        }
        Net.send('hello', { name: this.me.name, char: this.me.char, ph });
        setTimeout(ask, 1000);
      };
      ask();
    });
    if (!answer || !answer.ok) {
      Net.leave();
      this.mode = null;
      if (!answer) return 'Der Raum antwortet nicht (vielleicht gibt es ihn nicht mehr).';
      return { pw: 'Falsches Passwort.', full: 'Das Raumschiff ist voll.', started: 'Das Spiel läuft schon.' }[answer.denied] || 'Beitritt abgelehnt.';
    }
    this.hostId = answer.from;
    this.lobby = answer.lobby;
    this.bindNet();
    if (answer.s) {
      this.game = answer.s;
      this.fire('start', { s: answer.s });
    } else this.fire('lobby', this.lobby);
    return null;
  },
  pickSeat(i) {
    if (!this.lobby || this.lobby.started) return;
    if (this.isHost) this.hostPick(Net.id, i);
    else Net.send('pick', { seat: i }, this.hostId);
  },
  setMe(name, char) {
    this.me = { name, char };
    if (!this.lobby || this.lobby.started) return;
    if (this.isHost) this.hostMe(Net.id, this.me);
    else if (this.online) Net.send('me', this.me, this.hostId);
  },
  hostPick(id, i) {
    const seats = this.lobby.seats;
    const cur = seats.findIndex((s) => s.kind === 'human' && s.id === id);
    if (cur < 0 || i === cur || seats[i]?.kind !== 'open') return;
    seats[i] = seats[cur];
    seats[cur] = { kind: 'open' };
    this.lobbyChanged();
  },
  hostMe(id, me) {
    const s = this.lobby.seats.find((x) => x.kind === 'human' && x.id === id);
    if (!s) return;
    s.name = String(me.name || 'Spieler').slice(0, 16);
    s.char = Math.max(0, Math.min(CHARACTERS.length - 1, me.char | 0));
    this.lobbyChanged();
  },

  // ============================================================ messages
  bindNet() {
    for (const off of this._offs) off();
    this._offs = [
      Net.on('hello', (d, from) => this.isHost && this.onHello(d, from)),
      Net.on('pick', (d, from) => this.isHost && this.hostPick(from, d.seat | 0)),
      Net.on('me', (d, from) => this.isHost && this.hostMe(from, d)),
      Net.on('act', (d, from) => this.isHost && this.hostAct(d, from)),
      Net.on('lobby', (d, from) => {
        if (from !== this.hostId) return;
        this.lobby = d;
        if (!d.started && this.game) {
          this._endedGid = this.game.gid;
          this.game = null;
        }
        // the game runs but we never got it (lost 'start'): ask the host for the state
        if (d.started && !this.game) Net.send('hello', { name: this.me.name, char: this.me.char, ph: d.ph }, this.hostId);
        this.fire('lobby', d);
      }),
      Net.on('start', (d, from) => {
        if (from !== this.hostId) return;
        this.lobby = d.lobby;
        this.game = d.s;
        this.fire('start', { s: d.s });
      }),
      Net.on('ev', (d, from) => {
        if (from !== this.hostId || !d.s) return;
        if (!this.game || (d.s.gid && d.s.gid !== this.game.gid)) {
          // we missed the start (or a new game began): join in with this state
          if (d.s.gid && d.s.gid === this._endedGid) return;
          this.adopt(d.s, d.tl);
          return;
        }
        if (d.s.seq <= this.game.seq) return;
        this.game = d.s;
        this._deadline = d.tl ? performance.now() + d.tl : 0;
        this.fire('ev', { e: d.e, s: d.s });
      }),
      Net.on('room', (d, from) => {
        if (!d.ok || from !== this.hostId) return;
        if (d.s && (!this.game || (d.s.gid && d.s.gid !== this.game.gid))) return this.adopt(d.s, 0);
        if (d.s && this.game && d.s.seq > this.game.seq) {
          this.game = d.s;
          this.fire('ev', { e: [], s: d.s });
        }
      }),
      Net.on('emote', (d) => this.fire('emote', d)),
      Net.on('host', (d, from) => {
        const gen = d.gen | 0;
        if (this.isHost && from !== Net.id) {
          // two hosts: somebody took us for gone. The older claim (lower generation, then lower id) stays host.
          const mine = this.lobby?.gen | 0;
          if (mine < gen || (mine === gen && Net.id < from)) return this.reassertHost();
          this.yieldHost();
        }
        if (this.hostId === from) return;
        this.hostId = from;
        this.isHost = from === Net.id;
        if (this.lobby) this.lobby.gen = gen;
        if (this.game) this.game.seq = -1; // take the new host's next state whatever its counter says
        this.fire('toast', `${d.name} ist jetzt Host.`);
      }),
      Net.on('peerLeave', (p) => this.onPeerLeave(p)),
      Net.on('disconnect', () => this.onDisconnect()),
    ];
  },

  onHello(d, from) {
    const L = this.lobby;
    const name = String(d.name || 'Spieler').slice(0, 16);
    if (this.game) {
      const p = this.game.players.find((x) => x.was === from || (x.kind === 'human' && x.id === from));
      if (p) {
        if (p.kind === 'bot') {
          p.kind = 'human';
          p.id = from;
          delete p.was;
          this.push([{ t: 'say', title: '', text: `${p.name} ist wieder da!`, color: '#59ff73', dur: 0 }]);
        }
        Net.send('room', { ok: true, lobby: this.lobbyPublic(), s: E.publicState(this.game) }, from);
        return;
      }
      return Net.send('room', { denied: 'started' }, from);
    }
    const seated = L.seats.findIndex((s) => s.kind === 'human' && s.id === from);
    if (seated < 0) {
      if (L.ph && d.ph !== L.ph) return Net.send('room', { denied: 'pw' }, from);
      const free = L.seats.findIndex((s) => s.kind === 'open');
      if (free < 0) return Net.send('room', { denied: 'full' }, from);
      L.seats[free] = { kind: 'human', id: from, name, char: Math.max(0, Math.min(CHARACTERS.length - 1, d.char | 0)) };
      this.fire('toast', `${name} ist an Bord.`);
    }
    Net.send('room', { ok: true, lobby: this.lobbyPublic() }, from);
    this.lobbyChanged();
  },

  onPeerLeave(peer) {
    if (!this.online) return;
    if (this.isHost) {
      if (this.game) {
        const p = this.game.players.find((x) => x.kind === 'human' && x.id === peer.id);
        if (p) this.toBot(p, `${p.name} hat das Spiel verlassen – ein Bot übernimmt.`);
      } else if (this.lobby) {
        const i = this.lobby.seats.findIndex((s) => s.kind === 'human' && s.id === peer.id);
        if (i >= 0) {
          this.fire('toast', `${this.lobby.seats[i].name} hat das Raumschiff verlassen.`);
          this.lobby.seats[i] = { kind: 'open' };
          this.lobbyChanged();
        }
      }
      return;
    }
    if (peer.id === this.hostId) this.migrate(peer.id);
  },

  /** Host: a human player is replaced by a bot (keeps everything; gets it back on return). */
  toBot(p, text) {
    p.kind = 'bot';
    p.was = p.id;
    p.id = null;
    this.push([{ t: 'say', title: 'Verbindung verloren', text, color: '#ff4d40', dur: 3000 }]);
    // a bot now has to answer / decide for them
    if (this.game.phase === 'question') this.scheduleBot(this.game, p.i);
    if (this._wake) this._wake();
  },

  /** The host is gone: the human in the lowest seat who is still here takes over. */
  migrate(goneId) {
    const humans = this.game ? this.game.players.filter((p) => p.kind === 'human').map((p) => ({ id: p.id, name: p.name })) : this.lobby?.seats.filter((s) => s.kind === 'human');
    if (!humans) return;
    const cand = humans.find((s) => s.id !== goneId && (s.id === Net.id || Net.peers.has(s.id)));
    if (!cand) return;
    this.hostId = cand.id;
    if (cand.id !== Net.id) {
      this.fire('toast', `Der Host ist weg – ${cand.name} übernimmt.`);
      return;
    }
    this.isHost = true;
    if (this.lobby) this.lobby.gen = (this.lobby.gen | 0) + 1;
    Net.send('host', { name: this.me.name, gen: this.lobby?.gen | 0 });
    this.fire('toast', 'Der Host ist weg – du bist jetzt Host.');
    if (this.game) {
      const st = this.game;
      const gone = st.players.find((p) => p.kind === 'human' && p.id === goneId);
      if (gone) {
        gone.kind = 'bot';
        gone.was = gone.id;
        gone.id = null;
      }
      // the hidden quiz data left with the old host: ask the current question again
      if (st.quiz && (st.phase === 'question' || st.phase === 'quizintro') && st.quiz.ci == null) {
        st.quiz.num = Math.max(0, st.quiz.num - (st.phase === 'question' ? 1 : 0));
        st.next = { f: 'nextQ', a: [], d: 800 };
      }
      this.push([]);
      this.startResync();
      this.runLoop();
    } else {
      const i = this.lobby.seats.findIndex((s) => s.kind === 'human' && s.id === goneId);
      if (i >= 0) this.lobby.seats[i] = { kind: 'open' };
      this.lobbyChanged();
    }
    this.announce();
  },

  /** A client starts showing a game it did not see start (lost message, reconnect). */
  adopt(s, tl) {
    if (this.lobby) this.lobby.started = true;
    this.game = s;
    this._deadline = tl ? performance.now() + tl : 0;
    this.fire('start', { s });
  },
  /** We are the rightful host but someone else claimed it: tell everyone again, with the full state. */
  reassertHost() {
    Net.send('host', { name: this.me.name, gen: this.lobby?.gen | 0 });
    if (this.lobby) this.lobbyChanged();
    if (this.game) this.push([]);
  },
  /** We took over by mistake (the host was only frozen): stop running the game and sit down again. */
  yieldHost() {
    this.stopLoop();
    this.isHost = false;
    Rooms.stopAd();
    Net.send('hello', { name: this.me.name, char: this.me.char, ph: this.lobby?.ph });
  },

  async onDisconnect() {
    if (!this.online) return;
    const code = this.lobby?.code;
    this.fire('toast', 'Verbindung verloren – verbinde neu …');
    for (let k = 0; k < 4 && this.online && !Net.connected; k++) {
      await sleep(1500 + k * 1500);
      if (!this.online || Net.connected) break;
      try {
        await Net.connect(code);
        if (this.isHost) {
          this.lobbyChanged();
          if (this.game) this.push([]);
        } else Net.send('hello', { name: this.me.name, char: this.me.char, ph: this.lobby?.ph });
        this.fire('toast', 'Wieder verbunden.');
        return;
      } catch (_) {}
    }
    if (!Net.connected && this.online) {
      this.fire('leftRoom', { reason: 'Die Verbindung ist abgerissen.' });
      this.leave();
    }
  },

  emote(e) {
    const d = { p: this.myPlayer(), e };
    if (this.online) Net.send('emote', d);
    this.fire('emote', d);
  },

  // ============================================================ playing
  /** This device wants something: { a: 'choose', serial, i } | { a: 'answer', num, i } | { a: 'item', item } */
  act(d) {
    if (!this.game) return;
    if (this.isHost) this.hostAct(d, Net.id);
    else Net.send('act', d, this.hostId);
  },

  hostAct(d, from) {
    const st = this.game;
    if (!st || st.phase === 'over') return;
    const p = st.players.find((x) => x.kind === 'human' && x.id === from);
    if (!p) return;
    const ctx = E.newCtx(rnd, this.db);
    if (d.a === 'choose') {
      if (st.next?.f !== 'prompt' || !E.choose(st, ctx, p.i, d.serial, d.i | 0)) return;
      this.push(ctx.ev);
      if (this._wake) this._wake();
    } else if (d.a === 'answer') {
      if (!E.answer(st, p.i, d.num | 0, d.i | 0, performance.now() - this._qStart)) return;
      this.push(ctx.ev);
      if (E.allAnswered(st) && this._wake) this._wake();
    } else if (d.a === 'item') {
      if (!E.useQuizItem(st, ctx, p.i, d.item)) return;
      this.push(ctx.ev);
    }
  },

  /** Host: publish effects + the state after them to everyone (this device included). */
  push(ev) {
    const st = this.game;
    st.seq++;
    const pub = E.publicState(st);
    const tl = Math.round(this.timeLeft());
    if (this.online) Net.send('ev', { e: ev, s: pub, tl });
    this.fire('ev', { e: ev, s: pub, tl });
  },

  stopLoop() {
    this._loop++;
    clearInterval(this._resync);
    for (const t of this._botTimers) clearTimeout(t);
    this._botTimers = [];
    if (this._wake) this._wake();
    this._deadline = 0;
  },

  /** Host: run the match step by step. */
  async runLoop() {
    const id = ++this._loop;
    const alive = () => this._loop === id && this.isHost && this.game;
    while (alive()) {
      const st = this.game;
      const n = st.next;
      if (!n || st.phase === 'over') return;
      if (n.d) await sleep(n.d);
      if (!alive() || st.next !== n) continue;
      if (n.f === 'prompt') await this.handlePrompt(st, alive);
      else if (n.f === 'question') await this.handleQuestion(st, alive);
      else {
        const ctx = E.newCtx(rnd, this.db);
        try {
          E.run(st, ctx);
        } catch (err) {
          console.error('[engine]', err);
          st.next = { f: 'endTurn', a: [], d: 500 };
        }
        this.push(ctx.ev);
      }
      await this.whenIdle();
    }
  },

  wait(ms) {
    return new Promise((res) => {
      const t = setTimeout(done, ms / SPEED);
      const prev = this._wake;
      function done() {
        clearTimeout(t);
        res();
      }
      this._wake = () => {
        this._wake = prev;
        done();
      };
    });
  },

  async handlePrompt(st, alive) {
    const pr = st.prompt;
    if (!pr) {
      st.next = { f: 'endTurn', a: [], d: 0 };
      return;
    }
    const pl = st.players[pr.p];
    if (pl.kind === 'bot') {
      await sleep(900 + Math.random() * 800);
      if (!alive() || st.prompt !== pr) return;
      const ctx = E.newCtx(rnd, this.db);
      E.choose(st, ctx, pr.p, pr.serial, E.botChoice(st, ctx));
      this.push(ctx.ev);
      return;
    }
    this._deadline = performance.now() + PROMPT_TIMEOUT;
    await this.wait(PROMPT_TIMEOUT);
    this._deadline = 0;
    if (!alive() || st.prompt !== pr) return;
    if (st.players[pr.p].kind === 'bot') return; // dropped out: the bot decides on the next pass
    const ctx = E.newCtx(rnd, this.db);
    E.choose(st, ctx, pr.p, null, pr.def);
    this.push(ctx.ev);
  },

  scheduleBot(st, p) {
    const q = st.quiz;
    const num = q.num;
    const ctx = E.newCtx(rnd, this.db);
    for (const it of E.botQuizItems(st, ctx, p)) E.useQuizItem(st, ctx, p, it);
    const plan = E.botAnswer(st, ctx, p);
    const elapsed = performance.now() - this._qStart;
    this._botTimers.push(
      setTimeout(() => {
        if (this.game !== st || st.phase !== 'question' || st.quiz.num !== num || st.players[p].kind !== 'bot') return;
        if (E.answer(st, p, num, plan.idx, plan.ms)) {
          this.push([]);
          if (E.allAnswered(st) && this._wake) this._wake();
        }
      }, Math.max(200, plan.ms - elapsed) / SPEED),
    );
  },

  async handleQuestion(st, alive) {
    const q = st.quiz;
    this._qStart = performance.now();
    this._deadline = this._qStart + q.dur;
    for (const t of this._botTimers) clearTimeout(t);
    this._botTimers = [];
    for (const i of q.parts) if (st.players[i].kind === 'bot') this.scheduleBot(st, i);
    this.push([]); // the question with its timer
    if (!E.allAnswered(st)) await this.wait(q.dur + 250);
    this._deadline = 0;
    if (!alive() || st.phase !== 'question') return;
    E.closeQuestion(st);
    this.push([]);
  },

  startResync() {
    clearInterval(this._resync);
    if (!this.online) return;
    this._resync = setInterval(() => {
      if (this.isHost && this.game && Net.connected) Net.send('ev', { e: [], s: E.publicState(this.game), tl: Math.round(this.timeLeft()) });
    }, RESYNC_EVERY);
  },

  leave() {
    this.stopLoop();
    if (this.online) {
      if (this.isHost) Rooms.stopAd();
      Net.leave();
    }
    for (const off of this._offs) off();
    this._offs = [];
    this.mode = null;
    this.isHost = false;
    this.hostId = null;
    this.lobby = null;
    this.game = null;
  },
};

export { MAX_PLAYERS };
