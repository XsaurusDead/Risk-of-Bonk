// Quick-time events: a big circular prompt in the centre of the screen.
//   press: press the action once before the ring runs out
//   mash:  press it `target` times (default 8) within `duration`
//   hold:  hold it for `target` seconds total (default 1.2); progress drains slowly on release
// Polling happens in update(dt, input) with input.pressed(action) / input.down(action).
// Touch: the prompt itself is tappable. A tap counts as a press of the action
// (and holding the finger on it counts as "down"), handled internally; opts.onTap(action)
// is additionally called on each tap if given (e.g. for haptics or network sync).

const GLYPHS = {
  kbm: {
    interact: { main: 'E' },
    jump: { main: 'Space', wide: true },
    ability: { main: 'Q', alt: 'RMB' },
    dash: { main: 'Shift', wide: true },
  },
  pad: {
    interact: { main: 'X', alt: '□', cls: 'st-pad-x' },
    jump: { main: 'A', alt: '✕', cls: 'st-pad-a' },
    ability: { main: 'Y', alt: '△', cls: 'st-pad-y' },
    dash: { main: 'B', alt: '○', cls: 'st-pad-b' },
  },
  touch: {
    interact: { main: 'Use', wide: true },
    jump: { main: 'Jump', wide: true },
    ability: { main: 'Ability', wide: true },
    dash: { main: 'Dash', wide: true },
  },
};
const DEFAULT_LABEL = { press: 'Press', mash: 'Mash!', hold: 'Hold' };
const RESULT_TIME = 0.6;  // seconds the success/fail flash stays visible

const SVG_NS = 'http://www.w3.org/2000/svg';
const R_MAIN = 44, R_TIMER = 52, R_PARTNER = 20;
const circ = (r) => 2 * Math.PI * r;

function el(tag, cls, parent) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (parent) parent.appendChild(e);
  return e;
}
function ring(svg, r, cls) {
  const c = document.createElementNS(SVG_NS, 'circle');
  c.setAttribute('cx', '60'); c.setAttribute('cy', '60'); c.setAttribute('r', String(r));
  c.setAttribute('class', cls);
  c.style.strokeDasharray = String(circ(r));
  svg.appendChild(c);
  return c;
}
function setRing(c, r, k) {
  c.style.strokeDashoffset = String(circ(r) * (1 - Math.max(0, Math.min(1, k))));
}

export class QTE {
  constructor(root) {
    this.wrap = el('div', 'st-qte', root);
    this.prompt = el('div', 'st-qte-prompt', this.wrap);
    const svg = document.createElementNS(SVG_NS, 'svg');
    svg.setAttribute('viewBox', '0 0 120 120');
    svg.setAttribute('class', 'st-qte-svg');
    this.prompt.appendChild(svg);
    ring(svg, R_MAIN, 'st-ring-bg');
    this.timerRing = ring(svg, R_TIMER, 'st-ring-timer');
    this.progRing = ring(svg, R_MAIN, 'st-ring-prog');
    this.glyph = el('div', 'st-qte-glyph', this.prompt);
    this.glyphMain = el('span', 'st-glyph-main', this.glyph);
    this.glyphAlt = el('span', 'st-glyph-alt', this.glyph);
    this.label = el('div', 'st-qte-label', this.wrap);

    // partner's progress (synced by the lead over the network)
    this.partner = el('div', 'st-qte-partner', this.wrap);
    const psvg = document.createElementNS(SVG_NS, 'svg');
    psvg.setAttribute('viewBox', '0 0 120 120');
    this.partner.appendChild(psvg);
    ring(psvg, R_PARTNER + 20, 'st-ring-bg');
    this.partnerRing = ring(psvg, R_PARTNER + 20, 'st-ring-partner');
    this.partnerLabel = el('span', 'st-partner-name', this.partner);

    this.waiting = el('div', 'st-waiting', root);

    this.device = 'kbm';
    this.cur = null;
    this._resultT = 0;
    this._taps = 0;          // taps since last update (none lost at low frame rates)
    this._tapDown = false;

    const down = (e) => {
      if (!this.cur) return;
      e.preventDefault();
      this._taps++; this._tapDown = true;
      try { this.cur.opts.onTap && this.cur.opts.onTap(this.cur.opts.action); } catch (err) { console.error(err); }
    };
    const up = () => { this._tapDown = false; };
    this.prompt.addEventListener('pointerdown', down);
    this.prompt.addEventListener('pointerup', up);
    this.prompt.addEventListener('pointercancel', up);
    this.prompt.addEventListener('pointerleave', up);
    this.prompt.addEventListener('contextmenu', (e) => e.preventDefault());
  }

