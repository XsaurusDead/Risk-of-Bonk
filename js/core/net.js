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

  /**
   * Join a room by its code. `hello` goes along with our info (e.g. the password hash). Resolves
   * with the host's answer ({ host, players, … } or { denied }) or null if nobody answered.
   */
  async join(code, info, hello = {}) {
    this.leave(true);
    this.isHost = false;
    this.hostId = null;
    await this.connect(code.toUpperCase().replace(/[^A-Z0-9]/g, ''), info);
    // ask who's there; the host answers with the room state
    return new Promise((res) => {
      const t0 = performance.now();
      let answered = false;
      const off = this.on('room', (d, from) => {
        if (!d.host) return;
        answered = true;
        if (!d.denied && !d.full && !d.started) this.hostId = from;
        off();
        res(d);
      });
      const ask = () => {
        if (answered) return;
        if (performance.now() - t0 > 6000) {
          off();
          res(null);
          return;
        }
        this.send('hello', { ...this.info, ...hello });
        setTimeout(ask, 900);
      };
      ask();
    });
  },

  /**
   * Enter a room whose host is already known (ranked matches: the matchmaker decided who hosts).
   * No lobby handshake; the players greet each other with their own messages.
   */
  async enter(code, info, hostId) {
    this.leave(true);
    this.isHost = hostId === this.id;
    this.hostId = hostId;
    await this.connect(code, info);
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

// ------------------------------------------------------------------ room directory
// Hosts announce their room every 2 s on one shared channel ('ad': name, host, players, locked,
// started); the co-op screen lists what it heard in the last few seconds.
const DIR_TOPIC = 'realtime:rob-rooms';
const AD_EVERY = 2000, AD_TTL = 7000;

export const Rooms = {
  ws: null,
  rooms: new Map(), // code -> { code, name, host, n, max, locked, started, t }
  listeners: new Set(),
  ad: null,
  _adT: 0,
  _pruneT: 0,
  ref: 1,

  /** Start listening (and announcing, if we host). Safe to call repeatedly. */
  open() {
    if (this.ws && this.ws.readyState <= 1) return;
    const url = ONLINE.url.replace(/^http/, 'ws') + '/realtime/v1/websocket?apikey=' + encodeURIComponent(ONLINE.key) + '&vsn=1.0.0';
    const ws = new WebSocket(url);
    this.ws = ws;
    ws.onopen = () => ws.send(JSON.stringify({ topic: DIR_TOPIC, event: 'phx_join', payload: { config: { broadcast: { self: false, ack: false } } }, ref: String(this.ref++) }));
    ws.onmessage = (ev) => {
      let m;
      try {
        m = JSON.parse(ev.data);
      } catch (_) {
        return;
      }
      if (m.event === 'phx_reply' && m.topic === DIR_TOPIC) this.announce();
      if (m.event !== 'broadcast') return;
      const p = m.payload?.payload;
      if (m.payload?.event === 'ad' && p?.code) {
        this.rooms.set(p.code, { ...p, t: performance.now() });
        this.changed();
      } else if (m.payload?.event === 'gone' && p?.code) {
        if (this.rooms.delete(p.code)) this.changed();
      }
    };
    ws.onclose = () => {
      if (this.ws === ws) this.ws = null;
    };
    clearInterval(this._adT);
    this._adT = setInterval(() => {
      this.announce();
      if (ws.readyState === 1) ws.send(JSON.stringify({ topic: 'phoenix', event: 'heartbeat', payload: {}, ref: String(this.ref++) }));
    }, AD_EVERY);
    clearInterval(this._pruneT);
    this._pruneT = setInterval(() => {
      const now = performance.now();
      let ch = false;
      for (const [k, r] of this.rooms) if (now - r.t > AD_TTL) ch = this.rooms.delete(k) || ch;
      if (ch) this.changed();
    }, 1000);
  },
  close() {
    this.stopAd();
    clearInterval(this._adT);
    clearInterval(this._pruneT);
    const ws = this.ws;
    this.ws = null;
    if (ws) setTimeout(() => ws.close(), 150);
    this.rooms.clear();
  },
  /** Host: announce (and keep announcing) our room. */
  setAd(ad) {
    this.ad = ad;
    this.open();
    this.announce();
  },
  stopAd() {
    if (this.ad && this.ws?.readyState === 1) this.send('gone', { code: this.ad.code });
    this.ad = null;
  },
  announce() {
    if (this.ad && this.ws?.readyState === 1) this.send('ad', this.ad);
  },
  send(event, payload) {
    this.ws.send(JSON.stringify({ topic: DIR_TOPIC, event: 'broadcast', ref: String(this.ref++), payload: { type: 'broadcast', event, payload } }));
  },
  list() {
    return [...this.rooms.values()].sort((a, b) => (a.started ? 1 : 0) - (b.started ? 1 : 0) || b.n - a.n || a.name.localeCompare(b.name));
  },
  onChange(fn) {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  },
  changed() {
    for (const fn of this.listeners) fn();
  },
};

/** SHA-256 of a room's password (salted with its code): the password itself never goes over the wire. */
export async function roomPassHash(code, pw) {
  if (!pw) return null;
  const data = new TextEncoder().encode('rob|' + code + '|' + pw);
  const buf = await crypto.subtle.digest('SHA-256', data);
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
