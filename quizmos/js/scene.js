// The 3D view: the board in space, the figures, the golden planet, effects and the camera
// (overview, chase cam and the first-person view while you walk).
// Models and sky/planet textures are made in Blender by tools/blender/build_assets.py (CC0);
// the coin and flag are Kenney's (CC0, assets/models/kenney).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { getBoard, moonGround, switchTarget } from './boards.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { SPACES, SLOT_COLORS, CHARACTERS } from './data.js';
import { sfx } from './audio.js';

const SPEED = +(new URLSearchParams(location.search).get('speed') || 1);
const SPACE_R = 0.75;
const DISC_TOP = 0.07;
const lerp = (a, b, k) => a + (b - a) * k;
const easeInOut = (k) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
const rand = (a, b) => a + Math.random() * (b - a);
const V = (a) => new THREE.Vector3(a[0], a[1], a[2]);
const hdr = (hex, k) => new THREE.Color(hex).multiplyScalar(k);

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
function glowTexture(inner = 'rgba(255,255,255,1)', outer = 'rgba(255,255,255,0)') {
  return canvasTex(128, 128, (g, w) => {
    const grd = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
    grd.addColorStop(0, inner);
    grd.addColorStop(0.25, inner.replace(/[\d.]+\)$/, '0.55)'));
    grd.addColorStop(1, outer);
    g.fillStyle = grd;
    g.fillRect(0, 0, w, w);
  });
}

/** Loads a .glb; builds that can't serve binary files ship it as base64 text (`<name>.glb.b64.txt`). */
async function loadModel(loader, path) {
  if (!document.querySelector('meta[name="quizmos:b64models"]')) return loader.loadAsync(path);
  const text = await (await fetch(path + '.b64.txt')).text();
  const bin = Uint8Array.from(atob(text.trim()), (c) => c.charCodeAt(0));
  return loader.parseAsync(bin.buffer, '');
}

export class SpaceView {
  constructor(canvas, tags) {
    this.canvas = canvas;
    this.tags = tags;
    this.quality = localStorage.getItem('qz.quality') || (matchMedia('(pointer: coarse)').matches ? 'low' : 'high');
    const r = (this.renderer = new THREE.WebGLRenderer({ canvas, antialias: this.quality === 'high', powerPreference: 'high-performance' }));
    r.setPixelRatio(Math.min(devicePixelRatio, this.quality === 'high' ? 2 : 1.25));
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 1.05;
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFSoftShadowMap;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(60, 1, 0.1, 4000);
    this.camera.position.set(0, 30, 40);
    const pmrem = new THREE.PMREMGenerator(r);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.3;

    this.hemi = new THREE.HemisphereLight(0x9aa8ff, 0x1a1020, 0.7);
    this.scene.add(this.hemi);
    this.sun = new THREE.DirectionalLight(0xfff2e0, 2.4);
    this.sun.position.set(30, 45, 20);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(this.quality === 'high' ? 4096 : 2048, this.quality === 'high' ? 4096 : 2048);
    const sc = this.sun.shadow.camera;
    sc.left = sc.bottom = -40;
    sc.right = sc.top = 40;
    sc.near = 1;
    sc.far = 160;
    this.sun.shadow.bias = -0.0004;
    this.scene.add(this.sun, this.sun.target);
    const fill = new THREE.DirectionalLight(0x6f86ff, 0.6);
    fill.position.set(-30, 12, -25);
    this.scene.add(fill);

    this.composer = new EffectComposer(r);
    this.composer.addPass(new RenderPass(this.scene, this.camera));
    this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.85, 0.55, 0.82);
    this.composer.addPass(this.bloom);
    this.composer.addPass(new OutputPass());

