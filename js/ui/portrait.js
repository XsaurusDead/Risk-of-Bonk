// Live 3D portrait of your survivor (current skin, idle animation, the BossKit's surface effects) for the
// pause menu. It has its own small WebGL renderer that only draws while the pause menu is open.
import * as THREE from 'three';
import { buildCharacter } from '../game/charmodels.js';

export class Portrait {
  constructor(canvas) {
    this.canvas = canvas;
    this.renderer = null;
    this.model = null;
    this.key = '';
    this.raf = 0;
    this.yaw = 0.5;
    this.drag = null;
  }

  init() {
    if (this.renderer) return true;
    try {
      this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
    } catch (_) {
      return false; // no second WebGL context: the panel shows without the portrait
    }
    const r = this.renderer;
    r.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 1.0;
    this.scene = new THREE.Scene();
    this.scene.add(new THREE.HemisphereLight(0xeef2ff, 0x2a1838, 1.3));
    const key = new THREE.DirectionalLight(0xffffff, 2.2);
    key.position.set(2, 4, 3);
    this.scene.add(key);
    const rim = new THREE.DirectionalLight(0xb48aff, 1.6);
    rim.position.set(-3, 2, -3);
    this.scene.add(rim);
    this.camera = new THREE.PerspectiveCamera(30, 1, 0.1, 50);
    this.pivot = new THREE.Group();
    this.scene.add(this.pivot);
    // drag to turn the survivor
    this.canvas.addEventListener('pointerdown', (e) => { this.drag = e.clientX; this.canvas.setPointerCapture?.(e.pointerId); });
    this.canvas.addEventListener('pointermove', (e) => {
      if (this.drag === null) return;
      this.yaw += (e.clientX - this.drag) * 0.012;
      this.drag = e.clientX;
    });
    const up = () => { this.drag = null; };
    this.canvas.addEventListener('pointerup', up);
    this.canvas.addEventListener('pointercancel', up);
    return true;
  }

  /** Show survivor `id` in skin `costume` (rebuilt only when either changes). */
  show(id, costume) {
    if (!this.init()) return;
    const key = id + ':' + costume;
    if (key !== this.key || !this.model) {
      if (this.model) this.pivot.remove(this.model.root);
      try {
        this.model = buildCharacter(id, costume, { renderer: this.renderer });
      } catch (err) {
        console.warn('[portrait]', err);
        this.model = null;
        return;
      }
      this.key = key;
      this.pivot.add(this.model.root);
      const box = new THREE.Box3().setFromObject(this.model.root);
      const h = Math.max(1, box.max.y - box.min.y);
      this.h = h;
      this.camera.position.set(0, h * 0.56, h * 2.35);
      this.camera.lookAt(0, h * 0.47, 0);
    }
    this.start();
  }

  resize() {
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    if (!w || !h) return;
    if (this.w !== w || this.hh !== h) {
      this.w = w;
      this.hh = h;
      this.renderer.setSize(w, h, false);
      this.camera.aspect = w / h;
      this.camera.updateProjectionMatrix();
    }
  }

  start() {
    if (this.raf) return;
    let last = performance.now();
    const loop = (now) => {
      this.raf = requestAnimationFrame(loop);
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      if (!this.model) return;
      this.resize();
      if (this.drag === null) this.yaw += dt * 0.35;
      this.pivot.rotation.y = this.yaw;
      this.model.rig.anim?.update(dt, 'idle');
      this.renderer.render(this.scene, this.camera);
    };
    this.raf = requestAnimationFrame(loop);
  }

  stop() {
    if (this.raf) cancelAnimationFrame(this.raf);
    this.raf = 0;
  }

  /** Play the skin's emote once (clicking the portrait). */
  emote() {
    const r = this.model?.rig;
    if (r?.anim?.emote && r.skin) r.anim.emote(r.skin.emote);
  }
}

/** The survivor portrait used by the pause menu (one per page). */
let shared = null;
export function pausePortrait(canvas) {
  if (!shared || shared.canvas !== canvas) shared = new Portrait(canvas);
  return shared;
}
export const portraitActive = () => !!shared?.raf;
