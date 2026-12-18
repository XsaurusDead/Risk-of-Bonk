// The running game: renderer, camera, the two players, the chapter, online sync and the story layer
// (dialogue, cutscenes, quick-time events, Klopsi & Nanami).
import * as THREE from 'three';
import { Input } from './input.js';
import { Net } from './net.js';
import { Level } from './level.js';
import { Player } from './player.js';
import { Box, rayBoxes, groundBelow } from './physics.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Dialogue } from './story/dialogue.js';
import { Cutscene } from './story/cutscene.js';
import { QTE } from './story/qte.js';
import { buildKlopsi, CompanionFollower } from './story/companions.js';
import { BANTER, pick } from './banter.js';
import { Audio } from './audio.js';
import { LINES } from './story/lines.js';
import { Voice, expandLines } from './story/voice.js';

const SEND_HZ = 12;
const NOCUT = new URLSearchParams(location.search).has('nocut');
const OTHER = { nico: 'eileen', eileen: 'nico' };
const NAMES = { nico: 'Nico', eileen: 'Eileen' };

export class Game {
  /**
   * @param {object} opts { canvas, chapter (module with build/chapter), me: 'nico'|'eileen', solo: bool, onExit }
   */
  constructor(opts) {
    this.opts = opts;
    this.solo = !!opts.solo;
    this.me = opts.me;
    this.canvas = opts.canvas;
    this.touch = Input.device === 'touch' || matchMedia('(pointer: coarse)').matches;

    // ---- renderer / scene
    const r = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: !this.touch, powerPreference: 'high-performance' });
    r.setPixelRatio(Math.min(devicePixelRatio, this.touch ? 1.5 : 2));
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFSoftShadowMap;
    r.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer = r;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(62, 1, 0.1, 800);
    this.resize = () => {
      const w = innerWidth, h = innerHeight;
      r.setSize(w, h, false);
      this.camera.aspect = w / h;
      this.camera.fov = w / h < 1.2 ? 72 : 62;
      this.camera.updateProjectionMatrix();
    };
    addEventListener('resize', this.resize);
    this.resize();

    // ---- story layer (DOM overlay)
    this.ui = document.getElementById('story');
    this.dialogue = new Dialogue(this.ui);
    this.qte = new QTE(this.ui);
    this.qte.setDevice(Input.device);
    Input.onDevice((d) => {
      this.qte.setDevice(d);
      this.updateTouchLabels();
    });

    // ---- the chapter
    this.level = new Level(this.scene);
    this.level.sendFlag = (f) => Net.send('flag', f);
    this.level.onCheckpoint = (c) => {
      for (const p of Object.values(this.players)) {
        const off = p.who === 'nico' ? -0.8 : 0.8;
        p.checkpoint.set(c.pos.x + off, c.pos.y + 0.05, c.pos.z);
      }
    };
    const FLAG_SFX = { brk: 'break', door: 'door', lever: 'lever', sock: 'place', code: 'unlock', en: 'defeat', col: 'photo', cp: 'checkpoint' };
    this.level.anyFlag.push((f) => {
      const kind = f.split(':')[0];
      if (FLAG_SFX[kind] && f !== 'cp:start' && !this.syncing) Audio.sfx(FLAG_SFX[kind], { vol: kind === 'cp' ? 0.6 : 0.9 });
    });
    this.level.onSound = (n, o) => Audio.sfx(n, o);
    this.level.anyFlag.push((f, fromNet) => {
      if (f.startsWith('col:')) {
        const c = this.level.collectibles.find((x) => 'col:' + x.id === f);
        this.toast(`📷 ${c?.title || 'Memory found'}`);
        if (!fromNet && Math.random() < 0.6) this.barkShared(pick(BANTER.photo));
        this.opts.onCollect?.(f);
      }
    });

    // ---- players
    this.players = {
      nico: new Player('nico', this.scene, this.solo || this.me === 'nico'),
      eileen: new Player('eileen', this.scene, this.solo || this.me === 'eileen'),
    };
    this.partnerBox = new Box([0, 0, 0], [0, 0, 0], { oneWay: true, tag: 'partner' });

    // ---- Klopsi & Nanami
    this.klopsi = buildKlopsi();
    this.scene.add(this.klopsi);
    this.follower = new CompanionFollower(this.klopsi);

    this.cutscene = new Cutscene({
      camera: this.camera,
      dialogue: this.dialogue,
      actors: { nico: this.players.nico.model, eileen: this.players.eileen.model, klopsi: this.klopsi },
      letterbox: this.ui,
      onStart: () => this.setFrozen(true, true),
      onEnd: () => this.setFrozen(false, true),
    });

    // ---- chapter hooks (the G API a chapter builds against)
    this.startHooks = [];
    this.updateHooks = [];
    this.playedCuts = new Set();
    this.qtes = new Map();
    this.ready = this.init(opts.chapter);
  }

  async init(C) {
    const loading = document.getElementById('loading');
    loading.classList.remove('hidden');
    const bar = loading.querySelector('.fill');
    this.env(C.chapter.sky || {}, C.chapter.env || {});
    this.level.send = (d) => Net.send('lv', d);
    this.level.onHit = (p) => this.hurt(p);
    this.level.onLock = (l) => this.openLock(l);
    this.loadProgress = (k) => (bar.style.width = Math.round(k * 100) + '%');
    try {
      await C.build(this.level, this.api());
    } catch (err) {
      console.error(err);
      this.toast('Could not load this chapter: ' + err.message, 8);
    }
    loading.classList.add('hidden');
    for (const p of Object.values(this.players)) p.spawn(this.level.spawns[p.who].clone(), this.level.spawnYaw ?? Math.PI);
    this.follower.teleport(this.level.spawns.nico.clone().add(new THREE.Vector3(0, 0, -2)));

    // ---- camera state
    this.camYaw = (this.level.spawnYaw ?? Math.PI) + Math.PI;
    this.camPitch = 0.32;
    this.camDist = (this.touch ? 5.4 : 4.8) * (C.chapter.camScale || 1);
    this.camTarget = this.local.pos.clone();
    this.camCur = new THREE.Vector3();

    this.netHandlers = [];
    if (!this.solo) this.bindNet();
    this.banterT = 0;
    this.apart = false;
    this.idleT = 0;
    this.sendT = 0;
    this.time = 0;
    this.paused = false;
    this.last = performance.now();
    this.setupHud();
    this.running = true;
    Input.setPointerLock(true);
    requestAnimationFrame(this.loop);

    Audio.music(C.chapter.id || this.opts.chapterId);
    this.titleCard(C.chapter.title, C.chapter.subtitle).then(() => {
      for (const fn of this.startHooks) fn();
    });
  }

  /** The player this screen controls (in solo: whichever is selected). */
  get local() {
    return this.players[this.me];
  }
  get partner() {
    return this.players[OTHER[this.me]];
  }
  clock() {
    if (this.fixedTime !== undefined) return this.fixedTime; // scripted tests drive the clock
    return this.solo ? performance.now() / 1000 : Net.time();
  }

  // ------------------------------------------------------------------ chapter API
  api() {
    const g = this;
    return {
      onStart: (fn) => g.startHooks.push(fn),
      onUpdate: (fn) => g.updateHooks.push(fn),
      /** bark('line_id') — or bark(speaker, 'free text') for quick tests. */
      bark: (a, b) => g.bark(a, b),
      hint: (text) => g.hint(text),
      toast: (text) => g.toast(text),
      /** Play a cutscene once (both screens: whoever reaches it first sets its flag). */
      cutscene: (flag, steps, actors = {}) => g.playCutscene(flag, steps, actors),
      startQTE: (flag, opts, onSuccess) => g.startQTE(flag, opts, onSuccess),
      chapterComplete: () => g.chapterComplete(),
      /** progress callback for L.loadMap */
      progress: (k) => g.loadProgress?.(k),
      get players() {
        return g.players;
      },
    };
  }

  /**
   * Lighting & atmosphere. sky: { top, bottom, fog, sun } colours (the gradient dome).
   * env: { fogNear, fogFar, sunDir:[x,y,z], sun: intensity, hemi: intensity, ground: colour,
   *        exposure, reflections: 0..1, shadow: half-size of the shadow box, background: false }
   */
  env(sky, e = {}) {
    const s = this.scene;
    const r = this.renderer;
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = e.exposure ?? 1.0;
    s.fog = new THREE.Fog(sky.fog ?? 0xc89ab8, e.fogNear ?? 30, e.fogFar ?? 140);
    const far = Math.max(400, (e.fogFar ?? 140) * 1.6);
    this.camera.far = far;
    this.camera.updateProjectionMatrix();
    const geo = new THREE.SphereGeometry(far * 0.9, 32, 16);
    const mat = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      depthWrite: false,
      fog: false,
      uniforms: { top: { value: new THREE.Color(sky.top ?? 0x2a1f4a) }, bottom: { value: new THREE.Color(sky.bottom ?? 0xe7a6b8) } },
      vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: 'uniform vec3 top; uniform vec3 bottom; varying vec3 vP;\nvoid main(){ float h = clamp(vP.y*0.5+0.5,0.0,1.0); gl_FragColor = vec4(mix(bottom, top, smoothstep(0.35,0.95,h)),1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}',
    });
    this.sky = new THREE.Mesh(geo, mat);
    this.sky.renderOrder = -1;
    if (e.background !== false) s.add(this.sky);
    // soft image-based light: makes metal, glass and plastic read properly
    if ((e.reflections ?? 0.6) > 0) {
      const pm = new THREE.PMREMGenerator(r);
      s.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
      s.environmentIntensity = e.reflections ?? 0.6;
      pm.dispose();
    }
    s.add(new THREE.HemisphereLight(sky.top ?? 0x2a1f4a, e.ground ?? 0x4a3b2a, e.hemi ?? 1.1));
    const sun = new THREE.DirectionalLight(sky.sun ?? 0xffe2c4, e.sun ?? 2.2);
    sun.castShadow = true;
    sun.shadow.mapSize.set(this.touch ? 1024 : 2048, this.touch ? 1024 : 2048);
    const sc = sun.shadow.camera;
    const half = e.shadow ?? 22;
    sc.left = sc.bottom = -half;
    sc.right = sc.top = half;
    sc.near = 1;
    sc.far = half * 5;
    sun.shadow.bias = -0.0005;
    sun.shadow.normalBias = 0.02;
    this.sunDir = new THREE.Vector3(...(e.sunDir || [14, 26, 10])).normalize().multiplyScalar(half * 2);
    s.add(sun, sun.target);
    this.sun = sun;
  }

  /**
   * Keep it smooth on phones: measure the frame rate every 2 s; below ~40 fps lower the render
   * resolution step by step, then the shadow detail; when there's plenty of headroom for a while,
   * go back up. (Big maps on small phones are the reason; desktops never notice.)
   */
  adaptQuality(now) {
    const q = (this.q ||= { frames: 0, t0: now, good: 0, maxPR: this.renderer.getPixelRatio(), shadow: this.sun?.shadow.mapSize.x || 2048 });
    q.frames++;
    if (now - q.t0 < 2000) return;
    const fps = (q.frames * 1000) / (now - q.t0);
    q.frames = 0;
    q.t0 = now;
    this.fps = fps;
    if (this.paused || this.cutscene.active) return;
    const r = this.renderer;
    const pr = r.getPixelRatio();
    if (fps < 40) {
      q.good = 0;
      if (pr > 0.75) {
        r.setPixelRatio(Math.max(0.75, pr - 0.25));
        this.resize();
      } else if (this.sun && this.sun.shadow.mapSize.x > 512) {
        const n = this.sun.shadow.mapSize.x / 2;
        this.sun.shadow.mapSize.set(n, n);
        this.sun.shadow.map?.dispose();
        this.sun.shadow.map = null;
      }
    } else if (fps > 56 && (pr < q.maxPR || (this.sun && this.sun.shadow.mapSize.x < q.shadow))) {
      if (++q.good >= 3) {
        q.good = 0;
        if (this.sun && this.sun.shadow.mapSize.x < q.shadow) {
          const n = this.sun.shadow.mapSize.x * 2;
          this.sun.shadow.mapSize.set(n, n);
          this.sun.shadow.map?.dispose();
          this.sun.shadow.map = null;
        } else {
          r.setPixelRatio(Math.min(q.maxPR, pr + 0.25));
          this.resize();
        }
      }
    }
  }

  /** Something hurt the local player: a flash, a squeak, back to the checkpoint. */
  hurt(p) {
    if (p.hurtT > 0) return;
    p.hurtT = 0.6;
    document.getElementById('hurt').classList.remove('on');
    void document.getElementById('hurt').offsetWidth;
    document.getElementById('hurt').classList.add('on');
    this.level.burst(p.pos.clone().add(new THREE.Vector3(0, 1, 0)), p.who === 'nico' ? 0x6fb7ff : 0xc58bff, 14, 3);
    p.events.push('fell');
    Audio.sfx('hurt');
    p.respawn();
  }

  /** Escape-room dial lock. */
  openLock(l) {
    const el = document.getElementById('lock');
    const wheels = el.querySelector('.wheels');
    el.querySelector('h3').textContent = l.title;
    el.querySelector('.hint').textContent = l.hint;
    wheels.innerHTML = '';
    const vals = Array.from(l.code, () => 0);
    l.code.split('').forEach((_, i) => {
      const w = document.createElement('div');
      w.className = 'wheel';
      w.innerHTML = '<button class="up">▲</button><span></span><button class="dn">▼</button>';
      const show = () => (w.querySelector('span').textContent = l.symbols[vals[i]]);
      w.querySelector('.up').onclick = () => {
        vals[i] = (vals[i] + 1) % l.symbols.length;
        show();
      };
      w.querySelector('.dn').onclick = () => {
        vals[i] = (vals[i] - 1 + l.symbols.length) % l.symbols.length;
        show();
      };
      show();
      wheels.appendChild(w);
    });
    const close = () => {
      el.classList.add('hidden');
      this.setFrozen(false);
      Input.setPointerLock(true);
    };
    el.querySelector('.try').onclick = () => {
      if (vals.map((v) => l.symbols[v]).join('') === l.code) {
        this.level.setFlag('code:' + l.id);
        this.toast('🔓 Click!', 2);
        close();
      } else {
        Audio.sfx('wrong', { vol: 0.8 });
        el.querySelector('.panel').classList.remove('shake');
        void el.offsetWidth;
        el.querySelector('.panel').classList.add('shake');
      }
    };
    el.querySelector('.close').onclick = close;
    el.classList.remove('hidden');
    this.setFrozen(true);
    Input.setPointerLock(false);
  }

  // ------------------------------------------------------------------ net
  bindNet() {
    const on = (t, fn) => this.netHandlers.push(Net.on(t, fn));
    on('st', (d) => {
      if (d.w === this.me) return; // shouldn't happen, but never let the partner move us
      this.partner.pushSnap(d);
    });
    on('flag', (f) => this.level.setFlag(f, true));
    on('lv', (d) => this.level.receive(d));
    on('flags', (list) => {
      this.syncing = true;
      for (const f of list) this.level.setFlag(f, true);
      this.syncing = false;
    });
    on('bark', (d) => (Array.isArray(d) ? this.barkSeq(d) : this.bark(d)));
    on('skip', (d) => {
      if (this.cutscene.active && d === this.curCut) this.cutscene.skip();
    });
    on('qteRes', (d) => this.qteResult(d.f, d.n, 'theirs', d.ok));
    on('qteP', (d) => {
      const q = this.qtes.get(d.f);
      if (q && q.running) this.qte.setPartnerProgress(d.p, NAMES[OTHER[this.me]]);
    });
    on('partnerJoin', () => {
      // a reconnect: bring them up to date
      Net.send('flags', [...this.level.flags]);
      const snap = this.level.snapshot();
      for (const d of [...snap.items, ...snap.crates]) Net.send('lv', d);
      this.toast(`${NAMES[OTHER[this.me]]} is back`);
    });
    on('partnerLeave', () => this.toast(`${NAMES[OTHER[this.me]]} lost the connection… waiting`, 5));
    on('disconnect', () => this.toast('Connection lost. Trying to keep going…', 5));
  }

  // ------------------------------------------------------------------ main loop
  loop = (now) => {
    if (!this.running) return;
    requestAnimationFrame(this.loop);
    let dt = Math.min(0.05, (now - this.last) / 1000);
    this.last = now;
    Input.update();
    if (Input.pressed('pause')) this.togglePause();
    if (this.paused) dt = 0;
    // fixed small sub-steps keep collisions solid at low frame rates
    const steps = Math.ceil(dt / (1 / 120));
    const h = steps ? dt / steps : 0;
    for (let i = 0; i < steps; i++) this.step(h, i === 0);
    this.frame(dt);
    this.adaptQuality(now);
    this.renderer.render(this.scene, this.camera);
  };

  step(dt, first, inputOverride = null) {
    const t = this.clock();
    this.time = t;
    // everything solid this step: the level plus the partner's head
    const P = this.partner;
    this.partnerBox.data = P.who;
    const pr = 0.24;
    this.partnerBox.moveTo(P.pos.x, P.pos.y + P.height - 0.1, P.pos.z);
    this.partnerBox.min.set(P.pos.x - pr, P.pos.y + P.height - 0.2, P.pos.z - pr);
    this.partnerBox.max.set(P.pos.x + pr, P.pos.y + P.height, P.pos.z + pr);
    const boxes = this.level.boxes.concat(this.partnerBox);

    // the first sub-step consumes the frame's button presses, later ones only keep moving
    const input = inputOverride || (first ? Input : HELD_INPUT);
    this.local.update(dt, { input, camYaw: this.camYaw, boxes, killY: this.level.killY, wind: (p) => this.level.wind(p) });
    if (this.local.hurtT > 0) this.local.hurtT -= dt;
    if (this.solo) {
      // the other one stands still (and can be stood on): Tab switches who you control
      this.partnerBox.data = this.local.who;
      const lb = this.local;
      const pb2 = new Box([lb.pos.x - pr, lb.pos.y + lb.height - 0.2, lb.pos.z - pr], [lb.pos.x + pr, lb.pos.y + lb.height, lb.pos.z + pr], { oneWay: true, tag: 'partner', data: lb.who });
      P.update(dt, { input: NO_INPUT, camYaw: 0, boxes: this.level.boxes.concat(pb2), killY: this.level.killY, wind: (p) => this.level.wind(p) });
    }
    for (const fn of this.updateHooks) fn(dt, t);
    this.level.update(dt, t, this.players, this.local);
    this.handleEvents(this.local, first);
  }

  frame(dt) {
    const t = this.time;
    if (!this.solo) this.partner.updateRemote(dt, t);
    if (this.solo && Input.keys.has('Tab')) {
      Input.keys.delete('Tab');
      this.swap();
    }

    // footsteps & the shimmer of Notice
    const lp0 = this.local;
    if (lp0.body.grounded && lp0.speed > 1.2 && !lp0.ride && !lp0.frozen) {
      this.stepT = (this.stepT || 0) - dt * lp0.speed;
      if (this.stepT <= 0) {
        this.stepT = 1.55;
        Audio.sfx('step' + (1 + Math.floor(Math.random() * 4)), { vol: lp0.who === 'eileen' ? 0.28 : 0.35, rate: lp0.who === 'eileen' ? 1.12 : 0.95 });
      }
    }
    if (lp0.noticing && !this.wasNoticing) Audio.sfx('notice', { vol: 0.35 });
    this.wasNoticing = lp0.noticing;

    // send our state
    this.sendT -= dt;
    if (!this.solo && this.sendT <= 0) {
      this.sendT = 1 / SEND_HZ;
      Net.send('st', { ...this.local.netState(t), w: this.me });
    }

    // interact prompt
    const it = this.local.frozen ? null : this.level.interactable(this.local);
    this.setPrompt(it ? it.label : null);
    if (it && Input.pressed('interact')) it.use();

    // shadows under the characters
    for (const p of Object.values(this.players)) {
      const g = groundBelow(p.pos.x, p.pos.y + 0.1, p.pos.z, this.level.boxes);
      p.groundY = g > -Infinity ? g : p.pos.y - 30;
    }

    // Klopsi follows between the two of you
    const mid = this.players.nico.pos.clone().add(this.players.eileen.pos).multiplyScalar(0.5);
    const far = this.players.nico.pos.distanceTo(this.players.eileen.pos) > 10;
    if (!this.cutscene.active) this.follower.update(dt, far ? this.local.pos : mid, this.local.pos);
    this.klopsi.userData.update?.(dt, { moving: this.cutscene.active ? !!this.klopsi.userData.cutsceneMoving : !!this.follower.moving, talking: this.dialogue.speaker === 'klopsi' });

    // story systems
    this.dialogue.update(dt);
    this.cutscene.update(dt);
    if (this.cutscene.active) {
      // hold to skip (everyone's cutscene ends)
      if (Input.down('skip') || Input.down('jump')) this.skipHold = (this.skipHold || 0) + dt;
      else this.skipHold = 0;
      this.cutscene.skipProgress?.(Math.min(1, this.skipHold / 0.8));
      if (this.skipHold > 0.8) {
        this.skipHold = 0;
        Net.send('skip', this.curCut);
        this.cutscene.skip();
      }
    }
    this.updateQTE(dt);
    this.banter(dt);
    if (!this.cutscene.active) this.updateCamera(dt);
    this.updateHud();
    // the sun's shadow box follows you
    const lp = this.local.pos;
    this.sun.position.copy(lp).add(this.sunDir);
    this.sun.target.position.copy(lp);
    this.sky.position.copy(this.camera.position);
  }

  /** Solo practice: take over the other character. */
  swap() {
    this.me = OTHER[this.me];
    document.body.dataset.me = this.me;
    this.tagEl.querySelector('.name').textContent = NAMES[OTHER[this.me]];
    this.camYaw = this.local.yaw + Math.PI;
    this.toast(`Now playing as ${NAMES[this.me]}`);
    this.updateTouchLabels();
  }

  handleEvents(p, first) {
    for (const e of p.events) {
      const S = { jump: ['jump', 0.6], jump2: ['jump2', 0.5], dash: ['dash', 0.6], land: ['land', 0.5], bonk: ['bonk', 0.9], boost: ['bounce', 0.8], bounce: ['bounce', 0.8], ride: ['zip', 0.8], stomp: ['stomp', 0.9] }[e];
      if (S) Audio.sfx(S[0], { vol: S[1] });
      if (e === 'bonk') {
        const hit = this.level.bonk(p.front(0.85), new THREE.Vector3(Math.sin(p.yaw), 0, Math.cos(p.yaw)));
        if (!hit && Math.random() < 0.15) this.barkShared(pick(BANTER.bonkMiss));
      } else if (e === 'landOnPartner') {
        this.barkShared(pick(BANTER.landOn[p.who]));
      } else if (e === 'boost') {
        if (Math.random() < 0.5) this.barkShared(pick(BANTER.boost));
      } else if (e === 'fell') {
        if (Math.random() < 0.5) this.barkShared(pick(BANTER.fell[OTHER[p.who]]));
      }
    }
  }

  updateCamera(dt) {
    if (!this.local.frozen) {
      this.camYaw -= Input.look.x;
      this.camPitch = Math.max(-0.5, Math.min(1.2, this.camPitch + Input.look.y));
    }
    const p = this.local.pos;
    const target = new THREE.Vector3(p.x, p.y + this.local.height * 0.9, p.z);
    this.camTarget.lerp(target, Math.min(1, dt * 12));
    const dir = new THREE.Vector3(Math.sin(this.camYaw) * Math.cos(this.camPitch), Math.sin(this.camPitch), Math.cos(this.camYaw) * Math.cos(this.camPitch));
    const hit = rayBoxes(this.camTarget, dir, this.camDist, this.level.boxes);
    const d = Math.max(0.8, hit - 0.25);
    this.camera.position.copy(this.camTarget).addScaledVector(dir, d);
    this.camera.lookAt(this.camTarget);
  }

  setFrozen(on, cine = false) {
    for (const p of Object.values(this.players)) {
      p.frozen = on;
      if (cine) p.cine = on;
      // keep wherever the cutscene put them
      if (cine && !on) {
        p.body.pos.copy(p.model.position);
        p.body.vel.set(0, 0, 0);
        p.yaw = p.model.rotation.y;
      }
    }
    if (on) this.setPrompt(null);
    this.hudEl.classList.toggle('cinematic', on);
  }

  // ------------------------------------------------------------------ story glue
  screenPosFn(speaker) {
    const obj = speaker === 'klopsi' || speaker === 'nanami' ? null : this.players[speaker];
    return () => {
      const v = obj ? obj.head() : this.klopsi.position.clone().add(new THREE.Vector3(0, 0.9, 0));
      v.project(this.camera);
      const visible = v.z < 1 && Math.abs(v.x) < 1.1 && Math.abs(v.y) < 1.1;
      return { x: (v.x * 0.5 + 0.5) * innerWidth, y: (-v.y * 0.5 + 0.5) * innerHeight, visible };
    };
  }
  /** A short floating line: bark('line_id') (with its recording, if there is one) or bark(speaker, text). */
  bark(idOrSpeaker, text) {
    let sp = idOrSpeaker;
    if (text === undefined) {
      const l = LINES[idOrSpeaker];
      if (!l) return;
      sp = l.s;
      text = l.t;
      Voice.play(idOrSpeaker);
    }
    this.dialogue.bark(sp, text, this.screenPosFn(sp));
  }
  /** Several barks one after another (a tiny exchange). */
  barkSeq(ids) {
    ids.forEach((id, i) => setTimeout(() => this.running && this.bark(id), i * 2700));
  }
  /** A bark only this screen noticed: show it on both. */
  barkShared(id) {
    if (!id) return;
    if (Array.isArray(id)) this.barkSeq(id);
    else this.bark(id);
    Net.send('bark', id);
  }

  async playCutscene(flag, steps, actors = {}) {
    if (this.playedCuts.has(flag) || this.syncing) return;
    if (NOCUT) {
      // testing: ?nocut skips every cutscene (but still sets its flag)
      this.playedCuts.add(flag);
      this.level.setFlag(flag);
      return;
    }
    this.playedCuts.add(flag);
    this.level.setFlag(flag);
    Object.assign(this.cutscene.actors, actors);
    this.curCut = flag;
    Input.setPointerLock(false);
    await Voice.ready;
    Audio.duck(true);
    await this.cutscene.play(expandLines(steps));
    Audio.duck(false);
    Input.setPointerLock(true);
    // land the camera behind the player again
    this.camYaw = this.local.yaw + Math.PI;
    this.camTarget.copy(this.local.pos);
  }

  /**
   * A quick-time event both players do at the same time. Each screen runs it, both results are swapped;
   * it only counts when both made it. Failing restarts it after a moment.
   */
  startQTE(flag, opts, onSuccess) {
    if (this.level.has(flag + ':done') || this.qtes.get(flag)?.running) return;
    let q = this.qtes.get(flag);
    if (!q) {
      q = { flag, opts, onSuccess, n: 0, res: {} };
      this.qtes.set(flag, q);
    }
    this.runQTE(q);
  }
  async runQTE(q) {
    q.running = true;
    q.res[q.n] = q.res[q.n] || {};
    this.setFrozen(true);
    this.qte.setPartnerProgress(0, NAMES[OTHER[this.me]]);
    const ok = await this.qte.run({ ...q.opts, onTap: (a) => Input.tap(a) });
    Net.send('qteRes', { f: q.flag, n: q.n, ok });
    if (this.solo) this.qteResult(q.flag, q.n, 'theirs', true);
    this.qteResult(q.flag, q.n, 'mine', ok);
  }
  qteResult(flag, n, who, ok) {
    const q = this.qtes.get(flag);
    if (!q) return;
    q.res[n] = q.res[n] || {};
    q.res[n][who] = ok;
    const r = q.res[n];
    if (n !== q.n) return;
    if (r.mine === undefined) return;
    if (r.theirs === undefined) {
      this.qte.showWaiting(`Waiting for ${NAMES[OTHER[this.me]]}…`);
      return;
    }
    this.qte.hideWaiting();
    q.running = false;
    if (r.mine && r.theirs) {
      Audio.sfx('success', { vol: 0.8 });
      this.setFrozen(false);
      this.level.setFlag(flag + ':done');
      if (this.solo || Net.isHost) this.barkShared(pick(BANTER.qteWin));
      q.onSuccess?.();
    } else {
      Audio.sfx('fail', { vol: 0.7 });
      this.toast(r.mine ? `${NAMES[OTHER[this.me]]} slipped — again!` : 'Again!', 1.6);
      q.n++;
      setTimeout(() => this.runQTE(q), 1300);
    }
  }
  updateQTE(dt) {
    if (!this.qte.active) return;
    this.qte.update(dt, Input);
    this.qteSendT = (this.qteSendT || 0) - dt;
    if (this.qteSendT <= 0) {
      this.qteSendT = 0.2;
      const q = [...this.qtes.values()].find((x) => x.running);
      const c = this.qte.cur;
      const p = c ? (c.opts.target ? Math.min(1, c.progress / c.opts.target) : c.t / (c.opts.duration || 1)) : 0;
      if (q) Net.send('qteP', { f: q.flag, p });
    }
  }

  /** Ambient chatter when you meet again, when you stand around, … */
  banter(dt) {
    if (this.cutscene.active) return;
    const d = this.players.nico.pos.distanceTo(this.players.eileen.pos);
    if (d > 16) this.apart = true;
    if (this.apart && d < 3) {
      this.apart = false;
      // only the host decides, so both screens show the same line
      if (this.solo || Net.isHost) {
        const who = Math.random() < 0.5 ? 'nico' : 'eileen';
        this.barkShared(pick(BANTER.reunite[who]));
      }
    }
    const still = this.players.nico.speed < 0.2 && this.players.eileen.speed < 0.2 && !this.dialogue.busy;
    this.idleT = still ? this.idleT + dt : 0;
    if (this.idleT > 28) {
      this.idleT = -30;
      if (this.solo || Net.isHost) {
        this.barkShared(pick(BANTER.idle));
      }
    }
  }

  chapterComplete() {
    Audio.sfx('complete');
    this.opts.onComplete?.(this.opts.chapter.chapter.id);
    const el = document.getElementById('complete');
    el.classList.remove('hidden');
    Input.setPointerLock(false);
  }

  // ------------------------------------------------------------------ HUD
  setupHud() {
    this.hudEl = document.getElementById('hud');
    this.hudEl.classList.remove('hidden');
    this.promptEl = document.getElementById('prompt');
    this.hintEl = document.getElementById('hint');
    this.toastEl = document.getElementById('toast');
    this.tagEl = document.getElementById('partner-tag');
    this.tagEl.querySelector('.name').textContent = NAMES[OTHER[this.me]];
    document.getElementById('touch').classList.toggle('hidden', !this.touch && Input.device !== 'touch');
    this.updateTouchLabels();
    document.getElementById('pause-resume').onclick = () => this.togglePause(false);
    document.getElementById('pause-quit').onclick = () => this.exit();
    document.getElementById('complete-menu').onclick = () => this.exit();
    document.getElementById('pause-btn').onclick = () => this.togglePause(true);
    document.body.dataset.me = this.me;
    const sw = document.getElementById('swap-btn');
    sw.classList.toggle('hidden', !this.solo);
    sw.onclick = () => this.swap();
    document.getElementById('pause-voice').onchange = (e) => this.dialogue.setVoice(e.target.checked);
  }

  updateTouchLabels() {
    const ab = document.querySelector('#touch [data-act="ability"]');
    if (ab) ab.textContent = this.me === 'nico' ? 'Bonk' : 'Notice';
    document.getElementById('touch').classList.toggle('hidden', Input.device !== 'touch');
    const keys = document.getElementById('keys-help');
    if (keys) keys.innerHTML = this.me === 'nico' ? '<b>Q / RMB</b> Bonk' : '<b>Q / RMB (hold)</b> Notice';
  }

  setPrompt(label) {
    if (label === this._prompt) return;
    this._prompt = label;
    this.promptEl.classList.toggle('hidden', !label);
    if (label) this.promptEl.innerHTML = `<span class="key">${Input.device === 'pad' ? 'X' : Input.device === 'touch' ? '✋' : 'E'}</span> ${label}`;
  }

  hint(text, secs = 7) {
    this.hintEl.textContent = text;
    this.hintEl.classList.add('show');
    clearTimeout(this._hintT);
    this._hintT = setTimeout(() => this.hintEl.classList.remove('show'), secs * 1000);
  }

  toast(text, secs = 2.6) {
    const d = document.createElement('div');
    d.className = 'toast';
    d.textContent = text;
    this.toastEl.appendChild(d);
    setTimeout(() => d.classList.add('out'), secs * 1000);
    setTimeout(() => d.remove(), secs * 1000 + 600);
  }

  titleCard(title, sub) {
    const el = document.getElementById('title-card');
    el.querySelector('h1').textContent = title;
    el.querySelector('p').textContent = sub || '';
    el.classList.remove('hidden');
    el.classList.add('show');
    return new Promise((res) =>
      setTimeout(() => {
        el.classList.remove('show');
        setTimeout(() => {
          el.classList.add('hidden');
          res();
        }, 900);
      }, 2600),
    );
  }

  /** Name tag over the partner, or an arrow at the screen edge pointing to them. */
  updateHud() {
    const P = this.partner;
    const v = P.head().project(this.camera);
    const behind = v.z > 1;
    let x = v.x, y = v.y;
    if (behind) {
      x = -x;
      y = -y;
    }
    const off = behind || Math.abs(x) > 0.95 || Math.abs(y) > 0.9;
    if (off) {
      const m = Math.max(Math.abs(x) / 0.92, Math.abs(y) / 0.85);
      x /= m;
      y /= m;
    }
    const sx = (x * 0.5 + 0.5) * innerWidth, sy = (-y * 0.5 + 0.5) * innerHeight;
    this.tagEl.style.transform = `translate(${sx}px, ${sy}px) translate(-50%, -100%)`;
    this.tagEl.classList.toggle('edge', off);
    const dist = P.pos.distanceTo(this.local.pos);
    this.tagEl.querySelector('.dist').textContent = off || dist > 12 ? `${Math.round(dist)} m` : '';
    this.tagEl.querySelector('.arrow').style.transform = `rotate(${Math.atan2(-y, x)}rad)`;
    this.tagEl.classList.toggle('stale', !!P.stale && !this.solo);
    this.tagEl.classList.toggle('hidden', this.cutscene.active);
  }

  togglePause(on = !this.paused) {
    // online, pausing only opens the menu; the world keeps going for your partner
    this.paused = on && this.solo;
    this.pauseOpen = on;
    document.getElementById('pause').classList.toggle('hidden', !on);
    Input.setPointerLock(!on);
  }

  /** Leave the chapter. opts.next = chapter id to go on to (the room stays open). */
  exit(opts = {}) {
    if (!this.running && this.exited) return;
    this.exited = true;
    this.running = false;
    removeEventListener('resize', this.resize);
    for (const off of this.netHandlers) off();
    this.dialogue.clear();
    this.qte.cancel?.();
    this.renderer.dispose();
    this.level.dispose();
    for (const id of ['hud', 'pause', 'complete', 'touch']) document.getElementById(id).classList.add('hidden');
    Input.setPointerLock(false);
    if (!opts.next) Audio.music('menu');
    this.opts.onExit?.(opts);
  }
}

// a do-nothing input for the idle solo partner
const NO_INPUT = { move: { x: 0, y: 0 }, look: { x: 0, y: 0 }, down: () => false, pressed: () => false };
// later sub-steps of a frame: same stick and held buttons, but no new presses
const HELD_INPUT = { get move() { return Input.move; }, look: { x: 0, y: 0 }, down: (a) => Input.down(a), pressed: () => false };
