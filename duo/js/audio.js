// Sound: short effects (duo/assets/sfx, picked from the 400 Sounds Pack / 96 Extra SFX already in the repo)
// and ORIGINAL music made right here with WebAudio — a music-box theme for "the reel of us", played
// over soft pads, a bass and (in the livelier chapters) a light beat. Each chapter has its own mood:
// key, tempo, scale and instruments; the theme stays the same, so it feels like one film.
//
//   Audio.unlock()            call on the first click/tap (browsers start audio only after a gesture)
//   Audio.sfx('jump', {vol, rate, pan})
//   Audio.music('subway')     crossfade to a chapter's mood ('menu', 'house', …, or null for silence)
//   Audio.setVolume('music'|'sfx', 0..1)  (saved)

const SFX = ['step1', 'step2', 'step3', 'step4', 'jump', 'jump2', 'dash', 'land', 'bonk', 'break', 'push', 'pickup', 'place', 'lever', 'door', 'checkpoint', 'photo', 'notice', 'bounce', 'zip', 'wrong', 'unlock', 'pop', 'success', 'fail', 'complete', 'click', 'defeat', 'hurt', 'fizz', 'page', 'stomp'];
const BASE = new URL('../assets/sfx/', import.meta.url);
const VOL_KEY = 'reel-of-us-volume';

// moods: root (MIDI), scale, bpm, progression (scale degrees), instruments
const MAJOR = [0, 2, 4, 5, 7, 9, 11];
const MINOR = [0, 2, 3, 5, 7, 8, 10];
const DORIAN = [0, 2, 3, 5, 7, 9, 10];
const MOODS = {
  menu: { root: 62, scale: MAJOR, bpm: 72, prog: [0, 5, 3, 4], box: 1, pad: 0.8, bass: 0.4, beat: 0 },
  house: { root: 60, scale: MAJOR, bpm: 66, prog: [0, 3, 5, 4], box: 1, pad: 0.9, bass: 0.5, beat: 0, warm: 1 },
  subway: { root: 65, scale: MAJOR, bpm: 104, prog: [0, 4, 5, 3], box: 0.8, pad: 0.5, bass: 0.8, beat: 0.7, bright: 1 },
  zoo: { root: 67, scale: MAJOR, bpm: 98, prog: [0, 3, 4, 0], box: 0.9, pad: 0.6, bass: 0.7, beat: 0.6, bright: 1 },
  park: { root: 64, scale: MAJOR, bpm: 118, prog: [0, 5, 3, 4], box: 0.8, pad: 0.5, bass: 0.9, beat: 0.9, bright: 1 },
  academy: { root: 62, scale: DORIAN, bpm: 76, prog: [0, 6, 3, 4], box: 1, pad: 1, bass: 0.6, beat: 0.2, warm: 1 },
  apartment: { root: 63, scale: MAJOR, bpm: 92, prog: [0, 5, 1, 4], box: 0.9, pad: 0.7, bass: 0.7, beat: 0.5, warm: 1 },
  pc: { root: 61, scale: DORIAN, bpm: 112, prog: [0, 6, 5, 4], box: 0.6, pad: 0.6, bass: 1, beat: 1, chip: 1 },
  concert: { root: 57, scale: MINOR, bpm: 132, prog: [0, 5, 6, 4], box: 0.5, pad: 0.6, bass: 1, beat: 1 },
  graveyard: { root: 57, scale: MINOR, bpm: 70, prog: [0, 5, 3, 4], box: 1, pad: 1, bass: 0.6, beat: 0.15, eerie: 1 },
  snowglobe: { root: 66, scale: MAJOR, bpm: 84, prog: [0, 3, 4, 5], box: 1, pad: 0.8, bass: 0.5, beat: 0.3, bells: 1 },
  beach: { root: 64, scale: MAJOR, bpm: 88, prog: [0, 4, 3, 4], box: 0.8, pad: 0.7, bass: 0.7, beat: 0.5, warm: 1 },
  blueprint: { root: 60, scale: MAJOR, bpm: 80, prog: [0, 4, 5, 3], box: 1, pad: 1, bass: 0.7, beat: 0.4, warm: 1 },
  test: { root: 62, scale: MAJOR, bpm: 96, prog: [0, 4, 5, 3], box: 0.8, pad: 0.6, bass: 0.7, beat: 0.5 },
};
// the reel's theme, in scale steps (two bars of 8 eighths; null = rest)
const THEME = [4, null, 2, 3, 4, null, 7, 6, 4, null, 2, 1, 2, null, null, null, 4, null, 2, 3, 4, null, 7, 8, 9, 8, 7, 6, 7, null, null, null];

