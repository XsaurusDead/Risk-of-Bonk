// The game session: lobby, the host's authority over the rules, the bots, the turn timer and the
// online messages. The UI (main.js) listens to Session events and calls Session's actions; the 3D view
// replays every event the host sends ("ev": the event + the full state after it).
//
// Online: the host runs the rules and rolls the dice; everyone else only sends requests ("act") and
// shows what comes back. If the host leaves, the player in the lowest seat takes over with the state
// everybody already has. A player who drops out is replaced by a bot (and gets the seat back on return).
import { Net, Rooms, newRoomCode, passHash } from './net.js';
import * as R from './rules.js';
import { chooseMove, botName } from './bot.js';

const SPEED = typeof location !== 'undefined' ? +(new URLSearchParams(location.search).get('speed') || 1) : 1;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms / SPEED));
export const AVATARS = ['male-a', 'female-a', 'male-b', 'female-b', 'male-c', 'female-c', 'male-d', 'female-d', 'male-e', 'female-e', 'male-f', 'female-f'];
const RESYNC_EVERY = 8000;

export const Session = {
  mode: null, // null | 'offline' | 'online'
  isHost: false,
  hostId: null,
  me: { name: 'Spieler', avatar: 'male-a' },
  lobby: null, // { code, name, ph, seats: [{ kind: 'open'|'human'|'bot'|'closed', id, name, avatar }], opts, started }
  game: null, // the rules state (host: authoritative; client: the last one received)
  listeners: new Map(),
  whenIdle: () => Promise.resolve(), // set by the UI: resolves when the view has shown everything
  _offs: [],
  _deadline: 0,
  _timer: 0,
  _resync: 0,
  _pumpId: 0,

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
  /** Seats this device plays (one online; several in a local hot-seat game). */
  mine(seat, st = this.game) {
    const s = st?.seats[seat];
    return !!s && s.kind === 'human' && s.id === Net.id;
  },
  mySeat() {
    const seats = this.game ? this.game.seats : this.lobby?.seats;
    if (!seats) return 0;
    const i = seats.findIndex((s) => s.kind === 'human' && s.id === Net.id);
    return i < 0 ? 0 : i;
  },
  /** Milliseconds left on the turn clock (0 = no clock). */
  timeLeft() {
    return this._deadline ? Math.max(0, this._deadline - performance.now()) : 0;
  },

  // ============================================================ offline (bots / hot-seat)
  /** A local game. `seats`: 4 × 'me' | 'local' | 'bot' | 'empty'. */
  startOffline(seatKinds, opts) {
    this.leave();
    this.mode = 'offline';
    this.isHost = true;
    this.hostId = Net.id;
    let localN = 1, botN = Math.floor(Math.random() * 10);
    const seats = seatKinds.map((k, i) => {
      if (k === 'me') return { kind: 'human', id: Net.id, name: this.me.name, avatar: this.me.avatar };
      if (k === 'local') return { kind: 'human', id: Net.id, name: 'Spieler ' + ++localN, avatar: AVATARS[(i * 3 + 1) % AVATARS.length] };
      if (k === 'bot') return { kind: 'bot', name: botName(botN++), avatar: AVATARS[(i * 5 + 2) % AVATARS.length] };
      return { kind: 'empty' };
    });
    this.lobby = { code: null, name: 'Lokales Spiel', seats: seats.map((s) => ({ ...s })), opts: { ...R.defaultOpts(), ...opts, turnTime: 0 }, started: true };
    this.beginGame(seats);
  },

  // ============================================================ online: hosting
  async host(roomName, password, opts) {
    this.leave();
    const code = newRoomCode();
    await Net.connect(code);
    this.mode = 'online';
    this.isHost = true;
    this.hostId = Net.id;
    this.lobby = {
      code,
      name: roomName || this.me.name + 's Tisch',
      ph: await passHash(code, password),
      seats: [
        { kind: 'human', id: Net.id, name: this.me.name, avatar: this.me.avatar },
        { kind: 'open' },
        { kind: 'open' },
        { kind: 'open' },
      ],
      opts: { ...R.defaultOpts(), ...opts },
      started: false,
    };
    this.bindNet();
    this.lobbyChanged();
    return code;
  },

  /** Host: seat kinds for the empty chairs cycle open → bot → closed. */
  cycleSeat(i) {
    if (!this.isHost || !this.lobby || this.lobby.started) return;
    const s = this.lobby.seats[i];
    if (s.kind === 'human') return;
    const next = { open: 'bot', bot: 'closed', closed: 'open' }[s.kind];
    this.lobby.seats[i] = next === 'bot' ? { kind: 'bot', name: botName(i + Math.floor(Math.random() * 9)), avatar: AVATARS[(i * 5 + 2 + Math.floor(Math.random() * 6)) % AVATARS.length] } : { kind: next };
    this.lobbyChanged();
  },
  setOpt(k, v) {
    if (!this.isHost || !this.lobby) return;
    this.lobby.opts[k] = v;
    this.lobbyChanged();
  },
  canStart() {
    if (!this.lobby) return false;
    return this.lobby.seats.filter((s) => s.kind === 'human' || s.kind === 'bot').length >= 2;
  },
  start() {
    if (!this.isHost || !this.canStart()) return;
    const seats = this.lobby.seats.map((s) => (s.kind === 'human' || s.kind === 'bot' ? { ...s } : { kind: 'empty' }));
    this.lobby.started = true;
    this.beginGame(seats);
    this.announce();
  },

  beginGame(seats) {
    const order = seats.map((s, i) => (s.kind !== 'empty' ? i : -1)).filter((i) => i >= 0);
    const first = order[Math.floor(Math.random() * order.length)];
    this.game = R.newGame(seats, this.lobby.opts, first);
    this.game.seq = 1;
    if (this.online) Net.send('start', { s: this.game, lobby: this.lobbyPublic() });
    this.fire('start', { s: R.clone(this.game) });
    this.armClock();
    this.pump();
    this.startResync();
  },

  /** Host, after the game: everyone back to the lobby. */
  backToLobby() {
    if (!this.isHost || !this.lobby) return;
    if (!this.online) {
      this.fire('leftRoom', {});
      return;
    }
    // players who dropped out during the game lose their seat now
    this.lobby.seats = this.lobby.seats.map((s) => (s.kind === 'human' && s.id !== Net.id && !Net.peers.has(s.id) ? { kind: 'open' } : s));
    this.lobby.started = false;
    this.game = null;
    this.stopClock();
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
    const host = seats.find((s) => s.id === Net.id);
    Rooms.setAd({
      code: this.lobby.code,
      name: this.lobby.name,
      host: host?.name || '?',
      n: seats.filter((s) => s.kind === 'human').length,
      max: seats.filter((s) => s.kind === 'human' || s.kind === 'open').length,
      bots: seats.filter((s) => s.kind === 'bot').length,
      locked: !!this.lobby.ph,
      started: !!this.lobby.started,
    });
  },

  // ============================================================ online: joining
  /** Join a room. Resolves with null on success, else an error text. */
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
        Net.send('hello', { name: this.me.name, avatar: this.me.avatar, ph });
        setTimeout(ask, 1000);
      };
      ask();
    });
    if (!answer || !answer.ok) {
      Net.leave();
      this.mode = null;
      if (!answer) return 'Der Raum antwortet nicht (vielleicht gibt es ihn nicht mehr).';
      return { pw: 'Falsches Passwort.', full: 'Der Tisch ist voll.', started: 'Das Spiel läuft schon.' }[answer.denied] || 'Beitritt abgelehnt.';
    }
    this.hostId = answer.from;
    this.lobby = answer.lobby;
    this.bindNet();
    if (answer.s) {
      // back into a running game (after a dropped connection)
      this.game = answer.s;
      this.fire('start', { s: R.clone(this.game) });
    } else this.fire('lobby', this.lobby);
    return null;
  },

  /** Client: sit somewhere else / change name or figure. */
  pickSeat(i) {
    if (!this.lobby || this.lobby.started) return;
    if (this.isHost) this.hostPick(Net.id, i);
    else Net.send('pick', { seat: i }, this.hostId);
  },
  setMe(name, avatar) {
    this.me = { name, avatar };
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
    if (AVATARS.includes(me.avatar)) s.avatar = me.avatar;
    this.lobbyChanged();
  },

  // ============================================================ messages
  bindNet() {
    for (const off of this._offs) off();
    this._offs = [
      Net.on('hello', (d, from) => this.isHost && this.onHello(d, from)),
      Net.on('pick', (d, from) => this.isHost && this.hostPick(from, d.seat | 0)),
      Net.on('me', (d, from) => this.isHost && this.hostMe(from, d)),
      Net.on('act', (d, from) => this.isHost && this.onAct(d, from)),
      Net.on('lobby', (d, from) => {
        if (from !== this.hostId) return;
        const wasStarted = !!this.game;
        this.lobby = d;
        if (!d.started && wasStarted) {
          this.game = null;
          this._deadline = 0;
        }
        this.fire('lobby', d);
      }),
      Net.on('start', (d, from) => {
        if (from !== this.hostId) return;
        this.lobby = d.lobby;
        this.game = d.s;
        this._deadline = d.s.opts.turnTime ? performance.now() + d.s.opts.turnTime * 1000 : 0;
        this.fire('start', { s: R.clone(d.s) });
      }),
      Net.on('ev', (d, from) => {
        if (from !== this.hostId || !this.game) return;
        if (d.s.seq <= this.game.seq) return;
        this.game = d.s;
        this._deadline = d.tl ? performance.now() + d.tl : 0;
        this.fire('ev', { e: d.e, s: R.clone(d.s) });
      }),
      Net.on('room', (d, from) => {
        // the host's answer to a 'hello' after we reconnected
        if (!d.ok || from !== this.hostId) return;
        if (d.s && this.game && d.s.seq > this.game.seq) {
          this.game = d.s;
          this.fire('ev', { e: null, s: R.clone(d.s) });
        }
      }),
      Net.on('chat', (d, from) => this.fire('chat', { ...d, from })),
      Net.on('emote', (d) => this.fire('emote', d)),
      Net.on('host', (d, from) => {
        // someone took over as host
        this.hostId = from;
        this.isHost = from === Net.id;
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
      // a player whose seat a bot took over comes back
      const i = this.game.seats.findIndex((s) => s.was === from || (s.kind === 'human' && s.id === from));
      if (i >= 0) {
        const s = this.game.seats[i];
        if (s.kind === 'bot') {
          this.game.seats[i] = { kind: 'human', id: from, name: s.was ? name : s.name, avatar: s.avatar };
          this.push({ kind: 'seat', seat: i, back: true });
        }
        Net.send('room', { ok: true, lobby: this.lobbyPublic(), s: this.game }, from);
        return;
      }
      return Net.send('room', { denied: 'started' }, from);
    }
    const seated = L.seats.findIndex((s) => s.kind === 'human' && s.id === from);
    if (seated < 0) {
      if (L.ph && d.ph !== L.ph) return Net.send('room', { denied: 'pw' }, from);
      const free = L.seats.findIndex((s) => s.kind === 'open');
      if (free < 0) return Net.send('room', { denied: 'full' }, from);
      L.seats[free] = { kind: 'human', id: from, name, avatar: AVATARS.includes(d.avatar) ? d.avatar : AVATARS[0] };
      this.fire('toast', `${name} hat sich an den Tisch gesetzt.`);
    }
    Net.send('room', { ok: true, lobby: this.lobbyPublic() }, from);
    this.lobbyChanged();
  },

  onPeerLeave(p) {
    if (!this.online) return;
    if (this.isHost) {
      if (this.game) {
        const i = this.game.seats.findIndex((s) => s.kind === 'human' && s.id === p.id);
        if (i >= 0) {
          const s = this.game.seats[i];
          this.game.seats[i] = { kind: 'bot', name: s.name, avatar: s.avatar, was: s.id };
          this.push({ kind: 'seat', seat: i, left: true });
        }
      } else if (this.lobby) {
        const i = this.lobby.seats.findIndex((s) => s.kind === 'human' && s.id === p.id);
        if (i >= 0) {
          this.fire('toast', `${this.lobby.seats[i].name} hat den Tisch verlassen.`);
          this.lobby.seats[i] = { kind: 'open' };
          this.lobbyChanged();
        }
      }
      return;
    }
    if (p.id === this.hostId) this.migrate(p.id);
  },

  /** The host is gone: the human in the lowest seat who is still here takes over. */
  migrate(goneId) {
    const seats = this.game ? this.game.seats : this.lobby?.seats;
    if (!seats) return;
    const cand = seats.findIndex((s) => s.kind === 'human' && s.id !== goneId && (s.id === Net.id || Net.peers.has(s.id)));
    if (cand < 0) return;
    const newHost = seats[cand].id;
    this.hostId = newHost;
    if (newHost !== Net.id) {
      this.fire('toast', `Der Host ist weg – ${seats[cand].name} übernimmt.`);
      return;
    }
    this.isHost = true;
    Net.send('host', { name: this.me.name });
    this.fire('toast', 'Der Host ist weg – du bist jetzt Host.');
    this.fire('host', {});
    if (this.game) {
      const i = this.game.seats.findIndex((s) => s.kind === 'human' && s.id === goneId);
      if (i >= 0) {
        const s = this.game.seats[i];
        this.game.seats[i] = { kind: 'bot', name: s.name, avatar: s.avatar, was: s.id };
      }
      this.push({ kind: 'seat', seat: i, left: true });
      this.startResync();
    } else {
      const i = this.lobby.seats.findIndex((s) => s.kind === 'human' && s.id === goneId);
      if (i >= 0) this.lobby.seats[i] = { kind: 'open' };
      this.lobbyChanged();
    }
    this.announce();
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
          if (this.game) this.push(null);
        } else Net.send('hello', { name: this.me.name, avatar: this.me.avatar, ph: this.lobby?.ph });
        this.fire('toast', 'Wieder verbunden.');
        return;
      } catch (_) {}
    }
    if (!Net.connected && this.online) {
      this.fire('leftRoom', { reason: 'Die Verbindung ist abgerissen.' });
      this.leave();
    }
  },

  chat(text) {
    text = String(text).trim().slice(0, 140);
    if (!text) return;
    const d = { name: this.me.name, seat: this.mySeat(), text };
    if (this.online) Net.send('chat', d);
    this.fire('chat', { ...d, from: Net.id });
  },
  emote(e) {
    const d = { seat: this.mySeat(), e };
    if (this.online) Net.send('emote', d);
    this.fire('emote', d);
  },

  // ============================================================ playing
  /** This device wants to roll / move. */
  act(a, piece = 0) {
    const st = this.game;
    if (!st || st.phase === 'over' || !this.mine(st.turn)) return;
    if (this.isHost) this.hostAct(st.turn, a, piece);
    else Net.send('act', { a, piece, seq: st.seq }, this.hostId);
  },
  onAct(d, from) {
    const st = this.game;
    if (!st || st.phase === 'over') return;
    const s = st.seats[st.turn];
    if (s.kind !== 'human' || s.id !== from) return;
    this.hostAct(st.turn, d.a, d.piece | 0);
  },
  hostAct(seat, a, piece) {
    const st = this.game;
    if (st.turn !== seat) return;
    let e;
    try {
      if (a === 'roll' && st.phase === 'roll') e = R.applyRoll(st, R.rollDie());
      else if (a === 'move' && st.phase === 'move') e = R.applyMove(st, piece);
      else return;
    } catch (err) {
      return; // an outdated or illegal request
    }
    this.push(e);
  },
  /** Host: publish an event (or just the state, e = null) to everyone, then keep the game going. */
  push(e) {
    const st = this.game;
    st.seq++;
    this.armClock();
    if (this.online) Net.send('ev', { e, s: st, tl: Math.round(this.timeLeft()) });
    this.fire('ev', { e, s: R.clone(st) });
    this.pump();
  },

  /** Host: bots play, and the turn clock runs for humans. */
  async pump() {
    const id = ++this._pumpId;
    const st = this.game;
    if (!st || st.phase === 'over' || !this.isHost) return;
    const seat = st.seats[st.turn];
    if (seat.kind !== 'bot') return;
    await this.whenIdle();
    await sleep(st.phase === 'roll' ? 550 : 650);
    await this.whenIdle();
    if (id !== this._pumpId || this.game !== st || !this.isHost || st.phase === 'over') return;
    if (st.seats[st.turn].kind !== 'bot') return;
    if (st.phase === 'roll') this.hostAct(st.turn, 'roll');
    else this.hostAct(st.turn, 'move', chooseMove(st, st.turn, st.dice));
  },

  armClock() {
    clearTimeout(this._timer);
    this._deadline = 0;
    const st = this.game;
    if (!st || !this.online || !st.opts.turnTime || st.phase === 'over') return;
    if (st.seats[st.turn].kind !== 'human') return;
    const ms = st.opts.turnTime * 1000;
    this._deadline = performance.now() + ms;
    if (!this.isHost) return;
    const seq = st.seq;
    this._timer = setTimeout(() => {
      if (!this.isHost || this.game !== st || st.seq !== seq) return;
      // time's up: play this step for them
      if (st.phase === 'roll') this.hostAct(st.turn, 'roll');
      else if (st.phase === 'move') this.hostAct(st.turn, 'move', chooseMove(st, st.turn, st.dice));
    }, ms + 400);
  },
  stopClock() {
    clearTimeout(this._timer);
    this._deadline = 0;
  },
  startResync() {
    clearInterval(this._resync);
    if (!this.online) return;
    this._resync = setInterval(() => {
      if (this.isHost && this.game && Net.connected) Net.send('ev', { e: null, s: this.game, tl: Math.round(this.timeLeft()) });
    }, RESYNC_EVERY);
  },

  leave() {
    if (this.online) {
      if (this.isHost) Rooms.stopAd();
      Net.leave();
    }
    for (const off of this._offs) off();
    this._offs = [];
    clearInterval(this._resync);
    this.stopClock();
    this._pumpId++;
    this.mode = null;
    this.isHost = false;
    this.hostId = null;
    this.lobby = null;
    this.game = null;
  },
};