    this.board = null;
    this.boardGroup = new THREE.Group();
    this.scene.add(this.boardGroup);
    this.figures = [];
    this.spinners = [];
    this.updaters = [];
    this.models = {};
    this.tex = {};
    this.time = 0;
    this.busy = 0; // running animations (for whenIdle)
    this.cam = { mode: 'orbit' };
    this.camPos = new THREE.Vector3(0, 30, 40);
    this.camLook = new THREE.Vector3();
    this.camFov = 60;
    this.orbitYaw = 0;
    this.shake = 0;
    this.mapView = false;
    this.clock = new THREE.Clock();
    this.matCache = new Map();
    this.addStars();
    addEventListener('resize', () => this.resize());
    this.resize();
    r.setAnimationLoop(() => this.frame());
  }

  /** Twinkling stars in front of the nebula background. */
  addStars() {
    const n = 2600;
    const pos = new Float32Array(n * 3), size = new Float32Array(n), phase = new Float32Array(n), tint = new Float32Array(n);
    for (let k = 0; k < n; k++) {
      const u = Math.random() * 2 - 1, a = Math.random() * Math.PI * 2, r = 1400 + Math.random() * 400;
      const q = Math.sqrt(1 - u * u);
      pos.set([Math.cos(a) * q * r, u * r, Math.sin(a) * q * r], k * 3);
      size[k] = Math.random() < 0.04 ? rand(5, 8) : rand(1.5, 3.6);
      phase[k] = Math.random() * 100;
      tint[k] = Math.random();
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('size', new THREE.BufferAttribute(size, 1));
    geo.setAttribute('phase', new THREE.BufferAttribute(phase, 1));
    geo.setAttribute('tint', new THREE.BufferAttribute(tint, 1));
    const mat = new THREE.ShaderMaterial({
      uniforms: { time: { value: 0 }, scale: { value: Math.min(devicePixelRatio, 2) } },
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      vertexShader: `attribute float size; attribute float phase; attribute float tint; uniform float time; uniform float scale;
        varying float vA; varying vec3 vC;
        void main() {
          float tw = 0.55 + 0.45 * sin(time * (1.2 + fract(phase) * 2.5) + phase);
          vA = tw;
          vC = mix(vec3(0.7, 0.8, 1.0), vec3(1.0, 0.9, 0.75), tint);
          gl_PointSize = size * scale * (0.75 + 0.35 * tw);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }`,
      fragmentShader: `varying float vA; varying vec3 vC;
        void main() {
          vec2 d = gl_PointCoord - 0.5;
          float r = length(d) * 2.0;
          float core = smoothstep(1.0, 0.0, r);
          float cross = max(0.0, 1.0 - abs(d.x) * 14.0) * max(0.0, 1.0 - abs(d.y) * 2.2) + max(0.0, 1.0 - abs(d.y) * 14.0) * max(0.0, 1.0 - abs(d.x) * 2.2);
          float a = (core * core + cross * 0.35) * vA;
          gl_FragColor = vec4(vC * a * 1.6, a);
        }`,
    });
    this.stars = new THREE.Points(geo, mat);
    this.stars.frustumCulled = false;
    this.scene.add(this.stars);
  }

  setQuality(q) {
    this.quality = q;
    localStorage.setItem('qz.quality', q);
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, q === 'high' ? 2 : 1.25));
    this.bloom.enabled = q !== 'off';
    this.resize();
  }

  resize() {
    const w = innerWidth, h = innerHeight;
    this.renderer.setSize(w, h, false);
    this.composer.setSize(w, h);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  // ------------------------------------------------------------------ loading
  async load(onProgress) {
    const loader = new GLTFLoader();
    loader.setMeshoptDecoder(MeshoptDecoder);
    const tl = new THREE.TextureLoader();
    const models = ['astronaut', 'alien', 'robot', 'jelly', 'station', 'rocket', 'dome', 'satellite', 'rocks', 'crate', 'moon_island', 'tile', 'tower', 'gate', 'switch', 'lift', 'ship', 'gacha'];
    const jobs = [
      ...models.map((m) => loadModel(loader, `assets/models/${m}.glb`).then((g) => (this.models[m] = g.scene))),
      // optional extras (Kenney CC0): the game runs without them (the solo preview build ships without)
      ...(document.querySelector('meta[name="quizmos:offline"]')
        ? []
        : [
            loader.loadAsync('assets/models/kenney/coin.glb').then((g) => (this.models.coin = g.scene), () => null),
            loader.loadAsync('assets/models/kenney/flag.glb').then((g) => (this.models.flag = g.scene), () => null),
          ]),
      ...['nebula_blue', 'nebula_warm', 'planet_earth', 'planet_gas', 'planet_ice', 'planet_rock'].map((t) =>
        tl.loadAsync(`assets/sky/${t}.jpg`).then((x) => {
          x.colorSpace = THREE.SRGBColorSpace;
          if (t.startsWith('nebula')) x.mapping = THREE.EquirectangularReflectionMapping;
          this.tex[t] = x;
        }),
      ),
    ];
    // procedural PBR textures (tools/textures/build_textures.py)
    const PBR = ['moon_albedo', 'moon_normal', 'moon_rough', 'road_albedo', 'road_normal', 'road_rough', 'deck_albedo', 'deck_normal', 'rock_albedo', 'rock_normal'];
    jobs.push(
      ...PBR.map((t) =>
        tl.loadAsync(`assets/tex/${t}.jpg`).then((x) => {
          if (t.endsWith('albedo')) x.colorSpace = THREE.SRGBColorSpace;
          x.wrapS = x.wrapT = THREE.RepeatWrapping;
          x.anisotropy = 8;
          this.tex[t] = x;
        }, () => null),
      ),
    );
    let done = 0;
    await Promise.all(jobs.map((j) => j.then(() => onProgress?.(++done / jobs.length))));
    this.models.moon_island.traverse((o) => {
      if (!o.isMesh) return;
      planarUV(o.geometry, 1 / 72);
      if (o.material.name === 'MoonTop') {
        const m = o.material;
        m.vertexColors = true;
        m.color.setScalar(0.42);
        m.roughness = 1;
        if (this.tex.moon_albedo) {
          m.map = this.tex.moon_albedo;
          m.normalMap = this.tex.moon_normal;
          m.normalScale = new THREE.Vector2(1.4, 1.4);
          m.roughnessMap = this.tex.moon_rough;
          m.color.setScalar(0.5);
        }
      } else if (this.tex.rock_albedo) {
        o.material.map = this.tex.rock_albedo;
        o.material.normalMap = this.tex.rock_normal;
        o.material.color.setScalar(0.55);
        o.material.needsUpdate = true;
      }
    });
    // the asteroids get the rock texture through a box projection
    for (const r of this.models.rocks.children) {
      if (!r.isMesh || !this.tex.rock_albedo) continue;
      boxUV(r.geometry, 0.35);
      r.material = r.material.clone();
      r.material.map = this.tex.rock_albedo;
      r.material.normalMap = this.tex.rock_normal;
      r.material.normalScale = new THREE.Vector2(0.8, 0.8);
      r.material.color.setScalar(0.8);
    }
    for (const o of Object.values(this.models)) {
      o.traverse((m) => {
        if (!m.isMesh) return;
        m.castShadow = true;
        m.receiveShadow = true;
        if (/Glass/.test(m.material.name)) {
          m.material.transparent = true;
          m.material.opacity = 0.42;
          m.material.depthWrite = false;
          m.castShadow = false;
        }
      });
    }
    this.glow = glowTexture();
  }

  // ------------------------------------------------------------------ board
  mat(key, make) {
    if (!this.matCache.has(key)) this.matCache.set(key, make());
    return this.matCache.get(key);
  }
  discMat(type) {
    const c = SPACES[type].color;
    return this.mat('disc:' + type, () => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: type === 'start' ? 0.12 : 0.35, roughness: 0.35, metalness: 0.15 }));
  }
  rimMat(type) {
    return this.mat('rim:' + type, () => {
      const m = new THREE.MeshBasicMaterial({ color: hdr(SPACES[type].color, type === 'hole' ? 3.5 : type === 'start' ? 1.4 : 2.2) });
      m.userData.base = m.color.clone();
      m.userData.phase = Math.random() * 6;
      return m;
    });
  }
  glowMat(hex, k = 2.5) {
    return this.mat('glow:' + hex + k, () => new THREE.MeshBasicMaterial({ color: hdr(hex, k) }));
  }
  litMat(hex, rough = 0.5, metal = 0, emissive = 0) {
    return this.mat(`lit:${hex}:${rough}:${metal}:${emissive}`, () => new THREE.MeshStandardMaterial({ color: hex, roughness: rough, metalness: metal, emissive: hex, emissiveIntensity: emissive }));
  }
  symbolTex(text) {
    return this.mat('sym:' + text, () =>
      canvasTex(256, 256, (g, w) => {
        g.font = `900 ${text.length > 3 ? 70 : text.length > 2 ? 92 : 132}px "Trebuchet MS", system-ui, sans-serif`;
        g.textAlign = 'center';
        g.textBaseline = 'middle';
        g.lineWidth = 14;
        g.strokeStyle = 'rgba(0,0,0,0.35)';
        g.strokeText(text, w / 2, w / 2 + 6);
        g.fillStyle = '#fff';
        g.fillText(text, w / 2, w / 2 + 6);
      }),
    );
  }

  /** Build board `id` with the given space types / traps / golden planet. */
  setBoard(id, types, traps = {}, golden = -1) {
    const b = getBoard(id);
    if (this.board?.id === b.id && this.spaceObjs) {
      this.setTypes(types || b.nodes.map((n) => n.type));
      this.setTraps(traps);
      this.setGolden(golden, false);
      return;
    }
    this.clearBoard();
    this.board = b;
    const G = this.boardGroup;
    const theme = b.theme;
    this.scene.background = this.tex[theme === 'asteroids' || theme === 'sun' ? 'nebula_warm' : 'nebula_blue'];
    this.scene.backgroundIntensity = 0.85;
    this.scene.backgroundRotation = new THREE.Euler(0, id * 1.3, 0);
    this.center = V(b.center);
    this.radius = b.radius;
    // the sun board is bright on its own: higher bloom threshold and a bit less exposure keep the figures readable
    const hot = theme === 'sun';
    this.bloom.threshold = hot ? 0.97 : 0.9;
    this.bloom.strength = hot ? 0.5 : 0.6;
    this.renderer.toneMappingExposure = hot ? 0.92 : 1.0;
    this.sun.target.position.copy(this.center);
    this.sun.position.copy(this.center).add(new THREE.Vector3(28, 46, 18));

    this.usedSpots = [];
    this.buildDecor(b);
    this.buildTraffic(b);
    this.usedSpots = [];
    this.buildPaths(b);
    this.buildProps(b);
    this.spaceObjs = b.nodes.map((n, i) => this.buildSpace(b, i));
    this.types = b.nodes.map(() => null);
    this.setTypes(types || b.nodes.map((n) => n.type));
    this.traps = {};
    this.setTraps(traps);
    this.buildGolden();
    this.setGolden(golden, false);
    this.arrows = [];
    for (const f of this.figures) f?.snap();
  }

  clearBoard() {
    const G = this.boardGroup;
    G.traverse((o) => {
      if (o.isMesh || o.isInstancedMesh || o.isSprite || o.isPoints) {
        if (o.userData.ownGeo) o.geometry.dispose();
      }
    });
    G.clear();
    this.spinners = [];
    this.updaters = [];
    this.spaceObjs = null;
    this.golden = null;
  }

  spin(obj, rate, bob = 0, bobSpeed = 2) {
    this.spinners.push({ obj, rate, bob, bobSpeed, base: obj.position.y, phase: Math.random() * 6 });
    return obj;
  }

  model(name, scale = 1) {
    const m = this.models[name].clone(true);
    m.scale.setScalar(scale);
    return m;
  }

  nodePos(i) {
    return V(this.board.nodes[i].pos);
  }

  buildSpace(b, i) {
    const n = b.nodes[i];
    const g = new THREE.Group();
    g.position.copy(V(n.pos));
    this.boardGroup.add(g);
    this.buildSupport(b, i, g);
    // the space itself: a metal-rimmed tile (Blender) whose top takes the colour of the space type
    const tile = this.model('tile');
    tile.position.y = DISC_TOP - 0.16;
    let disc = null;
    tile.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = false;
      o.receiveShadow = true;
      if (o.material.name === 'Top') disc = o;
    });
    const rim = new THREE.Mesh(this.geo('rim', () => new THREE.TorusGeometry(0.88, 0.03, 8, 56)), this.rimMat('blue'));
    rim.rotation.x = Math.PI / 2;
    rim.position.y = DISC_TOP - 0.035;
    const icon = new THREE.Group();
    g.add(tile, rim, icon);
    // reading direction of the symbol: along the path
    const nx = n.next.length ? b.nodes[n.next[0]].pos : [n.pos[0] + 1, 0, n.pos[2]];
    const yaw = Math.atan2(nx[0] - n.pos[0], nx[2] - n.pos[2]);
    return { g, disc, rim, icon, yaw, trap: null };
  }

  /** What holds a space up: a column down to the ground (moon), a rock (asteroids) or a glowing keel. */
  buildSupport(b, i, g) {
    const n = b.nodes[i];
    if (b.theme === 'moon') {
      const h = n.pos[1] - moonGround(n.pos[0], n.pos[2]);
      const len = h + 0.5;
      const col = new THREE.Mesh(this.geo('column', () => new THREE.CylinderGeometry(0.3, 0.42, 1, 20)), this.litMat('#c3c7d2', 0.5, 0.35));
      col.scale.y = len;
      col.position.y = -0.1 - len / 2;
      col.castShadow = col.receiveShadow = true;
      g.add(col);
      if (h > 1.6) {
        const foot = new THREE.Mesh(this.geo('foot', () => new THREE.CylinderGeometry(0.7, 0.85, 0.35, 20)), this.litMat('#7d818c', 0.6, 0.4));
        foot.position.y = -h + 0.05;
        foot.receiveShadow = true;
        const band = new THREE.Mesh(this.geo('band', () => new THREE.TorusGeometry(0.33, 0.035, 8, 24)), this.glowMat(b.accent, 2.2));
        band.rotation.x = Math.PI / 2;
        band.position.y = -Math.min(h - 0.4, 1.1);
        g.add(foot, band);
      }
      return;
    }
    // no keel when another space hangs right below (the lift shaft)
    const below = b.nodes.some((m, j) => j !== i && Math.hypot(m.pos[0] - n.pos[0], m.pos[2] - n.pos[2]) < 1.5 && m.pos[1] < n.pos[1] && n.pos[1] - m.pos[1] < 4.5);
    if (b.theme === 'asteroids') {
      const rocks = this.models.rocks.children;
      const rock = rocks[i % rocks.length].clone();
      rock.material = this.mat('rockUnder', () => {
        const m = rock.material.clone();
        m.color.setRGB(0.5, 0.46, 0.43);
        return m;
      });
      rock.position.set(0, -0.72, 0);
      rock.scale.set(1.0, below ? 0.45 : 0.75, 1.0).multiplyScalar(1.0 + (i % 3) * 0.08);
      rock.rotation.set(0, i * 1.7, 0);
      rock.castShadow = rock.receiveShadow = true;
      g.add(rock);
      return;
    }
    if (below) return;
    const keel = new THREE.Mesh(this.geo('keel', () => new THREE.ConeGeometry(0.62, 1.1, 24)), this.litMat('#23252e', 0.35, 0.85));
    keel.rotation.x = Math.PI;
    keel.position.y = -0.66;
    const lamp = new THREE.Mesh(this.geo('keelLamp', () => new THREE.SphereGeometry(0.11, 12, 8)), this.glowMat(b.accent, 3));
    lamp.position.y = -1.25;
    g.add(keel, lamp);
  }

  geo(key, make) {
    return this.mat('geo:' + key, make);
  }

  setTypes(types) {
    if (!this.spaceObjs) return;
    types.forEach((t, i) => {
      if (this.types[i] === t) return;
      this.types[i] = t;
      const o = this.spaceObjs[i];
      if (o.disc) o.disc.material = this.discMat(t);
      o.rim.material = this.rimMat(t);
      o.icon.clear();
      this.buildIcon(o, t, i);
    });
  }

  buildIcon(o, type, i) {
    const S = SPACES[type];
    const icon = o.icon;
    if (S.symbol) {
      const plane = new THREE.Mesh(this.geo('sym', () => new THREE.PlaneGeometry(1.15, 1.15)), this.mat('symm:' + S.symbol, () => new THREE.MeshBasicMaterial({ map: this.symbolTex(S.symbol), transparent: true, depthWrite: false })));
      plane.rotation.order = 'YXZ';
      plane.rotation.set(-Math.PI / 2, o.yaw + Math.PI, 0);
      plane.position.y = DISC_TOP + 0.005;
      icon.add(plane);
    }
    const float = new THREE.Group();
    float.position.y = 0.95;
    // the symbol breathes a little on every space
    const sym = icon.children[0];
    if (sym) {
      const ph = Math.random() * 6;
      this.updaters.push((t) => {
        if (!sym.parent) return false;
        const k = 1 + Math.sin(t * 1.6 + ph) * 0.04;
        sym.scale.set(k, k, k);
        return true;
      });
    }
    switch (type) {
      case 'blue': {
        // a thin orbit ring with two sparks circling the space
        const orbit = new THREE.Group();
        orbit.position.y = DISC_TOP + 0.35;
        orbit.rotation.x = 0.35;
        const ring = new THREE.Mesh(this.geo('blueOrbit', () => new THREE.TorusGeometry(0.62, 0.012, 6, 48)), this.glowMat('#7fb0ff', 1.6));
        ring.rotation.x = Math.PI / 2;
        orbit.add(ring);
        for (const a of [0, Math.PI]) {
          const spark = new THREE.Mesh(this.geo('spark', () => new THREE.SphereGeometry(0.05, 8, 6)), this.glowMat('#cfe2ff', 3));
          spark.position.set(Math.cos(a) * 0.62, 0, Math.sin(a) * 0.62);
          orbit.add(spark);
        }
        icon.add(this.spin(orbit, [0, 1.1 + Math.random() * 0.4, 0]));
        float.position.y = -10;
        break;
      }
      case 'red': {
        // embers rising from a cracked, glowing core
        const core = new THREE.Mesh(this.geo('emberCore', () => new THREE.SphereGeometry(0.26, 16, 10)), this.glowMat('#ff5a2a', 2.6));
        core.scale.set(1, 0.4, 1);
        core.position.y = DISC_TOP + 0.08;
        icon.add(core);
        const embers = [];
        for (let k = 0; k < 4; k++) {
          const e = new THREE.Mesh(this.geo('ember', () => new THREE.SphereGeometry(0.045, 6, 5)), this.glowMat('#ffb347', 3.2));
          icon.add(e);
          embers.push({ e, ph: Math.random() * 6, r: 0.15 + Math.random() * 0.3, sp: 0.7 + Math.random() * 0.6 });
        }
        this.updaters.push((t) => {
          if (!core.parent) return false;
          core.scale.set(1 + Math.sin(t * 5) * 0.08, 0.4, 1 + Math.cos(t * 4) * 0.08);
          for (const m of embers) {
            const k = ((t * m.sp + m.ph) % 2) / 2;
            m.e.position.set(Math.cos(m.ph + t) * m.r, DISC_TOP + 0.1 + k * 1.1, Math.sin(m.ph + t) * m.r);
            m.e.scale.setScalar(1 - k);
          }
          return true;
        });
        float.position.y = -10;
        break;
      }
      case 'gacha': {
        const g = this.model('gacha', 0.78);
        g.rotation.y = o.yaw + Math.PI;
        g.position.y = DISC_TOP - 0.02;
        const reels = [];
        let lights = null;
        g.traverse((m) => {
          if (!m.isMesh) return;
          if (m.material.name === 'Reel') reels.push(m);
          if (m.material.name === 'Lights') {
            if (!lights) lights = m.material = m.material.clone();
            else m.material = lights;
          }
        });
        icon.add(g);
        g.traverse((m) => {
          if (m.isMesh && m.material.name === 'Screen') m.material.emissiveIntensity = 1.2;
        });
        const lamp = new THREE.PointLight('#5dffd0', 1.2, 4, 2);
        lamp.position.y = 1.4;
        icon.add(lamp);
        o.gacha = { reels, lights, spin: 0, ph: Math.random() * 6 };
        this.updaters.push((t, dt) => {
          if (!g.parent) return false;
          const G = o.gacha;
          if (G.spin > 0) {
            G.spin = Math.max(0, G.spin - dt);
            reels.forEach((r, k) => (r.rotation.x += dt * (14 + k * 3) * Math.min(1, G.spin / 0.6)));
            if (lights) lights.emissiveIntensity = 1.5 + Math.sin(t * 30) * 1.5;
          } else {
            reels.forEach((r, k) => (r.rotation.x += dt * 0.25 * (k + 1)));
            if (lights) lights.emissiveIntensity = 1.1 + Math.sin(t * 6 + G.ph) * 0.8;
          }
          return true;
        });
        float.position.y = -10;
        break;
      }
      case 'item': {
        const c = this.model('crate', 0.55);
        float.add(c);
        this.spin(float, [0.4, 1.1, 0], 0.12);
        break;
      }
      case 'event': {
        const m = new THREE.Mesh(this.geo('octa', () => new THREE.OctahedronGeometry(0.32)), this.glowMat(S.color, 2.2));
        float.add(m);
        this.spin(float, [0, 1.4, 0], 0.12);
        break;
      }
      case 'lucky': {
        const star = new THREE.Mesh(this.geo('star', () => starGeometry()), this.glowMat('#ffd84d', 3));
        float.add(star);
        const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: '#ffcc33', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.8 }));
        halo.scale.setScalar(1.6);
        float.add(halo);
        this.spin(float, [0, 1.8, 0], 0.15);
        break;
      }
      case 'hole': {
        const core = new THREE.Mesh(this.geo('holecore', () => new THREE.SphereGeometry(0.62, 32, 16)), this.mat('holecore', () => new THREE.MeshBasicMaterial({ color: 0x000000 })));
        core.scale.set(1, 0.12, 1);
        core.position.y = DISC_TOP;
        icon.add(core);
        const swirl = new THREE.Mesh(this.geo('swirl', () => swirlGeometry()), this.glowMat('#b44dff', 3));
        swirl.position.y = DISC_TOP + 0.05;
        icon.add(this.spin(swirl, [0, -2.6, 0]));
        float.position.y = -10;
        break;
      }
      case 'duel': {
        for (const s of [-1, 1]) {
          const blade = new THREE.Mesh(this.geo('blade', () => new THREE.BoxGeometry(0.08, 0.9, 0.08)), this.glowMat(s < 0 ? '#ff5555' : '#55aaff', 2.5));
          blade.rotation.z = s * 0.6;
          float.add(blade);
        }
        this.spin(float, [0, 1.2, 0], 0.1);
        break;
      }
      case 'shop': {
        const st = this.model('station', 0.55);
        float.add(st);
        float.position.y = 1.7;
        this.spin(float, [0, 0.5, 0], 0.1, 1);
        const light = new THREE.PointLight('#4de6ff', 4, 6, 2);
        light.position.y = 1.4;
        icon.add(light);
        break;
      }
      case 'worm': {
        const ring = new THREE.Mesh(this.geo('wormring', () => swirlGeometry(0.75, 3)), this.glowMat('#9a66ff', 3));
        ring.position.y = DISC_TOP + 0.08;
        icon.add(this.spin(ring, [0, 3.5, 0]));
        const core = new THREE.Mesh(this.geo('wormcore', () => new THREE.CircleGeometry(0.62, 40)), this.mat('wormcore', () => new THREE.MeshBasicMaterial({ color: hdr('#3a0f8a', 1.5) })));
        core.rotation.x = -Math.PI / 2;
        core.position.y = DISC_TOP + 0.01;
        icon.add(core);
        float.position.y = -10;
        break;
      }
      case 'start': {
        // a rotating beacon
        const beam = new THREE.Mesh(this.geo('beacon', () => new THREE.ConeGeometry(0.5, 2.2, 16, 1, true)), this.mat('beaconMat', () => new THREE.MeshBasicMaterial({ color: hdr('#9fb4ff', 1.2), transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })));
        beam.position.y = DISC_TOP + 1.1;
        beam.rotation.z = 0.5;
        const pivot = new THREE.Group();
        pivot.add(beam);
        icon.add(this.spin(pivot, [0, 1.6, 0]));
        if (this.models.flag) {
          const flag = this.model('flag', 1.6);
          flag.position.set(0.55, DISC_TOP, 0);
          icon.add(flag);
        }
        float.position.y = -10;
        break;
      }
      default:
        float.position.y = -10;
    }
    if (float.children.length) icon.add(float);
  }

  /** The slot machine on `space` spins its reels and flashes (played with the 'slot' event). */
  spinGacha(space, seconds = 2.4) {
    const o = this.spaceObjs?.[space];
    if (o?.gacha) o.gacha.spin = seconds;
  }

  setTraps(traps) {
    if (!this.spaceObjs) return;
    const want = new Map(Object.entries(traps || {}).map(([k, v]) => [+k, v]));
    for (const [i, o] of this.spaceObjs.entries()) {
      const owner = want.has(i) ? want.get(i) : null;
      if ((o.trapOwner ?? null) === owner) continue;
      if (o.trap) o.g.remove(o.trap);
      o.trap = null;
      o.trapOwner = owner;
      if (owner == null) continue;
      const t = new THREE.Group();
      for (let k = 0; k < 6; k++) {
        const spike = new THREE.Mesh(this.geo('spike', () => new THREE.ConeGeometry(0.09, 0.35, 8)), this.glowMat('#ff2a1a', 2.5));
        const a = (k / 6) * Math.PI * 2;
        spike.position.set(Math.cos(a) * 0.5, 0.25, Math.sin(a) * 0.5);
        t.add(spike);
      }
      const orb = new THREE.Mesh(this.geo('trapOrb', () => new THREE.SphereGeometry(0.14, 16, 8)), this.glowMat(this.playerColor(owner), 3));
      orb.position.y = 0.35;
      t.add(orb);
      o.g.add(t);
      o.trap = this.spin(t, [0, 1.5, 0]);
    }
  }

  /** The roads between the spaces: smooth curved ribbons with curbs and glowing side strips, chevrons show the way. */
  buildPaths(b) {
    const N = b.nodes;
    const P = (i) => V(N[i].pos);
    const style = {
      moon: { road: '#9a9eaa', tone: 0.9 },
      asteroids: { road: '#58617a', tone: 0.75 },
      blackhole: { road: '#4a3f6e', tone: 0.7 },
      sun: { road: '#6e5248', tone: 0.75 },
    }[b.theme] || { road: '#666', tone: 0.8 };
    const W = 0.56, TOP = 0.045, TH = 0.18, CW = 0.09, CH = 0.045, TRIM = 0.84;
    const road = [[-W, TOP, 0], [W, TOP, 1], [W, TOP - TH, 1], [-W, TOP - TH, 0]];
    const curbs = [-1, 1].map((s) => [[s * (W - CW), TOP - 0.01, 0], [s * W, TOP - 0.01, 0], [s * W, TOP + CH, 0], [s * (W - CW), TOP + CH, 0]]);
    const glow = [-1, 1].map((s) => [[s * (W + 0.004), TOP - 0.035, 0], [s * (W + 0.004), TOP - 0.11, 0]]);
    const out = { road: [], curb: [], glow: [] };
    const chevrons = [];
    const up = new THREE.Vector3(0, 1, 0);
    for (const [i, n] of N.entries()) {
      for (const j of n.next) {
        const A = P(i), B = P(j);
        const L = A.distanceTo(B);
        const pv = b.prev[i].length === 1 ? P(b.prev[i][0]) : A;
        const nx = N[j].next.length === 1 ? P(N[j].next[0]) : B;
        const m0 = B.clone().sub(pv).normalize().multiplyScalar(L);
        const m1 = nx.clone().sub(A).normalize().multiplyScalar(L);
        const S = Math.max(6, Math.round(L * 2.5));
        const frames = [];
        let lat = null;
        let arc = 0;
        // the ribbon starts and ends at the tile's edge, so nothing pokes through the space
        const t0 = Math.min(0.45, TRIM / L), t1 = 1 - t0;
        for (let k = 0; k <= S; k++) {
          const t = t0 + (t1 - t0) * (k / S), t2 = t * t, t3 = t2 * t;
          const p = A.clone().multiplyScalar(2 * t3 - 3 * t2 + 1).addScaledVector(m0, t3 - 2 * t2 + t).addScaledVector(B, -2 * t3 + 3 * t2).addScaledVector(m1, t3 - t2);
          const T = A.clone().multiplyScalar(6 * t2 - 6 * t).addScaledVector(m0, 3 * t2 - 4 * t + 1).addScaledVector(B, -6 * t2 + 6 * t).addScaledVector(m1, 3 * t2 - 2 * t).normalize();
          const flat = Math.hypot(T.x, T.z);
          if (flat > 0.25 || !lat) {
            const h = flat > 0.05 ? T : B.clone().sub(A).setY(0);
            if (h.lengthSq() < 1e-6) h.set(1, 0, 0);
            const l = new THREE.Vector3().crossVectors(h, up).normalize();
            if (flat > 0.25 || !lat) lat = l;
          }
          const nrm = new THREE.Vector3().crossVectors(lat, T).normalize();
          if (k) arc += p.distanceTo(frames[k - 1].p);
          frames.push({ p, T, lat: lat.clone(), nrm, arc });
        }
        sweep(out.road, frames, road, true);
        for (const c of curbs) sweep(out.curb, frames, c, true);
        for (const c of glow) sweep(out.glow, frames, c, false);
        const mid = frames[Math.round(S / 2)];
        chevrons.push(mid);
      }
    }
    const roadTex = this.mat('roadTex', () => {
      const t = canvasTex(128, 256, (g, w, h) => {
        g.fillStyle = '#8a8a8a';
        g.fillRect(0, 0, w, h);
        for (let k = 0; k < 900; k++) {
          g.fillStyle = `rgba(${Math.random() < 0.5 ? '255,255,255' : '0,0,0'},${(Math.random() * 0.05).toFixed(3)})`;
          g.fillRect(Math.random() * w, Math.random() * h, 3, 3);
        }
        g.fillStyle = 'rgba(0,0,0,0.35)';
        g.fillRect(0, 0, w, 4);
        g.fillStyle = 'rgba(255,255,255,0.18)';
        g.fillRect(0, 4, w, 2);
        g.fillStyle = 'rgba(0,0,0,0.18)';
        g.fillRect(w * 0.5 - 1, 0, 2, h);
        g.fillStyle = 'rgba(255,255,255,0.22)';
        g.fillRect(6, 0, 3, h);
        g.fillRect(w - 9, 0, 3, h);
      });
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.anisotropy = 8;
      return t;
    });
    const pbr = this.tex.road_albedo
      ? { map: this.tex.road_albedo, normalMap: this.tex.road_normal, normalScale: new THREE.Vector2(0.9, 0.9), roughnessMap: this.tex.road_rough, roughness: 1, metalness: 0.55 }
      : { map: roadTex, roughness: 0.62, metalness: 0.35 };
    const mats = {
      road: new THREE.MeshStandardMaterial({ color: new THREE.Color(style.road).multiplyScalar(1.25), ...pbr }),
      curb: new THREE.MeshStandardMaterial({ color: '#e4e7ef', roughness: 0.3, metalness: 0.75 }),
      glow: new THREE.MeshBasicMaterial({ color: hdr(b.accent, 2.4), side: THREE.DoubleSide }),
    };
    for (const key of ['road', 'curb', 'glow']) {
      const d = out[key];
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(d.flatMap((v) => v.p), 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(d.flatMap((v) => v.n), 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(d.flatMap((v) => v.uv), 2));
      const mesh = new THREE.Mesh(geo, mats[key]);
      mesh.userData.ownGeo = true;
      mesh.receiveShadow = key !== 'glow';
      mesh.castShadow = key === 'road';
      this.boardGroup.add(mesh);
    }
    // chevrons along the direction of travel
    const shape = new THREE.Shape();
    shape.moveTo(-0.28, -0.12);
    shape.lineTo(0, 0.14);
    shape.lineTo(0.28, -0.12);
    shape.lineTo(0.28, -0.26);
    shape.lineTo(0, -0.02);
    shape.lineTo(-0.28, -0.26);
    shape.closePath();
    const cg = new THREE.ShapeGeometry(shape);
    cg.rotateX(-Math.PI / 2); // point along +z, lie flat
    const chev = new THREE.InstancedMesh(cg, new THREE.MeshBasicMaterial({ color: hdr(b.accent, 2.6), side: THREE.DoubleSide }), chevrons.length * 2);
    const m4 = new THREE.Matrix4();
    chevrons.forEach((f, k) => {
      const x = f.lat.clone().negate();
      for (const [o, d] of [[0, -0.22], [1, 0.22]]) {
        const pos = f.p.clone().addScaledVector(f.nrm, TOP + 0.006).addScaledVector(f.T, d);
        m4.makeBasis(x, f.nrm, f.T).setPosition(pos);
        chev.setMatrixAt(k * 2 + o, m4);
      }
    });
    chev.userData.ownGeo = true;
    this.boardGroup.add(chev);
  }

  /** Toll gates in front of paid paths and switch signals at the switch junctions. */
  buildProps(b) {
    this.switchObjs = {};
    for (const [i, n] of b.nodes.entries()) {
      if (n.toll && b.prev[i].length) {
        const A = this.nodePos(b.prev[i][0]), B = this.nodePos(i);
        const gate = this.model('gate', 0.62);
        const M = A.clone().lerp(B, 0.6);
        gate.position.copy(M).add(new THREE.Vector3(0, 0.03, 0));
        gate.rotation.y = Math.atan2(B.x - A.x, B.z - A.z);
        gate.traverse((o) => o.isMesh && (o.castShadow = true));
        this.boardGroup.add(gate);
        const label = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.badgeTex(`🚧 ${n.toll} 🪙`), transparent: true, depthWrite: false }));
        label.scale.set(1.9, 0.75, 1);
        label.position.copy(M).add(new THREE.Vector3(0, 3.65, 0));
        this.boardGroup.add(this.spin(label, [0, 0, 0], 0.08, 2));
      }
      if (n.switch) {
        const P = this.nodePos(i);
        const ahead = new THREE.Vector3();
        for (const j of n.next) ahead.add(this.nodePos(j).sub(P).setY(0).normalize());
        const side = new THREE.Vector3(-ahead.z, 0, ahead.x).normalize();
        if (side.dot(P.clone().sub(this.center).setY(0)) < 0) side.negate();
        const post = this.model('switch', 0.75);
        post.position.copy(P).addScaledVector(side, 1.55).add(new THREE.Vector3(0, -0.12, 0));
        post.traverse((o) => o.isMesh && (o.castShadow = true));
        this.boardGroup.add(post);
        const lamp = new THREE.PointLight('#4de6ff', 3, 5, 2);
        lamp.position.set(0, 2.9, 0);
        post.add(lamp);
        this.switchObjs[i] = { post, yaw: null, target: 0, whirl: 0 };
      }
    }
  }

  badgeTex(text) {
    return this.mat('badge:' + text, () =>
      canvasTex(256, 100, (g, w, h) => {
        g.fillStyle = 'rgba(16,20,40,0.82)';
        g.beginPath();
        g.roundRect(4, 4, w - 8, h - 8, 40);
        g.fill();
        g.lineWidth = 5;
        g.strokeStyle = '#ffcf4d';
        g.stroke();
        g.font = '800 50px Fredoka, "Trebuchet MS", system-ui, sans-serif';
        g.textAlign = 'center';
        g.textBaseline = 'middle';
        g.fillStyle = '#fff';
        g.fillText(text, w / 2, h / 2 + 3);
      }),
    );
  }

  /** Point the switch signals at the way each switch currently leads (whirl them when they just flipped). */
  setSwitches(switches, flipped = false) {
    if (!this.board || !this.switchObjs) return;
    for (const [k, o] of Object.entries(this.switchObjs)) {
      const i = +k;
      const to = switchTarget(this.board, switches || {}, i);
      const d = this.nodePos(to).sub(this.nodePos(i));
      const yaw = Math.atan2(-d.z, d.x);
      if (o.yaw == null) o.post.rotation.y = o.yaw = yaw;
      o.target = yaw;
      if (flipped) o.whirl = 1;
    }
  }

  planet(texName, radius, pos, { ring = null, glow = '#88aaff', spinRate = 0.01 } = {}) {
    const g = new THREE.Group();
    g.position.copy(pos);
    const sphere = new THREE.Mesh(new THREE.SphereGeometry(radius, 64, 32), new THREE.MeshStandardMaterial({ map: this.tex[texName], roughness: 0.9, metalness: 0 }));
    sphere.userData.ownGeo = true;
    sphere.rotation.z = 0.35;
    g.add(this.spin(sphere, [0, spinRate, 0]));
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: glow, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.55 }));
    halo.scale.setScalar(radius * 2.9);
    g.add(halo);
    if (ring) {
      const tex = canvasTex(512, 8, (c, w, h) => {
        const grd = c.createLinearGradient(0, 0, w, 0);
        grd.addColorStop(0, 'rgba(0,0,0,0)');
        for (let k = 1; k < 10; k++) grd.addColorStop(k / 10, `rgba(${ring},${(0.25 + 0.55 * Math.abs(Math.sin(k * 1.7))).toFixed(2)})`);
        grd.addColorStop(1, 'rgba(0,0,0,0)');
        c.fillStyle = grd;
        c.fillRect(0, 0, w, h);
      });
      const geo = new THREE.RingGeometry(radius * 1.4, radius * 2.3, 128, 1);
      const pos2 = geo.attributes.position, uv = geo.attributes.uv;
      for (let k = 0; k < pos2.count; k++) {
        const r = Math.hypot(pos2.getX(k), pos2.getY(k));
        uv.setXY(k, (r - radius * 1.4) / (radius * 0.9), 0.5);
      }
      const ringMesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, side: THREE.DoubleSide, depthWrite: false }));
      ringMesh.userData.ownGeo = true;
      ringMesh.rotation.set(-Math.PI / 2 + 0.35, 0, 0.25);
      g.add(ringMesh);
    }
    this.boardGroup.add(g);
    return g;
  }

  buildDecor(b) {
    const G = this.boardGroup;
    const C = this.center;
    const R = this.radius;
    const A = b.anchors || {};
    if (b.theme === 'moon') {
      // the island is built in Blender from the same height formula as moonGround(), at real size
      const island = this.model('moon_island');
      G.add(island);
      const T = A.tower;
      const tower = this.model('tower');
      tower.position.set(T[0], moonGround(T[0], T[2]) - 0.4, T[2]);
      G.add(tower);
      const towerLight = new THREE.PointLight('#9fd3ff', 8, 14, 2);
      towerLight.position.set(T[0], 6, T[2]);
      G.add(towerLight);
      for (const s of [3.2, 2.6, 2.3]) {
        const spot = this.groundSpot(b, s * 1.6 + 1.4);
        if (!spot) continue;
        const d = this.model('dome', s);
        d.position.copy(spot).add(new THREE.Vector3(0, -0.1, 0));
        G.add(d);
        const l = new THREE.PointLight('#ffd890', 2.5, 10, 2);
        l.position.copy(spot).add(new THREE.Vector3(0, 2, 0));
        G.add(l);
      }
      // the launch pad district: rocket on a plated pad, warning lights
      const pad = A.pad || [24, 0, -7];
      const padMesh = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.4, 0.3, 32), this.deckMat('#8e939f'));
      padMesh.userData.ownGeo = true;
      planarUV(padMesh.geometry, 0.25);
      padMesh.position.set(pad[0], moonGround(pad[0], pad[2]) + 0.1, pad[2]);
      padMesh.receiveShadow = true;
      G.add(padMesh);
      const rocket = this.model('rocket', 1.25);
      rocket.position.set(pad[0], padMesh.position.y + 0.1, pad[2]);
      G.add(rocket);
      for (let k = 0; k < 8; k++) {
        const a = (k / 8) * Math.PI * 2;
        const lamp = new THREE.Mesh(this.geo('padLamp', () => new THREE.SphereGeometry(0.12, 10, 8)), this.glowMat(k % 2 ? '#ff4040' : '#ffffff', 3));
        lamp.position.set(pad[0] + Math.cos(a) * 3.0, padMesh.position.y + 0.3, pad[2] + Math.sin(a) * 3.0);
        G.add(lamp);
        this.updaters.push((t) => {
          lamp.visible = Math.sin(t * 4 + k * 0.8) > 0;
          return true;
        });
      }
      const dishSpot = this.groundSpot(b, 3.2);
      if (dishSpot) {
        const dish = this.model('satellite', 2.2);
        dish.position.copy(dishSpot);
        dish.rotation.y = 0.8;
        G.add(dish);
      }
      this.planet('planet_earth', 42, C.clone().add(new THREE.Vector3(-320, 95, -210)), { glow: '#6ab0ff', spinRate: 0.008 });
    } else if (b.theme === 'asteroids') {
      const variants = this.models.rocks.children;
      const ring = new THREE.Group();
      const rockMat = variants[0].material.clone();
      rockMat.color.setRGB(0.3, 0.27, 0.25);
      for (const [k, v] of variants.entries()) {
        const count = 32;
        const inst = new THREE.InstancedMesh(v.geometry, rockMat, count);
        const m4 = new THREE.Matrix4();
        for (let n = 0; n < count; n++) {
          const a = Math.random() * Math.PI * 2;
          const r = R + rand(14, 60);
          const s = rand(0.5, 3.2) * (Math.random() < 0.08 ? 2.2 : 1);
          m4.compose(
            new THREE.Vector3(Math.cos(a) * r, rand(-22, 14), Math.sin(a) * r),
            new THREE.Quaternion().setFromEuler(new THREE.Euler(rand(0, 6), rand(0, 6), rand(0, 6))),
            new THREE.Vector3(s, s * rand(0.6, 1), s * rand(0.6, 1.1)),
          );
          inst.setMatrixAt(n, m4);
        }
        inst.castShadow = false;
        ring.add(inst);
      }
      ring.position.copy(C);
      G.add(this.spin(ring, [0, 0.008, 0]));
      // the mining outpost: a drill tower on a big rock with ore lights
      if (A.mine) {
        const M = V(A.mine);
        const base = variants[2].clone();
        base.material = rockMat;
        base.scale.set(4.2, 2.6, 4.2);
        base.position.copy(M).add(new THREE.Vector3(0, -3.2, 0));
        G.add(base);
        const drill = this.model('tower', 0.32);
        drill.position.copy(M).add(new THREE.Vector3(0, -1.0, 0));
        G.add(drill);
        for (let k = 0; k < 6; k++) {
          const a = (k / 6) * Math.PI * 2;
          const ore = new THREE.Mesh(this.geo('ore', () => new THREE.OctahedronGeometry(0.35)), this.glowMat('#ffb347', 2.4));
          ore.position.copy(M).add(new THREE.Vector3(Math.cos(a) * 3.2, -1.3 + Math.sin(k) * 0.4, Math.sin(a) * 3.2));
          G.add(this.spin(ore, [0.4, 0.7, 0.2], 0.1));
        }
        const l = new THREE.PointLight('#ffb060', 8, 14, 2);
        l.position.copy(M).add(new THREE.Vector3(0, 2, 0));
        G.add(l);
      }
      // a few big boulders inside the eight, slowly tumbling
      for (const [x, y, z, s] of [[0, -3, 0, 3.2], [-14, 9, -4, 1.8], [15, -9, 4, 2.2], [3, 16, 12, 1.4]]) {
        const rock = variants[(x + 30) % variants.length].clone();
        rock.material = rockMat;
        rock.scale.setScalar(s);
        rock.position.set(x, y, z);
        G.add(this.spin(rock, [0.05, 0.08, 0.03], 0.4, 0.5));
      }
      this.planet('planet_gas', 85, C.clone().add(new THREE.Vector3(260, -40, -330)), { ring: '230,200,160', glow: '#ffb070', spinRate: 0.01 });
      this.planet('planet_rock', 14, C.clone().add(new THREE.Vector3(-180, 60, 150)), { glow: '#ff8855' });
    } else if (b.theme === 'blackhole') {
      const HY = A.holeY ?? -19;
      const holePos = new THREE.Vector3(0, HY, 0);
      // the gravity well: a glowing space-time grid funnel down into the hole
      const prof = [];
      for (let k = 0; k <= 64; k++) {
        const r = 5.4 + (40 - 5.4) * (k / 64) ** 1.3;
        prof.push(new THREE.Vector2(r, -1.5 - 13.5 * Math.pow(Math.max(0, 34 - r) / 24, 1.6) + (r > 34 ? -0.02 * (r - 34) : 0)));
      }
      const funnelGeo = new THREE.LatheGeometry(prof, 160);
      const gridTex = canvasTex(64, 64, (g, w, h) => {
        g.clearRect(0, 0, w, h);
        g.fillStyle = 'rgba(255,255,255,0.9)';
        g.fillRect(0, 0, w, 2);
        g.fillRect(0, 0, 2, h);
        g.fillStyle = 'rgba(255,255,255,0.12)';
        g.fillRect(0, 2, w, h - 2);
      });
      gridTex.wrapS = gridTex.wrapT = THREE.RepeatWrapping;
      gridTex.repeat.set(48, 22);
      const funnel = new THREE.Mesh(funnelGeo, new THREE.MeshBasicMaterial({ map: gridTex, color: hdr('#7a4dff', 0.9), transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
      funnel.userData.ownGeo = true;
      G.add(funnel);
      this.updaters.push((t) => {
        gridTex.offset.set(t * 0.01, -t * 0.05);
      });
      const hole = new THREE.Mesh(new THREE.SphereGeometry(4.6, 48, 24), new THREE.MeshBasicMaterial({ color: 0x000000 }));
      hole.userData.ownGeo = true;
      hole.position.copy(holePos);
      G.add(hole);
      const disk = new THREE.Mesh(new THREE.RingGeometry(5.0, 12.5, 160, 1), accretionMaterial());
      disk.userData.ownGeo = true;
      disk.rotation.x = -Math.PI / 2 + 0.08;
      disk.position.copy(holePos);
      G.add(disk);
      this.updaters.push((t) => (disk.material.uniforms.time.value = t));
      const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: '#ff9a4d', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.6 }));
      halo.scale.setScalar(18);
      halo.position.copy(holePos);
      G.add(halo);
      const photon = new THREE.Mesh(new THREE.TorusGeometry(4.75, 0.07, 8, 96), new THREE.MeshBasicMaterial({ color: hdr('#ffd9a0', 4) }));
      photon.userData.ownGeo = true;
      photon.position.copy(holePos);
      G.add(photon);
      this.updaters.push(() => photon.lookAt(this.camera.position));
      const light = new THREE.PointLight('#ff8a40', 120, 70, 1.4);
      light.position.copy(holePos).add(new THREE.Vector3(0, 7, 0));
      G.add(light);
      // the gravity lift
      if (A.lift) {
        const [x, , z, y0, y1] = A.lift;
        const lift = this.model('lift');
        lift.scale.set(1, (y1 - y0) / 14, 1);
        lift.position.set(x, y0, z);
        G.add(lift);
        const beam = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, y1 - y0, 24, 1, true), new THREE.MeshBasicMaterial({ color: hdr('#b46dff', 0.6), transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
        beam.userData.ownGeo = true;
        beam.position.set(x, (y0 + y1) / 2, z);
        G.add(beam);
      }
      // the orbital station outside the ring
      if (A.station) {
        const S = V(A.station);
        const st = this.model('station', 3.4);
        st.position.copy(S).add(new THREE.Vector3(0, 2.5, 0));
        st.rotation.x = 0.35;
        G.add(this.spin(st, [0, 0.15, 0], 0.3, 0.8));
        const l = new THREE.PointLight('#5de0ff', 14, 24, 2);
        l.position.copy(S).add(new THREE.Vector3(0, 3, 0));
        G.add(l);
        // a plated platform under the station loop
        const plat = new THREE.Mesh(new THREE.RingGeometry(27.5, 34, 96, 1, 0.95, 1.25), this.deckMat('#4a4260'));
        plat.userData.ownGeo = true;
        planarUV(plat.geometry, 0.25, true);
        plat.rotation.x = -Math.PI / 2;
        plat.position.y = 0.55;
        plat.receiveShadow = true;
        G.add(plat);
      }
      this.planet('planet_ice', 30, C.clone().add(new THREE.Vector3(-240, 80, -260)), { ring: '190,170,255', glow: '#a080ff' });
    } else {
      const UP = A.upperY ?? 8.5;
      const sunPos = new THREE.Vector3(0, A.sunY ?? 4.2, 0);
      const sunMesh = new THREE.Mesh(new THREE.SphereGeometry(6.4, 64, 32), sunMaterial());
      sunMesh.userData.ownGeo = true;
      sunMesh.position.copy(sunPos);
      G.add(sunMesh);
      this.updaters.push((t) => (sunMesh.material.uniforms.time.value = t));
      for (const [s, o] of [[20, 0.5], [38, 0.16]]) {
        const corona = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: '#ff8a26', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: o }));
        corona.scale.setScalar(s);
        corona.position.copy(sunPos);
        G.add(corona);
      }
      const light = new THREE.PointLight('#ffa050', 70, 90, 1.5);
      light.position.copy(sunPos);
      G.add(light);
      for (let p = 0; p < 5; p++) {
        const arc = new THREE.Group();
        arc.position.copy(sunPos);
        arc.rotation.set(rand(-0.4, 0.4), (p / 5) * Math.PI * 2, rand(-0.3, 0.3));
        const pts = [];
        for (let k = 0; k <= 20; k++) {
          const a = (k / 20) * Math.PI;
          pts.push(new THREE.Vector3(Math.cos(a) * 2.8, 5.0 + Math.sin(a) * 2.6, 0));
        }
        const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.3, 8), new THREE.MeshBasicMaterial({ color: hdr('#ff6a10', 3) }));
        tube.userData.ownGeo = true;
        arc.add(tube);
        G.add(this.spin(arc, [0, 0.05 + p * 0.01, 0]));
      }
      // the upper deck: a ring platform around the sun, held by struts
      const deckGeo = new THREE.LatheGeometry([new THREE.Vector2(11.9, -0.12), new THREE.Vector2(15.1, -0.12), new THREE.Vector2(15.3, -0.35), new THREE.Vector2(14.6, -0.75), new THREE.Vector2(12.2, -0.75), new THREE.Vector2(11.7, -0.35), new THREE.Vector2(11.9, -0.12)].reverse(), 128);
      const deck = new THREE.Mesh(deckGeo, this.deckMat('#4d5160'));
      planarUV(deckGeo, 0.22);
      deck.userData.ownGeo = true;
      deck.position.y = UP - 0.06;
      deck.receiveShadow = deck.castShadow = true;
      G.add(deck);
      for (const r of [11.72, 15.28]) {
        const edge = new THREE.Mesh(new THREE.TorusGeometry(r, 0.05, 8, 160), this.glowMat('#ff8c26', 2.6));
        edge.userData.ownGeo = true;
        edge.rotation.x = Math.PI / 2;
        edge.position.y = UP - 0.36;
        G.add(edge);
      }
      for (let k = 0; k < 8; k++) {
        const a = (k / 8) * Math.PI * 2 + 0.2;
        const top = new THREE.Vector3(Math.cos(a) * 13.4, UP - 0.7, Math.sin(a) * 13.4);
        const bot = new THREE.Vector3(Math.cos(a) * 10.3, 1.4, Math.sin(a) * 10.3);
        const strut = new THREE.Mesh(this.geo('strut', () => new THREE.CylinderGeometry(0.16, 0.22, 1, 12)), this.litMat('#555a66', 0.35, 0.85));
        strut.position.copy(top).add(bot).multiplyScalar(0.5);
        strut.scale.y = top.distanceTo(bot);
        strut.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), top.clone().sub(bot).normalize());
        strut.castShadow = true;
        G.add(strut);
      }
      const forge = new THREE.Group();
      forge.position.set(0, 1.2, 0);
      for (let k = 0; k < 18; k++) {
        const a = (k / 18) * Math.PI * 2;
        const seg = new THREE.Mesh(this.geo('forge', () => new THREE.BoxGeometry(0.6, 0.5, 2.6)), this.litMat('#30333d', 0.3, 0.95));
        seg.position.set(Math.cos(a) * 10, 0, Math.sin(a) * 10);
        seg.rotation.y = -a;
        const lamp = new THREE.Mesh(this.geo('lamp', () => new THREE.SphereGeometry(0.2, 12, 8)), this.glowMat('#ff8a26', 3));
        lamp.position.set(Math.cos(a) * 10, 0.4, Math.sin(a) * 10);
        forge.add(seg, lamp);
      }
      G.add(this.spin(forge, [0, -0.06, 0]));
      // the cooling basin: a glowing coolant pool with pipes
      if (A.basin) {
        const Bp = V(A.basin);
        const rim = new THREE.Mesh(new THREE.TorusGeometry(5.2, 0.5, 12, 64), this.litMat('#3a3d48', 0.35, 0.85));
        rim.userData.ownGeo = true;
        rim.rotation.x = Math.PI / 2;
        rim.position.copy(Bp).add(new THREE.Vector3(0, -0.6, 0));
        G.add(rim);
        const pool = new THREE.Mesh(new THREE.CircleGeometry(5.0, 48), new THREE.MeshStandardMaterial({ color: '#1fd9ff', emissive: '#19b8e8', emissiveIntensity: 0.9, roughness: 0.1, metalness: 0.2, transparent: true, opacity: 0.85 }));
        pool.userData.ownGeo = true;
        pool.rotation.x = -Math.PI / 2;
        pool.position.copy(Bp).add(new THREE.Vector3(0, -0.5, 0));
        G.add(pool);
        this.updaters.push((t) => {
          pool.material.emissiveIntensity = 0.8 + Math.sin(t * 1.3) * 0.25;
          return true;
        });
        for (const s of [-1, 1]) {
          const pipe = new THREE.Mesh(new THREE.TorusGeometry(2.4, 0.25, 10, 32, Math.PI), this.litMat('#7a7f8e', 0.3, 0.9));
          pipe.userData.ownGeo = true;
          pipe.position.copy(Bp).add(new THREE.Vector3(s * 6.4, -0.6, 0));
          pipe.rotation.y = s > 0 ? 0 : Math.PI;
          G.add(pipe);
        }
        const steam = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: '#9ff2ff', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.35 }));
        steam.scale.setScalar(9);
        steam.position.copy(Bp).add(new THREE.Vector3(0, 1.5, 0));
        G.add(steam);
      }
      this.planet('planet_rock', 26, C.clone().add(new THREE.Vector3(280, 70, 190)), { glow: '#ff7744' });
      this.planet('planet_ice', 40, C.clone().add(new THREE.Vector3(-260, -30, -240)), { ring: '220,220,240', glow: '#88bbff' });
    }
  }

  /** Hex-plated deck material (procedural texture) tinted with `hex`. */
  deckMat(hex) {
    return this.mat('deck:' + hex, () =>
      this.tex.deck_albedo
        ? new THREE.MeshStandardMaterial({ color: new THREE.Color(hex).multiplyScalar(1.6), map: this.tex.deck_albedo, normalMap: this.tex.deck_normal, normalScale: new THREE.Vector2(0.8, 0.8), roughness: 0.5, metalness: 0.75 })
        : new THREE.MeshStandardMaterial({ color: hex, roughness: 0.35, metalness: 0.85 }),
    );
  }

  /** A random free spot on the moon's ground (outside the crater, away from paths), or null. */
  groundSpot(b, clear, tries = 300) {
    for (let k = 0; k < tries; k++) {
      const a = Math.random() * Math.PI * 2, d = 8 + Math.sqrt(Math.random()) * 20;
      const x = Math.cos(a) * d, z = Math.sin(a) * d;
      if (Math.hypot(x - 2, z - 2) < 15.5 + clear * 0.5 || Math.hypot(x, z) > 28) continue;
      if (!b.nodes.every((n) => Math.hypot(n.pos[0] - x, n.pos[2] - z) > clear)) continue;
      const T = b.anchors?.tower;
      if (T && Math.hypot(T[0] - x, T[2] - z) < 8 + clear) continue;
      if (this.usedSpots?.some((s) => Math.hypot(s.x - x, s.z - z) < clear + s.r)) continue;
      (this.usedSpots ||= []).push({ x, z, r: clear });
      return new THREE.Vector3(x, moonGround(x, z), z);
    }
    return null;
  }


  /** Space ships (Blender model, each in its own colour) flying slow loops around the board, with glowing engines. */
  buildTraffic(b) {
    if (!this.models.ship) return;
    const C = this.center, R = this.radius;
    const paints = ['#ff5a3c', '#2f8cff', '#ffc233', '#7ad94a', '#c86bff', '#ff7ab8'];
    for (let k = 0; k < 6; k++) {
      const ship = this.model('ship', rand(0.55, 0.8));
      ship.traverse((o) => {
        if (!o.isMesh) return;
        o.castShadow = false;
        if (o.material.name === 'Paint') {
          o.material = o.material.clone();
          o.material.color.set(paints[k]);
        }
      });
      for (const s of [-1, 1]) {
        const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: '#66d9ff', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
        glow.scale.setScalar(1.1);
        glow.position.set(0.32 * s, -0.02, -1.65); // engines at the back (nose looks along +z)
        ship.add(glow);
      }
      this.boardGroup.add(ship);
      const rx = R + rand(9, 26), rz = (R + rand(9, 26)) * rand(0.7, 1);
      const h = rand(5, 16), speed = rand(0.05, 0.11) * (k % 3 === 0 ? -1 : 1), phase = rand(0, Math.PI * 2), tilt = rand(-0.25, 0.25);
      const pos = (a) => new THREE.Vector3(C.x + Math.cos(a) * rx, h + Math.sin(a * 2 + phase) * 2.5 + Math.sin(a) * rz * tilt * 0.2, C.z + Math.sin(a) * rz);
      this.updaters.push((t) => {
        const a = phase + t * speed;
        ship.position.copy(pos(a));
        ship.lookAt(pos(a + 0.02 * Math.sign(speed)));
        ship.rotateZ(Math.sin(t * 0.7 + k) * 0.25 - Math.sign(speed) * 0.35);
      });
    }
  }


  // ------------------------------------------------------------------ golden planet
  buildGolden() {
    const g = new THREE.Group();
    const gold = new THREE.MeshStandardMaterial({ color: '#ffc23a', metalness: 1, roughness: 0.22, emissive: '#ff9d1a', emissiveIntensity: 0.35, envMapIntensity: 2 });
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.55, 48, 24), gold);
    ball.userData.ownGeo = true;
    g.add(ball);
    const band = new THREE.Mesh(new THREE.TorusGeometry(0.85, 0.06, 12, 64), this.glowMat('#ffd060', 3));
    band.userData.ownGeo = true;
    band.rotation.x = Math.PI / 2 - 0.4;
    g.add(band);
    const orbit = new THREE.Group();
    for (let k = 0; k < 14; k++) {
      const a = (k / 14) * Math.PI * 2;
      const s = new THREE.Mesh(this.geo('sparkle', () => new THREE.SphereGeometry(0.05, 8, 6)), this.glowMat('#ffe08a', 4));
      s.position.set(Math.cos(a) * 1.1, 0, Math.sin(a) * 1.1);
      orbit.add(s);
    }
    orbit.rotation.x = 0.35;
    g.add(this.spin(orbit, [0, 1.6, 0]));
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: '#ffbb33', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.7 }));
    halo.scale.setScalar(3.2);
    g.add(halo);
    const beamTex = canvasTex(4, 128, (c, w, h) => {
      const grd = c.createLinearGradient(0, h, 0, 0);
      grd.addColorStop(0, 'rgba(255,220,120,0.9)');
      grd.addColorStop(1, 'rgba(255,220,120,0)');
      c.fillStyle = grd;
      c.fillRect(0, 0, w, h);
    });
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 18, 16, 1, true), new THREE.MeshBasicMaterial({ map: beamTex, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    beam.userData.ownGeo = true;
    beam.position.y = 9;
    g.add(beam);
    const light = new THREE.PointLight('#ffbb44', 14, 10, 2);
    g.add(light);
    g.visible = false;
    this.boardGroup.add(g);
    this.golden = { g, cur: new THREE.Vector3(), space: -1, flying: 0 };
  }

  goldenTarget(space) {
    return this.nodePos(space).add(new THREE.Vector3(0, 2.1, 0));
  }

  /** Move the golden planet (animated arc unless `instant`). */
  setGolden(space, animate = true) {
    const G = this.golden;
    if (!G || G.space === space) return;
    const prev = G.space;
    G.space = space;
    if (space < 0) {
      G.g.visible = false;
      return;
    }
    G.g.visible = true;
    if (!animate || prev < 0) {
      G.cur.copy(this.goldenTarget(space));
      G.from = null;
      return;
    }
    G.from = G.cur.clone();
    G.t = 0;
    sfx('whoosh', 0.6);
  }

  // ------------------------------------------------------------------ figures
  playerColor(i) {
    const f = this.figures[i];
    return f ? f.color : '#ffffff';
  }

  /** players: [{ i, char, slot, name, space }] */
  setPlayers(players) {
    for (const f of this.figures) f?.dispose();
    this.figures = [];
    for (const p of players) this.figures[p.i] = new Figure(this, p);
  }

  // ------------------------------------------------------------------ path choice arrows
  setPathChoices(choices, color) {
    for (const a of this.arrows || []) {
      this.boardGroup.remove(a.obj);
      a.label.remove();
    }
    this.arrows = [];
    if (!choices || !this.board) return;
    choices.forEach((c, k) => {
      const obj = new THREE.Mesh(this.geo('choiceArrow', () => new THREE.ConeGeometry(0.42, 0.75, 4)), this.glowMat(color || '#ffffff', 2.5));
      obj.rotation.x = Math.PI;
      const base = this.nodePos(c.value).add(new THREE.Vector3(0, 2.0, 0));
      obj.position.copy(base);
      this.boardGroup.add(obj);
      const label = document.createElement('div');
      label.className = 'tag choice-tag';
      label.textContent = k + 1;
      this.tags.appendChild(label);
      this.arrows.push({ obj, base, label, k });
    });
  }

  // ------------------------------------------------------------------ fx
  popup(i, text, color = '#fff') {
    const f = this.figures[i];
    if (!f) return;
    const el = document.createElement('div');
    el.className = 'popup';
    el.textContent = text;
    el.style.color = color;
    this.tags.appendChild(el);
    const pos = f.root.position.clone().add(new THREE.Vector3(0, 2.3, 0));
    const pop = { el, pos, t: 0 };
    (this.popups ||= []).push(pop);
    if (/^\+\d/.test(text) && this.models.coin) this.coinBurst(f, Math.min(8, parseInt(text.slice(1), 10)));
  }

  coinBurst(f, n) {
    for (let k = 0; k < n; k++) {
      const c = this.model('coin', 0.7);
      c.position.copy(f.root.position).add(new THREE.Vector3(rand(-0.3, 0.3), 1.2, rand(-0.3, 0.3)));
      const vel = new THREE.Vector3(rand(-1.5, 1.5), rand(3.5, 5.5), rand(-1.5, 1.5));
      this.scene.add(c);
      const start = this.time + k * 0.05;
      const life = 1.1;
      this.updaters.push((t, dt) => {
        if (t < start) return true;
        vel.y -= 11 * dt;
        c.position.addScaledVector(vel, dt);
        c.rotation.y += dt * 9;
        const age = t - start;
        c.scale.setScalar(0.7 * Math.max(0, 1 - Math.max(0, age - 0.7) / 0.4));
        if (age > life) {
          this.scene.remove(c);
          return false;
        }
        return true;
      });
    }
  }

  quake() {
    this.shake = 1.2;
  }

  // ------------------------------------------------------------------ camera
  /** mode: 'title' | 'orbit' | 'chase' | 'ego' | 'focus' | 'quiz'; fig: player index; space: focus space */
  setCamera(c) {
    this.cam = c;
  }

  updateCamera(dt) {
    if (!this.board) return;
    const C = this.center, R = this.radius;
    let pos, look, fov = 60, speed = 2;
    const fig = this.figures[this.cam.fig];
    const orbit = (dist, height, rate) => {
      this.orbitYaw += rate * dt;
      pos = C.clone().add(new THREE.Vector3(Math.cos(this.orbitYaw) * dist, height, Math.sin(this.orbitYaw) * dist));
      look = C.clone().add(new THREE.Vector3(0, -R * 0.05, 0));
    };
    let mode = this.cam.mode;
    if (this.mapView && !['title', 'quiz'].includes(mode)) mode = 'map';
    let egoFig = null;
    switch (mode) {
      case 'title':
        orbit(R * 1.35 + 9, R * 0.5 + 6, 0.05);
        speed = 1.2;
        break;
      case 'quiz':
        orbit(R * 0.95 + 5, R * 0.38 + 3, 0.035);
        speed = 0.9;
        break;
      case 'map':
        pos = C.clone().add(new THREE.Vector3(0, R * 1.9 + 8, R * 0.55));
        look = C.clone();
        speed = 3.5;
        fov = 62;
        break;
      case 'focus': {
        const P = this.cam.space === this.golden?.space ? this.golden.cur.clone() : this.nodePos(this.cam.space);
        const out = P.clone().sub(C).setY(0);
        if (out.lengthSq() < 0.01) out.set(0, 0, 1);
        out.normalize();
        pos = P.clone().addScaledVector(out, 7.5).add(new THREE.Vector3(0, 4.8, 0));
        look = P.clone().add(new THREE.Vector3(0, 0.6, 0));
        speed = 2.4;
        break;
      }
      case 'ego':
        if (fig) {
          egoFig = fig;
          const eye = fig.eye();
          const fwd = fig.forward();
          pos = eye;
          look = eye.clone().addScaledVector(fwd, 6).add(new THREE.Vector3(0, this.cam.lookDown ? -2.2 : -1.0, 0));
          if (this.cam.lookAtGolden && this.golden?.space >= 0) look = this.golden.cur.clone();
          fov = 82;
          speed = 14;
          break;
        }
      // falls through
      case 'chase':
        if (fig) {
          const P = fig.root.position;
          const fwd = fig.forward();
          pos = P.clone().addScaledVector(fwd, -5.4).add(new THREE.Vector3(0, 3.7, 0));
          look = P.clone().addScaledVector(fwd, 2.6).add(new THREE.Vector3(0, 0.4, 0));
          fov = 66;
          speed = 3.2;
          break;
        }
      // falls through
      default:
        orbit(R * 1.1 + 6, R * 0.55 + 4, 0.04);
    }
    const k = 1 - Math.exp(-speed * dt);
    if (!this.camInit) {
      this.camPos.copy(pos);
      this.camLook.copy(look);
      this.camInit = true;
    }
    this.camPos.lerp(pos, k);
    this.camLook.lerp(look, k);
    this.camFov = lerp(this.camFov, fov, 1 - Math.exp(-3 * dt));
    this.camera.position.copy(this.camPos);
    if (this.shake > 0) {
      this.shake = Math.max(0, this.shake - dt);
      const s = this.shake * 0.25;
      this.camera.position.add(new THREE.Vector3(rand(-s, s), rand(-s, s), rand(-s, s)));
    }
    this.camera.lookAt(this.camLook);
    if (Math.abs(this.camera.fov - this.camFov) > 0.01) {
      this.camera.fov = this.camFov;
      this.camera.updateProjectionMatrix();
    }
    for (const f of this.figures) f?.setEgo(f === egoFig && f.eye().distanceTo(this.camPos) < 1.2);
    // the sun's shadow follows what we look at
    const focus = this.camLook.clone();
    this.sun.target.position.copy(focus);
    this.sun.position.copy(focus).add(new THREE.Vector3(28, 46, 18));
  }

  // ------------------------------------------------------------------ frame
  project(pos, el) {
    const v = pos.clone().project(this.camera);
    const vis = v.z < 1 && v.z > -1 && Math.abs(v.x) < 1.2 && Math.abs(v.y) < 1.2;
    el.style.display = vis ? '' : 'none';
    if (vis) el.style.transform = `translate(-50%, -100%) translate(${((v.x + 1) / 2) * innerWidth}px, ${((1 - v.y) / 2) * innerHeight}px)`;
    return v;
  }

  /** Name tags above the figures; tags that would overlap (figures on the same space) are stacked upwards. */
  layoutTags() {
    const placed = [];
    const items = [];
    for (const f of this.figures) {
      if (!f) continue;
      if (!f.model.visible) {
        f.tag.style.display = 'none';
        continue;
      }
      const v = f.root.position.clone().add(new THREE.Vector3(0, f.dice ? 3.15 : 2.05, 0)).project(this.camera);
      const vis = v.z < 1 && v.z > -1 && Math.abs(v.x) < 1.2 && Math.abs(v.y) < 1.2;
      f.tag.style.display = vis ? '' : 'none';
      if (!vis) continue;
      if (!f.tagW) f.tagW = f.tag.offsetWidth || 80;
      items.push({ f, x: ((v.x + 1) / 2) * innerWidth, y: ((1 - v.y) / 2) * innerHeight, z: v.z, w: f.tagW, h: f.tag.offsetHeight || 22 });
    }
    // nearest first keeps its place, the others move up out of the way
    items.sort((a, b) => a.z - b.z);
    for (const it of items) {
      let y = it.y;
      for (let guard = 0; guard < 6; guard++) {
        const hit = placed.find((p) => Math.abs(p.x - it.x) < (p.w + it.w) / 2 + 4 && Math.abs(p.y - y) < (p.h + it.h) / 2 + 2);
        if (!hit) break;
        y = hit.y - (hit.h + it.h) / 2 - 3;
      }
      // ease towards the target so stacked tags don't jump around
      it.f.tagY = it.f.tagY == null || Math.abs(it.f.tagY - y) > 80 ? y : it.f.tagY + (y - it.f.tagY) * 0.35;
      placed.push({ x: it.x, y, w: it.w, h: it.h });
      it.f.tag.style.transform = `translate(-50%, -100%) translate(${it.x}px, ${it.f.tagY}px)`;
    }
  }

  frame() {
    const dt = Math.min(0.05, this.clock.getDelta()) * SPEED;
    this.time += dt;
    const t = this.time;
    for (const s of this.spinners) {
      const o = s.obj;
      o.rotation.x += s.rate[0] * dt;
      o.rotation.y += s.rate[1] * dt;
      o.rotation.z += s.rate[2] * dt;
      if (s.bob) o.position.y = s.base + Math.sin(t * s.bobSpeed + s.phase) * s.bob;
    }
    this.updaters = this.updaters.filter((u) => u(t, dt) !== false);
    // the tile rims breathe
    for (const [key, m] of this.matCache) {
      if (key.startsWith('rim:')) m.color.copy(m.userData.base).multiplyScalar(0.88 + Math.sin(t * 2.2 + m.userData.phase) * 0.18);
    }
    // golden planet
    const G = this.golden;
    if (G && G.space >= 0) {
      const target = this.goldenTarget(G.space);
      if (G.from) {
        G.t += dt / 1.6;
        const k = easeInOut(Math.min(1, G.t));
        G.cur.lerpVectors(G.from, target, k);
        G.cur.y += Math.sin(k * Math.PI) * 9;
        if (G.t >= 1) G.from = null;
      } else G.cur.copy(target);
      G.g.position.copy(G.cur).add(new THREE.Vector3(0, Math.sin(t * 2) * 0.15, 0));
      G.g.rotation.y = t * 0.5;
    }
    for (const a of this.arrows || []) {
      a.obj.position.copy(a.base).add(new THREE.Vector3(0, Math.sin(t * 4 + a.k) * 0.2, 0));
      a.obj.rotation.y = t * 2;
      this.project(a.obj.position.clone().add(new THREE.Vector3(0, 0.9, 0)), a.label);
    }
    for (const o of Object.values(this.switchObjs || {})) {
      let dy = o.target - o.yaw;
      dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      o.yaw += dy * (1 - Math.exp(-6 * dt));
      if (o.whirl > 0) o.whirl = Math.max(0, o.whirl - dt * 0.8);
      o.post.rotation.y = o.yaw + Math.sin(o.whirl * Math.PI) * Math.PI * 2 * o.whirl;
    }
    if (this.stars) this.stars.material.uniforms.time.value = t;
    for (const f of this.figures) f?.update(dt, t);
    this.updateCamera(dt);
    this.layoutTags();
    if (this.popups) {
      this.popups = this.popups.filter((p) => {
        p.t += dt;
        const pos = p.pos.clone().add(new THREE.Vector3(0, p.t * 1.1, 0));
        this.project(pos, p.el);
        p.el.style.opacity = String(Math.min(1, 2.2 - p.t * 1.2));
        if (p.t > 1.8) {
          p.el.remove();
          return false;
        }
        return true;
      });
    }
    if (this.bloom.enabled) this.composer.render(dt);
    else this.renderer.render(this.scene, this.camera);
  }
}

