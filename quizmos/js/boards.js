// The four boards. Pure geometry + data, deterministic: every client builds the same board from its id.
// Coordinates in metres, three.js style (y is up). Paths are directed: `next` lists where you can go.
//
// Boards are drawn as smooth splines through hand-placed waypoints, with spaces every ~3.9 m. They have
// several levels (a crater, an observatory spiral, a figure eight that crosses over itself, a funnel into a
// black hole with a lift back up, two decks around a sun) and two special kinds of junctions:
//   toll   – the first space of a path costs coins to enter (a shortcut you pay for)
//   switch – a junction without a choice: it sends everybody the same way and flips every round

const SPACING = 3.9;

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const add3 = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub3 = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul3 = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const len3 = (a) => Math.hypot(a[0], a[1], a[2]);
const lerp3 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const deg = (d) => (d * Math.PI) / 180;
const onCircle = (cx, cz, r, a, y) => [cx + Math.cos(deg(a)) * r, y, cz + Math.sin(deg(a)) * r];

/** Catmull-Rom curve through `pts` (closed or open), sampled densely. */
function catmull(pts, closed, perSeg = 24) {
  const n = pts.length;
  const P = (i) => {
    if (closed) return pts[((i % n) + n) % n];
    if (i < 0) return sub3(mul3(pts[0], 2), pts[1]);
    if (i >= n) return sub3(mul3(pts[n - 1], 2), pts[n - 2]);
    return pts[i];
  };
  const out = [];
  const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
    for (let k = 0; k < perSeg; k++) {
      const t = k / perSeg, t2 = t * t, t3 = t2 * t;
      out.push([0, 1, 2].map((c) => 0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3)));
    }
  }
  if (!closed) out.push(pts[n - 1]);
  return out;
}

/** Points at equal arc length: closed → `count` points starting at the first sample; open → interior points only. */
function resample(samples, count, closed) {
  const cum = [0];
  const segs = closed ? samples.length : samples.length - 1;
  for (let i = 0; i < segs; i++) cum.push(cum[i] + len3(sub3(samples[(i + 1) % samples.length], samples[i])));
  const L = cum[segs];
  const out = [];
  let s = 0;
  for (let k = 0; k < count; k++) {
    const target = closed ? (L * k) / count : (L * (k + 1)) / (count + 1);
    while (s < segs - 1 && cum[s + 1] < target) s++;
    const t = Math.min(1, Math.max(0, (target - cum[s]) / Math.max(cum[s + 1] - cum[s], 1e-6)));
    out.push(lerp3(samples[s], samples[(s + 1) % samples.length], t));
  }
  return { points: out, length: L };
}

function curveLength(samples, closed) {
  let L = 0;
  const segs = closed ? samples.length : samples.length - 1;
  for (let i = 0; i < segs; i++) L += len3(sub3(samples[(i + 1) % samples.length], samples[i]));
  return L;
}

