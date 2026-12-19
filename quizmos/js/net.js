// Online transport: Supabase Realtime broadcast channels (the same public Supabase project as the other
// games in this repo, see config.js). There is no game server: every player joins the channel of a room
// code and each message is relayed to everyone else in the room. One player is the host and runs the rules
// (js/session.js); if the host leaves, the next player takes over.
//
// Wire format: one broadcast event 'm' with { f: sender id, t: message type, d: data, to?: id }.
import { ONLINE } from './config.js';

const HEARTBEAT = 25000; // Phoenix channel keep-alive
const PEER_TIMEOUT = 25000; // not heard from a peer for this long → it has left (a real exit sends 'bye' at once)
const KEEPALIVE = 3000;
const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const PREFIX = 'realtime:quizmos-';

const rid = () => Math.random().toString(36).slice(2, 10);
const wsUrl = () => ONLINE.url.replace(/^http/, 'ws') + '/realtime/v1/websocket?apikey=' + encodeURIComponent(ONLINE.key) + '&vsn=1.0.0';

export const newRoomCode = () => {
  let c = '';
  for (let i = 0; i < 5; i++) c += CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)];
  return c;
};

export const Net = {
  ws: null,
  room: null,
  id: rid(), // this browser tab's player id (new per page load)
  connected: false,
  peers: new Map(), // id -> { id, last }
  handlers: new Map(),
  ref: 1,
  _timers: [],
  _queue: [],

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

  /** Join a room's channel. Resolves once the channel is joined. */
  connect(code) {
    this.leave(true);
    this.room = code;
    const topic = PREFIX + code;
    this.topic = topic;
    return new Promise((resolve, reject) => {
      let done = false;
      const ws = new WebSocket(wsUrl());
      this.ws = ws;
      ws.onopen = () => ws.send(JSON.stringify({ topic, event: 'phx_join', payload: { config: { broadcast: { self: false, ack: false } } }, ref: String(this.ref++) }));
      ws.onmessage = (ev) => {
        let m;
        try {
          m = JSON.parse(ev.data);
        } catch (_) {
          return;
        }
        if (m.event === 'phx_reply' && m.topic === topic && !done) {
          done = true;
          if (m.payload?.status !== 'ok') return reject(new Error('join refused'));
          this.connected = true;
          for (const q of this._queue.splice(0)) ws.send(q);
          resolve();
          return;
        }
        if (m.event === 'broadcast' && m.payload?.event === 'm') this.receive(m.payload.payload);
      };
      ws.onclose = () => {
        const was = this.connected && this.ws === ws;
        if (this.ws === ws) this.connected = false;
        if (!done) {
          done = true;
          reject(new Error('connection closed'));
        }
        if (was) this.emit('disconnect', {});
      };
      ws.onerror = () => {};
      this.clearTimers();
      this._timers.push(
        setInterval(() => {
          if (ws.readyState === 1) ws.send(JSON.stringify({ topic: 'phoenix', event: 'heartbeat', payload: {}, ref: String(this.ref++) }));
        }, HEARTBEAT),
        setInterval(() => {
          if (this.connected) this.send('ka', 0);
          this.checkPeers();
        }, KEEPALIVE),
      );
      setTimeout(() => {
        if (!done) {
          done = true;
          reject(new Error('timeout'));
        }
      }, 9000);
    });
  },

  receive(msg) {
    if (!msg || msg.f === this.id) return;
    if (msg.to && msg.to !== this.id) return;
    const from = msg.f;
    let p = this.peers.get(from);
    if (msg.t === 'bye') {
      if (p) {
        this.peers.delete(from);
        this.emit('peerLeave', p);
      }
      return;
    }
    if (!p) {
      p = { id: from, last: 0 };
      this.peers.set(from, p);
      this.emit('peerJoin', p);
    }
    p.last = performance.now();
    if (msg.t !== 'ka') this.emit(msg.t, msg.d, from);
  },

  checkPeers() {
    const now = performance.now();
    // this tab itself was frozen (background tab, phone app switch, long load): nobody else is to blame,
    // give everyone a fresh start instead of declaring them all gone
    const stalled = this._lastCheck && now - this._lastCheck > KEEPALIVE * 3;
    this._lastCheck = now;
    if (stalled) {
      for (const p of this.peers.values()) p.last = now;
      return;
    }
    for (const [id, p] of this.peers) {
      if (now - p.last > PEER_TIMEOUT) {
        this.peers.delete(id);
        this.emit('peerLeave', p);
      }
    }
  },

  /** Broadcast to the room (or to one player with `to`). */
  send(type, data, to = null) {
    if (!this.ws) return;
    const payload = { f: this.id, t: type, d: data };
    if (to) payload.to = to;
    const msg = JSON.stringify({ topic: this.topic, event: 'broadcast', ref: String(this.ref++), payload: { type: 'broadcast', event: 'm', payload } });
    if (this.connected && this.ws.readyState === 1) this.ws.send(msg);
    else if (this.ws.readyState === 0 && this._queue.length < 30) this._queue.push(msg);
  },

  clearTimers() {
    for (const t of this._timers) clearInterval(t);
    this._timers.length = 0;
  },

  leave(quiet = false) {
    if (this.ws) {
      if (!quiet) this.send('bye', {});
      const ws = this.ws;
      this.ws = null;
      setTimeout(() => ws.close(), 150);
    }
    this.clearTimers();
    this.connected = false;
    this.room = null;
    this.peers.clear();
    this._queue.length = 0;
  },
};