// ------------------------------------------------------------------ figures

const DICE_Y = 2.65;
// box faces in BoxGeometry order (+x -x +y -y +z -z) and which way is "up" on each face's texture
const DICE_N = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]].map((a) => new THREE.Vector3(...a));
const DICE_U = [[0, 1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [0, 1, 0], [0, 1, 0]].map((a) => new THREE.Vector3(...a));
// rotation that turns face k towards +z, upright
const DICE_Q = DICE_N.map((n, k) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(DICE_U[k].clone().cross(n), DICE_U[k], n)).invert());

/** A box with rounded edges (keeps BoxGeometry's six face groups and UVs). */
function diceGeometry(s = 0.68, r = 0.12, seg = 4) {
  const m = seg + 1;
  const g = new THREE.BoxGeometry(s, s, s, 2 * m, 2 * m, 2 * m);
  const h = s / 2 - r;
  const remap = (x) => {
    const i = Math.round((x / (s / 2) + 1) * m) - m;
    const a = Math.abs(i);
    return a <= 1 ? i * h : Math.sign(i) * (h + r * Math.sin(((Math.PI / 2) * (a - 1)) / seg));
  };
  const clamp = (x) => Math.max(-h, Math.min(h, x));
  const p = g.attributes.position, nrm = g.attributes.normal, uv = g.attributes.uv;
  // the texture follows the same remapping, so the face picture keeps its proportions
  const reUV = (t) => (remap((t - 0.5) * s) + s / 2) / s;
  for (let k = 0; k < uv.count; k++) uv.setXY(k, reUV(uv.getX(k)), reUV(uv.getY(k)));
  const v = new THREE.Vector3(), c = new THREE.Vector3(), d = new THREE.Vector3();
  for (let k = 0; k < p.count; k++) {
    v.set(remap(p.getX(k)), remap(p.getY(k)), remap(p.getZ(k)));
    c.set(clamp(v.x), clamp(v.y), clamp(v.z));
    d.copy(v).sub(c);
    if (d.lengthSq() > 1e-10) {
      d.normalize();
      v.copy(c).addScaledVector(d, r);
      nrm.setXYZ(k, d.x, d.y, d.z);
    }
    p.setXYZ(k, v.x, v.y, v.z);
  }
  return g;
}

