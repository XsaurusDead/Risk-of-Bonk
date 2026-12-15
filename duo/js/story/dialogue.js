// Dialogue: queued subtitle lines with typewriter reveal, floating barks and an
// optional placeholder voice (speechSynthesis). All timing is driven by update(dt)
// so pausing the game pauses dialogue too (recorded audio keeps its own clock).

export const SPEAKERS = {
  nico:     { name: 'Nico',          color: '#6fb7ff' },
  eileen:   { name: 'Eileen',        color: '#c58bff' },
  klopsi:   { name: 'Klopsi',        color: '#ffb347' },
  nanami:   { name: 'Nanami',        color: '#9be36b' },
  both:     { name: 'Nico & Eileen', color: '#e6d3ff' },
  narrator: { name: '',              color: '#e8e2f0' },
};

// Placeholder voice settings per speaker (speechSynthesis pitch 0..2, rate 0.1..10).
const VOICE = {
  nico:     { pitch: 0.95, rate: 1.05 },
  eileen:   { pitch: 1.15, rate: 1.0 },
  klopsi:   { pitch: 1.9,  rate: 1.35 },
  nanami:   { pitch: 0.45, rate: 0.8 },
  both:     { pitch: 1.05, rate: 1.0 },
  narrator: { pitch: 0.9,  rate: 0.95 },
};

const CHARS_PER_SEC = 48;   // typewriter speed
const BARK_TIME = 2.6;      // seconds a bark stays (incl. fade)
const BARK_FADE = 0.4;

const lineDuration = (text) => 0.9 + 0.055 * text.length;
const speakerOf = (id) => SPEAKERS[id] || { name: String(id ?? ''), color: '#e8e2f0' };

function el(tag, cls, parent) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (parent) parent.appendChild(e);
  return e;
}

export class Dialogue {
  constructor(root) {
    this.root = root;
    this.wrap = el('div', 'st-dialogue', root);
    this.barkLines = el('div', 'st-barklines', this.wrap);   // barks without a screen position
    this.box = el('div', 'st-sub', this.wrap);
    this.nameEl = el('div', 'st-sub-name', this.box);
    this.textEl = el('div', 'st-sub-text', this.box);
    this.shownEl = el('span', 'st-shown', this.textEl);
    this.hiddenEl = el('span', 'st-hidden', this.textEl);     // keeps layout stable while typing
    this.bubbleLayer = el('div', 'st-bubbles', root);

    this.queue = [];
    this.current = null;
    this.barks = new Map();   // speaker -> bark record
    this.voiceOn = false;
    this._voice = null;
    this._hideIn = 0;
  }

  get busy() { return !!this.current || this.queue.length > 0; }
  /** Speaker id of the line currently shown (handy for "talking" animations), or null. */
  get speaker() { return this.current ? this.current.speaker : null; }

  say(speaker, text, opts = {}) {
    return new Promise((resolve) => {
      this.queue.push({ speaker, text: String(text), opts, resolve });
      if (!this.current) this._next();
    });
  }

  /** Ends the current line immediately (next queued line starts). */
  skipLine() { if (this.current) this._finish(); }

  bark(speaker, text, getScreenPos) {
    this._removeBark(speaker);
    const sp = speakerOf(speaker);
    const node = el('div', getScreenPos ? 'st-bubble' : 'st-barkline',
      getScreenPos ? this.bubbleLayer : this.barkLines);
    node.style.setProperty('--st-color', sp.color);
    if (sp.name) el('b', 'st-bark-name', node).textContent = sp.name;
    el('span', 'st-bark-text', node).textContent = text;
    const rec = { speaker, node, t: 0, getScreenPos };
    this.barks.set(speaker, rec);
    this._placeBubble(rec);
    requestAnimationFrame(() => node.classList.add('st-in'));
  }

  setVoice(on) {
    this.voiceOn = !!on && this._synth() !== null;
    if (!this.voiceOn) this._cancelSpeech();
    return this.voiceOn;
  }

  update(dt) {
    if (this._hideIn > 0 && (this._hideIn -= dt) <= 0) this.box.classList.remove('st-show');
    const c = this.current;
    if (c) {
      c.t += dt;
      // Reveal text: finish typing by ~75% of the line at the latest.
      const speed = Math.max(CHARS_PER_SEC, c.text.length / Math.max(0.3, c.duration * 0.75));
      const n = Math.min(c.text.length, Math.floor(c.t * speed));
      if (n !== c.shown) { c.shown = n; this._renderText(c); }
      if (c.audioState === 'playing') {
        if (c.t > c.duration + 30) this._finish(); // safety net for a stuck audio element
      } else if (c.speechState === 'speaking' && c.t < c.duration * 2.2) {
        // wait for the synthesized voice (capped)
      } else if (c.t >= c.duration) {
        this._finish();
      }
    }
    for (const rec of [...this.barks.values()]) {
      rec.t += dt;
      if (rec.t > BARK_TIME - BARK_FADE) rec.node.classList.remove('st-in');
      if (rec.t > BARK_TIME) this._removeBark(rec.speaker);
      else this._placeBubble(rec);
    }
  }

