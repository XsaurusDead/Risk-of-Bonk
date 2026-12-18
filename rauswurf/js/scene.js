// The 3D table: board, pieces, die, the players' figures on their chairs, and the room / garden around.
// Art: board, pieces and die are built here (procedural geometry + canvas textures); furniture, snacks
// and the seated figures are Kenney's CC0 kits (assets/kenney), trees and plants Quaternius' CC0
// Stylized Nature MegaKit (../assets/packs/stylized-nature).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { COLORS, HOME, TRACK, PIECES } from './rules.js';
import { RING, HOMES, GOALS, DICE_SPOT, toWorld, cellOf, seatAngle } from './layout.js';
import { sfx } from './audio.js';

const KENNEY = 'assets/kenney/';
const NATURE = '../assets/packs/stylized-nature/web/';

const BOARD_HALF = 6.2;
const BOARD_TH = 0.32;
const TABLE_HALF = 8.6;
const TABLE_TH = 0.5;
const TABLE_TOP = -BOARD_TH; // y of the table top
const CHAR_SCALE = 10; // Kenney mini characters (0.78 tall) → ~8.6 units
const FURN = 10.5; // Kenney furniture scale
const SEAT_R = TABLE_HALF + 2.4; // chair distance from the middle
const FLOOR_Y = TABLE_TOP - 3.9;
const PIECE_H = 0.9;
const SIT_Y = FLOOR_Y + 0.75; // the figures' root while sitting (hips ~1.4 below the table top)

const ease = (k) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
const easeOut = (k) => 1 - Math.pow(1 - k, 3);
const lerp = (a, b, k) => a + (b - a) * k;
const rand = (a, b) => a + Math.random() * (b - a);

// ------------------------------------------------------------------ canvas textures
function canvas(w, h = w) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return [c, c.getContext('2d')];
}
function tex(c, repeat = null, srgb = true) {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeat[0], repeat[1]);
  }
  return t;
}
/** Wood grain: long wavy stripes. `planks` > 0 draws plank seams. */
function woodTexture(base, dark, { w = 1024, h = 1024, planks = 0, rings = 60, seed = 1 } = {}) {
  const [c, g] = canvas(w, h);
  g.fillStyle = base;
  g.fillRect(0, 0, w, h);
  let s = seed;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const rows = planks || 1;
  const ph = h / rows;
  for (let k = 0; k < rows; k++) {
    const y0 = k * ph;
    g.save();
    g.beginPath();
    g.rect(0, y0, w, ph);
    g.clip();
    // plank tint
    g.fillStyle = `rgba(${r() < 0.5 ? '255,240,220' : '60,30,10'},${0.04 + r() * 0.08})`;
    g.fillRect(0, y0, w, ph);
    for (let i = 0; i < rings; i++) {
      const y = y0 + r() * ph;
      const amp = 2 + r() * 10, freq = 0.002 + r() * 0.01, phs = r() * 10;
      g.strokeStyle = dark;
      g.globalAlpha = 0.05 + r() * 0.18;
      g.lineWidth = 0.6 + r() * 2.2;
      g.beginPath();
      for (let x = 0; x <= w; x += 8) {
        const yy = y + Math.sin(x * freq + phs) * amp + Math.sin(x * freq * 3.1 + phs * 2) * amp * 0.3;
        x ? g.lineTo(x, yy) : g.moveTo(x, yy);
      }
      g.stroke();
    }
    g.globalAlpha = 1;
    if (planks) {
      g.fillStyle = 'rgba(30,15,5,0.55)';
      g.fillRect(0, y0, w, 2.5);
      // staggered butt joints
      const jx = r() * w;
      g.fillRect(jx, y0, 2.5, ph);
      g.fillRect((jx + w / 2) % w, y0, 2.5, ph);
    }
    g.restore();
  }
  return c;
}

// ------------------------------------------------------------------ the board
function boardTexture() {
  const N = 2048;
  const [c, g] = canvas(N);
  const ppu = N / (2 * BOARD_HALF);
  const P = ([col, row]) => {
    const [x, z] = toWorld([col, row]);
    return [(x + BOARD_HALF) * ppu, (z + BOARD_HALF) * ppu];
  };
  // paper / lacquered top
  const grd = g.createRadialGradient(N / 2, N / 2, N * 0.1, N / 2, N / 2, N * 0.75);
  grd.addColorStop(0, '#f6ecd2');
  grd.addColorStop(1, '#e6d3a8');
  g.fillStyle = grd;
  g.fillRect(0, 0, N, N);
  // fine paper fibres
  for (let i = 0; i < 9000; i++) {
    g.fillStyle = `rgba(120,90,40,${Math.random() * 0.05})`;
    g.fillRect(Math.random() * N, Math.random() * N, 1 + Math.random() * 3, 1);
  }
  // decorative double frame
  g.strokeStyle = '#7a5a33';
  g.lineWidth = 10;
  g.strokeRect(34, 34, N - 68, N - 68);
  g.lineWidth = 3;
  g.strokeRect(56, 56, N - 112, N - 112);
  // home areas: soft coloured rounded squares
  for (let s = 0; s < 4; s++) {
    const cs = HOMES[s].map(P);
    const xs = cs.map((p) => p[0]), ys = cs.map((p) => p[1]);
    const x0 = Math.min(...xs) - ppu * 0.72, y0 = Math.min(...ys) - ppu * 0.72;
    const w = Math.max(...xs) - Math.min(...xs) + ppu * 1.44;
    g.fillStyle = COLORS[s].css + '38';
    g.strokeStyle = COLORS[s].css;
    g.lineWidth = 8;
    g.beginPath();
    g.roundRect(x0, y0, w, w, ppu * 0.4);
    g.fill();
    g.stroke();
  }
  // the path lines
  g.lineCap = 'round';
  g.strokeStyle = '#4a3420';
  g.lineWidth = ppu * 0.14;
  g.beginPath();
  RING.forEach((cell, i) => {
    const [x, y] = P(cell);
    i ? g.lineTo(x, y) : g.moveTo(x, y);
  });
  g.closePath();
  g.stroke();
  for (let s = 0; s < 4; s++) {
    g.strokeStyle = COLORS[s].css;
    g.lineWidth = ppu * 0.12;
    g.beginPath();
    const entry = RING[(s * 10 + 39) % 40];
    g.moveTo(...P(entry));
    for (const cell of GOALS[s]) g.lineTo(...P(cell));
    g.stroke();
  }
  // start arrows (outside the start field, pointing along the path)
  for (let s = 0; s < 4; s++) {
    const [x, y] = P(RING[s * 10]);
    const [nx, ny] = P(RING[s * 10 + 1]);
    const ang = Math.atan2(ny - y, nx - x);
    g.save();
    g.translate(x, y);
    g.rotate(ang);
    g.translate(-ppu * 0.05, -ppu * 0.75);
    g.fillStyle = COLORS[s].css;
    g.strokeStyle = '#4a3420';
    g.lineWidth = 5;
    g.beginPath();
    g.moveTo(-ppu * 0.38, -ppu * 0.1);
    g.lineTo(ppu * 0.12, -ppu * 0.1);
    g.lineTo(ppu * 0.12, -ppu * 0.24);
    g.lineTo(ppu * 0.42, 0);
    g.lineTo(ppu * 0.12, ppu * 0.24);
    g.lineTo(ppu * 0.12, ppu * 0.1);
    g.lineTo(-ppu * 0.38, ppu * 0.1);
    g.closePath();
    g.fill();
    g.stroke();
    g.restore();
  }
  // the middle: a rosette with the title
  const [cx, cy] = P([5, 5]);
  for (let s = 0; s < 4; s++) {
    g.fillStyle = COLORS[s].css;
    g.beginPath();
    g.moveTo(cx, cy);
    const a0 = [Math.PI, -Math.PI / 2, 0, Math.PI / 2][s];
    g.arc(cx, cy, ppu * 0.62, a0 - Math.PI / 4, a0 + Math.PI / 4);
    g.closePath();
    g.fill();
  }
  g.fillStyle = '#f6ecd2';
  g.beginPath();
  g.arc(cx, cy, ppu * 0.36, 0, Math.PI * 2);
  g.fill();
  g.strokeStyle = '#4a3420';
  g.lineWidth = 6;
  g.beginPath();
  g.arc(cx, cy, ppu * 0.62, 0, Math.PI * 2);
  g.stroke();
  g.fillStyle = '#4a3420';
  g.font = `bold ${ppu * 0.34}px Georgia, serif`;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText('★', cx, cy + 4);
  // title in two corners of the free quadrants (readable from two sides)
  g.font = `italic bold ${ppu * 0.42}px Georgia, serif`;
  g.fillStyle = '#7a5a33';
  for (const [col, row, rot] of [[2.5, 7.5, Math.PI / 4], [7.5, 2.5, Math.PI + Math.PI / 4]]) {
    const [x, y] = P([col, row]);
    g.save();
    g.translate(x, y);
    g.rotate(rot);
    g.fillText('Rauswurf!', 0, 0);
    g.restore();
  }
  return tex(c);
}