class Builder {
  constructor() {
    this.nodes = [];
  }
  add(p, zone = 0) {
    this.nodes.push({ pos: p, next: [], type: 'blue', zone, partner: -1, sun: false, fixed: false, toll: 0, switch: false });
    return this.nodes.length - 1;
  }
  link(a, b) {
    if (!this.nodes[a].next.includes(b)) this.nodes[a].next.push(b);
  }
  fix(i, type) {
    this.nodes[i].type = type;
    this.nodes[i].fixed = true;
  }
  /** A closed loop through waypoints (or a function t ∈ [0,1) → point). */
  loop(way, { zone = 0, spacing = SPACING } = {}) {
    const samples = typeof way === 'function' ? Array.from({ length: 900 }, (_, i) => way(i / 900)) : catmull(way, true);
    const count = Math.max(3, Math.round(curveLength(samples, true) / spacing));
    const ids = resample(samples, count, true).points.map((p) => this.add(p, zone));
    ids.forEach((id, i) => this.link(id, ids[(i + 1) % ids.length]));
    return ids;
  }
  /** An open path from space `from` through waypoints to space `to`. */
  path(from, way, to, { zone = 1, spacing = SPACING, lead = 3.4 } = {}) {
    // leave the junction (and arrive at the end) at a clear angle, so the side path never hugs the main path
    const A = this.nodes[from].pos, B = this.nodes[to].pos;
    const out = lead ? this.sideStep(from, way[0] || B, lead, 1) : null;
    const inn = lead ? this.sideStep(to, way[way.length - 1] || A, lead, -1) : null;
    const ctrl = [A, ...(out ? [out] : []), ...way, ...(inn ? [inn] : []), B];
    const samples = catmull(ctrl, false);
    const count = Math.max(1, Math.round(curveLength(samples, false) / spacing) - 1);
    const ids = resample(samples, count, false).points.map((p) => this.add(p, zone));
    let prev = from;
    for (const id of ids) {
      this.link(prev, id);
      prev = id;
    }
    this.link(prev, to);
    return ids;
  }
  /** A point `d` m to the side of space i (towards `toward`), a little along the path (dir = +1 after, -1 before). */
  sideStep(i, toward, d, dir) {
    const n = this.nodes[i];
    const prev = this.nodes.find((m) => m.next.includes(i));
    const nxt = n.next.length ? this.nodes[n.next[0]].pos : n.pos;
    const back = prev ? prev.pos : n.pos;
    let tx = nxt[0] - back[0], tz = nxt[2] - back[2];
    const tl = Math.hypot(tx, tz) || 1;
    tx /= tl;
    tz /= tl;
    let sx = -tz, sz = tx;
    if ((toward[0] - n.pos[0]) * sx + (toward[2] - n.pos[2]) * sz < 0) (sx = -sx), (sz = -sz);
    const dy = Math.max(-1.6, Math.min(1.6, (toward[1] - n.pos[1]) * 0.25));
    return [n.pos[0] + sx * d + tx * dir * 1.4, n.pos[1] + dy, n.pos[2] + sz * d + tz * dir * 1.4];
  }
  nearest(cands, p) {
    let best = cands[0], bd = Infinity;
    for (const i of cands) {
      const q = this.nodes[i].pos;
      const d = (q[0] - p[0]) ** 2 + (q[2] - p[2]) ** 2 + ((q[1] - p[1]) * 2) ** 2;
      if (d < bd) (bd = d), (best = i);
    }
    return best;
  }
  worm(a, b) {
    this.fix(a, 'worm');
    this.fix(b, 'worm');
    this.nodes[a].partner = b;
    this.nodes[b].partner = a;
  }
  assignTypes(seed, start) {
    const rnd = mulberry32(seed);
    const kinds = ['blue', 'red', 'event', 'item', 'lucky', 'hole', 'duel'];
    const weights = [
      [50, 15, 12, 10, 3, 2, 8],
      [28, 20, 12, 11, 14, 9, 6],
    ];
    this.nodes.forEach((n, i) => {
      if (!n.fixed && (n.next.length > 1 || n.toll)) this.fix(i, 'blue');
    });
    for (const n of this.nodes[start].next) if (!this.nodes[n].fixed) this.fix(n, 'blue');
    let prev = 'blue';
    for (const n of this.nodes) {
      if (n.fixed) {
        prev = n.type;
        continue;
      }
      const w = weights[Math.min(1, n.zone)];
      let r = rnd() * w.reduce((a, b) => a + b, 0);
      let pick = 'blue';
      for (let k = 0; k < kinds.length; k++) {
        if (r < w[k]) {
          pick = kinds[k];
          break;
        }
        r -= w[k];
      }
      if (pick !== 'blue' && pick === prev) pick = 'blue';
      if ((pick === 'hole' || pick === 'lucky') && (prev === 'hole' || prev === 'lucky')) pick = 'blue';
      n.type = pick;
      prev = pick;
    }
  }
}

// ------------------------------------------------------------------ the boards

/** Height of the moon island's surface (the Blender model is built from the same formula). */
export function moonGround(x, z) {
  const r = Math.hypot(x - 2, z - 2);
  let h = 0;
  if (r < 14) h -= 5.4 * Math.cos(((r / 14) * Math.PI) / 2) ** 2;
  h += 0.7 * Math.exp(-(((r - 14.6) / 1.7) ** 2));
  const e = Math.hypot(x, z);
  if (e > 30) h -= (e - 30) ** 2 * 0.25;
  return h;
}

