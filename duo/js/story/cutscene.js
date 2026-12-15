// Cutscene: runs a scripted list of steps (camera tweens, dialogue, actor moves,
// fades). All timing is driven by update(dt), so pausing the game pauses the scene.
import * as THREE from 'three';

export const EASE = {
  linear: (k) => k,
  in: (k) => k * k,
  out: (k) => 1 - (1 - k) * (1 - k),
  inOut: (k) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2),
  sine: (k) => 0.5 - 0.5 * Math.cos(Math.PI * k),
};
const easeFn = (e) => (typeof e === 'function' ? e : EASE[e] || EASE.inOut);

const DEG = Math.PI / 180;
const _v = new THREE.Vector3();
const _dir = new THREE.Vector3();

function el(tag, cls, parent) {
  const e = document.createElement(tag);
  e.className = cls;
  parent.appendChild(e);
  return e;
}

// Shortest signed angle from a to b.
function angleDelta(a, b) {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  if (d < -Math.PI) d += Math.PI * 2;
  return d;
}

export class Cutscene {
  constructor(ctx) {
    this.ctx = ctx;
    this.camera = ctx.camera;
    this.dialogue = ctx.dialogue;
    this.actors = ctx.actors || {};
    const root = this.root = ctx.letterbox || ctx.root;

    this.fadeEl = el('div', 'st-fade', root);
    this.barTop = el('div', 'st-letterbox st-top', root);
    this.barBot = el('div', 'st-letterbox st-bottom', root);
    this.hint = el('div', 'st-skip', root);
    this.hint.innerHTML = '<span class="st-skip-ring"></span><span class="st-skip-text"></span>';
    this.hintText = this.hint.querySelector('.st-skip-text');
    this.setSkipHint('Hold to skip');

    this.active = false;
    this.skipping = false;
    this._timers = new Set();   // { t, dur, tick(k), resolve }
    this._chain = Promise.resolve();
    this._fade = 0;             // current fade opacity
    this._lookTarget = new THREE.Vector3();
  }

  /** Change the hint label, e.g. 'Hold E to skip' / 'Hold ✕ to skip'. */
  setSkipHint(text) { this.hintText.textContent = text; }

  /** Fill the hint ring (0..1) while the skip button is held. */
  skipProgress(p) {
    const k = Math.max(0, Math.min(1, p || 0));
    this.hint.style.setProperty('--st-p', k.toFixed(3));
    this.hint.classList.toggle('st-holding', k > 0);
  }

  /** Plays a script; calls made while another one plays are queued. */
  play(script) {
    const run = this._chain.then(() => this._play(script));
    this._chain = run.catch(() => {});
    return run;
  }

  skip() {
    if (!this.active || this.skipping) return;
    this.skipping = true;
    if (this.dialogue) this.dialogue.clear();
    this._flushTimers();
  }

  update(dt) {
    for (const t of [...this._timers]) {
      t.t += dt;
      const k = t.dur > 0 ? Math.min(1, t.t / t.dur) : 1;
      t.tick && t.tick(k);
      if (k >= 1) { this._timers.delete(t); t.resolve(); }
    }
  }

  /** Full-screen black fade usable outside cutscenes too: 'out' = to black. */
  fade(dir, dur = 0.6) { return this._runStep({ fade: dir, dur }); }

  // ---- internals ----

  async _play(script) {
    this.active = true;
    this.skipping = false;
    this.skipProgress(0);
    this._lookTarget.copy(this._currentLook());
    this.root.classList.add('st-cutscene'); // hook for hiding the HUD
    this.barTop.classList.add('st-in'); this.barBot.classList.add('st-in');
    this.hint.classList.add('st-in');
    try { this.ctx.onStart && this.ctx.onStart(); } catch (e) { console.error(e); }
    try {
      await this._runSteps(script || []);
    } catch (e) {
      console.error('Cutscene step failed:', e);
    } finally {
      this._flushTimers();
      for (const a of Object.values(this.actors)) if (a) a.userData.cutsceneMoving = false;
      this.active = false;
      this.skipping = false;
      this.barTop.classList.remove('st-in'); this.barBot.classList.remove('st-in');
      this.hint.classList.remove('st-in');
      this.root.classList.remove('st-cutscene');
      this.skipProgress(0);
      try { this.ctx.onEnd && this.ctx.onEnd(); } catch (e) { console.error(e); }
    }
  }

  async _runSteps(steps) {
    for (const step of steps) await this._runStep(step);
  }

  _runStep(s) {
    if (!s) return Promise.resolve();
    if (s.parallel) return Promise.all(s.parallel.map((c) => this._runStep(c)));
    if (s.steps) return this._runSteps(s.steps);
    if (s.cam) return this._cam(s.cam);
    if (s.say) {
      if (this.skipping || !this.dialogue) return Promise.resolve();
      const [speaker, text] = s.say;
      return this.dialogue.say(speaker, text, { audio: s.audio, duration: s.duration });
    }
    if (s.bark) {
      if (!this.skipping && this.dialogue) this.dialogue.bark(s.bark[0], s.bark[1], s.bark[2]);
      return Promise.resolve();
    }
    if (s.move) return this._move(s.move);
    if (s.face) return this._face(s.face);
    if (s.wait !== undefined) return this._tween(s.wait);
    if (s.call) {
      if (this.skipping && s.skippable) return Promise.resolve();
      return Promise.resolve(s.call(this));
    }
    if (s.fade) return this._fadeStep(s.fade, s.dur ?? 0.6);
    console.warn('Cutscene: unknown step', s);
    return Promise.resolve();
  }

