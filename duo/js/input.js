// One input layer for keyboard + mouse, gamepads and touch. The game only ever asks:
//   Input.move      {x, y}   stick / WASD (y = forward)
//   Input.look      {x, y}   camera delta this frame (radians-ish, already scaled)
//   Input.down(a)   held     Input.pressed(a)   went down this frame
// Actions: 'jump', 'ability', 'interact', 'dash', 'skip', 'pause'.

const KEYS = {
  jump: ['Space'],
  ability: ['KeyQ'],
  interact: ['KeyE', 'KeyF'],
  dash: ['ShiftLeft', 'ShiftRight'],
  skip: ['Enter', 'KeyE'],
  pause: ['Escape', 'KeyP'],
};
// standard gamepad mapping
const PAD = { jump: [0], dash: [1], interact: [2], ability: [3, 6, 7], skip: [2, 0], pause: [9] };

export const Input = {
  device: 'kbm', // 'kbm' | 'pad' | 'touch' — last used, decides the button glyphs
  move: { x: 0, y: 0 },
  look: { x: 0, y: 0 },
  keys: new Set(),
  _down: new Set(),
  _prev: new Set(),
  _taps: new Set(), // touch buttons pressed since the last frame (so a quick tap is never lost)
  mouse: { dx: 0, dy: 0, rmb: false },
  touch: { stick: null, look: null, lookDx: 0, lookDy: 0, buttons: new Map() },
  sens: 1,
  enabled: true,
  listeners: new Set(),

  init(canvas) {
    this.canvas = canvas;
    addEventListener('keydown', (e) => {
      if (e.target && /INPUT|TEXTAREA/.test(e.target.tagName)) return;
      this.keys.add(e.code);
      this.setDevice('kbm');
      if (e.code === 'Space' || e.code === 'Tab' || e.code.startsWith('Arrow')) e.preventDefault();
    });
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('blur', () => this.keys.clear());
    canvas.addEventListener('mousedown', (e) => {
      this.setDevice('kbm');
      if (e.button === 2) this.mouse.rmb = true;
      if (this.wantLock && document.pointerLockElement !== canvas) canvas.requestPointerLock?.()?.catch?.(() => {});
    });
    addEventListener('mouseup', (e) => {
      if (e.button === 2) this.mouse.rmb = false;
    });
    canvas.addEventListener('contextmenu', (e) => e.preventDefault());
    addEventListener('mousemove', (e) => {
      if (document.pointerLockElement === canvas) {
        this.mouse.dx += e.movementX;
        this.mouse.dy += e.movementY;
      }
    });
    addEventListener('gamepadconnected', () => this.setDevice('pad'));
    this.initTouch();
    if (matchMedia('(pointer: coarse)').matches) this.setDevice('touch');
  },

  setDevice(d) {
    if (this.device === d) return;
    this.device = d;
    document.body.dataset.device = d;
    for (const fn of this.listeners) fn(d);
  },
  onDevice(fn) {
    this.listeners.add(fn);
  },

  /** Lock the mouse to the canvas while playing on PC (the first click grabs it). */
  setPointerLock(on) {
    this.wantLock = on;
    if (!on && document.pointerLockElement) document.exitPointerLock();
  },

  // ------------------------------------------------------------ touch
  initTouch() {
    const ui = document.getElementById('touch');
    if (!ui) return;
    this.touchUi = ui;
    const stickEl = ui.querySelector('.stick');
    const knob = ui.querySelector('.knob');
    const T = this.touch;
    const R = 56; // stick radius in px

    // left half of the screen: floating joystick; right half: drag to look
    ui.addEventListener('touchstart', (e) => {
      this.setDevice('touch');
      for (const t of e.changedTouches) {
        const btn = t.target.closest?.('[data-act]');
        if (btn) {
          T.buttons.set(t.identifier, btn.dataset.act);
          this._taps.add(btn.dataset.act);
          btn.classList.add('on');
          continue;
        }
        if (t.clientX < innerWidth * 0.42 && !T.stick) {
          T.stick = { id: t.identifier, x0: t.clientX, y0: t.clientY, x: 0, y: 0 };
          stickEl.style.left = t.clientX + 'px';
          stickEl.style.top = t.clientY + 'px';
          stickEl.classList.add('on');
        } else if (!T.look) {
          T.look = { id: t.identifier, x: t.clientX, y: t.clientY };
        }
      }
      e.preventDefault();
    }, { passive: false });
    ui.addEventListener('touchmove', (e) => {
      for (const t of e.changedTouches) {
        if (T.stick && t.identifier === T.stick.id) {
          let dx = t.clientX - T.stick.x0, dy = t.clientY - T.stick.y0;
          const l = Math.hypot(dx, dy);
          if (l > R) {
            dx *= R / l;
            dy *= R / l;
          }
          T.stick.x = dx / R;
          T.stick.y = -dy / R;
          knob.style.transform = `translate(${dx}px, ${dy}px)`;
        } else if (T.look && t.identifier === T.look.id) {
          T.lookDx += t.clientX - T.look.x;
          T.lookDy += t.clientY - T.look.y;
          T.look.x = t.clientX;
          T.look.y = t.clientY;
        }
      }
      e.preventDefault();
    }, { passive: false });
    const end = (e) => {
      for (const t of e.changedTouches) {
        if (T.stick && t.identifier === T.stick.id) {
          T.stick = null;
          knob.style.transform = '';
          stickEl.classList.remove('on');
        } else if (T.look && t.identifier === T.look.id) T.look = null;
        const act = T.buttons.get(t.identifier);
        if (act) {
          T.buttons.delete(t.identifier);
          ui.querySelectorAll(`[data-act="${act}"]`).forEach((b) => b.classList.remove('on'));
        }
      }
    };
    ui.addEventListener('touchend', end);
    ui.addEventListener('touchcancel', end);
  },

  /** Something outside (a tappable QTE prompt, a menu) can press an action too. */
  tap(action) {
    this._taps.add(action);
  },

  // ------------------------------------------------------------ per frame
  update() {
    this._prev = this._down;
    this._down = new Set();
    let mx = 0, my = 0, lx = 0, ly = 0;

    if (this.enabled) {
      // keyboard
      const k = this.keys;
      if (k.has('KeyW') || k.has('ArrowUp')) my += 1;
      if (k.has('KeyS') || k.has('ArrowDown')) my -= 1;
      if (k.has('KeyD') || k.has('ArrowRight')) mx += 1;
      if (k.has('KeyA') || k.has('ArrowLeft')) mx -= 1;
      for (const [a, codes] of Object.entries(KEYS)) if (codes.some((c) => k.has(c))) this._down.add(a);
      if (this.mouse.rmb) this._down.add('ability');
      lx += this.mouse.dx * 0.0024 * this.sens;
      ly += this.mouse.dy * 0.0024 * this.sens;

      // gamepad (first connected one)
      for (const gp of navigator.getGamepads?.() || []) {
        if (!gp) continue;
        const dz = (v) => (Math.abs(v) < 0.16 ? 0 : (v - Math.sign(v) * 0.16) / 0.84);
        const ax = dz(gp.axes[0] || 0), ay = dz(gp.axes[1] || 0);
        const rx = dz(gp.axes[2] || 0), ry = dz(gp.axes[3] || 0);
        if (ax || ay || rx || ry || gp.buttons.some((b) => b.pressed)) this.setDevice('pad');
        mx += ax;
        my -= ay;
        lx += rx * 0.05 * this.sens;
        ly += ry * 0.04 * this.sens;
        for (const [a, idx] of Object.entries(PAD)) if (idx.some((i) => gp.buttons[i]?.pressed)) this._down.add(a);
        break;
      }

      // touch
      const T = this.touch;
      if (T.stick) {
        mx += T.stick.x;
        my += T.stick.y;
      }
      lx += T.lookDx * 0.0062 * this.sens;
      ly += T.lookDy * 0.0062 * this.sens;
      for (const a of T.buttons.values()) this._down.add(a);
    }
    for (const a of this._taps) this._down.add(a);
    this._tapped = this._taps;
    this._taps = new Set();

    this.mouse.dx = this.mouse.dy = 0;
    this.touch.lookDx = this.touch.lookDy = 0;
    const l = Math.hypot(mx, my);
    if (l > 1) {
      mx /= l;
      my /= l;
    }
    this.move.x = mx;
    this.move.y = my;
    this.look.x = lx;
    this.look.y = ly;
  },

  down(a) {
    return this._down.has(a);
  },
  pressed(a) {
    return (this._down.has(a) && !this._prev.has(a)) || this._tapped?.has(a);
  },
};