function pieceGeometry() {
  const pts = [];
  const add = (r, y) => pts.push(new THREE.Vector2(r, y));
  add(0, 0);
  add(0.3, 0);
  add(0.315, 0.025);
  add(0.31, 0.07);
  add(0.27, 0.1);
  add(0.215, 0.15);
  add(0.18, 0.24);
  add(0.15, 0.36);
  add(0.125, 0.48);
  add(0.11, 0.53);
  add(0.165, 0.565);
  add(0.17, 0.59);
  add(0.12, 0.62);
  const cy = 0.75, R = 0.165;
  for (let i = 0; i <= 12; i++) {
    const a = -1.2 + (i / 12) * (Math.PI / 2 + 1.2);
    add(Math.max(0.0001, R * Math.cos(a)), cy + R * Math.sin(a));
  }
  const geo = new THREE.LatheGeometry(pts, 40);
  geo.scale(PIECE_H / 0.915, PIECE_H / 0.915, PIECE_H / 0.915);
  return geo;
}

function roundedBox(size, radius, seg = 6) {
  const geo = new THREE.BoxGeometry(size, size, size, seg, seg, seg);
  const pos = geo.attributes.position, nor = geo.attributes.normal;
  const h = size / 2 - radius, v = new THREE.Vector3(), c = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    c.set(THREE.MathUtils.clamp(v.x, -h, h), THREE.MathUtils.clamp(v.y, -h, h), THREE.MathUtils.clamp(v.z, -h, h));
    const n = v.clone().sub(c).normalize();
    v.copy(c).addScaledVector(n, radius);
    pos.setXYZ(i, v.x, v.y, v.z);
    nor.setXYZ(i, n.x, n.y, n.z);
  }
  return geo;
}
const PIPS = { 1: [[0.5, 0.5]], 2: [[0.27, 0.27], [0.73, 0.73]], 3: [[0.25, 0.25], [0.5, 0.5], [0.75, 0.75]], 4: [[0.27, 0.27], [0.73, 0.27], [0.27, 0.73], [0.73, 0.73]], 5: [[0.25, 0.25], [0.75, 0.25], [0.5, 0.5], [0.25, 0.75], [0.75, 0.75]], 6: [[0.27, 0.22], [0.73, 0.22], [0.27, 0.5], [0.73, 0.5], [0.27, 0.78], [0.73, 0.78]] };
function dieFace(n) {
  const [c, g] = canvas(256);
  g.fillStyle = '#fbf8f1';
  g.fillRect(0, 0, 256, 256);
  for (const [x, y] of PIPS[n]) {
    const gr = g.createRadialGradient(x * 256 - 4, y * 256 - 4, 2, x * 256, y * 256, 24);
    gr.addColorStop(0, n === 1 ? '#c0302a' : '#2a2a2a');
    gr.addColorStop(1, n === 1 ? '#7a1410' : '#000');
    g.fillStyle = gr;
    g.beginPath();
    g.arc(x * 256, y * 256, n === 1 ? 30 : 23, 0, Math.PI * 2);
    g.fill();
  }
  return tex(c);
}
// BoxGeometry face order: +x, -x, +y, -y, +z, -z  →  values (opposite faces add up to 7)
const FACE_VALUES = [2, 5, 1, 6, 3, 4];
const FACE_NORMALS = { 1: [0, 1, 0], 6: [0, -1, 0], 2: [1, 0, 0], 5: [-1, 0, 0], 3: [0, 0, 1], 4: [0, 0, -1] };

// ------------------------------------------------------------------ the view
export class TableView {
  constructor(canvasEl) {
    this.canvas = canvasEl;
    const r = (this.renderer = new THREE.WebGLRenderer({ canvas: canvasEl, antialias: true, powerPreference: 'high-performance' }));
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 1.05;
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFSoftShadowMap;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(42, 1, 0.1, 400);
    this.loader = new GLTFLoader();
    this.clock = new THREE.Clock();
    this.tweens = [];
    this.speed = +(new URLSearchParams(location.search).get('speed') || 1); // ?speed=8 for tests
    this.fps = 0;
    this.pieces = [];
    this.avatars = [null, null, null, null];
    this.mixers = [];
    this.selectable = new Map(); // piece mesh → piece index
    this.markers = [];
    this.onPick = null;
    this.onDice = null;
    this.diceActive = false;
    this.ray = new THREE.Raycaster();
    this.ptr = new THREE.Vector2();
    // camera orbit (around the middle of the board)
    this.orbit = { theta: seatAngle(3), phi: 0.78, radius: 19, tTheta: seatAngle(3), tPhi: 0.78, tRadius: 19, auto: 0 };
    const pm = new THREE.PMREMGenerator(r);
    this.scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.55;
    this.buildLights();
    this.buildTable();
    this.buildBoard();
    this.buildPieces();
    this.buildDie();
    this.bindInput();
    this.resize();
    window.addEventListener('resize', () => this.resize());
    document.addEventListener('visibilitychange', () => document.hidden && this.flushTweens());
    this.renderer.setAnimationLoop(() => this.frame());
  }

