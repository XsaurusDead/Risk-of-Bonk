// Online transport for two players: Supabase Realtime broadcast channels (the same project that hosts
// Risk of Bonk's co-op; see ../../js/config/online.js). There is no game server: both players join the
// channel of a room code and every message is relayed to the other one.
//
// Authority model (kept simple on purpose):
//   - each player simulates and owns their OWN character and sends its state ~12x a second;
//   - shared level state (doors, revealed bridges, broken walls, checkpoints...) is a set of "flags"
//     that either player may set; flags only ever go forward, so both sides end up agreeing;
//   - the host owns the shared clock (moving platforms, hazards) and story progress (cutscenes, level).
//
// Wire format: one broadcast event 'm' with { f: sender id, t: type, d: data }.
import { ONLINE } from './config.js';

const HEARTBEAT = 25000; // Phoenix keep-alive
const PEER_TIMEOUT = 15000; // the partner is gone if we haven't heard from them for this long
const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const rid = () => Math.random().toString(36).slice(2, 10);

export const Net = {
  ws: null,
  room: null,
  id: rid(),
  isHost: false,
  connected: false,
  partner: null, // { id, last, ...info } once the other player said hello
  handlers: new Map(),
  ref: 1,
  clockOffset: 0, // hostTime - ourTime (ms); 0 on the host
  _timers: [],
  _queue: [],

  get online() {
    return !!this.room && this.connected;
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

  /** Shared clock in seconds (the host's performance.now). Drives everything both screens must agree on. */
  time() {
    return (performance.now() + this.clockOffset) / 1000;
  },

  async create(info) {
    let code = '';
    for (let i = 0; i < 4; i++) code += CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)];
    this.leave(true);
    this.isHost = true;
    await this.connect(code, info);
    return code;
  },

  /** Join by code. Resolves with the host's 'welcome' data, { full: true }, or null if nobody answered. */
  async join(code, info) {
    this.leave(true);
    this.isHost = false;
    await this.connect(code.toUpperCase().replace(/[^A-Z0-9]/g, ''), info);
    return new Promise((res) => {
      const t0 = performance.now();
      let done = false;
      const off = this.on('welcome', (d) => {
        done = true;
        off();
        res(d);
      });
      const ask = () => {
        if (done) return;
        if (performance.now() - t0 > 7000) {
          off();
          res(null);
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
      this.topic = 'realtime:duo-' + code;
      ws.onopen = () => {
        ws.send(JSON.stringify({ topic: this.topic, event: 'phx_join', payload: { config: { broadcast: { self: false, ack: false } } }, ref: String(this.ref++) }));
      };
      ws.onmessage = (ev) => {
        let m;
        try {
          m = JSON.parse(ev.data);
        } catch (_) {
          return;
        }
        if (m.event === 'phx_reply' && !done && m.topic === this.topic) {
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
        const was = this.connected;
        if (this.ws === ws) this.connected = false;
        if (!done) {
          done = true;
          reject(new Error('connection closed'));
        }
        if (was && this.ws === ws) this.emit('disconnect', {});
      };
      ws.onerror = () => {};
      this._clearTimers();
      this._timers.push(
        setInterval(() => {
          if (ws.readyState === 1) ws.send(JSON.stringify({ topic: 'phoenix', event: 'heartbeat', payload: {}, ref: String(this.ref++) }));
        }, HEARTBEAT),
        setInterval(() => {
          if (!this.connected) return;
          this.send('ka', 0);
          if (!this.isHost && this.partner) this.send('ping', { t: performance.now() });
          if (this.partner && performance.now() - this.partner.last > PEER_TIMEOUT) {
            const p = this.partner;
            this.partner = null;
            this.emit('partnerLeave', p);
          }
        }, 1500),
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
    const from = msg.f;
    if (msg.t === 'hello' && this.isHost) {
      // a second player: let them in unless someone else already is
      if (this.partner && this.partner.id !== from) {
        this.send('welcome', { full: true }, from);
        return;
      }
    }
    if (msg.to && msg.to !== this.id) return;
    if (!this.partner || this.partner.id !== from) {
      if (msg.t === 'bye') return;
      if (this.partner && this.partner.id !== from) return; // a third browser: ignore
      this.partner = { id: from, last: 0 };
      this.emit('partnerJoin', this.partner);
    }
    this.partner.last = performance.now();
    if (msg.t === 'hello' || msg.t === 'info') Object.assign(this.partner, msg.d);
    if (msg.t === 'bye') {
      const p = this.partner;
      this.partner = null;
      this.emit('partnerLeave', p);
      return;
    }
    // clock sync: the guest measures the round trip and adopts the host's clock
    if (msg.t === 'ping' && this.isHost) {
      this.send('pong', { t: msg.d.t, h: performance.now() }, from);
      return;
    }
    if (msg.t === 'pong' && !this.isHost) {
      const now = performance.now();
      const rtt = now - msg.d.t;
      const off = msg.d.h + rtt / 2 - now;
      // first sample is taken as is, later ones smoothed (and big jumps accepted quickly)
      this.clockOffset = this._synced && Math.abs(off - this.clockOffset) < 250 ? this.clockOffset * 0.8 + off * 0.2 : off;
      this._synced = true;
      this.rtt = rtt;
      return;
    }
    this.emit(msg.t, msg.d, from);
  },

  send(type, data, to = null) {
    if (!this.ws) return;
    const payload = { f: this.id, t: type, d: data };
    if (to) payload.to = to;
    const msg = JSON.stringify({ topic: this.topic, event: 'broadcast', ref: String(this.ref++), payload: { type: 'broadcast', event: 'm', payload } });
    if (this.connected && this.ws.readyState === 1) this.ws.send(msg);
    else if (this.ws.readyState === 0 && this._queue.length < 30) this._queue.push(msg);
  },

  setInfo(info) {
    Object.assign(this.info, info);
    this.send('info', this.info);
  },

  _clearTimers() {
    for (const t of this._timers) clearInterval(t);
    this._timers.length = 0;
  },

  leave(quiet = false) {
    if (this.ws) {
      if (!quiet) this.send('bye', {});
      const ws = this.ws;
      this.ws = null;
      setTimeout(() => ws.close(), 100);
    }
    this._clearTimers();
    this.connected = false;
    this.room = null;
    this.partner = null;
    this.isHost = false;
    this.clockOffset = 0;
    this._synced = false;
    this._queue.length = 0;
  },
};