/** Planar UVs from x/z (or x/y for `fromXY`) for a geometry: scale = texture repeats per metre. */
function planarUV(geo, scale, fromXY = false) {
  const p = geo.attributes.position;
  const uv = new Float32Array(p.count * 2);
  for (let k = 0; k < p.count; k++) {
    uv[k * 2] = p.getX(k) * scale;
    uv[k * 2 + 1] = (fromXY ? p.getY(k) : p.getZ(k)) * scale;
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}

/** Box-projected UVs (each vertex uses the two axes its normal points along the least). */
function boxUV(geo, scale) {
  const p = geo.attributes.position, n = geo.attributes.normal;
  const uv = new Float32Array(p.count * 2);
  for (let k = 0; k < p.count; k++) {
    const ax = Math.abs(n.getX(k)), ay = Math.abs(n.getY(k)), az = Math.abs(n.getZ(k));
    let u, v;
    if (ax >= ay && ax >= az) (u = p.getZ(k)), (v = p.getY(k));
    else if (ay >= az) (u = p.getX(k)), (v = p.getZ(k));
    else (u = p.getX(k)), (v = p.getY(k));
    uv[k * 2] = u * scale;
    uv[k * 2 + 1] = v * scale;
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}

/** Sweep a 2D profile ([lateral, up, v]) along road frames; appends triangle vertices to `out`. */
function sweep(out, frames, prof, closed) {
  const n = prof.length;
  const segs = closed ? n : n - 1;
  let cx = 0, cy = 0;
  for (const q of prof) (cx += q[0]), (cy += q[1]);
  cx /= n;
  cy /= n;
  const pt = (f, q) => f.p.clone().addScaledVector(f.lat, q[0]).addScaledVector(f.nrm, q[1]);
  const e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), fn = new THREE.Vector3();
  for (let k = 0; k < frames.length - 1; k++) {
    const f0 = frames[k], f1 = frames[k + 1];
    const centre = pt(f0, [cx, cy]);
    for (let s = 0; s < segs; s++) {
      const q0 = prof[s], q1 = prof[(s + 1) % n];
      const a = pt(f0, q0), b = pt(f0, q1), c = pt(f1, q1), d = pt(f1, q0);
      fn.crossVectors(e1.subVectors(b, a), e2.subVectors(c, a)).normalize();
      const mid = a.clone().add(b).multiplyScalar(0.5).sub(centre);
      let quad = [[a, f0, q0], [b, f0, q1], [c, f1, q1], [d, f1, q0]];
      if (closed && fn.dot(mid) < 0) {
        fn.negate();
        quad = [quad[0], quad[3], quad[2], quad[1]];
      }
      for (const idx of [0, 1, 2, 0, 2, 3]) {
        const [P, F, Q] = quad[idx];
        out.push({ p: [P.x, P.y, P.z], n: [fn.x, fn.y, fn.z], uv: [Q[2], F.arc / 2.2] });
      }
    }
  }
}

const EYE = { astronaut: [0, 1.2, 0.32], alien: [0, 1.05, 0.38], robot: [0, 1.2, 0.3], jelly: [0, 1.05, 0.42] };

class Figure {
  constructor(view, p) {
    this.view = view;
    this.i = p.i;
    this.slot = p.slot ?? p.i;
    this.color = SLOT_COLORS[this.slot % 4];
    this.char = CHARACTERS[p.char % CHARACTERS.length].id;
    this.space = p.space ?? -1;
    this.root = new THREE.Group();
    this.body = new THREE.Group();
    this.root.add(this.body);
    const model = view.models[this.char].clone(true);
    const accent = new THREE.Color(this.color);
    model.traverse((o) => {
      if (!o.isMesh) return;
      const name = o.material.name || '';
      if (name.startsWith('Accent')) {
        o.material = o.material.clone();
        o.material.color.copy(accent);
        if (name === 'AccentGlow') {
          o.material.emissive.copy(accent);
          o.material.emissiveIntensity = 1.3;
        }
      }
    });
    model.rotation.y = 0; // models look along +z
    this.model = model;
    this.body.add(model);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.3, 0.38, 32), new THREE.MeshBasicMaterial({ color: hdr(this.color, 2), transparent: true, opacity: 0.9, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.012;
    this.root.add(ring);
    this.float = this.char === 'jelly' ? 0.18 : 0;
    view.scene.add(this.root);
    this.tag = document.createElement('div');
    this.tag.className = 'tag name-tag';
    this.tag.style.setProperty('--c', this.color);
    this.tag.textContent = p.name;
    view.tags.appendChild(this.tag);
    this.yaw = 0;
    this.targetYaw = 0;
    this.walk = null;
    this.idle = 1;
    this.tele = null;
    this.cheerT = -10;
    this.dice = null;
    this.snap();
  }

  standPos(space = this.space) {
    const b = this.view.board;
    if (!b || space < 0 || space >= b.nodes.length) return this.root.position.clone();
    const a = (Math.PI / 4) * (1 + 2 * (this.slot % 4));
    const n = b.nodes[space].pos;
    return new THREE.Vector3(n[0] + Math.cos(a) * 0.36, n[1] + DISC_TOP, n[2] + Math.sin(a) * 0.36);
  }
  snap() {
    if (!this.view.board) return;
    this.root.position.copy(this.standPos());
    const C = this.view.center;
    this.yaw = this.targetYaw = Math.atan2(this.root.position.x - C.x, this.root.position.z - C.z);
  }
  forward() {
    return new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw));
  }
  eye() {
    const e = EYE[this.char];
    return this.root.position.clone().add(new THREE.Vector3(0, e[1] + this.float, 0)).addScaledVector(this.forward(), e[2]);
  }
  setEgo(on) {
    if (this.model.visible === !on) return;
    this.model.visible = !on;
    if (this.dice) this.dice.mesh.visible = !on;
  }

  /** Walk one step to `to` (centre of the space). */
  step(to, ms) {
    const b = this.view.board;
    const n = b.nodes[to].pos;
    const from = this.root.position.clone();
    const target = new THREE.Vector3(n[0], n[1] + DISC_TOP, n[2]);
    this.targetYaw = Math.atan2(target.x - from.x, target.z - from.z);
    this.space = to;
    return new Promise((res) => {
      this.walk = { from, target, t: 0, dur: ms / 1000, res };
    });
  }
  teleport(to) {
    sfx('whoosh', 0.7);
    return new Promise((res) => {
      this.tele = { to, t: 0, res, moved: false };
    });
  }
  cheer() {
    this.cheerT = this.view.time;
  }
  setName(name) {
    this.tag.textContent = name;
    this.tagW = 0;
  }

  /** The dice block above the head: mode 'spin' | number | null. Spins smoothly; numbers only change on faces turned away. */
  setDice(mode) {
    if (mode == null) {
      if (this.dice) {
        this.root.remove(this.dice.mesh);
        this.dice = null;
      }
      return;
    }
    if (!this.dice) this.makeDice();
    const d = this.dice;
    if (d.mode === mode) return;
    const was = d.mode;
    d.mode = mode;
    if (mode === 'spin') {
      d.land = null;
      d.speed = 11;
      return;
    }
    if (was === 'spin' || was == null) {
      // the result goes on the face turned away the most, then the block rolls it to the front
      const dots = this.diceDots();
      let back = 0;
      for (let k = 1; k < 6; k++) if (dots[k] < dots[back]) back = k;
      d.face = back;
      this.drawFace(back, mode);
      d.land = { t: 0, from: d.mesh.quaternion.clone() };
    } else {
      this.drawFace(d.face, mode);
      d.pop = 1;
    }
  }

  makeDice() {
    const faces = [];
    const mats = [];
    for (let k = 0; k < 6; k++) {
      const c = document.createElement('canvas');
      c.width = c.height = 256;
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = 8;
      // a glossy toy block: clear coat, no glow (bloom would blur the numbers)
      mats.push(new THREE.MeshPhysicalMaterial({ map: tex, roughness: 0.4, metalness: 0, clearcoat: 0.5, clearcoatRoughness: 0.35, envMapIntensity: 0.8 }));
      faces.push({ c, tex, n: null, seen: true });
    }
    const mesh = new THREE.Mesh(diceGeometry(0.72, 0.13, 5), mats);
    mesh.position.y = DICE_Y;
    mesh.castShadow = true;
    mesh.quaternion.setFromEuler(new THREE.Euler(rand(0, 6), rand(0, 6), rand(0, 6)));
    this.root.add(mesh);
    this.dice = { mesh, faces, mode: null, axis: new THREE.Vector3(0.6, 1, 0.3).normalize(), speed: 11, front: -1, nextTick: 0, pop: 0, land: null, face: 0 };
    for (let k = 0; k < 6; k++) this.drawFace(k, 1 + Math.floor(Math.random() * 10));
    // the rounded font may still be loading: draw again once it is there
    document.fonts?.load('700 120px Fredoka').then(() => {
      if (!this.dice || this.dice.mesh !== mesh) return;
      for (const [k, f] of this.dice.faces.entries()) {
        const n = f.n;
        f.n = null;
        this.drawFace(k, n);
      }
    });
  }

  drawFace(k, n) {
    const f = this.dice.faces[k];
    if (f.n === n) return;
    f.n = n;
    const g = f.c.getContext('2d');
    const W = 256;
    const col = new THREE.Color(this.color);
    const css = (c) => `#${c.getHexString()}`;
    const light = col.clone().lerp(new THREE.Color('#ffffff'), 0.35), dark = col.clone().lerp(new THREE.Color('#000000'), 0.35);
    // block colour with a soft top light
    const bg = g.createLinearGradient(0, 0, 0, W);
    bg.addColorStop(0, css(light));
    bg.addColorStop(1, css(dark));
    g.fillStyle = bg;
    g.fillRect(0, 0, W, W);
    // white panel with a little shadow
    const panel = (x, y, w, h, r, fill) => {
      g.beginPath();
      g.roundRect(x, y, w, h, r);
      g.fillStyle = fill;
      g.fill();
    };
    panel(50, 56, 156, 156, 34, 'rgba(0,0,0,0.22)');
    const pg = g.createLinearGradient(0, 46, 0, 202);
    pg.addColorStop(0, '#ffffff');
    pg.addColorStop(1, '#e3e8f7');
    panel(46, 46, 164, 164, 34, pg);
    // tiny stars in the corners
    g.fillStyle = 'rgba(255,255,255,0.85)';
    for (const [x, y] of [[24, 24], [232, 24], [24, 232], [232, 232]]) {
      g.beginPath();
      for (let i = 0; i < 10; i++) {
        const r = i % 2 ? 4 : 10, a = (i / 10) * Math.PI * 2 - Math.PI / 2;
        g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
      }
      g.fill();
    }
    // the number, sized to fit the panel
    const text = String(n);
    let size = 128;
    g.font = `700 ${size}px Fredoka, "Trebuchet MS", system-ui, sans-serif`;
    const w = g.measureText(text).width;
    if (w > 136) size = Math.floor((size * 136) / w);
    g.font = `700 ${size}px Fredoka, "Trebuchet MS", system-ui, sans-serif`;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.lineJoin = 'round';
    g.lineWidth = 10;
    g.strokeStyle = css(light);
    g.strokeText(text, 128, 134);
    g.fillStyle = '#1b2147';
    g.fillText(text, 128, 134);
    f.tex.needsUpdate = true;
  }

  /** How much each face (+x -x +y -y +z -z) looks at the camera, in -1..1. */
  diceDots() {
    const d = this.dice;
    const cam = this.root.worldToLocal(this.view.camera.position.clone()).sub(d.mesh.position).normalize();
    return DICE_N.map((n) => n.clone().applyQuaternion(d.mesh.quaternion).dot(cam));
  }

  updateDice(dt, t) {
    const d = this.dice;
    const mesh = d.mesh;
    if (d.mode === 'spin') {
      d.axis.applyAxisAngle(new THREE.Vector3(0, 1, 0), dt * 1.3).normalize();
      mesh.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(d.axis, dt * d.speed));
      mesh.position.y = DICE_Y + Math.sin(t * 7) * 0.07;
      mesh.scale.setScalar(1);
      // faces get a new number while they are turned away, so nothing ever flickers
      const dots = this.diceDots();
      let front = 0;
      dots.forEach((v, k) => {
        if (v > dots[front]) front = k;
        const f = d.faces[k];
        if (v > 0.2) f.seen = true;
        else if (v < -0.35 && f.seen) {
          f.seen = false;
          let n;
          do n = 1 + Math.floor(Math.random() * 10);
          while (n === f.n);
          this.drawFace(k, n);
        }
      });
      if (front !== d.front) {
        d.front = front;
        if (t > d.nextTick) {
          d.nextTick = t + 0.08;
          sfx('tick', 0.2);
        }
      }
      return;
    }
    // rest: the result face looks at the camera, upright
    const cam = this.root.worldToLocal(this.view.camera.position.clone()).sub(mesh.position);
    cam.y *= 0.5;
    const z = cam.normalize();
    const x = new THREE.Vector3(0, 1, 0).cross(z).normalize();
    const y = z.clone().cross(x);
    const look = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
    const target = look.multiply(DICE_Q[d.face]);
    let s = 1;
    if (d.land) {
      d.land.t += dt / 0.55;
      const k = Math.min(1, d.land.t);
      mesh.quaternion.slerpQuaternions(d.land.from, target, 1 - Math.pow(1 - k, 3));
      // a little wobble and a pop when it lands
      const after = Math.max(0, d.land.t - 0.75);
      const wob = Math.sin(after * 22) * Math.exp(-after * 7) * 0.22;
      mesh.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), wob));
      s = 1 + Math.sin(Math.min(1, d.land.t) * Math.PI) * 0.28;
      if (d.land.t >= 2) d.land = null;
    } else mesh.quaternion.slerp(target, 1 - Math.exp(-10 * dt));
    if (d.pop > 0) {
      d.pop = Math.max(0, d.pop - dt * 4);
      s *= 1 + Math.sin(d.pop * Math.PI) * 0.18;
    }
    mesh.scale.setScalar(s);
    mesh.position.y = DICE_Y + Math.sin(t * 2.5) * 0.06;
  }

  update(dt, t) {
    if (this.dice) this.updateDice(dt, t);
    // teleport: shrink, move, grow
    if (this.tele) {
      const T = this.tele;
      T.t += dt / 0.3;
      if (!T.moved && T.t >= 1) {
        T.moved = true;
        this.space = T.to;
        this.snap();
      }
      const s = T.t < 1 ? 1 - T.t : Math.min(1, T.t - 1);
      this.body.scale.setScalar(Math.max(0.02, s));
      this.body.rotation.y += dt * 18;
      if (T.t >= 2) {
        this.body.scale.setScalar(1);
        this.tele = null;
        this.idle = 0;
        T.res();
      }
      return;
    }
    // walking
    if (this.walk) {
      const W = this.walk;
      W.t += dt / W.dur;
      const k = Math.min(1, W.t);
      this.root.position.lerpVectors(W.from, W.target, k);
      this.root.position.y += Math.sin(k * Math.PI) * 0.32;
      if (k >= 1) {
        this.walk = null;
        this.idle = 0;
        sfx('step', 0.35);
        W.res();
      }
    } else {
      this.idle += dt;
      if (this.idle > 0.35 && this.view.board) this.root.position.lerp(this.standPos(), 1 - Math.exp(-8 * dt));
    }
    let dy = this.targetYaw - this.yaw;
    dy = Math.atan2(Math.sin(dy), Math.cos(dy));
    this.yaw += dy * (1 - Math.exp(-12 * dt));
    // body animation
    let bob = this.float + (this.float ? Math.sin(t * 2 + this.i) * 0.08 : Math.sin(t * 3 + this.i) * 0.015);
    let spinY = 0;
    const ct = t - this.cheerT;
    if (ct < 1.4) {
      bob += Math.abs(Math.sin(ct * Math.PI * 2.2)) * 0.55;
      spinY = (ct / 1.4) * Math.PI * 2;
    }
    this.body.position.y = bob;
    this.root.rotation.y = this.yaw + spinY;
    this.body.rotation.z = this.walk ? Math.sin(t * 18) * 0.08 : 0;
    if (this.char === 'jelly') this.model.scale.set(1 + Math.sin(t * 3) * 0.03, 1 - Math.sin(t * 3) * 0.03, 1 + Math.sin(t * 3) * 0.03);
  }

  /** Idle figures turn towards the camera after a while. */
  faceCamera() {
    const cam = this.view.camera.position;
    this.targetYaw = Math.atan2(cam.x - this.root.position.x, cam.z - this.root.position.z);
  }

  updateTag() {
    if (!this.model.visible) {
      this.tag.style.display = 'none';
      return;
    }
    this.view.project(this.root.position.clone().add(new THREE.Vector3(0, this.dice ? 3.15 : 2.05, 0)), this.tag);
  }

  dispose() {
    this.view.scene.remove(this.root);
    this.tag.remove();
  }
}