  clear() {
    const pending = this.queue.splice(0);
    if (this.current) this._finish(true);
    pending.forEach((l) => l.resolve());
    for (const s of [...this.barks.keys()]) this._removeBark(s);
    this._cancelSpeech();
  }

  // ---- internals ----

  _next() {
    const line = this.queue.shift();
    if (!line) {
      // hide after a short grace period so back-to-back lines don't flicker
      this.current = null;
      this._hideIn = 0.35;
      return;
    }
    this._hideIn = 0;
    const sp = speakerOf(line.speaker);
    const c = this.current = {
      ...line, t: 0, shown: -1,
      duration: line.opts.duration ?? lineDuration(line.text),
      audioState: null, speechState: null,
    };
    this.box.style.setProperty('--st-color', sp.color);
    this.nameEl.textContent = sp.name;
    this.nameEl.style.display = sp.name ? '' : 'none';
    this.box.classList.toggle('st-narrator', line.speaker === 'narrator');
    this._renderText(c);
    this.box.classList.add('st-show');
    // restart pop animation
    this.box.classList.remove('st-pop'); void this.box.offsetWidth; this.box.classList.add('st-pop');

    if (line.opts.audio) this._playAudio(c);
    else if (this.voiceOn) this._speak(c);
  }

  _finish(clearing = false) {
    const c = this.current;
    if (!c) return;
    this.current = null;
    if (c.audio) { try { c.audio.pause(); } catch { /* ignore */ } c.audio = null; }
    if (c.speechState === 'speaking') this._cancelSpeech();
    c.resolve();
    if (clearing) { this._hideIn = 0; this.box.classList.remove('st-show'); }
    else this._next();
  }

  _renderText(c) {
    const n = Math.max(0, c.shown);
    this.shownEl.textContent = c.text.slice(0, n);
    this.hiddenEl.textContent = c.text.slice(n);
  }

  _playAudio(c) {
    let a;
    try { a = new Audio(c.opts.audio); } catch { return this._audioFailed(c); }
    c.audio = a;
    c.audioState = 'playing';
    a.addEventListener('ended', () => { if (this.current === c) this._finish(); });
    a.addEventListener('error', () => this._audioFailed(c));
    const p = a.play();
    if (p && p.catch) p.catch(() => this._audioFailed(c));
  }

  _audioFailed(c) {
    if (this.current !== c || c.audioState === 'failed') return;
    c.audioState = 'failed';
    c.audio = null;
    if (this.voiceOn) this._speak(c); // fall back to text timing (+ placeholder voice)
  }

  _synth() {
    try {
      const s = window.speechSynthesis;
      return s && typeof window.SpeechSynthesisUtterance === 'function' ? s : null;
    } catch { return null; }
  }

  _pickVoice(synth) {
    if (this._voice) return this._voice;
    try {
      const voices = synth.getVoices() || [];
      this._voice = voices.find((v) => /^en[-_](US|GB)/i.test(v.lang) && v.localService)
        || voices.find((v) => /^en/i.test(v.lang)) || null;
    } catch { this._voice = null; }
    return this._voice;
  }

  _speak(c) {
    const synth = this._synth();
    if (!synth) return;
    try {
      synth.cancel();
      const u = new SpeechSynthesisUtterance(c.text);
      const v = VOICE[c.speaker] || VOICE.narrator;
      u.pitch = v.pitch; u.rate = v.rate; u.lang = 'en-US';
      const voice = this._pickVoice(synth);
      if (voice) u.voice = voice;
      const done = () => { if (c.speechState === 'speaking') c.speechState = 'done'; };
      u.onend = done; u.onerror = done;
      c.speechState = 'speaking';
      synth.speak(u);
    } catch { c.speechState = null; }
  }

  _cancelSpeech() {
    const synth = this._synth();
    try { if (synth) synth.cancel(); } catch { /* ignore */ }
  }

  _placeBubble(rec) {
    if (!rec.getScreenPos) return;
    let p = null;
    try { p = rec.getScreenPos(); } catch { p = null; }
    if (!p || p.visible === false) { rec.node.style.visibility = 'hidden'; return; }
    rec.node.style.visibility = '';
    rec.node.style.transform = `translate(${p.x.toFixed(1)}px, ${p.y.toFixed(1)}px) translate(-50%, -100%)`;
  }

  _removeBark(speaker) {
    const rec = this.barks.get(speaker);
    if (!rec) return;
    rec.node.remove();
    this.barks.delete(speaker);
  }
}
