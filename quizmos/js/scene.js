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
import { getBoard } from './boards.js';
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
    addEventListener('resize', () => this.resize());
    this.resize();
    r.setAnimationLoop(() => this.frame());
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
    const tl = new THREE.TextureLoader();
    const models = ['astronaut', 'alien', 'robot', 'jelly', 'station', 'rocket', 'dome', 'satellite', 'rocks', 'crate', 'moon_island'];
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
    // Kenney Space Kit (CC0): ships, craters, ore rocks, a big dish - optional as well
    const SPACE_KIT = ['spaceCraft1', 'spaceCraft2', 'spaceCraft3', 'spaceCraft4', 'spaceCraft5', 'spaceCraft6', 'crater', 'craterLarge', 'rocksTallOre', 'rocksOre', 'satelliteDishLarge'];
    this.kit = {};
    if (!document.querySelector('meta[name="quizmos:offline"]')) {
      jobs.push(...SPACE_KIT.map((m) => loadModel(loader, `assets/models/kenney/space/${m}.glb`).then((g) => (this.kit[m] = g.scene), () => null)));
    }
    let done = 0;
    await Promise.all(jobs.map((j) => j.then(() => onProgress?.(++done / jobs.length))));
    this.models.moon_island.traverse((o) => {
      if (o.isMesh && o.material.name === 'MoonTop') {
        o.material.vertexColors = true;
        o.material.color.setScalar(0.5);
        o.material.roughness = 1;
      }
    });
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
    return this.mat('rim:' + type, () => new THREE.MeshBasicMaterial({ color: hdr(SPACES[type].color, type === 'hole' ? 3.5 : type === 'start' ? 1.4 : 2.2) }));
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
    this.sun.target.position.copy(this.center);
    this.sun.position.copy(this.center).add(new THREE.Vector3(28, 46, 18));

    this.buildDecor(b);
    this.buildTraffic(b);
    this.buildPaths(b);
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
    // the base under the space, depending on the theme
    if (b.theme === 'moon') {
      const h = n.pos[1] + 1.15;
      const pillar = new THREE.Mesh(this.geo('pillar', () => new THREE.CylinderGeometry(0.62, 0.7, 1, 24)), this.litMat('#6b6b72', 0.9));
      pillar.scale.y = h;
      pillar.position.y = -h / 2 - 0.02;
      pillar.receiveShadow = pillar.castShadow = true;
      g.add(pillar);
    } else if (b.theme === 'asteroids') {
      const rocks = this.models.rocks.children;
      const rock = rocks[i % rocks.length].clone();
      rock.material = this.mat('rockUnder', () => {
        const m = rock.material.clone();
        m.color.multiplyScalar(0.6);
        return m;
      });
      rock.position.set(0, -0.75, 0);
      rock.scale.set(1.0, 0.75, 1.0).multiplyScalar(1.05 + (i % 3) * 0.08);
      rock.rotation.set(0, i * 1.7, 0);
      g.add(rock);
    } else {
      const plate = new THREE.Mesh(this.geo('plate', () => new THREE.CylinderGeometry(0.95, 0.95, 0.25, 6)), this.litMat('#1b1d24', 0.3, 0.9));
      plate.position.y = -0.18;
      plate.receiveShadow = true;
      const keel = new THREE.Mesh(this.geo('keel', () => new THREE.ConeGeometry(0.9, 1.2, 6)), this.litMat('#14161c', 0.4, 0.8));
      keel.rotation.x = Math.PI;
      keel.position.y = -0.9;
      g.add(plate, keel);
    }
    const disc = new THREE.Mesh(this.geo('disc', () => new THREE.CylinderGeometry(SPACE_R, SPACE_R, 0.14, 40)), this.discMat('blue'));
    disc.receiveShadow = true;
    const rim = new THREE.Mesh(this.geo('rim', () => new THREE.TorusGeometry(SPACE_R + 0.03, 0.045, 8, 48)), this.rimMat('blue'));
    rim.rotation.x = Math.PI / 2;
    rim.position.y = 0.02;
    const icon = new THREE.Group();
    g.add(disc, rim, icon);
    // reading direction of the symbol: along the path
    const nx = n.next.length ? b.nodes[n.next[0]].pos : [n.pos[0] + 1, 0, n.pos[2]];
    const yaw = Math.atan2(nx[0] - n.pos[0], nx[2] - n.pos[2]);
    return { g, disc, rim, icon, yaw, trap: null };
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
      o.disc.material = this.discMat(t);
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
    switch (type) {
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
        if (!this.models.flag) break;
        const flag = this.model('flag', 1.6);
        flag.position.set(0.55, DISC_TOP, 0);
        icon.add(flag);
        float.position.y = -10;
        break;
      }
      default:
        float.position.y = -10;
    }
    if (float.children.length) icon.add(float);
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

  buildPaths(b) {
    const accent = b.accent;
    const dots = [], arrows = [], walks = [];
    for (const [i, n] of b.nodes.entries()) {
      for (const j of n.next) {
        const A = V(n.pos), B = V(b.nodes[j].pos);
        const D = B.clone().sub(A);
        const L = D.length();
        const dir = D.clone().normalize();
        for (let d = SPACE_R + 0.2; d < L - SPACE_R - 0.2; d += 0.55) dots.push(A.clone().addScaledVector(dir, d).add(new THREE.Vector3(0, 0.05, 0)));
        arrows.push([A.clone().addScaledVector(D, 0.5).add(new THREE.Vector3(0, 0.1, 0)), dir]);
        walks.push([A.clone().addScaledVector(D, 0.5).add(new THREE.Vector3(0, -0.05, 0)), dir, Math.max(0.1, L - 2 * SPACE_R)]);
      }
    }
    const m4 = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const dotMesh = new THREE.InstancedMesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshBasicMaterial({ color: hdr(accent, 2.2) }), dots.length);
    dots.forEach((p, k) => dotMesh.setMatrixAt(k, m4.makeTranslation(p.x, p.y, p.z)));
    const arrowMesh = new THREE.InstancedMesh(new THREE.ConeGeometry(0.11, 0.28, 12), new THREE.MeshBasicMaterial({ color: hdr(accent, 3) }), arrows.length);
    arrows.forEach(([p, dir], k) => {
      q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
      arrowMesh.setMatrixAt(k, m4.compose(p, q, new THREE.Vector3(1, 1, 1)));
    });
    const walkMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.08, 0.55), new THREE.MeshStandardMaterial({ color: '#23262f', roughness: 0.35, metalness: 0.8 }), walks.length);
    walks.forEach(([p, dir, L], k) => {
      q.setFromUnitVectors(new THREE.Vector3(1, 0, 0), dir);
      walkMesh.setMatrixAt(k, m4.compose(p, q, new THREE.Vector3(L, 1, 1)));
    });
    walkMesh.receiveShadow = true;
    for (const m of [dotMesh, arrowMesh, walkMesh]) m.userData.ownGeo = true;
    this.boardGroup.add(dotMesh, arrowMesh, walkMesh);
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
    if (b.theme === 'moon') {
      const island = this.model('moon_island');
      island.scale.set(R + 6, 9, (R + 6) * 0.82);
      island.position.set(C.x, -1.15, C.z);
      G.add(island);
      this.moonExtras(b, island);
      // base domes, rocket, dish
      const spots = [[-4, 7.8, 3.2], [2.5, -8.2, 2.6], [8.5, 9.5, 2.2]];
      for (const [x, z, s] of spots) {
        const d = this.model('dome', s);
        d.position.set(C.x + x, -1.12, C.z + z);
        G.add(d);
        const l = new THREE.PointLight('#ffd890', 6, 10, 2);
        l.position.set(C.x + x, 0.8, C.z + z);
        G.add(l);
      }
      const start = this.nodePos(b.start);
      const out = start.clone().sub(C).setY(0).normalize();
      const rocket = this.model('rocket', 1.25);
      rocket.position.copy(start).addScaledVector(out, 4.5).setY(-1.12);
      G.add(rocket);
      const dish = this.model('satellite', 2.2);
      dish.position.set(C.x - 11, -1.12, C.z - 5);
      dish.rotation.y = 0.8;
      G.add(dish);
      this.planet('planet_earth', 42, C.clone().add(new THREE.Vector3(-320, 95, -210)), { glow: '#6ab0ff', spinRate: 0.008 });
    } else if (b.theme === 'asteroids') {
      const variants = this.models.rocks.children;
      const ring = new THREE.Group();
      const rockMat = variants[0].material.clone();
      rockMat.color.multiplyScalar(0.45);
      for (const [k, v] of variants.entries()) {
        const count = 32;
        const inst = new THREE.InstancedMesh(v.geometry, rockMat, count);
        const m4 = new THREE.Matrix4();
        for (let n = 0; n < count; n++) {
          const a = Math.random() * Math.PI * 2;
          const r = R + rand(14, 60);
          const s = rand(0.5, 3.2) * (Math.random() < 0.08 ? 2.2 : 1);
          m4.compose(
            new THREE.Vector3(Math.cos(a) * r, rand(-16, 8), Math.sin(a) * r),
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
      this.planet('planet_gas', 85, C.clone().add(new THREE.Vector3(260, -40, -330)), { ring: '230,200,160', glow: '#ffb070', spinRate: 0.01 });
      this.planet('planet_rock', 14, C.clone().add(new THREE.Vector3(-180, 60, 150)), { glow: '#ff8855' });
    } else if (b.theme === 'blackhole') {
      const hole = new THREE.Mesh(new THREE.SphereGeometry(4.6, 48, 24), new THREE.MeshBasicMaterial({ color: 0x000000 }));
      hole.userData.ownGeo = true;
      hole.position.copy(C).setY(0.8);
      G.add(hole);
      const disk = new THREE.Mesh(new THREE.RingGeometry(5.0, 12.5, 160, 1), accretionMaterial());
      disk.userData.ownGeo = true;
      disk.rotation.x = -Math.PI / 2 + 0.08;
      disk.position.copy(C).setY(0.8);
      G.add(disk);
      this.updaters.push((t) => (disk.material.uniforms.time.value = t));
      const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: '#ff9a4d', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.55 }));
      halo.scale.setScalar(16);
      halo.position.copy(hole.position);
      G.add(halo);
      const photon = new THREE.Mesh(new THREE.TorusGeometry(4.75, 0.07, 8, 96), new THREE.MeshBasicMaterial({ color: hdr('#ffd9a0', 4) }));
      photon.userData.ownGeo = true;
      photon.position.copy(hole.position);
      G.add(photon);
      this.updaters.push(() => photon.lookAt(this.camera.position));
      const light = new THREE.PointLight('#ff8a40', 60, 60, 1.6);
      light.position.copy(C).setY(4);
      G.add(light);
      for (const r of [27, 15]) {
        const track = new THREE.Mesh(new THREE.TorusGeometry(r, 0.45, 12, 160), this.litMat('#2a2d38', 0.3, 0.9));
        track.userData.ownGeo = true;
        track.rotation.x = Math.PI / 2;
        track.position.copy(C).setY(r > 20 ? -0.55 : 1.05);
        track.receiveShadow = true;
        G.add(track);
      }
      this.planet('planet_ice', 30, C.clone().add(new THREE.Vector3(-240, 80, -260)), { ring: '190,170,255', glow: '#a080ff' });
    } else {
      const sunPos = C.clone().setY(2.6);
      const sunMesh = new THREE.Mesh(new THREE.SphereGeometry(6.4, 64, 32), sunMaterial());
      sunMesh.userData.ownGeo = true;
      sunMesh.position.copy(sunPos);
      G.add(sunMesh);
      this.updaters.push((t) => (sunMesh.material.uniforms.time.value = t));
      for (const [s, o] of [[24, 0.75], [44, 0.3]]) {
        const corona = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: '#ff8a26', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: o }));
        corona.scale.setScalar(s);
        corona.position.copy(sunPos);
        G.add(corona);
      }
      const light = new THREE.PointLight('#ffa050', 260, 90, 1.4);
      light.position.copy(sunPos);
      G.add(light);
      for (let p = 0; p < 5; p++) {
        const arc = new THREE.Group();
        arc.position.copy(sunPos);
        arc.rotation.set(rand(-0.4, 0.4), (p / 5) * Math.PI * 2, rand(-0.3, 0.3));
        const pts = [];
        for (let k = 0; k <= 20; k++) {
          const a = (k / 20) * Math.PI;
          pts.push(new THREE.Vector3(Math.cos(a) * 2.8, 5.6 + Math.sin(a) * 3.2, 0));
        }
        const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.32, 8), new THREE.MeshBasicMaterial({ color: hdr('#ff6a10', 3) }));
        tube.userData.ownGeo = true;
        arc.add(tube);
        G.add(this.spin(arc, [0, 0.05 + p * 0.01, 0]));
      }
      const forge = new THREE.Group();
      forge.position.copy(sunPos).setY(1.2);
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
      this.planet('planet_rock', 26, C.clone().add(new THREE.Vector3(280, 70, 190)), { glow: '#ff7744' });
      this.planet('planet_ice', 40, C.clone().add(new THREE.Vector3(-260, -30, -240)), { ring: '220,220,240', glow: '#88bbff' });
    }
  }

  kitModel(name, scale) {
    if (!this.kit?.[name]) return null;
    const m = this.kit[name].clone(true);
    m.scale.setScalar(scale);
    m.traverse((o) => {
      if (o.isMesh) o.castShadow = o.receiveShadow = true;
    });
    return m;
  }

  /** Kenney space ships flying slow loops around the board, with glowing engines. */
  buildTraffic(b) {
    const ships = ['spaceCraft1', 'spaceCraft2', 'spaceCraft3', 'spaceCraft4', 'spaceCraft5', 'spaceCraft6'].filter((n) => this.kit?.[n]);
    if (!ships.length) return;
    const C = this.center, R = this.radius;
    for (let k = 0; k < 6; k++) {
      const ship = this.kitModel(ships[k % ships.length], 0.16);
      const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, color: k % 2 ? '#66d9ff' : '#ffaa55', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
      glow.scale.setScalar(2.2);
      glow.position.set(0, 0.4, 1.8);
      ship.add(glow);
      ship.traverse((o) => (o.castShadow = false));
      this.boardGroup.add(ship);
      const rx = R + rand(9, 26), rz = (R + rand(9, 26)) * rand(0.7, 1);
      const h = rand(5, 16), speed = rand(0.05, 0.11) * (k % 3 === 0 ? -1 : 1), phase = rand(0, Math.PI * 2), tilt = rand(-0.25, 0.25);
      const pos = (a) => new THREE.Vector3(C.x + Math.cos(a) * rx, h + Math.sin(a * 2 + phase) * 2.5 + Math.sin(a) * rz * tilt * 0.2, C.z + Math.sin(a) * rz);
      this.updaters.push((t) => {
        const a = phase + t * speed;
        const p = pos(a);
        ship.position.copy(p);
        // the ships' noses point along -z: look backwards along the path
        ship.lookAt(p.clone().multiplyScalar(2).sub(pos(a + 0.02 * Math.sign(speed))));
        ship.rotateZ(Math.sin(t * 0.7 + k) * 0.15);
      });
    }
  }

  /** Moon board: Kenney craters, ore rocks and a big dish on the island, away from the path. */
  moonExtras(b, island) {
    if (!this.kit?.crater) return;
    const C = this.center, R = this.radius;
    const free = (x, z, r) => b.nodes.every((n) => Math.hypot(n.pos[0] - x, n.pos[2] - z) > r);
    const place = (name, count, scale, clearance, grey) => {
      for (let k = 0, tries = 0; k < count && tries < 400; tries++) {
        const a = Math.random() * Math.PI * 2, d = Math.sqrt(Math.random()) * (R + 3);
        const x = C.x + Math.cos(a) * d, z = C.z + Math.sin(a) * d * 0.8;
        if (!free(x, z, clearance)) continue;
        const m = this.kitModel(name, scale * rand(0.8, 1.25));
        if (!m) return;
        if (grey) m.traverse((o) => o.isMesh && (o.material = this.mat('moonKit:' + o.material.name, () => {
          const g = o.material.clone();
          g.color.setRGB(0.32, 0.32, 0.34);
          return g;
        })));
        m.position.set(x, -1.14, z);
        m.rotation.y = Math.random() * Math.PI * 2;
        this.boardGroup.add(m);
        k++;
      }
    };
    place('craterLarge', 6, 0.55, 3.4, true);
    place('crater', 8, 0.4, 2.6, true);
    place('rocksTallOre', 4, 0.32, 3, false);
    place('rocksOre', 5, 0.3, 2.8, false);
    place('satelliteDishLarge', 1, 0.35, 5, false);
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
    for (const f of this.figures) f.dispose();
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
    for (const f of this.figures) f?.update(dt, t);
    this.updateCamera(dt);
    for (const f of this.figures) f?.updateTag();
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
          o.material.emissiveIntensity = 3;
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
  }

  /** The dice block above the head: mode 'spin' | number | null */
  setDice(mode) {
    if (mode == null) {
      if (this.dice) {
        this.root.remove(this.dice.mesh);
        this.dice = null;
      }
      return;
    }
    if (!this.dice) {
      const c = document.createElement('canvas');
      c.width = c.height = 128;
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      const m = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.3, metalness: 0.1, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: 0.35 });
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.62, 0.62), m);
      mesh.position.y = 2.55;
      mesh.castShadow = true;
      this.root.add(mesh);
      this.dice = { mesh, c, tex, shown: null, next: 0 };
    }
    this.dice.mode = mode;
  }
  drawDice(n) {
    const d = this.dice;
    if (d.shown === n) return;
    d.shown = n;
    const g = d.c.getContext('2d');
    g.fillStyle = '#f5f6ff';
    g.fillRect(0, 0, 128, 128);
    g.strokeStyle = this.color;
    g.lineWidth = 14;
    g.strokeRect(7, 7, 114, 114);
    g.fillStyle = '#16204a';
    g.font = '900 76px "Trebuchet MS", system-ui, sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(String(n), 64, 70);
    d.tex.needsUpdate = true;
  }

  update(dt, t) {
    // dice
    if (this.dice) {
      const d = this.dice;
      if (d.mode === 'spin') {
        d.mesh.rotation.x += dt * 7;
        d.mesh.rotation.y += dt * 9;
        d.mesh.position.y = 2.55 + Math.abs(Math.sin(t * 11)) * 0.25;
        if (t > d.next) {
          d.next = t + 0.07;
          this.drawDice(1 + Math.floor(Math.random() * 10));
          sfx('tick', 0.25);
        }
      } else {
        this.drawDice(d.mode);
        d.mesh.position.y = 2.55;
        const cam = this.view.camera.position;
        const yaw = Math.atan2(cam.x - this.root.position.x, cam.z - this.root.position.z);
        d.mesh.rotation.set(0, yaw, 0);
      }
    }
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