export const Audio = {
  ctx: null,
  buffers: new Map(),
  vol: { music: 0.5, sfx: 0.8, ...JSON.parse(localStorage.getItem(VOL_KEY) || '{}') },
  mood: null,

  unlock() {
    if (this.ctx) {
      if (this.ctx.state === 'suspended') this.ctx.resume();
      return;
    }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    this.master = this.ctx.createGain();
    this.master.connect(this.ctx.destination);
    this.sfxGain = this.ctx.createGain();
    this.sfxGain.gain.value = this.vol.sfx;
    this.sfxGain.connect(this.master);
    this.musicGain = this.ctx.createGain();
    this.musicGain.gain.value = this.vol.music * 0.55;
    // a little room: a short feedback delay makes the music box sing
    const delay = this.ctx.createDelay(1);
    delay.delayTime.value = 0.28;
    const fb = this.ctx.createGain();
    fb.gain.value = 0.28;
    const wet = this.ctx.createGain();
    wet.gain.value = 0.35;
    this.musicBus = this.ctx.createGain();
    this.musicBus.connect(this.musicGain);
    this.musicBus.connect(delay);
    delay.connect(fb);
    fb.connect(delay);
    delay.connect(wet);
    wet.connect(this.musicGain);
    this.musicGain.connect(this.master);
    for (const n of SFX) this.load(n);
    this.timer = setInterval(() => this.schedule(), 60);
    if (this.pendingMood !== undefined) this.music(this.pendingMood);
  },

  load(name) {
    if (this.buffers.has(name)) return;
    this.buffers.set(name, null);
    fetch(new URL(name + '.mp3', BASE))
      .then((r) => r.arrayBuffer())
      .then((a) => this.ctx.decodeAudioData(a))
      .then((b) => this.buffers.set(name, b))
      .catch(() => {});
  },

  /** Play a sound effect. opts: { vol, rate, pan, vary } */
  sfx(name, o = {}) {
    if (!this.ctx || this.vol.sfx <= 0) return;
    const b = this.buffers.get(name);
    if (!b) return;
    const s = this.ctx.createBufferSource();
    s.buffer = b;
    const vary = o.vary ?? 0.06;
    s.playbackRate.value = (o.rate ?? 1) * (1 + (Math.random() - 0.5) * 2 * vary);
    const g = this.ctx.createGain();
    g.gain.value = o.vol ?? 1;
    let node = g;
    if (o.pan && this.ctx.createStereoPanner) {
      const p = this.ctx.createStereoPanner();
      p.pan.value = Math.max(-1, Math.min(1, o.pan));
      g.connect(p);
      node = p;
    }
    s.connect(g);
    node.connect(this.sfxGain);
    s.start();
  },

  setVolume(kind, v) {
    this.vol[kind] = v;
    localStorage.setItem(VOL_KEY, JSON.stringify(this.vol));
    if (!this.ctx) return;
    if (kind === 'sfx') this.sfxGain.gain.setTargetAtTime(v, this.ctx.currentTime, 0.05);
    else this.musicGain.gain.setTargetAtTime(v * 0.55, this.ctx.currentTime, 0.2);
  },

  // ------------------------------------------------------------------ the music
  /** Switch the mood (crossfade over a bar). id = chapter id, 'menu', or null. */
  music(id) {
    if (!this.ctx) {
      this.pendingMood = id;
      return;
    }
    const m = id ? MOODS[id] || MOODS.test : null;
    if (m === this.mood) return;
    this.mood = m;
    this.nextT = Math.max(this.nextT || 0, this.ctx.currentTime + 0.1);
    this.step = 0;
    this.fadeIn = 0;
  },
  /** Duck the music while a cutscene talks, a little. */
  duck(on) {
    if (!this.ctx) return;
    this.musicBus.gain.setTargetAtTime(on ? 0.55 : 1, this.ctx.currentTime, 0.4);
  },

  schedule() {
    const c = this.ctx, m = this.mood;
    if (!c || !m || c.state !== 'running') return;
    const eighth = 60 / m.bpm / 2;
    while (this.nextT < c.currentTime + 0.25) {
      this.playStep(m, this.step, this.nextT, eighth);
      this.nextT += eighth;
      this.step++;
    }
  },

  note(m, degree, octave = 0) {
    const s = m.scale;
    const o = Math.floor(degree / s.length);
    const d = ((degree % s.length) + s.length) % s.length;
    return m.root + s[d] + 12 * (o + octave);
  },
  hz: (midi) => 440 * Math.pow(2, (midi - 69) / 12),

  playStep(m, step, t, eighth) {
    const bar = Math.floor(step / 8);
    const inBar = step % 8;
    const chord = m.prog[bar % m.prog.length];
    const fade = Math.min(1, (this.fadeIn = (this.fadeIn || 0) + 0.04));
    // pad: a new chord each bar
    if (inBar === 0 && m.pad) for (const k of [0, 2, 4]) this.pad(this.hz(this.note(m, chord + k, -1)), t, eighth * 8, 0.05 * m.pad * fade, m);
    // bass on beats 1 and 3 (and a walk-up in the lively ones)
    if (m.bass && (inBar === 0 || inBar === 4 || (m.beat > 0.6 && inBar === 7))) this.bass(this.hz(this.note(m, chord + (inBar === 7 ? 4 : 0), -2)), t, eighth * (inBar === 7 ? 1 : 3), 0.16 * m.bass * fade);
    // the theme on the music box: every other phrase, the second time an octave up with variations
    const phrase = Math.floor(bar / 4);
    const deg = THEME[(bar % 4) * 8 + inBar];
    if (m.box && deg !== null && deg !== undefined && phrase % 3 !== 2) {
      const vary = phrase % 2 === 1 && inBar % 4 === 2 ? 1 : 0;
      this.box(this.hz(this.note(m, deg + vary, phrase % 2)), t, 0.11 * m.box * fade, m);
    } else if (m.box && phrase % 3 === 2 && inBar % 2 === 0) {
      // a gentle arpeggio between theme statements
      this.box(this.hz(this.note(m, chord + [0, 2, 4, 7][(inBar / 2) % 4], 1)), t, 0.06 * m.box * fade, m);
    }
    // light beat
    if (m.beat) {
      if (inBar % 4 === 0) this.kick(t, 0.22 * m.beat * fade);
      if (inBar % 4 === 2) this.hat(t, 0.05 * m.beat * fade, m.beat > 0.8 ? 0.09 : 0.05);
      if (m.beat > 0.5 && inBar % 2 === 1) this.hat(t, 0.025 * m.beat * fade, 0.03);
    }
  },

  env(g, t, a, peak, d) {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, peak), t + a);
    g.gain.exponentialRampToValueAtTime(0.0001, t + a + d);
  },
  box(f, t, v, m) {
    const c = this.ctx;
    for (const [mult, amp, dec] of [[1, 1, 1.6], [2.01, 0.35, 0.7], [m.bells ? 3.98 : 3, m.bells ? 0.3 : 0.12, 0.35]]) {
      const o = c.createOscillator();
      o.type = m.chip && mult === 1 ? 'square' : 'sine';
      o.frequency.value = f * mult;
      const g = c.createGain();
      this.env(g, t, 0.004, v * amp * (m.chip && mult === 1 ? 0.35 : 1), dec);
      o.connect(g);
      g.connect(this.musicBus);
      o.start(t);
      o.stop(t + dec + 0.05);
    }
  },
  pad(f, t, dur, v, m) {
    const c = this.ctx;
    const lp = c.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = m.eerie ? 700 : m.warm ? 1100 : 1600;
    const g = c.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(v, t + dur * 0.3);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur * 1.05);
    for (const det of m.eerie ? [-14, 9] : [-6, 6]) {
      const o = c.createOscillator();
      o.type = 'triangle';
      o.frequency.value = f;
      o.detune.value = det;
      o.connect(lp);
      o.start(t);
      o.stop(t + dur * 1.1);
    }
    lp.connect(g);
    g.connect(this.musicBus);
  },
  bass(f, t, dur, v) {
    const c = this.ctx;
    const o = c.createOscillator();
    o.type = 'sine';
    o.frequency.value = f;
    const g = c.createGain();
    this.env(g, t, 0.01, v, dur);
    o.connect(g);
    g.connect(this.musicBus);
    o.start(t);
    o.stop(t + dur + 0.1);
  },
  kick(t, v) {
    const c = this.ctx;
    const o = c.createOscillator();
    o.frequency.setValueAtTime(120, t);
    o.frequency.exponentialRampToValueAtTime(45, t + 0.12);
    const g = c.createGain();
    this.env(g, t, 0.003, v, 0.2);
    o.connect(g);
    g.connect(this.musicGain);
    o.start(t);
    o.stop(t + 0.3);
  },
  hat(t, v, dur) {
    const c = this.ctx;
    if (!this.noise) {
      const b = c.createBuffer(1, c.sampleRate * 0.2, c.sampleRate);
      const d = b.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      this.noise = b;
    }
    const s = c.createBufferSource();
    s.buffer = this.noise;
    const hp = c.createBiquadFilter();
    hp.type = 'highpass';
    hp.frequency.value = 7000;
    const g = c.createGain();
    this.env(g, t, 0.002, v, dur);
    s.connect(hp);
    hp.connect(g);
    g.connect(this.musicGain);
    s.start(t);
    s.stop(t + dur + 0.05);
  },
};