/** Fix the space in the middle of a path to a type (shops, Glücksautomat). */
const mid = (b, ids, type, at = 0.5) => b.fix(ids[Math.min(ids.length - 1, Math.floor(ids.length * at))], type);

/**
 * Mondbasis Selene – four districts around a crater:
 * the crater floor (down and up again, with a climb out to the north), the observatory spiral with its sky bridge,
 * the launch pad district in the east (Glücksautomat) and the rim road that ties it all together.
 */
function moon(b) {
  const CR = [2, 0, 2]; // crater centre
  const rim = b.loop([
    [22, 0.9, 0], [19, 1.3, 11], [9, 1.0, 17.5], [-4, 0.9, 18.5], [-15, 1.2, 14.5], [-22, 1.0, 4],
    [-21, 0.9, -8], [-13, 1.1, -16.5], [0, 0.9, -18.5], [12, 1.3, -15.5], [20, 0.9, -8],
  ]);
  const start = b.nearest(rim, [20, 0, -8]);
  b.fix(start, 'start');
  b.fix(b.nearest(rim, [-21, 0, -8]), 'shop');
  // down into the crater and up the other side …
  const g = (x, z) => moonGround(x, z) + 0.75;
  const crater = b.path(b.nearest(rim, [22, 0, 0]), [[15.5, g(15.5, 0.5), 0.5], [9, g(9, 1.5), 1.5], [2, g(2, 3), 3], [-5, g(-5, 3.5), 3.5], [-11.5, g(-11.5, 4), 4]], b.nearest(rim, [-22, 0, 4]));
  // … or climb out early to the north rim
  b.path(b.nearest(crater, [9, -3, 1.5]), [[11.5, g(11.5, 6.5), 6.5], [12.5, g(12.5, 12), 12]], b.nearest(rim, [9, 0, 17.5]), { zone: 1 });
  // the launch pad district: a loop outside the rim in the east
  const pad = b.path(b.nearest(rim, [12, 0, -15.5]), [[19, 0.9, -23], [27, 1.0, -17], [29, 0.9, -6], [27, 1.0, 6]], b.nearest(rim, [19, 0, 11]), { zone: 1 });
  mid(b, pad, 'gacha', 0.5);
  b.fix(b.nearest(rim, [-13, 0, -16.5]), 'gacha');
  // up the observatory tower and over the crater on a sky bridge
  const T = [-11, 0, -5];
  const spiral = [];
  for (let k = 0; k <= 10; k++) {
    const a = -50 - k * 45; // 1.25 turns, clockwise seen from above
    spiral.push(onCircle(T[0], T[2], 5.6, a, 2.2 + k * 0.7));
  }
  const obs = b.path(b.nearest(rim, [0, 0, -18.5]), [[-3.5, 1.0, -14], ...spiral, [-1, 9.4, 3], [0, 8.6, 11], [-3, 4.5, 15]], b.nearest(rim, [-4, 0, 18.5]), { zone: 1 });
  b.fix(obs[obs.findIndex((i) => b.nodes[i].pos[1] > 8.2)], 'shop');
  b.assignTypes(7101, start);
  return {
    start,
    theme: 'moon',
    name: 'Mondbasis Selene',
    desc: 'Rund um einen Krater: hinab durch den Kratergrund, hinauf aufs Observatorium und über die Himmelsbrücke, oder außen herum durch das Startrampen-Viertel mit dem Glücksautomaten.',
    event: 'Mondbeben',
    eventDesc: 'Alle 4 Runden bebt der Mond: Der goldene Planet springt und einige Felder verändern sich.',
    every: 4,
    accent: '#8cbfff',
    anchors: { crater: CR, tower: T, pad: [24, 0, -7] },
  };
}

