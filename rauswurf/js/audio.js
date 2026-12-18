// All sounds are synthesized with WebAudio (no sound files): dice clatter, wooden hops, the "bonk"
// of a capture, chimes for the goal and a little fanfare for the winner.
let ctx = null, master = null, noiseBuf = null;
let volume = parseFloat(localStorage.getItem('rw.vol') ?? '0.7');

function ensure() {
  if (ctx) return ctx.state === 'running' || ctx.resume();
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return false;
  ctx = new AC();
  master = ctx.createGain();
  master.gain.value = volume;
  master.connect(ctx.destination);
  noiseBuf = ctx.createBuffer(1, ctx.sampleRate * 0.5, ctx.sampleRate);
  const d = noiseBuf.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  return true;
}
// browsers only allow audio after a user gesture
for (const ev of ['pointerdown', 'keydown', 'touchstart']) window.addEventListener(ev, () => ensure(), { passive: true });

export const getVolume = () => volume;
export function setVolume(v) {
  volume = v;
  localStorage.setItem('rw.vol', String(v));
  if (master) master.gain.value = v;
}

function tone(freq, t0, dur, { type = 'sine', gain = 0.3, to = null, attack = 0.005 } = {}) {
  const o = ctx.createOscillator();
  const g = ctx.createGain();
  o.type = type;
  o.frequency.setValueAtTime(freq, t0);
  if (to) o.frequency.exponentialRampToValueAtTime(to, t0 + dur);
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(gain, t0 + attack);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g).connect(master);
  o.start(t0);
  o.stop(t0 + dur + 0.02);
}
function noise(t0, dur, { freq = 2000, q = 1, gain = 0.3, type = 'bandpass' } = {}) {
  const s = ctx.createBufferSource();
  s.buffer = noiseBuf;
  const f = ctx.createBiquadFilter();
  f.type = type;
  f.frequency.value = freq;
  f.Q.value = q;
  const g = ctx.createGain();
  g.gain.setValueAtTime(gain, t0);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  s.connect(f).connect(g).connect(master);
  s.start(t0, Math.random() * 0.3);
  s.stop(t0 + dur + 0.02);
}
const knock = (t, f = 1, g = 0.35) => {
  noise(t, 0.05, { freq: 2600 * f, q: 3, gain: g });
  tone(420 * f, t, 0.07, { type: 'triangle', gain: g * 0.6, to: 260 * f });
};

const S = {
  click() {
    tone(880, ctx.currentTime, 0.06, { type: 'triangle', gain: 0.12, to: 660 });
  },
  shake() {
    const t = ctx.currentTime;
    for (let i = 0; i < 6; i++) noise(t + i * 0.045 + Math.random() * 0.02, 0.04, { freq: 3500 + Math.random() * 1500, q: 4, gain: 0.12 });
  },
  /** the die hitting the board: `bounces` knocks getting softer */
  roll(bounces = 4) {
    const t = ctx.currentTime;
    let dt = 0;
    for (let i = 0; i < bounces; i++) {
      knock(t + dt, 0.9 + Math.random() * 0.3, 0.38 * Math.pow(0.62, i));
      dt += 0.16 * Math.pow(0.75, i) + Math.random() * 0.03;
    }
  },
  hop(i = 0) {
    knock(ctx.currentTime, 1.25 + (i % 2) * 0.08, 0.18);
  },
  land() {
    knock(ctx.currentTime, 0.85, 0.3);
  },
  exit() {
    const t = ctx.currentTime;
    tone(330, t, 0.25, { type: 'triangle', gain: 0.18, to: 990 });
    noise(t, 0.25, { freq: 1200, q: 0.7, gain: 0.08 });
  },
  capture() {
    const t = ctx.currentTime;
    tone(220, t, 0.35, { type: 'sine', gain: 0.5, to: 70 });
    tone(330, t, 0.12, { type: 'square', gain: 0.08, to: 110 });
    noise(t, 0.15, { freq: 800, q: 1.5, gain: 0.25 });
    tone(880, t + 0.15, 0.45, { type: 'sine', gain: 0.15, to: 220 });
  },
  goal() {
    const t = ctx.currentTime;
    [784, 988, 1175, 1568].forEach((f, i) => tone(f, t + i * 0.07, 0.4, { type: 'sine', gain: 0.16 }));
  },
  six() {
    const t = ctx.currentTime;
    tone(1046, t, 0.18, { type: 'triangle', gain: 0.14 });
    tone(1568, t + 0.08, 0.3, { type: 'triangle', gain: 0.12 });
  },
  turn() {
    const t = ctx.currentTime;
    tone(660, t, 0.3, { type: 'sine', gain: 0.18 });
    tone(990, t + 0.12, 0.45, { type: 'sine', gain: 0.16 });
  },
  nope() {
    const t = ctx.currentTime;
    tone(300, t, 0.15, { type: 'triangle', gain: 0.15, to: 200 });
    tone(220, t + 0.14, 0.25, { type: 'triangle', gain: 0.15, to: 140 });
  },
  win() {
    const t = ctx.currentTime;
    const notes = [523, 659, 784, 1046, 784, 1046, 1318];
    const len = [0.14, 0.14, 0.14, 0.3, 0.12, 0.14, 0.7];
    let dt = 0;
    notes.forEach((f, i) => {
      tone(f, t + dt, len[i] + 0.1, { type: 'triangle', gain: 0.2 });
      tone(f / 2, t + dt, len[i] + 0.1, { type: 'sine', gain: 0.12 });
      dt += len[i];
    });
  },
  chat() {
    tone(1200, ctx.currentTime, 0.08, { type: 'sine', gain: 0.08 });
  },
};

export function sfx(name, ...args) {
  if (!ensure() || !ctx || ctx.state !== 'running' || volume <= 0) return;
  try {
    S[name]?.(...args);
  } catch (_) {}
}