// ------------------------------------------------------------------ room directory
// Hosts announce their room every 2 s on one shared channel; the lobby browser lists what it heard
// in the last few seconds.
const DIR_TOPIC = PREFIX + 'rooms';
const AD_EVERY = 2000, AD_TTL = 7000;

export const Rooms = {
  ws: null,
  rooms: new Map(), // code -> { code, name, host, n, max, locked, started, t }
  listeners: new Set(),
  ad: null,
  ref: 1,
  _timers: [],
  status: 'off', // 'off' | 'connecting' | 'on' | 'error'

  open() {
    if (this.ws && this.ws.readyState <= 1) return;
    this.status = 'connecting';
    const ws = new WebSocket(wsUrl());
    this.ws = ws;
    ws.onopen = () => ws.send(JSON.stringify({ topic: DIR_TOPIC, event: 'phx_join', payload: { config: { broadcast: { self: false, ack: false } } }, ref: String(this.ref++) }));
    ws.onmessage = (ev) => {
      let m;
      try {
        m = JSON.parse(ev.data);
      } catch (_) {
        return;
      }
      if (m.event === 'phx_reply' && m.topic === DIR_TOPIC && this.status !== 'on') {
        this.status = m.payload?.status === 'ok' ? 'on' : 'error';
        this.changed();
        this.announce();
        this.send('who', {});
      }
      if (m.event !== 'broadcast') return;
      const p = m.payload?.payload;
      const e = m.payload?.event;
      if (e === 'ad' && p?.code) {
        this.rooms.set(p.code, { ...p, t: performance.now() });
        this.changed();
      } else if (e === 'gone' && p?.code) {
        if (this.rooms.delete(p.code)) this.changed();
      } else if (e === 'who') this.announce();
    };
    ws.onclose = () => {
      if (this.ws === ws) {
        this.ws = null;
        this.status = 'error';
        this.changed();
        // come back after a moment (network hiccup / tab asleep)
        setTimeout(() => {
          if (!this.ws && (this.listeners.size || this.ad)) this.open();
        }, 3000);
      }
    };
    ws.onerror = () => {};
    for (const t of this._timers) clearInterval(t);
    this._timers = [
      setInterval(() => {
        this.announce();
        if (ws.readyState === 1) ws.send(JSON.stringify({ topic: 'phoenix', event: 'heartbeat', payload: {}, ref: String(this.ref++) }));
      }, AD_EVERY),
      setInterval(() => {
        const now = performance.now();
        let ch = false;
        for (const [k, r] of this.rooms) if (now - r.t > AD_TTL) ch = this.rooms.delete(k) || ch;
        if (ch) this.changed();
      }, 1000),
    ];
  },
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
    if (this.ws?.readyState === 1) this.ws.send(JSON.stringify({ topic: DIR_TOPIC, event: 'broadcast', ref: String(this.ref++), payload: { type: 'broadcast', event, payload } }));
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

/** SHA-256 of a room's password, salted with its code: the password itself never goes over the wire. */
export async function passHash(code, pw) {
  if (!pw) return null;
  const data = new TextEncoder().encode('quizmos|' + code + '|' + pw);
  const buf = await crypto.subtle.digest('SHA-256', data);
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