/**
 * Asteroidengürtel Ceres – a figure eight that crosses over itself, with a high comet arc (toll), a rock tunnel
 * through the east lobe (toll), the mining outpost in the west (Glücksautomat, shop) and the debris field behind a switch.
 */
function asteroids(b) {
  const f = (t) => {
    const a = t * Math.PI * 2;
    return [27 * Math.sin(a), 5.5 * Math.cos(a) + 1.2 * Math.sin(3 * a), 14 * Math.sin(2 * a)];
  };
  const ring = b.loop(f);
  const at = (t) => b.nearest(ring, f(t));
  const start = at(0.25);
  b.fix(start, 'start');
  b.fix(at(0.16), 'shop');
  // Kometenbogen: a toll shortcut high over the north
  const comet = b.path(at(0.12), [[13, 9.5, 21], [0, 13.5, 23.5], [-13, 8.5, 21]], at(0.62), { zone: 1 });
  b.nodes[comet[0]].toll = 5;
  // Felsentunnel: a paid shortcut through the inside of the east lobe
  const tunnel = b.path(at(0.3), [[20, -3.5, -5], [14, -4.5, -5.5]], at(0.47), { zone: 1, lead: 3.8 });
  b.nodes[tunnel[0]].toll = 4;
  // Bergbau-Außenposten: a detour far out in the west, with its own station and the Glücksautomat
  const mine = b.path(at(0.7), [[-33, -0.5, 11], [-39, 1.0, 3], [-37, 2.5, -6]], at(0.78), { zone: 1 });
  mid(b, mine, 'gacha', 0.3);
  mid(b, mine, 'shop', 0.75);
  b.fix(at(0.92), 'gacha');
  // Trümmerfeld: deep below the south side, behind a switch
  const debris = at(0.8);
  b.path(debris, [[-23, -4.5, -17], [-14, -8.5, -21], [-5, -6.5, -19], [1, -2.5, -15]], at(0.97), { zone: 1 });
  b.nodes[debris].switch = true;
  b.worm(at(0.37), at(0.87));
  b.worm(at(0.52), at(0.06));
  b.assignTypes(7102, start);
  return {
    start,
    theme: 'asteroids',
    name: 'Asteroidengürtel Ceres',
    desc: 'Eine Acht aus Felsbrocken, die sich selbst überkreuzt – mit Kometenbogen und Felsentunnel gegen Maut, dem Bergbau-Außenposten samt Glücksautomat und einer Weiche ins Trümmerfeld.',
    event: 'Meteoritenschauer',
    eventDesc: 'Alle 3 Runden schlagen Meteoriten ein und verwandeln blaue Felder in rote.',
    every: 3,
    accent: '#ffa04d',
    anchors: { mine: [-34, 0, 2] },
  };
}

/**
 * Ereignishorizont – a ring around a funnel: a switch pulls you down the spiral, the dive is a steeper way down of
 * your own choosing, the gravity lift brings you back up, the bridge across the top costs coins, and the orbital
 * station outside the ring holds the Glücksautomat.
 */