  // Timer that calls tick(k) with k in 0..1; instant while skipping.
  _tween(dur, tick) {
    if (this.skipping || !(dur > 0)) { tick && tick(1); return Promise.resolve(); }
    return new Promise((resolve) => this._timers.add({ t: 0, dur, tick, resolve }));
  }

  _flushTimers() {
    for (const t of [...this._timers]) { t.tick && t.tick(1); t.resolve(); }
    this._timers.clear();
  }

  _actor(name) {
    const a = typeof name === 'string' ? this.actors[name] : name;
    if (!a) console.warn('Cutscene: missing actor', name);
    return a;
  }

  _currentLook() {
    this.camera.getWorldDirection(_dir);
    return _v.copy(this.camera.position).addScaledVector(_dir, 5);
  }

  _cam(c) {
    const cam = this.camera;
    const ease = easeFn(c.ease);
    const dur = c.dur ?? 0;
    if (c.orbit !== undefined) {
      // Orbit around an actor (or a point) with angles in degrees (0 = +Z side).
      const centerOf = () => {
        if (Array.isArray(c.orbit)) return _v.fromArray(c.orbit);
        const a = this._actor(c.orbit);
        return a ? a.getWorldPosition(_v) : _v.set(0, 0, 0);
      };
      const r = c.radius ?? 3, h = c.height ?? 1.6, lookH = c.lookHeight ?? 1.0;
      const a0 = (c.angleFrom ?? 0) * DEG, a1 = (c.angleTo ?? 90) * DEG;
      return this._tween(dur, (k) => {
        const a = a0 + (a1 - a0) * ease(k);
        const ctr = centerOf();
        cam.position.set(ctr.x + Math.sin(a) * r, ctr.y + h, ctr.z + Math.cos(a) * r);
        this._lookTarget.set(ctr.x, ctr.y + lookH, ctr.z);
        cam.lookAt(this._lookTarget);
      });
    }
    const p0 = cam.position.clone();
    const l0 = this._currentLook().clone();
    const p1 = c.pos ? new THREE.Vector3().fromArray(c.pos) : p0.clone();
    const l1 = c.look ? new THREE.Vector3().fromArray(c.look) : l0.clone();
    if (c.look === undefined && !c.pos) return Promise.resolve();
    return this._tween(dur, (k) => {
      const e = ease(k);
      cam.position.lerpVectors(p0, p1, e);
      this._lookTarget.lerpVectors(l0, l1, e);
      cam.lookAt(this._lookTarget);
    });
  }

  _move(m) {
    const a = this._actor(m.actor);
    if (!a) return Promise.resolve();
    const from = a.position.clone();
    const to = m.to.length === 2
      ? new THREE.Vector3(m.to[0], from.y, m.to[1])
      : new THREE.Vector3().fromArray(m.to);
    const ease = easeFn(m.ease || 'sine');
    const dur = m.dur ?? 1;
    const yaw0 = a.rotation.y;
    const yaw1 = Math.atan2(to.x - from.x, to.z - from.z); // models face +Z
    const turn = m.face && from.distanceToSquared(to) > 1e-4;
    const turnK = Math.min(1, 0.25 / Math.max(dur, 0.01));    // turn within ~0.25 s
    a.userData.cutsceneMoving = true;
    return this._tween(dur, (k) => {
      a.position.lerpVectors(from, to, ease(k));
      if (turn) a.rotation.y = yaw0 + angleDelta(yaw0, yaw1) * EASE.out(Math.min(1, k / turnK));
      if (k >= 1) a.userData.cutsceneMoving = false;
    });
  }

  _face(f) {
    const a = this._actor(f.actor);
    if (!a) return Promise.resolve();
    let tx, tz;
    if (Array.isArray(f.target)) [tx, tz] = f.target.length === 3 ? [f.target[0], f.target[2]] : f.target;
    else {
      const b = this._actor(f.target);
      if (!b) return Promise.resolve();
      tx = b.position.x; tz = b.position.z;
    }
    const yaw0 = a.rotation.y;
    const d = angleDelta(yaw0, Math.atan2(tx - a.position.x, tz - a.position.z));
    return this._tween(f.dur ?? 0.3, (k) => { a.rotation.y = yaw0 + d * EASE.out(k); });
  }

  _fadeStep(dir, dur) {
    const from = this._fade, to = dir === 'out' ? 1 : 0;
    this.fadeEl.style.display = 'block';
    return this._tween(dur, (k) => {
      this._fade = from + (to - from) * k;
      this.fadeEl.style.opacity = this._fade.toFixed(3);
      if (k >= 1 && this._fade === 0) this.fadeEl.style.display = 'none';
    });
  }
}
