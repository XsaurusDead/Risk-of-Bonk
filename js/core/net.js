// Online co-op transport: Supabase Realtime broadcast channels (the project that also hosts the
// online leaderboard; see js/config/online.js). No game server: every client joins the channel of a
// room code and messages are relayed to everyone else in the room. The player who created the room
// is the host (it runs the world: enemies, bosses, stages); see js/game/coop.js for the game side.
//
// Wire format: one broadcast event 'm' with { f: sender id, t: message type, d: data, to?: id }.
import { ONLINE } from '../config/online.js';

const HEARTBEAT = 25000; // Phoenix channel keep-alive
const PEER_TIMEOUT = 20000; // a peer we haven't heard from for this long has left (loading a stage can take a while)
const KEEPALIVE = 2000; // 'ka' while connected, independent of the game loop
export const MAX_PLAYERS = 4;
const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

const rid = () => Math.random().toString(36).slice(2, 10);

export const Net = {
  ws: null,
  room: null, // room code ("K7QF")
  id: rid(), // this browser's player id (new per page load)
  isHost: false,
  hostId: null,
  connected: false,
  peers: new Map(), // id -> { id, name, char, costume, last, ... } (everyone but us)
  handlers: new Map(), // message type -> [fn(data, from)]
  ref: 1,
  _hb: 0,
  _watch: 0,
  _queue: [],

  get active() {
    return !!this.room && this.connected;
  },
  /** Players in the room, us included (host first). */
  count() {
    return this.peers.size + 1;
  },

  on(type, fn) {
    if (!this.handlers.has(type)) this.handlers.set(type, []);
    this.handlers.get(type).push(fn);
    return () => this.handlers.set(type, this.handlers.get(type).filter((f) => f !== fn));
  },
  emit(type, data, from) {
    for (const fn of this.handlers.get(type) || []) {
      try {
        fn(data, from);
      } catch (err) {
        console.error('[net]', type, err);
      }
    }
  },

  /** A new room as its host. Resolves with the room code. */
  async create(info) {
    let code = '';
    for (let i = 0; i < 4; i++) code += CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)];
    this.leave(true);
    this.isHost = true;
    this.hostId = this.id;
    await this.connect(code, info);
    return code;
  },

  /** Join a friend's room by its code. Resolves true once the host answered. */
  async join(code, info) {
    this.leave(true);
    this.isHost = false;
    this.hostId = null;
    await this.connect(code.toUpperCase().replace(/[^A-Z0-9]/g, ''), info);
    // ask who's there; the host answers with the room state
    return new Promise((res) => {
      const t0 = performance.now();
      const off = this.on('room', (d, from) => {
        if (!d.host) return;
        this.hostId = from;
        off();
        res(true);
      });
      const ask = () => {
        if (this.hostId) return;
        if (performance.now() - t0 > 6000) {
          off();
          res(false);
          return;
        }
        this.send('hello', this.info);
        setTimeout(ask, 900);
      };
      ask();
    });
  },

  connect(code, info) {
    this.room = code;
    this.info = { ...info };
    const url = ONLINE.url.replace(/^http/, 'ws') + '/realtime/v1/websocket?apikey=' + encodeURIComponent(ONLINE.key) + '&vsn=1.0.0';
    return new Promise((resolve, reject) => {
      let done = false;
      const ws = new WebSocket(url);
      this.ws = ws;
      const topic = 'realtime:rob-' + code;
      this.topic = topic;
      ws.onopen = () => {
        ws.send(JSON.stringify({ topic, event: 'phx_join', payload: { config: { broadcast: { self: false, ack: false }, presence: { key: '' } } }, ref: String(this.ref++) }));
      };
      ws.onmessage = (ev) => {
        let m;
        try {
          m = JSON.parse(ev.data);
        } catch (_) {
          return;
        }
        if (m.event === 'phx_reply' && !done) {
          done = true;
          if (m.payload?.status !== 'ok') {
            reject(new Error('join refused'));
            return;
          }
          this.connected = true;
          for (const q of this._queue.splice(0)) ws.send(q);
          resolve();
          return;
        }
        if (m.event === 'broadcast' && m.payload?.event === 'm') this.receive(m.payload.payload);
      };
      ws.onclose = () => {
        const was = this.connected;
        this.connected = false;
        if (!done) {
          done = true;
          reject(new Error('connection closed'));
        }
        if (was && this.ws === ws) this.emit('disconnect', {});
      };
      ws.onerror = () => {};
      clearInterval(this._hb);
      this._hb = setInterval(() => {
        if (ws.readyState === 1) ws.send(JSON.stringify({ topic: 'phoenix', event: 'heartbeat', payload: {}, ref: String(this.ref++) }));
      }, HEARTBEAT);
      clearInterval(this._watch);
      this._watch = setInterval(() => {
        this.checkPeers();
        if ((this._ka = (this._ka || 0) + 1000) >= KEEPALIVE) {
          this._ka = 0;
          if (this.connected) this.send('ka', 0);
        }
      }, 1000);
      setTimeout(() => {
        if (!done) {
          done = true;
          reject(new Error('timeout'));
        }
      }, 8000);
    });
  },

  receive(msg) {
    if (!msg || msg.f === this.id) return;
    if (msg.to && msg.to !== this.id) return;
    const from = msg.f;
    let p = this.peers.get(from);
    if (!p && msg.t !== 'bye') {
      p = { id: from, last: 0 };
      this.peers.set(from, p);
      this.emit('peerJoin', p);
    }
    if (p) p.last = performance.now();
    if (msg.t === 'hello' || msg.t === 'info') Object.assign(p, msg.d);
    if (msg.t === 'bye') {
      if (p) {
        this.peers.delete(from);
        this.emit('peerLeave', p);
      }
      return;
    }
    this.emit(msg.t, msg.d, from);
  },

  checkPeers() {
    const now = performance.now();
    for (const [id, p] of this.peers) {
      if (now - p.last > PEER_TIMEOUT) {
        this.peers.delete(id);
        this.emit('peerLeave', p);
      }
    }
  },

  /** Broadcast to the room (or to one player with `to`). Dropped silently while offline. */
  send(type, data, to = null) {
    if (!this.ws) return;
    const msg = JSON.stringify({
      topic: this.topic, event: 'broadcast', ref: String(this.ref++),
      payload: { type: 'broadcast', event: 'm', payload: to ? { f: this.id, t: type, d: data, to } : { f: this.id, t: type, d: data } },
    });
    if (this.connected && this.ws.readyState === 1) this.ws.send(msg);
    else if (this.ws.readyState === 0 && this._queue.length < 20) this._queue.push(msg);
  },

  /** Update what others see of us in the lobby (name, survivor, skin, ready). */
  setInfo(info) {
    Object.assign(this.info, info);
    this.send('info', this.info);
  },

  leave(quiet = false) {
    if (this.ws) {
      if (!quiet) this.send('bye', {});
      const ws = this.ws;
      this.ws = null;
      setTimeout(() => ws.close(), 100);
    }
    clearInterval(this._hb);
    clearInterval(this._watch);
    this.connected = false;
    this.room = null;
    this.peers.clear();
    this.isHost = false;
    this.hostId = null;
    this._queue.length = 0;
  },
};
