// Entry point: renderer/camera setup, boot, and the main loop.
import * as THREE from 'three';
import { G } from './core/state.js';
import { Input } from './core/input.js';
import { loadSave } from './core/save.js';
import { Game } from './game/game.js';
import { UI } from './ui/ui.js';
import { Minimap } from './ui/minimap.js';
import { initMaterials } from './game/models.js';
import { Music } from './core/music.js';
import { saveRun } from './core/runsave.js';
import { preloadAssets } from './game/assets.js';
import { applyIcons, preloadIcons } from './data/icons.js';
import { preloadCharacterModels, preloadAllCharacterModels } from './game/charmodels.js';
import { preloadWeaponModels } from './game/weaponmodels.js';
import { preloadProps } from './game/propmodels.js';
import { preloadEnv } from './game/envmodels.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

// Safety net before the bloom: a single NaN / infinite pixel (from any shader, on any GPU) would be
// blurred by the bloom into a black square. Replace those pixels and cap extreme brightness.
const SanitizeShader = {
  name: 'SanitizeShader',
  uniforms: { tDiffuse: { value: null } },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv;
    void main() {
      vec4 c = texture2D(tDiffuse, vUv);
      if (any(isnan(c)) || any(isinf(c))) c = vec4(0.0, 0.0, 0.0, 1.0);
      gl_FragColor = vec4(clamp(c.rgb, 0.0, 48.0), clamp(c.a, 0.0, 1.0));
    }`,
};

function showError(msg) {
  let box = document.getElementById('err-box');
  if (!box) {
    box = document.createElement('div');
    box.id = 'err-box';
    box.style.cssText = 'position:fixed;left:8px;bottom:8px;max-width:90vw;z-index:99;background:#400;color:#fff;font:12px monospace;padding:8px;border-radius:6px;white-space:pre-wrap;pointer-events:auto';
    document.body.appendChild(box);
  }
  box.textContent = String(msg).slice(0, 600);
}
window.addEventListener('error', (e) => showError(e.message + (e.filename ? `\n${e.filename}:${e.lineno}` : '')));
window.addEventListener('unhandledrejection', (e) => showError('Promise: ' + (e.reason?.stack || e.reason)));

async function boot() {
  window.__G = G; // handy for debugging from the console
  window.__Game = Game;
  applyIcons(); // pixel-art icons replace the emoji in items, abilities and upgrades
  loadSave();
  const coarse = window.matchMedia?.('(pointer: coarse)').matches;
  if (coarse) {
    G.isTouch = true;
    document.body.classList.add('touch');
    Input.device = 'touch';
  }
  const q = G.save.settings.quality;
  G.quality = q === 'auto' ? (coarse ? 'low' : 'high') : q;

  const canvas = document.getElementById('game');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: G.quality === 'high', powerPreference: 'high-performance' });
  G.basePixelRatio = Math.min(window.devicePixelRatio || 1, G.quality === 'high' ? 2 : 1.25);
  renderer.setPixelRatio(G.basePixelRatio);
  renderer.setSize(window.innerWidth, window.innerHeight, false); // the canvas fills the screen by CSS
  renderer.shadowMap.enabled = G.quality === 'high';
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.92;
  G.renderer = renderer;
  initMaterials();

  G.scene = new THREE.Scene();
  G.camera = new THREE.PerspectiveCamera(70, window.innerWidth / window.innerHeight, 0.1, 450);
  G.clock = new THREE.Clock();

  // Bloom makes glowing bits (eyes, crystals, lava, projectiles) pop. High quality only.
  if (G.quality === 'high') {
    const composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(G.scene, G.camera));
    composer.addPass(new ShaderPass(SanitizeShader));
    const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth / 2, window.innerHeight / 2), 0.55, 0.45, 1.0);
    composer.addPass(bloom);
    composer.addPass(new OutputPass());
    G.composer = composer;
    G.bloom = bloom;
  }

  // Fit the view to the screen. Phones change their visible size all the time (address bar sliding in
  // and out, rotation, the keyboard, entering fullscreen) and don't always send a 'resize' for it — the
  // picture used to end up stretched or shifted. So: every size event plus a check twice a second.
  window.addEventListener('resize', () => fitView());
  window.addEventListener('orientationchange', () => [0, 150, 400, 900].forEach((t) => setTimeout(() => fitView(true), t)));
  window.visualViewport?.addEventListener('resize', () => fitView());
  document.addEventListener('fullscreenchange', () => [0, 200, 600].forEach((t) => setTimeout(() => fitView(true), t)));
  document.addEventListener('webkitfullscreenchange', () => [0, 200, 600].forEach((t) => setTimeout(() => fitView(true), t)));
  // a focused text field can scroll the page on phones; the game never scrolls
  document.addEventListener('focusout', () => setTimeout(() => window.scrollTo(0, 0), 50));
  // closing / hiding the tab saves the run at this exact moment (stage clock included)
  const saveNow = () => {
    if (G.run && G.player && ['playing', 'paused', 'levelup', 'shop'].includes(G.mode)) saveRun();
  };
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && G.mode === 'playing') Game.pause();
    if (document.hidden) saveNow();
  });
  window.addEventListener('pagehide', saveNow);
  window.addEventListener('beforeunload', saveNow);
  document.addEventListener('freeze', saveNow); // mobile browsers suspending the tab

  Input.init(canvas);
  Music.init();
  // load the 3D nature models before the first world is generated
  const loadingEl = document.getElementById('loading');
  await Promise.all([preloadAssets((f) => { loadingEl.textContent = `Loading… ${Math.round(f * 100)}%`; }), preloadIcons(), preloadCharacterModels(), preloadWeaponModels(), preloadProps(), preloadEnv()]);
  Game.init();
  UI.init();
  document.getElementById('loading').classList.add('hidden');
  try { sessionStorage.removeItem('rb_reload'); } catch (_) {}
  requestAnimationFrame(loop);
  // every other survivor model downloads quietly in the background
  setTimeout(() => preloadAllCharacterModels(), 1500);
}

// Adaptive resolution: when the frame rate stays low (huge endgame fights on a weak GPU) the game
// renders at a lower resolution, in steps, and goes back up once there's headroom again.
const adapt = { scale: 1, acc: 0, n: 0, last: 0 };
function adaptResolution() {
  const now = performance.now();
  const raw = adapt.last ? (now - adapt.last) / 1000 : 0;
  adapt.last = now;
  if (G.mode !== 'playing' || !raw || raw > 3) return; // menus, pauses and tab switches don't count (1 FPS does)
  adapt.acc += raw;
  adapt.n++;
  if (adapt.acc < 1.5) return;
  const avg = adapt.acc / adapt.n;
  adapt.acc = adapt.n = 0;
  let s = adapt.scale;
  if (avg > 1 / 40) s = Math.max(0.5, s - 0.15);
  else if (avg < 1 / 57) s = Math.min(1, s + 0.1);
  if (s === adapt.scale) return;
  adapt.scale = s;
  const pr = G.basePixelRatio * s;
  G.renderer.setPixelRatio(pr);
  G.renderer.setSize(window.innerWidth, window.innerHeight, false);
  if (G.composer) {
    G.composer.setPixelRatio(pr);
    G.composer.setSize(window.innerWidth, window.innerHeight);
  }
  G.renderScale = s;
}

/** Match the renderer, post-processing and camera to the current screen size (no-op if unchanged). */
let viewW = 0, viewH = 0, fitT = 0;
function fitView(force = false) {
  const w = Math.max(1, Math.round(window.innerWidth)), h = Math.max(1, Math.round(window.innerHeight));
  if (!force && w === viewW && h === viewH) return;
  viewW = w;
  viewH = h;
  if (window.scrollX || window.scrollY) window.scrollTo(0, 0);
  G.renderer.setSize(w, h, false);
  if (G.composer) G.composer.setSize(w, h);
  G.camera.aspect = w / h;
  G.camera.updateProjectionMatrix();
}

function loop() {
  requestAnimationFrame(loop);
  if ((fitT -= G.dt || 0) <= 0) {
    fitT = 0.5;
    fitView();
  }
  adaptResolution();
  const dt = Math.min(0.05, G.clock.getDelta());
  G.dt = dt;
  G.realTime += dt;
  Input.update(dt);

  if (G.hitStop > 0) G.hitStop -= dt;
  if (Input.pressed.pause && G.mode === 'shop') Game.closeShop();
  else if (Input.pressed.pause && G.mode !== 'chest') {
    if (Minimap.bigOpen) {
      // Escape with the big map open: close the map and everything that's open with it
      Minimap.toggleBig(false);
      if (G.mode === 'paused') Game.resume();
      else Input.requestLock();
    } else if (G.mode === 'playing') Game.pause();
    else if (G.mode === 'paused') Game.resume();
  }
  // I: your items and their effects (pauses the run while you read)
  if (Input.pressed.items && (G.mode === 'playing' || G.mode === 'paused')) {
    if (G.mode === 'playing') {
      if (Minimap.bigOpen) Minimap.toggleBig(false);
      Game.pause();
      UI.showScreen('items');
    } else if (UI.screen === 'items') Game.resume();
    else UI.showScreen('items');
  }
  try {
    switch (G.mode) {
      case 'menu':
        Game.menuUpdate(dt);
        break;
      case 'playing':
        // hit-stop: a few frames of near-freeze on huge impacts (not in co-op: the world is shared)
        Game.update(G.hitStop > 0 && !G.coop?.active ? dt * 0.06 : dt);
        break;
      case 'paused':
      case 'levelup':
      case 'chest':
      case 'moai':
        // co-op: level-ups, chests and the pause menu don't stop the shared world (you can't be hurt meanwhile)
        if (G.coop?.active && G.run && G.world) G.coop.menuUpdate(dt);
        break;
    }
    UI.update(dt);
  } catch (err) {
    console.error(err);
    showError(err.stack || err.message);
  }
  if (G.composer) G.composer.render(dt);
  else G.renderer.render(G.scene, G.camera);
  Input.endFrame();
}

boot();