// ------------------------------------------------------------------ procedural shapes / shaders

function starGeometry() {
  const shape = new THREE.Shape();
  for (let k = 0; k < 10; k++) {
    const r = k % 2 ? 0.17 : 0.42;
    const a = (k / 10) * Math.PI * 2 + Math.PI / 2;
    const x = Math.cos(a) * r, y = Math.sin(a) * r;
    k ? shape.lineTo(x, y) : shape.moveTo(x, y);
  }
  const g = new THREE.ExtrudeGeometry(shape, { depth: 0.12, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.03, bevelSegments: 2 });
  g.center();
  return g;
}

function swirlGeometry(radius = 0.6, arms = 4) {
  const pts = [];
  const group = [];
  for (let a = 0; a < arms; a++) {
    const curvePts = [];
    for (let k = 0; k <= 24; k++) {
      const f = k / 24;
      const ang = (a / arms) * Math.PI * 2 + f * Math.PI * 1.4;
      const r = radius * (0.25 + 0.75 * f);
      curvePts.push(new THREE.Vector3(Math.cos(ang) * r, 0, Math.sin(ang) * r));
    }
    group.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(curvePts), 32, 0.03, 6));
  }
  return mergeGeometries(group);
}

function mergeGeometries(geos) {
  let count = 0;
  for (const g of geos) count += g.index.count;
  const pos = [], nor = [], idx = [];
  let offset = 0;
  for (const g of geos) {
    const p = g.attributes.position, n = g.attributes.normal;
    for (let k = 0; k < p.count; k++) {
      pos.push(p.getX(k), p.getY(k), p.getZ(k));
      nor.push(n.getX(k), n.getY(k), n.getZ(k));
    }
    for (let k = 0; k < g.index.count; k++) idx.push(g.index.getX(k) + offset);
    offset += p.count;
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  out.setIndex(idx);
  return out;
}

const NOISE = `
  float hash(vec3 p) { p = fract(p * 0.3183099 + .1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float noise(vec3 x) {
    vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hash(i + vec3(0,0,0)), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
  }
  float fbm(vec3 p) { float v = 0.0, a = 0.5; for (int k = 0; k < 5; k++) { v += a * noise(p); p *= 2.03; a *= 0.5; } return v; }
`;

function sunMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: { time: { value: 0 } },
    vertexShader: `varying vec3 vPos; varying vec3 vN; varying vec3 vView;
      void main() { vPos = position; vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.0); vView = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float time; varying vec3 vPos; varying vec3 vN; varying vec3 vView; ${NOISE}
      void main() {
        vec3 p = normalize(vPos) * 3.0;
        float n = fbm(p + vec3(time * 0.15, time * 0.1, -time * 0.12));
        float n2 = fbm(p * 2.5 - vec3(time * 0.3));
        float h = n * 0.7 + n2 * 0.3;
        vec3 col = mix(vec3(1.0, 0.35, 0.05), vec3(1.0, 0.85, 0.45), smoothstep(0.35, 0.75, h));
        float rim = pow(1.0 - max(dot(vN, vView), 0.0), 2.0);
        col += vec3(1.0, 0.5, 0.15) * rim * 1.5;
        gl_FragColor = vec4(col * 3.2, 1.0);
      }`,
  });
}

function accretionMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: { time: { value: 0 } },
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    vertexShader: `varying vec2 vP; void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform float time; varying vec2 vP; ${NOISE}
      void main() {
        float r = length(vP);
        float a = atan(vP.y, vP.x);
        float t01 = clamp((r - 5.0) / 7.5, 0.0, 1.0);
        float swirl = a + time * (1.6 - t01) * 0.9 + r * 0.35;
        float n = fbm(vec3(cos(swirl) * r * 0.5, sin(swirl) * r * 0.5, time * 0.2));
        vec3 hot = vec3(1.0, 0.85, 0.6), mid = vec3(1.0, 0.45, 0.12), cold = vec3(0.55, 0.15, 0.9);
        vec3 col = t01 < 0.4 ? mix(hot, mid, t01 / 0.4) : mix(mid, cold, (t01 - 0.4) / 0.6);
        float alpha = (1.0 - t01) * smoothstep(0.0, 0.05, t01) * (0.35 + 0.9 * n);
        gl_FragColor = vec4(col * alpha * 2.6, alpha);
      }`,
  });
}