function blackhole(b) {
  const R = 24;
  const outer = b.loop(Array.from({ length: 12 }, (_, k) => onCircle(0, 0, R, k * 30, 0.6 * Math.sin(k * 1.7))));
  const INNER_Y = -10;
  const inner = b.loop(Array.from({ length: 8 }, (_, k) => onCircle(0, 0, 10, k * 45, INNER_Y + 0.4 * Math.sin(k * 2))), { zone: 1 });
  const O = (a) => b.nearest(outer, onCircle(0, 0, R, a, 0));
  const I = (a) => b.nearest(inner, onCircle(0, 0, 10, a, INNER_Y));
  const start = O(270);
  b.fix(start, 'start');
  b.fix(O(100), 'shop');
  // the spiral down ("Sog"), entered through a switch
  const way = [];
  for (let k = 1; k <= 8; k++) way.push(onCircle(0, 0, 22 - k * 0.95, 20 + k * 47, -0.6 - k * 0.95));
  const entry = O(20);
  b.path(entry, way, I(62), { zone: 1 });
  b.nodes[entry].switch = true;
  // the dive: a steep ramp down to the inner ring, chosen freely
  // (it swings out first and passes underneath the spiral)
  b.path(O(200), [onCircle(0, 0, 28, 218, -3.2), onCircle(0, 0, 23, 238, -7.2), onCircle(0, 0, 16.5, 256, -9.2)], I(282), { zone: 1 });
  // the gravity lift: a shaft straight up beside the hole, then out over the spiral back to the ring
  b.path(
    I(250),
    [onCircle(0, 0, 6.2, 262, -7.2), onCircle(0, 0, 6.2, 262, -3.4), onCircle(0, 0, 6.2, 262, 0.4), onCircle(0, 0, 9.5, 260, 2.8), onCircle(0, 0, 15, 258, 2.6), onCircle(0, 0, 19.5, 256, 1.4)],
    O(256),
    { zone: 0 },
  );
  // the event horizon bridge across the top: a shortcut that costs coins
  const bridge = b.path(O(150), [[-12, 3.2, 6], [0, 4.2, 0], [12, 3.2, -6]], O(330), { zone: 1 });
  b.nodes[bridge[0]].toll = 7;
  // the orbital station: a detour outside the ring with the Glücksautomat
  const station = b.path(O(50), [onCircle(0, 0, 30.5, 62, 1.2), onCircle(0, 0, 32, 85, 1.6), onCircle(0, 0, 30.5, 108, 1.2)], O(130), { zone: 1 });
  mid(b, station, 'gacha', 0.5);
  b.fix(O(320), 'gacha');
  b.assignTypes(7103, start);
  return {
    start,
    theme: 'blackhole',
    name: 'Ereignishorizont',
    desc: 'Ein Trichter um ein Schwarzes Loch: Die Weiche zieht dich in die Tiefe, der Sturzflug ist der schnelle Weg hinab, der Gravitationslift bringt dich zurück. Oben die Mautbrücke, außen die Orbitalstation mit dem Glücksautomaten.',
    event: 'Raum-Zeit-Riss',
    eventDesc: 'Alle 3 Runden reißt die Raumzeit: Der Führende und der Letzte tauschen die Plätze.',
    every: 3,
    accent: '#bf59ff',
    anchors: { holeY: -19, innerY: INNER_Y, lift: [...onCircle(0, 0, 6.2, 262, 0), -10.2, 0.8], station: [...onCircle(0, 0, 36, 85, 1.5)] },
  };
}

/**
 * Sonnenschmiede Helios – a lower and an upper deck around a sun: ramps up (one with a toll, one behind a switch),
 * slides down, the corona bridge right over the sun (toll) and the cooling basin outside with the Glücksautomat.
 */