  // ---------------------------------------------------------------- building
  buildLights() {
    this.hemi = new THREE.HemisphereLight(0xfff4e0, 0x6a5040, 1.1);
    this.scene.add(this.hemi);
    const sun = (this.sun = new THREE.DirectionalLight(0xfff0d8, 2.4));
    sun.position.set(-14, 26, 10);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    const sc = sun.shadow.camera;
    sc.left = sc.bottom = -16;
    sc.right = sc.top = 16;
    sc.near = 5;
    sc.far = 70;
    sun.shadow.bias = -0.0004;
    sun.shadow.normalBias = 0.03;
    this.scene.add(sun, sun.target);
  }

  buildTable() {
    const g = (this.tableGroup = new THREE.Group());
    const wood = new THREE.MeshStandardMaterial({ map: tex(woodTexture('#8a5a33', '#3b2110', { planks: 5, seed: 7 }), [1, 1]), roughness: 0.55, metalness: 0 });
    const top = new THREE.Mesh(new THREE.BoxGeometry(TABLE_HALF * 2, TABLE_TH, TABLE_HALF * 2), wood);
    top.position.y = TABLE_TOP - TABLE_TH / 2;
    top.receiveShadow = top.castShadow = true;
    g.add(top);
    const legMat = new THREE.MeshStandardMaterial({ color: 0x5b3a20, roughness: 0.6 });
    const legH = TABLE_TOP - TABLE_TH - FLOOR_Y;
    for (const sx of [-1, 1])
      for (const sz of [-1, 1]) {
        const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.3, legH, 16), legMat);
        leg.position.set(sx * (TABLE_HALF - 1.1), FLOOR_Y + legH / 2, sz * (TABLE_HALF - 1.1));
        leg.castShadow = true;
        g.add(leg);
      }
    const apron = new THREE.Mesh(new THREE.BoxGeometry(TABLE_HALF * 2 - 1.2, 0.6, TABLE_HALF * 2 - 1.2), legMat);
    apron.position.y = TABLE_TOP - TABLE_TH - 0.3;
    g.add(apron);
    this.scene.add(g);
  }

  buildBoard() {
    const g = (this.boardGroup = new THREE.Group());
    const side = new THREE.MeshStandardMaterial({ map: tex(woodTexture('#a8743f', '#4a2a12', { rings: 40, seed: 3 })), roughness: 0.45 });
    const topMat = new THREE.MeshStandardMaterial({ map: boardTexture(), roughness: 0.42, metalness: 0 });
    const box = new THREE.Mesh(new THREE.BoxGeometry(BOARD_HALF * 2, BOARD_TH, BOARD_HALF * 2), [side, side, topMat, side, side, side]);
    box.position.y = -BOARD_TH / 2;
    box.receiveShadow = true;
    box.castShadow = true;
    g.add(box);
    // fields: raised discs with a dark rim
    const cells = [];
    RING.forEach((c, i) => cells.push([c, i % 10 === 0 ? COLORS[i / 10].hex : 0xf7f1e3]));
    for (let s = 0; s < 4; s++) {
      for (const c of HOMES[s]) cells.push([c, COLORS[s].hex]);
      for (const c of GOALS[s]) cells.push([c, COLORS[s].hex]);
    }
    const disc = new THREE.CylinderGeometry(0.37, 0.39, 0.05, 40);
    const rim = new THREE.CylinderGeometry(0.44, 0.45, 0.03, 40);
    const dm = new THREE.MeshStandardMaterial({ roughness: 0.35 });
    const rm = new THREE.MeshStandardMaterial({ color: 0x3a2716, roughness: 0.6 });
    const discs = new THREE.InstancedMesh(disc, dm, cells.length);
    const rims = new THREE.InstancedMesh(rim, rm, cells.length);
    const m = new THREE.Matrix4(), col = new THREE.Color();
    cells.forEach(([c, hex], i) => {
      const [x, z] = toWorld(c);
      m.makeTranslation(x, 0.04, z);
      discs.setMatrixAt(i, m);
      discs.setColorAt(i, col.setHex(hex));
      m.makeTranslation(x, 0.015, z);
      rims.setMatrixAt(i, m);
    });
    discs.receiveShadow = rims.receiveShadow = true;
    g.add(discs, rims);
    this.scene.add(g);
  }

  buildPieces() {
    const geo = pieceGeometry();
    const ringGeo = new THREE.TorusGeometry(0.42, 0.05, 10, 40);
    ringGeo.rotateX(Math.PI / 2);
    this.markerGeo = new THREE.RingGeometry(0.2, 0.42, 40);
    this.markerGeo.rotateX(-Math.PI / 2);
    for (let s = 0; s < 4; s++) {
      const mat = new THREE.MeshPhysicalMaterial({ color: COLORS[s].hex, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.15, emissive: COLORS[s].hex, emissiveIntensity: 0 });
      const row = [];
      for (let i = 0; i < PIECES; i++) {
        const mesh = new THREE.Mesh(geo, mat.clone());
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        mesh.userData = { seat: s, piece: i };
        const halo = new THREE.Mesh(ringGeo, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.9, toneMapped: false }));
        halo.position.y = 0.06;
        halo.visible = false;
        mesh.add(halo);
        mesh.userData.halo = halo;
        this.place(mesh, s, i, HOME);
        mesh.visible = false;
        this.scene.add(mesh);
        row.push(mesh);
      }
      this.pieces.push(row);
    }
  }

  buildDie() {
    const mats = FACE_VALUES.map((v) => new THREE.MeshStandardMaterial({ map: dieFace(v), roughness: 0.3, emissive: 0xffd36b, emissiveIntensity: 0 }));
    const die = (this.die = new THREE.Mesh(roundedBox(0.62, 0.11), mats));
    die.castShadow = true;
    die.position.set(0, 0.31, 0);
    this.dieSeat = 3;
    this.dieValue = 1;
    this.scene.add(die);
    this.dieRest(3, 1, true);
  }

  dieQuat(value, yaw = Math.random() * Math.PI * 2) {
    const n = new THREE.Vector3(...FACE_NORMALS[value]);
    const q = new THREE.Quaternion().setFromUnitVectors(n, new THREE.Vector3(0, 1, 0));
    return new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw).multiply(q);
  }
  diceSpot(seat) {
    const [x, z] = toWorld(DICE_SPOT[seat]);
    return new THREE.Vector3(x, 0.31, z);
  }
  /** The die waits on the free square of the seat that's on turn. */
  dieRest(seat, value = this.dieValue, instant = false) {
    const to = this.diceSpot(seat);
    if (instant) {
      this.die.position.copy(to);
      this.die.quaternion.copy(this.dieQuat(value, seatAngle(seat)));
      this.dieSeat = seat;
      return Promise.resolve();
    }
    if (this.dieSeat === seat) return Promise.resolve();
    this.dieSeat = seat;
    const from = this.die.position.clone();
    return this.tween(0.45, (k) => {
      const e = ease(k);
      this.die.position.lerpVectors(from, to, e);
      this.die.position.y = 0.31 + Math.sin(e * Math.PI) * 0.6;
    });
  }

  // ---------------------------------------------------------------- scenery
  async setScenery(kind) {
    this.sceneryKind = kind;
    if (!this.scenery) this.scenery = {};
    for (const k in this.scenery) this.scenery[k].visible = k === kind;
    if (!this.scenery[kind]) {
      const grp = new THREE.Group();
      this.scenery[kind] = grp;
      this.scene.add(grp);
      try {
        if (kind === 'garden') await this.buildGarden(grp);
        else await this.buildRoom(grp);
      } catch (err) {
        console.warn('scenery', err);
      }
      grp.visible = this.sceneryKind === kind;
    }
    this.applySceneryLight(kind);
  }

  applySceneryLight(kind) {
    if (kind === 'garden') {
      this.scene.background = new THREE.Color(0x9fd2f2);
      this.scene.fog = new THREE.Fog(0xb9def2, 70, 190);
      this.hemi.color.setHex(0xe8f4ff);
      this.hemi.groundColor.setHex(0x5a7a3a);
      this.hemi.intensity = 1.25;
      this.sun.color.setHex(0xfff1d6);
      this.sun.intensity = 2.8;
      this.sun.position.set(-18, 30, 12);
    } else {
      this.scene.background = new THREE.Color(0x2a1f1a);
      this.scene.fog = new THREE.Fog(0x2a1f1a, 80, 160);
      this.hemi.color.setHex(0xffe9cc);
      this.hemi.groundColor.setHex(0x4a3428);
      this.hemi.intensity = 1.05;
      this.sun.color.setHex(0xffe2b8);
      this.sun.intensity = 2.2;
      this.sun.position.set(-16, 28, -8);
    }
  }

  async gltf(url) {
    this._cache ??= new Map();
    if (!this._cache.has(url)) this._cache.set(url, this.loader.loadAsync(url));
    return this._cache.get(url);
  }
  /** Place a static model: kit model, scale, x, z, rotation, y. Kenney furniture has its origin at a corner. */
  async prop(grp, url, scale, x, z, rot = 0, y = FLOOR_Y, center = true) {
    const g = await this.gltf(url);
    const o = g.scene.clone(true);
    o.scale.setScalar(scale);
    o.rotation.y = rot;
    o.updateMatrixWorld(true);
    if (center) {
      const b = new THREE.Box3().setFromObject(o);
      const c = b.getCenter(new THREE.Vector3());
      o.position.set(x - c.x, y - b.min.y, z - c.z);
    } else o.position.set(x, y, z);
    o.traverse((m) => {
      if (m.isMesh) {
        m.castShadow = true;
        m.receiveShadow = true;
      }
    });
    grp.add(o);
    return o;
  }

  async buildRoom(grp) {
    const S = 56; // room size
    const floor = new THREE.Mesh(
      new THREE.PlaneGeometry(S, S),
      new THREE.MeshStandardMaterial({ map: tex(woodTexture('#b07a48', '#4a2a12', { planks: 8, seed: 11, rings: 140 }), [5, 5]), roughness: 0.6 }),
    );
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = FLOOR_Y;
    floor.receiveShadow = true;
    grp.add(floor);
    // walls: warm plaster with a wainscot
    const [wc, wg] = canvas(512);
    wg.fillStyle = '#e9d8bd';
    wg.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 4000; i++) {
      wg.fillStyle = `rgba(120,90,60,${Math.random() * 0.05})`;
      wg.fillRect(Math.random() * 512, Math.random() * 512, 2, 2);
    }
    for (let x = 0; x < 512; x += 64) {
      wg.fillStyle = 'rgba(160,110,70,0.08)';
      wg.fillRect(x, 0, 30, 512);
    }
    const wallMat = new THREE.MeshStandardMaterial({ map: tex(wc, [6, 1]), roughness: 0.9 });
    const H = 26;
    const panelMat = new THREE.MeshStandardMaterial({ color: 0x6b4428, roughness: 0.6 });
    for (let k = 0; k < 4; k++) {
      const a = (k * Math.PI) / 2;
      const w = new THREE.Mesh(new THREE.PlaneGeometry(S, H), wallMat);
      w.position.set(Math.sin(a) * (-S / 2), FLOOR_Y + H / 2, Math.cos(a) * (-S / 2));
      w.rotation.y = a;
      w.receiveShadow = true;
      grp.add(w);
      const p = new THREE.Mesh(new THREE.BoxGeometry(S, 3.2, 0.3), panelMat);
      p.position.set(Math.sin(a) * (-S / 2 + 0.15), FLOOR_Y + 1.6, Math.cos(a) * (-S / 2 + 0.15));
      p.rotation.y = a;
      p.receiveShadow = true;
      grp.add(p);
    }
    // windows on the back wall: bright panes + frames
    const glow = new THREE.MeshBasicMaterial({ color: 0xcfe8ff, toneMapped: false });
    const frame = new THREE.MeshStandardMaterial({ color: 0xf4efe6, roughness: 0.5 });
    for (const wx of [-12, 12]) {
      const pane = new THREE.Mesh(new THREE.PlaneGeometry(9, 11), glow);
      pane.position.set(wx, FLOOR_Y + 14, -S / 2 + 0.05);
      grp.add(pane);
      for (const [fw, fh, fx, fy] of [[9.8, 0.5, 0, 5.6], [9.8, 0.5, 0, -5.6], [0.5, 11.6, -4.7, 0], [0.5, 11.6, 4.7, 0], [0.35, 11, 0, 0], [9, 0.35, 0, 1.5]]) {
        const f = new THREE.Mesh(new THREE.BoxGeometry(fw, fh, 0.4), frame);
        f.position.set(wx + fx, FLOOR_Y + 14 + fy, -S / 2 + 0.2);
        grp.add(f);
      }
    }
    // a soft light from the windows
    const fl = (this.lampLight = new THREE.PointLight(0xffc27a, 60, 40, 1.6));
    fl.position.set(19, FLOOR_Y + 9.5, 17);
    grp.add(fl);
    const F = FURN, f = KENNEY + 'furniture/';
    const D = S / 2;
    const jobs = [
      this.prop(grp, f + 'rugRectangle.glb', F * 1.55, 0, 0, 0, FLOOR_Y + 0.01),
      this.prop(grp, f + 'loungeSofa.glb', F * 1.05, 0, D - 5, Math.PI),
      this.prop(grp, f + 'sideTable.glb', F * 0.8, -12, D - 4.5, Math.PI),
      this.prop(grp, f + 'lampSquareTable.glb', F, -12, D - 4.5, Math.PI, FLOOR_Y + 0.38 * F * 0.8),
      this.prop(grp, f + 'lampRoundFloor.glb', F, 19, 17, 0),
      this.prop(grp, f + 'bookcaseOpen.glb', F, -D + 2.4, -14, Math.PI / 2),
      this.prop(grp, f + 'bookcaseClosedWide.glb', F, -D + 2.4, -2, Math.PI / 2),
      this.prop(grp, f + 'books.glb', F, -D + 2.4, -2, Math.PI / 2, FLOOR_Y + 0.79 * F),
      this.prop(grp, f + 'cabinetTelevision.glb', F, D - 3, 0, -Math.PI / 2),
      this.prop(grp, f + 'televisionModern.glb', F, D - 3, 0, -Math.PI / 2, FLOOR_Y + 0.31 * F),
      this.prop(grp, f + 'speaker.glb', F, D - 3, -11, -Math.PI / 2),
      this.prop(grp, f + 'speaker.glb', F, D - 3, 11, -Math.PI / 2),
      this.prop(grp, f + 'pottedPlant.glb', F * 1.3, -D + 3, D - 3, 0),
      this.prop(grp, f + 'pottedPlant.glb', F * 1.3, D - 3, -D + 3, 1),
      this.prop(grp, f + 'pottedPlant.glb', F * 1.1, 0, -D + 2.5, 2),
      this.prop(grp, f + 'loungeChair.glb', F, -18, 15, Math.PI * 0.8),
      this.prop(grp, f + 'coatRackStanding.glb', F, D - 3, D - 3, 0),
      this.prop(grp, f + 'plantSmall2.glb', F, -D + 2.4, -14, 0, FLOOR_Y + 0.88 * F),
    ];
    await Promise.all(jobs);
  }

  async buildGarden(grp) {
    // lawn
    const [gc, gg] = canvas(512);
    gg.fillStyle = '#5f9a3a';
    gg.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 26000; i++) {
      const l = 30 + Math.random() * 35;
      gg.fillStyle = `hsla(${88 + Math.random() * 30},${45 + Math.random() * 20}%,${l}%,0.5)`;
      gg.fillRect(Math.random() * 512, Math.random() * 512, 1.5, 3 + Math.random() * 5);
    }
    const lawn = new THREE.Mesh(new THREE.CircleGeometry(200, 64), new THREE.MeshStandardMaterial({ map: tex(gc, [40, 40]), roughness: 1 }));
    lawn.rotation.x = -Math.PI / 2;
    lawn.position.y = FLOOR_Y - 0.6;
    lawn.receiveShadow = true;
    grp.add(lawn);
    // a wooden deck under the table
    const deck = new THREE.Mesh(
      new THREE.BoxGeometry(34, 0.6, 34),
      new THREE.MeshStandardMaterial({ map: tex(woodTexture('#a0764a', '#4a2f18', { planks: 10, seed: 5, rings: 120 }), [2, 2]), roughness: 0.75 }),
    );
    deck.position.y = FLOOR_Y - 0.3;
    deck.receiveShadow = true;
    grp.add(deck);
    // fairy lights on poles at the deck corners
    const bulbs = new THREE.MeshBasicMaterial({ color: 0xffe2a0, toneMapped: false });
    const poleMat = new THREE.MeshStandardMaterial({ color: 0x5a3c22 });
    const corners = [[-16, -16], [16, -16], [16, 16], [-16, 16]];
    for (const [x, z] of corners) {
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.25, 15, 8), poleMat);
      pole.position.set(x, FLOOR_Y + 7.5, z);
      pole.castShadow = true;
      grp.add(pole);
    }
    const bulbGeo = new THREE.SphereGeometry(0.13, 8, 6);
    for (let k = 0; k < 4; k++) {
      const [x0, z0] = corners[k], [x1, z1] = corners[(k + 1) % 4];
      for (let i = 1; i < 14; i++) {
        const t = i / 14;
        const b = new THREE.Mesh(bulbGeo, bulbs);
        b.position.set(lerp(x0, x1, t), FLOOR_Y + 14.6 - Math.sin(t * Math.PI) * 2.2, lerp(z0, z1, t));
        grp.add(b);
      }
    }
    const N = NATURE;
    const jobs = [];
    const ring = (n, r0, r1, models, s0, s1) => {
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2 + rand(-0.15, 0.15);
        const r = rand(r0, r1);
        jobs.push(this.prop(grp, N + models[i % models.length] + '.gltf', rand(s0, s1), Math.sin(a) * r, Math.cos(a) * r, rand(0, 6.28), FLOOR_Y - 0.6));
      }
    };
    ring(16, 40, 60, ['CommonTree_1', 'CommonTree_2', 'CommonTree_3', 'CommonTree_4', 'CommonTree_5', 'Pine_1', 'Pine_2'], 3.6, 4.8);
    ring(10, 70, 95, ['Pine_3', 'Pine_4', 'CommonTree_2', 'Pine_5'], 4.5, 6);
    ring(22, 21, 32, ['Bush_Common', 'Bush_Common_Flowers', 'Flower_3_Group', 'Flower_4_Group', 'Fern_1', 'Plant_1_Big', 'Plant_7_Big'], 2.6, 3.8);
    ring(8, 24, 36, ['Rock_Medium_1', 'Rock_Medium_2', 'Rock_Medium_3', 'Mushroom_Common'], 2, 2.8);
    const fk = KENNEY + 'furniture/';
    jobs.push(this.prop(grp, fk + 'bench.glb', FURN * 1.2, 0, 23, Math.PI, FLOOR_Y - 0.6));
    jobs.push(this.prop(grp, fk + 'pottedPlant.glb', FURN * 1.2, -14, -14, 0));
    jobs.push(this.prop(grp, fk + 'pottedPlant.glb', FURN * 1.2, 14, -14, 2));
    await Promise.all(jobs);
  }

  /** Snacks and drinks on the table corners (Kenney food kit). */
  async buildSnacks() {
    if (this.snacks) return;
    const grp = (this.snacks = new THREE.Group());
    this.scene.add(grp);
    const f = KENNEY + 'food/';
    const y = TABLE_TOP;
    const C = TABLE_HALF - 1.0;
    await Promise.all([
      this.prop(grp, f + 'bowl.glb', 3.4, -C, -C, 0.4, y),
      this.prop(grp, f + 'bag.glb', 3.2, -C + 1.3, -C + 0.1, 1.2, y),
      this.prop(grp, f + 'plate.glb', 3, C, C, 0, y),
      this.prop(grp, f + 'cookie.glb', 3, C - 0.3, C + 0.2, 0.3, y + 0.2),
      this.prop(grp, f + 'cookie-chocolate.glb', 3, C + 0.3, C - 0.2, 1.3, y + 0.2),
      this.prop(grp, f + 'donut-sprinkles.glb', 3, C + 0.1, C + 0.35, 0.5, y + 0.2),
      this.prop(grp, f + 'pizza.glb', 3, C, -C, 0.2, y),
      this.prop(grp, f + 'soda-can.glb', 3, -C + 0.2, C, 0, y),
      this.prop(grp, f + 'soda-glass.glb', 3, -C + 0.9, C - 0.1, 0, y),
      this.prop(grp, f + 'cup-coffee.glb', 3, C - 1.4, -C, 2, y),
      this.prop(grp, f + 'candy-bar.glb', 3, -C, C - 1.0, 0.8, y),
    ]);
  }

  // ---------------------------------------------------------------- the players' figures
  /** Who sits where (figures on chairs). Calls run one after another; the last one wins. */
  setPlayers(seats) {
    seats = seats.map((x) => ({ ...x }));
    this._playersChain = (this._playersChain || Promise.resolve()).then(() => this._setPlayers(seats)).catch((e) => console.warn(e));
    return this._playersChain;
  }
  async _setPlayers(seats) {
    for (let s = 0; s < 4; s++) {
      const want = seats[s] && seats[s].kind !== 'empty' && seats[s].kind !== 'open' && seats[s].kind !== 'closed' ? seats[s].avatar : null;
      const cur = this.avatars[s];
      if (cur && cur.key === want) continue;
      if (cur) {
        this.scene.remove(cur.root);
        this.mixers = this.mixers.filter((m) => m !== cur.mixer);
        this.avatars[s] = null;
      }
      if (!want) continue;
      const g = await this.gltf(KENNEY + 'characters/character-' + want + '.glb');
      const root = new THREE.Group();
      const ch = SkeletonUtils.clone(g.scene);
      ch.scale.setScalar(CHAR_SCALE);
      ch.traverse((m) => {
        if (m.isMesh) {
          m.castShadow = true;
          m.receiveShadow = true;
          m.frustumCulled = false;
        }
      });
      root.add(ch);
      root.add(this.makeChair());
      ch.position.set(0, SIT_Y, 0.3);
      const a = seatAngle(s);
      root.position.set(Math.sin(a) * SEAT_R, 0, Math.cos(a) * SEAT_R);
      root.rotation.y = a + Math.PI; // face the table
      const mixer = new THREE.AnimationMixer(ch);
      const clips = Object.fromEntries(g.animations.map((c) => [c.name, c]));
      const av = { key: want, root, ch, mixer, clips, action: null, seat: s };
      this.avatars[s] = av;
      this.mixers.push(mixer);
      this.scene.add(root);
      this.playAnim(s, 'sit');
    }
  }

  /** A plain wooden chair sized for the chunky figures (local +z faces the table). */
  makeChair() {
    if (!this._chairParts) {
      const wood = new THREE.MeshStandardMaterial({ map: tex(woodTexture('#9a6a3c', '#4a2a12', { rings: 30, seed: 9, w: 256, h: 256 })), roughness: 0.6 });
      const cushion = new THREE.MeshStandardMaterial({ color: 0xb8443a, roughness: 0.9 });
      this._chairParts = { wood, cushion };
    }
    const { wood, cushion } = this._chairParts;
    const g = new THREE.Group();
    const seatY = SIT_Y + 1.15 - 0.45 - FLOOR_Y; // seat top just under the hips
    const add = (geo, mat, x, y, z) => {
      const m = new THREE.Mesh(geo, mat);
      m.position.set(x, FLOOR_Y + y, z);
      m.castShadow = m.receiveShadow = true;
      g.add(m);
      return m;
    };
    add(new THREE.BoxGeometry(4.4, 0.4, 4.0), wood, 0, seatY - 0.2, -0.2);
    add(new THREE.BoxGeometry(4.0, 0.3, 3.6), cushion, 0, seatY + 0.12, -0.15);
    for (const x of [-1.9, 1.9]) for (const z of [-2.0, 1.6]) add(new THREE.BoxGeometry(0.4, seatY - 0.4, 0.4), wood, x, (seatY - 0.4) / 2, z);
    add(new THREE.BoxGeometry(4.4, 4.6, 0.35), wood, 0, seatY + 2.4, -2.15);
    add(new THREE.BoxGeometry(0.45, 5.4, 0.45), wood, -2.0, seatY + 2.2, -2.15);
    add(new THREE.BoxGeometry(0.45, 5.4, 0.45), wood, 2.0, seatY + 2.2, -2.15);
    return g;
  }

  playAnim(seat, name, { once = false, back = 'sit' } = {}) {
    const av = this.avatars[seat];
    if (!av || !av.clips[name]) return;
    const act = av.mixer.clipAction(av.clips[name]);
    act.reset();
    act.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity);
    act.clampWhenFinished = true;
    act.timeScale = 1;
    act.enabled = true;
    act.play();
    if (av.action && av.action !== act) av.action.crossFadeTo(act, 0.25, false);
    av.action = act;
    const standing = name !== 'sit';
    // stand up next to the chair for emotes, sit back down after
    av.ch.position.x = standing ? 3.4 : 0;
    av.ch.position.z = standing ? 0.8 : 0.3;
    av.ch.position.y = standing ? FLOOR_Y : SIT_Y;
    if (once) {
      clearTimeout(av._back);
      av._back = setTimeout(() => this.playAnim(seat, back), av.clips[name].duration * 1000 + 150);
    }
  }

  /** Screen position (px) above a seat's head, for the name tags. */
  headScreen(seat, out = {}) {
    const av = this.avatars[seat];
    const a = seatAngle(seat);
    const v = new THREE.Vector3(Math.sin(a) * SEAT_R, 4.4, Math.cos(a) * SEAT_R);
    void av;
    v.project(this.camera);
    out.x = (v.x * 0.5 + 0.5) * this.w;
    out.y = (-v.y * 0.5 + 0.5) * this.h;
    out.visible = v.z < 1;
    return out;
  }

  // ---------------------------------------------------------------- pieces
  cellPos(seat, piece, p) {
    const [x, z] = toWorld(cellOf(seat, piece, p));
    return new THREE.Vector3(x, 0.065, z);
  }
  place(mesh, seat, piece, p) {
    mesh.position.copy(this.cellPos(seat, piece, p));
    mesh.rotation.set(0, 0, 0);
  }
  /** Show a state without animation. */
  setState(st) {
    this.state = st;
    for (let s = 0; s < 4; s++) {
      const on = st && st.seats[s].kind !== 'empty';
      for (let i = 0; i < PIECES; i++) {
        const m = this.pieces[s][i];
        m.visible = !!on;
        if (on) this.place(m, s, i, st.pieces[s][i]);
      }
    }
    if (st && st.phase !== 'over' && st.turn != null) this.dieRest(st.turn, this.dieValue, false);
  }

  hop(mesh, to, dur, height) {
    const from = mesh.position.clone();
    return this.tween(dur, (k) => {
      mesh.position.lerpVectors(from, to, ease(k));
      mesh.position.y = to.y + Math.sin(k * Math.PI) * height;
      const sq = k > 0.85 ? 1 - Math.sin(((k - 0.85) / 0.15) * Math.PI) * 0.12 : 1;
      mesh.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
    });
  }

  async playMove(ev, after) {
    const mesh = this.pieces[ev.seat][ev.piece];
    this.clearSelectable();
    const n = ev.path.length;
    if (ev.from === HOME) {
      sfx('exit');
      await this.hop(mesh, this.cellPos(ev.seat, ev.piece, 0), 0.5, 1.6);
      sfx('land');
    } else {
      const dur = n > 4 ? 0.17 : 0.21;
      for (let k = 0; k < n; k++) {
        await this.hop(mesh, this.cellPos(ev.seat, ev.piece, ev.path[k]), dur, 0.5);
        sfx('hop', k);
      }
    }
    if (ev.cap) {
      const v = this.pieces[ev.cap.seat][ev.cap.piece];
      sfx('capture');
      const from = v.position.clone();
      const to = this.cellPos(ev.cap.seat, ev.cap.piece, HOME);
      const spin = rand(8, 12);
      this.playAnim(ev.seat, 'emote-yes', { once: true });
      this.playAnim(ev.cap.seat, 'emote-no', { once: true });
      // the hitter wobbles in triumph
      this.tween(0.35, (k) => (mesh.rotation.z = Math.sin(k * Math.PI * 3) * 0.2 * (1 - k)));
      await this.tween(0.85, (k) => {
        v.position.lerpVectors(from, to, easeOut(k));
        v.position.y = to.y + Math.sin(k * Math.PI) * 4.2;
        v.rotation.x = k * spin;
        v.rotation.z = k * spin * 0.4;
      });
      v.rotation.set(0, 0, 0);
      sfx('land');
    } else if (ev.from !== HOME) sfx('land');
    if (ev.to >= TRACK) sfx('goal');
    if (ev.finished) this.playAnim(ev.seat, 'emote-yes', { once: true });
    this.setState(after);
  }

  /** Throw the die from the seat's side onto its square, ending on `value`. */
  async playRoll(seat, value) {
    this.dieValue = value;
    this.setDiceActive(false);
    const a = seatAngle(seat);
    const end = this.diceSpot(seat);
    end.x += rand(-0.35, 0.35);
    end.z += rand(-0.35, 0.35);
    const start = new THREE.Vector3(Math.sin(a) * 6.5, 3.2, Math.cos(a) * 6.5);
    const q0 = new THREE.Quaternion().random();
    const qf = this.dieQuat(value);
    const axis = new THREE.Vector3(rand(-1, 1), rand(-1, 1), rand(-1, 1)).normalize();
    const spins = rand(4, 6) * Math.PI;
    const tmp = new THREE.Quaternion(), rot = new THREE.Quaternion();
    sfx('shake');
    let knocked = false;
    await this.tween(1.05, (k) => {
      // position: one long arc, then two small bounces
      let p, y;
      if (k < 0.5) {
        p = k / 0.5;
        y = lerp(start.y, 0.31, p * p);
      } else if (k < 0.78) {
        p = 1;
        y = 0.31 + Math.sin(((k - 0.5) / 0.28) * Math.PI) * 0.55;
      } else {
        p = 1;
        y = 0.31 + Math.sin(((k - 0.78) / 0.22) * Math.PI) * 0.15;
      }
      const slide = k < 0.5 ? easeOut(p) * 0.85 : 0.85 + easeOut((k - 0.5) / 0.5) * 0.15;
      this.die.position.lerpVectors(start, end, slide);
      this.die.position.y = y;
      if (!knocked && k >= 0.5) {
        knocked = true;
        sfx('roll', 3);
      }
      rot.setFromAxisAngle(axis, spins * easeOut(k));
      tmp.copy(q0).premultiply(rot);
      const settle = THREE.MathUtils.smoothstep(k, 0.45, 0.92);
      this.die.quaternion.slerpQuaternions(tmp, qf, settle);
    });
    this.die.quaternion.copy(qf);
    this.dieSeat = seat;
    if (value === 6) sfx('six');
  }

  /** Let this device's player tap the die. */
  setDiceActive(on) {
    this.diceActive = on;
  }

  /** Pieces the player may move: glowing halo + a marker on the target field. */
  setSelectable(seat, moves) {
    this.clearSelectable();
    for (const m of moves) {
      const mesh = this.pieces[seat][m.piece];
      this.selectable.set(mesh, m.piece);
      mesh.userData.halo.visible = true;
      mesh.userData.halo.material.color.setHex(0xffffff);
      const mk = new THREE.Mesh(this.markerGeo, new THREE.MeshBasicMaterial({ color: COLORS[seat].hex, transparent: true, opacity: 0.85, toneMapped: false, depthWrite: false }));
      mk.position.copy(this.cellPos(seat, m.piece, m.to));
      mk.position.y = 0.08;
      mk.userData.piece = m.piece;
      this.selectable.set(mk, m.piece);
      this.scene.add(mk);
      this.markers.push(mk);
    }
  }
  clearSelectable() {
    for (const mesh of this.selectable.keys()) {
      if (mesh.userData.halo) mesh.userData.halo.visible = false;
      if (mesh.material.emissiveIntensity != null) mesh.material.emissiveIntensity = 0;
    }
    for (const mk of this.markers) this.scene.remove(mk);
    this.markers = [];
    this.selectable.clear();
    this.hovered = null;
  }

  // ---------------------------------------------------------------- camera & input
  viewFrom(seat, instant = false) {
    let t = seatAngle(seat);
    // the short way round
    while (t - this.orbit.tTheta > Math.PI) t -= Math.PI * 2;
    while (t - this.orbit.tTheta < -Math.PI) t += Math.PI * 2;
    this.orbit.tTheta = t;
    // portrait screens look more from above, so your own figure doesn't block the board
    this.orbit.tPhi = this.w < this.h ? 0.5 : 0.8;
    this.orbit.tRadius = this.w < this.h ? 28 : 21.5;
    if (instant) Object.assign(this.orbit, { theta: t, phi: this.orbit.tPhi, radius: this.orbit.tRadius });
  }
  /** Slow turn around the table (title screen). */
  setAutoOrbit(on) {
    this.orbit.auto = on ? 0.06 : 0;
    if (on) {
      this.orbit.tPhi = 0.95;
      this.orbit.tRadius = this.w < this.h ? 34 : 26;
    }
  }

  bindInput() {
    const el = this.canvas;
    const ptrs = new Map();
    let down = null, pinch0 = 0;
    el.addEventListener('pointerdown', (e) => {
      el.setPointerCapture(e.pointerId);
      ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (ptrs.size === 1) down = { x: e.clientX, y: e.clientY, moved: 0 };
      if (ptrs.size === 2) {
        const [a, b] = [...ptrs.values()];
        pinch0 = Math.hypot(a.x - b.x, a.y - b.y);
      }
    });
    el.addEventListener('pointermove', (e) => {
      const p = ptrs.get(e.pointerId);
      if (!p) {
        this.hover(e);
        return;
      }
      const dx = e.clientX - p.x, dy = e.clientY - p.y;
      p.x = e.clientX;
      p.y = e.clientY;
      if (ptrs.size === 2) {
        const [a, b] = [...ptrs.values()];
        const d = Math.hypot(a.x - b.x, a.y - b.y);
        if (pinch0) this.orbit.tRadius = THREE.MathUtils.clamp(this.orbit.tRadius * (pinch0 / d), 11, 42);
        pinch0 = d;
        if (down) down.moved += 99;
        return;
      }
      if (down) down.moved += Math.abs(dx) + Math.abs(dy);
      if (down && down.moved > 6) {
        this.orbit.auto = 0;
        this.orbit.tTheta -= dx * 0.006;
        this.orbit.tPhi = THREE.MathUtils.clamp(this.orbit.tPhi - dy * 0.005, 0.18, 1.3);
      }
    });
    const up = (e) => {
      ptrs.delete(e.pointerId);
      if (down && ptrs.size === 0) {
        if (down.moved <= 6) this.click(e);
        down = null;
      }
      if (ptrs.size < 2) pinch0 = 0;
    };
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', (e) => {
      ptrs.delete(e.pointerId);
      down = null;
    });
    el.addEventListener(
      'wheel',
      (e) => {
        e.preventDefault();
        this.orbit.tRadius = THREE.MathUtils.clamp(this.orbit.tRadius * (1 + Math.sign(e.deltaY) * 0.08), 11, 42);
      },
      { passive: false },
    );
  }
  pick(e) {
    const r = this.canvas.getBoundingClientRect();
    this.ptr.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    this.ray.setFromCamera(this.ptr, this.camera);
    const targets = [...this.selectable.keys()];
    if (this.diceActive) targets.push(this.die);
    const hit = this.ray.intersectObjects(targets, false)[0];
    if (!hit) {
      // generous touch: the nearest selectable piece within ~0.8 fields of the ray's board hit
      const pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), -0.3);
      const at = this.ray.ray.intersectPlane(pl, new THREE.Vector3());
      if (!at) return null;
      let best = null, bd = 0.8;
      for (const [o, piece] of this.selectable) {
        const d = Math.hypot(o.position.x - at.x, o.position.z - at.z);
        if (d < bd) {
          bd = d;
          best = { piece };
        }
      }
      if (this.diceActive && Math.hypot(this.die.position.x - at.x, this.die.position.z - at.z) < 0.9) return { dice: true };
      return best;
    }
    if (hit.object === this.die) return { dice: true };
    return { piece: this.selectable.get(hit.object) };
  }
  hover(e) {
    const h = this.pick(e);
    this.canvas.style.cursor = h ? 'pointer' : 'grab';
    this.hovered = h && h.piece != null ? h.piece : null;
  }
  click(e) {
    const h = this.pick(e);
    if (!h) return;
    if (h.dice) this.onDice?.();
    else if (h.piece != null) this.onPick?.(h.piece);
  }

  resize() {
    const w = (this.w = window.innerWidth), h = (this.h = window.innerHeight);
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.fov = w < h ? 55 : 42;
    this.camera.updateProjectionMatrix();
  }

  // ---------------------------------------------------------------- loop
  tween(dur, fn) {
    // a hidden tab gets no animation frames: finish at once so the game never waits on it
    if (document.hidden) {
      fn(1);
      return Promise.resolve();
    }
    return new Promise((resolve) => this.tweens.push({ t: 0, dur, fn, resolve }));
  }
  flushTweens() {
    for (const tw of this.tweens.splice(0)) {
      tw.fn(1);
      tw.resolve();
    }
  }
  /** True while something is still animating. */
  get busy() {
    return this.tweens.length > 0;
  }

  frame() {
    const rdt = this.clock.getDelta();
    const dt = Math.min(0.05, rdt);
    const t = this.clock.elapsedTime;
    for (let i = this.tweens.length - 1; i >= 0; i--) {
      const tw = this.tweens[i];
      tw.t += Math.min(0.12, rdt) * this.speed;
      const k = Math.min(1, tw.t / tw.dur);
      tw.fn(k);
      if (k >= 1) {
        this.tweens.splice(i, 1);
        tw.resolve();
      }
    }
    for (const m of this.mixers) m.update(dt);
    this.fps = this.fps * 0.95 + (1 / Math.max(rdt, 0.001)) * 0.05;
    // glow pulse on selectable pieces, markers and the die
    const pulse = 0.5 + 0.5 * Math.sin(t * 5);
    for (const [o, piece] of this.selectable) {
      const hot = this.hovered === piece;
      if (o.userData.halo) {
        o.material.emissiveIntensity = (hot ? 0.45 : 0.12) + pulse * 0.25;
        o.userData.halo.scale.setScalar(1 + pulse * 0.12);
      } else {
        o.material.opacity = hot ? 1 : 0.45 + pulse * 0.4;
        o.scale.setScalar(hot ? 1.15 : 1);
      }
    }
    for (const mat of this.die.material) mat.emissiveIntensity = this.diceActive ? 0.15 + pulse * 0.35 : 0;
    if (this.diceActive && !this.busy) this.die.position.y = 0.31 + 0.12 + Math.sin(t * 4) * 0.1;
    // camera
    const o = this.orbit;
    o.tTheta += o.auto * dt;
    const f = 1 - Math.pow(0.002, dt);
    o.theta = lerp(o.theta, o.tTheta, f);
    o.phi = lerp(o.phi, o.tPhi, f);
    o.radius = lerp(o.radius, o.tRadius, f);
    const target = new THREE.Vector3(0, -0.6, 0);
    this.camera.position.set(Math.sin(o.theta) * Math.sin(o.phi) * o.radius, Math.cos(o.phi) * o.radius, Math.cos(o.theta) * Math.sin(o.phi) * o.radius).add(target);
    this.camera.lookAt(target);
    this.onFrame?.(dt);
    this.renderer.render(this.scene, this.camera);
  }
}