  get active() { return !!this.cur; }

  setDevice(d) {
    this.device = GLYPHS[d] ? d : 'kbm';
    this.wrap.dataset.device = this.device;
    if (this.cur) this._renderGlyph(this.cur.opts.action);
  }

  /** @returns {Promise<boolean>} true on success. A running QTE is cancelled (false). */
  run(opts) {
    if (this.cur) this.cancel();
    const o = { type: 'press', action: 'interact', duration: 2, ...opts };
    if (o.target === undefined) o.target = o.type === 'mash' ? 8 : o.type === 'hold' ? 1.2 : 1;
    return new Promise((resolve) => {
      this.cur = { opts: o, t: 0, progress: 0, resolve };
      this._taps = 0; this._tapDown = false;
      this._resultT = 0;
      this._renderGlyph(o.action);
      this.label.textContent = o.label || DEFAULT_LABEL[o.type] || '';
      this.wrap.dataset.type = o.type;
      this.wrap.classList.remove('st-success', 'st-fail');
      this.wrap.classList.add('st-show');
      this.prompt.classList.remove('st-hit');
      setRing(this.timerRing, R_TIMER, 1);
      setRing(this.progRing, R_MAIN, 0);
    });
  }

  cancel() {
    if (!this.cur) return;
    const c = this.cur;
    this.cur = null;
    this.wrap.classList.remove('st-show');
    c.resolve(false);
  }

  update(dt, input) {
    if (this._resultT > 0) {
      this._resultT -= dt;
      if (this._resultT <= 0) this.wrap.classList.remove('st-show', 'st-success', 'st-fail');
    }
    const c = this.cur;
    if (!c) { this._taps = 0; return; }
    const o = c.opts;
    const presses = this._taps + (input && input.pressed && input.pressed(o.action) ? 1 : 0);
    const isDown = this._tapDown || !!(input && input.down && input.down(o.action));
    this._taps = 0;
    c.t += dt;

    if (o.type === 'press') {
      if (presses > 0) return this._end(true);
    } else if (o.type === 'mash') {
      if (presses > 0) { c.progress += presses; this._bump(); }
      setRing(this.progRing, R_MAIN, c.progress / o.target);
      if (c.progress >= o.target) return this._end(true);
    } else if (o.type === 'hold') {
      c.progress = Math.max(0, c.progress + (isDown ? dt : -dt * 0.5));
      this.prompt.classList.toggle('st-holding', isDown);
      setRing(this.progRing, R_MAIN, c.progress / o.target);
      if (c.progress >= o.target) return this._end(true);
    }
    setRing(this.timerRing, R_TIMER, 1 - c.t / o.duration);
    if (c.t >= o.duration) this._end(false);
  }

  /** Partner's progress 0..1 as a small second ring; null hides it. */
  setPartnerProgress(p, name = '') {
    const show = p !== null && p !== undefined;
    this.partner.classList.toggle('st-show', show);
    if (show) setRing(this.partnerRing, R_PARTNER + 20, p);
    this.partnerLabel.textContent = name;
  }

  showWaiting(text) {
    this.waiting.textContent = text;
    this.waiting.classList.add('st-show');
  }
  hideWaiting() { this.waiting.classList.remove('st-show'); }

  // ---- internals ----

  _end(ok) {
    const c = this.cur;
    this.cur = null;
    this.prompt.classList.remove('st-holding');
    if (ok) setRing(this.progRing, R_MAIN, 1);
    this.wrap.classList.add(ok ? 'st-success' : 'st-fail');
    this._resultT = RESULT_TIME;
    c.resolve(ok);
  }

  _bump() {
    this.prompt.classList.remove('st-hit'); void this.prompt.offsetWidth;
    this.prompt.classList.add('st-hit');
  }

  _renderGlyph(action) {
    const g = (GLYPHS[this.device] || GLYPHS.kbm)[action] || { main: action, wide: true };
    this.glyphMain.textContent = g.main;
    this.glyphAlt.textContent = g.alt || '';
    this.glyph.className = 'st-qte-glyph' + (g.wide ? ' st-wide' : '') + (g.cls ? ' ' + g.cls : '');
  }
}