function sun(b) {
  const lower = b.loop(Array.from({ length: 14 }, (_, k) => {
    const a = deg(k * (360 / 14));
    return [29 * Math.cos(a), 0.5 * Math.sin(3 * a), 21 * Math.sin(a)];
  }));
  const UP = 8.5;
  const upper = b.loop(Array.from({ length: 10 }, (_, k) => onCircle(0, 0, 13.5, k * 36, UP + 0.3 * Math.sin(k * 1.3))), { zone: 1 });
  const L = (a) => b.nearest(lower, [29 * Math.cos(deg(a)), 0, 21 * Math.sin(deg(a))]);
  const U = (a) => b.nearest(upper, onCircle(0, 0, 13.5, a, UP));
  const start = L(270);
  b.fix(start, 'start');
  b.fix(L(180), 'shop');
  b.fix(U(90), 'shop');
  const sunny = (ids) => ids.forEach((i) => (b.nodes[i].sun = true));
  upper.forEach((i) => (b.nodes[i].sun = true));
  // ramps up: east through the forge gate (toll), west behind a switch
  const east = b.path(L(0), [[24, 2.5, 6], [19, 5.5, 11]], U(55), { zone: 1 });
  b.nodes[east[0]].toll = 5;
  sunny(east);
  const west = b.path(L(200), [[-24, 2.5, -9], [-18.5, 5.8, -12.5]], U(235), { zone: 1 });
  b.nodes[L(200)].switch = true;
  sunny(west);
  // slides down
  sunny(b.path(U(130), [[-10.6, 5.6, 13.2], [-12.6, 2.8, 15.8]], L(120), { zone: 1 }));
  sunny(b.path(U(310), [[10.6, 5.6, -13.2], [12.6, 2.8, -15.8]], L(300), { zone: 1 }));
  // the corona bridge: straight over the sun, hot and expensive
  const corona = b.path(U(180), [[-7, 12.6, 0], [0, 14, 0], [7, 12.6, 0]], U(0), { zone: 1 });
  b.nodes[corona[0]].toll = 6;
  sunny(corona);
  // the cooling basin: a calm detour outside the north side with the Glücksautomat
  const basin = b.path(L(60), [[20, 0.4, 27], [6, 0.3, 30.5], [-9, 0.4, 29.5]], L(110), { zone: 1 });
  mid(b, basin, 'gacha', 0.5);
  b.fix(L(335), 'gacha');
  b.assignTypes(7104, start);
  return {
    start,
    theme: 'sun',
    name: 'Sonnenschmiede Helios',
    desc: 'Zwei Decks um eine kleine Sonne: Rampen hinauf, Rutschen hinab, die Koronabrücke direkt über der Sonne – und draußen das Kühlbecken mit dem Glücksautomaten.',
    event: 'Sonneneruption',
    eventDesc: 'Alle 4 Runden bricht die Sonne aus: Wer auf dem Oberdeck, einer Rampe, Rutsche oder Brücke steht, verliert 5 Münzen.',
    every: 4,
    accent: '#ff8c26',
    anchors: { sunY: 4.2, upperY: UP, basin: [5, 0, 24] },
  };
}

const BUILDERS = [moon, asteroids, blackhole, sun];
export const BOARD_COUNT = BUILDERS.length;
const cache = new Map();

/** The board with id `id`: { id, name, ..., start, nodes: [{ pos: [x,y,z] (m), next, type, partner, zone, sun, toll, switch }] } */
export function getBoard(id) {
  id = ((id % BOARD_COUNT) + BOARD_COUNT) % BOARD_COUNT;
  if (cache.has(id)) return cache.get(id);
  const b = new Builder();
  const meta = BUILDERS[id](b);
  const nodes = b.nodes;
  let cx = 0, cz = 0;
  for (const n of nodes) (cx += n.pos[0]), (cz += n.pos[2]);
  cx /= nodes.length;
  cz /= nodes.length;
  let r = 5;
  for (const n of nodes) r = Math.max(r, Math.hypot(n.pos[0] - cx, n.pos[2] - cz));
  const board = { id, ...meta, nodes, center: [cx, 0, cz], radius: r };
  board.prev = nodes.map(() => []);
  nodes.forEach((n, i) => n.next.forEach((j) => board.prev[j].push(i)));
  board.switches = nodes.map((n, i) => (n.switch ? i : -1)).filter((i) => i >= 0);
  cache.set(id, board);
  return board;
}

export const SPACE_COUNTS = (type) => type !== 'shop';

/** Where a switch currently sends you (index into next). */
export const switchTarget = (board, switches, i) => board.nodes[i].next[(switches?.[i] ?? 0) % board.nodes[i].next.length];

/** Steps from a to b along the directed paths (shops are free; switches only lead their current way). 9999 if unreachable. */
export function distance(board, types, a, b, switches = null) {
  if (a === b) return 0;
  const N = board.nodes.length;
  if (a < 0 || b < 0 || a >= N || b >= N) return 9999;
  const dist = new Array(N).fill(9999);
  dist[a] = 0;
  const dq = [a];
  while (dq.length) {
    const u = dq.shift();
    const n = board.nodes[u];
    const next = switches && n.switch ? [switchTarget(board, switches, u)] : n.next;
    for (const v of next) {
      const c = SPACE_COUNTS(types[v]) ? 1 : 0;
      if (dist[u] + c < dist[v]) {
        dist[v] = dist[u] + c;
        if (c === 0) dq.unshift(v);
        else dq.push(v);
      }
    }
  }
  return dist[b];
}
