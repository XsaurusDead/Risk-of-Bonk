// The four boards. Pure geometry + data, deterministic: every client builds the same board from its id.
// Coordinates in metres, three.js style (y is up). Paths are directed: `next` lists where you can go.

const RAD = Math.PI / 180;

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

// Layout helpers work in the "plan" coordinates (x, y on the ground, z up, centimetres) and convert at the end.
class Builder {
  constructor() {
    this.nodes = [];
  }
  add(p, zone) {
    this.nodes.push({ p, next: [], type: 'blue', zone, partner: -1, sun: false, fixed: false });
    return this.nodes.length - 1;
  }
  link(a, b) {
    if (!this.nodes[a].next.includes(b)) this.nodes[a].next.push(b);
  }
  fix(i, type) {
    this.nodes[i].type = type;
    this.nodes[i].fixed = true;
  }
  static resample(samples, count, closed) {
    const cum = [0];
    const segs = closed ? samples.length : samples.length - 1;
    for (let i = 0; i < segs; i++) {
      const a = samples[i], b = samples[(i + 1) % samples.length];
      cum.push(cum[cum.length - 1] + Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]));
    }
    const L = cum[cum.length - 1];
    const out = [];
    for (let k = 0; k < count; k++) {
      const target = closed ? (L * k) / count : (L * (k + 1)) / (count + 1);
      let s = 0;
      while (s < segs - 1 && cum[s + 1] < target) s++;
      const t = Math.min(1, Math.max(0, (target - cum[s]) / Math.max(cum[s + 1] - cum[s], 1e-6)));
      const a = samples[s], b = samples[(s + 1) % samples.length];
      out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]);
    }
    return out;
  }
  loop(count, f, zone = 0) {
    const samples = [];
    for (let i = 0; i < 720; i++) samples.push(f(i / 720));
    const ids = Builder.resample(samples, count, true).map((p) => this.add(p, zone));
    ids.forEach((id, i) => this.link(id, ids[(i + 1) % ids.length]));
    return ids;
  }
  /** A side path between two spaces along a cubic curve that leaves both ends steeply. */
  bridge(from, to, bulge, lift, zone, spacing = 390) {
    const A = this.nodes[from].p, B = this.nodes[to].p;
    const C1 = [0, 1, 2].map((k) => A[k] + (B[k] - A[k]) * 0.25 + bulge[k] * 1.6);
    const C2 = [0, 1, 2].map((k) => A[k] + (B[k] - A[k]) * 0.75 + bulge[k] * 1.6);
    const samples = [];
    for (let i = 0; i <= 160; i++) {
      const t = i / 160, u = 1 - t;
      const P = [0, 1, 2].map((k) => u * u * u * A[k] + 3 * u * u * t * C1[k] + 3 * u * t * t * C2[k] + t * t * t * B[k]);
      P[2] += lift * Math.sin(t * Math.PI);
      samples.push(P);
    }
    let L = 0;
    for (let i = 0; i < 160; i++) L += Math.hypot(samples[i + 1][0] - samples[i][0], samples[i + 1][1] - samples[i][1], samples[i + 1][2] - samples[i][2]);
    const count = Math.max(1, Math.round(L / spacing) - 1);
    const ids = [];
    let prev = from;
    for (const p of Builder.resample(samples, count, false)) {
      const id = this.add(p, zone);
      this.link(prev, id);
      prev = id;
      ids.push(id);
    }
    this.link(prev, to);
    return ids;
  }
  nearest(cands, p) {
    let best = cands[0], bd = Infinity;
    for (const i of cands) {
      const q = this.nodes[i].p;
      const d = (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2;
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
      [30, 20, 12, 10, 13, 9, 6],
    ];
    this.nodes.forEach((n, i) => {
      if (!n.fixed && n.next.length > 1) this.fix(i, 'blue');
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

const polar = (deg, rx, ry, z = 0) => [rx * Math.cos(deg * RAD), ry * Math.sin(deg * RAD), z];
const mid = (b, i, j) => [0, 1, 2].map((k) => (b.nodes[i].p[k] + b.nodes[j].p[k]) / 2);
const out2 = (v, s) => {
  const l = Math.hypot(v[0], v[1]) || 1;
  return [(v[0] / l) * s, (v[1] / l) * s, 0];
};

function moon(b) {
  const ring = b.loop(34, (t) => {
    const a = t * 2 * Math.PI;
    return [2500 * Math.cos(a) + 120 * Math.cos(3 * a), 1700 * Math.sin(a), 40 * Math.sin(3 * a)];
  });
  const start = ring[0];
  b.fix(start, 'start');
  b.fix(b.nearest(ring, polar(180, 2500, 1700)), 'shop');
  let f = b.nearest(ring, polar(48, 2500, 1700)), t = b.nearest(ring, polar(118, 2500, 1700));
  b.bridge(f, t, out2(mid(b, f, t), 1200), 120, 1);
  f = b.nearest(ring, polar(140, 2500, 1700));
  t = b.nearest(ring, polar(320, 2500, 1700));
  const path = b.bridge(f, t, [0, 250, 0], 60, 0);
  if (path.length > 2) b.fix(path[path.length >> 1], 'shop');
  b.assignTypes(7001, start);
  return {
    start,
    theme: 'moon',
    name: 'Mondbasis Selene',
    desc: 'Eine gemütliche Mondbasis mit Kraterpfad und Basis-Korridor – perfekt für den Einstieg.',
    event: 'Mondbeben',
    eventDesc: 'Alle 4 Runden bebt der Mond: Der goldene Planet springt und einige Felder verändern sich.',
    every: 4,
    accent: '#8cbfff',
  };
}

function asteroids(b) {
  const ring = b.loop(38, (t) => {
    const a = t * 2 * Math.PI;
    return [2800 * Math.cos(a) + 250 * Math.cos(3 * a), 2000 * Math.sin(a), 220 * Math.sin(2 * a) + 120 * Math.cos(5 * a)];
  });
  const start = ring[0];
  b.fix(start, 'start');
  b.fix(b.nearest(ring, polar(205, 2800, 2000)), 'shop');
  let f = b.nearest(ring, polar(30, 2800, 2000)), t = b.nearest(ring, polar(160, 2800, 2000));
  b.bridge(f, t, out2(mid(b, f, t), -900), 520, 1);
  f = b.nearest(ring, polar(245, 2800, 2000));
  t = b.nearest(ring, polar(318, 2800, 2000));
  b.bridge(f, t, out2(mid(b, f, t), 1350), -150, 1);
  b.worm(b.nearest(ring, polar(95, 2800, 2000)), b.nearest(ring, polar(282, 2800, 2000)));
  b.worm(b.nearest(ring, polar(178, 2800, 2000)), b.nearest(ring, polar(350, 2800, 2000)));
  b.assignTypes(7002, start);
  return {
    start,
    theme: 'asteroids',
    name: 'Asteroidengürtel Ceres',
    desc: 'Felder auf schwebenden Felsbrocken, Wurmlöcher quer über die Karte und eine wackelige Kometenbrücke.',
    event: 'Meteoritenschauer',
    eventDesc: 'Alle 3 Runden schlagen Meteoriten ein und verwandeln blaue Felder in rote.',
    every: 3,
    accent: '#ffa04d',
  };
}

function blackhole(b) {
  const outer = b.loop(42, (t) => {
    const a = t * 2 * Math.PI;
    return [2700 * Math.cos(a), 2700 * Math.sin(a), 60 * Math.sin(3 * a)];
  });
  const inner = b.loop(
    24,
    (t) => {
      const a = t * 2 * Math.PI;
      return [1500 * Math.cos(a), 1500 * Math.sin(a), 160 + 40 * Math.sin(4 * a)];
    },
    1,
  );
  const start = outer[0];
  b.fix(start, 'start');
  b.fix(b.nearest(outer, polar(100, 2700, 2700)), 'shop');
  b.fix(b.nearest(outer, polar(280, 2700, 2700)), 'shop');
  const z = [0, 0, 0];
  b.bridge(b.nearest(outer, polar(25, 2700, 2700)), b.nearest(inner, polar(38, 1500, 1500)), z, 40, 1);
  b.bridge(b.nearest(outer, polar(205, 2700, 2700)), b.nearest(inner, polar(218, 1500, 1500)), z, 40, 1);
  b.bridge(b.nearest(inner, polar(135, 1500, 1500)), b.nearest(outer, polar(150, 2700, 2700)), z, 40, 1);
  b.bridge(b.nearest(inner, polar(315, 1500, 1500)), b.nearest(outer, polar(330, 2700, 2700)), z, 40, 1);
  b.assignTypes(7003, start);
  return {
    start,
    theme: 'blackhole',
    name: 'Ereignishorizont',
    desc: 'Zwei Ringe um ein Schwarzes Loch. Der innere Ring lockt mit Kometen – und mit dem Abgrund.',
    event: 'Raum-Zeit-Riss',
    eventDesc: 'Alle 3 Runden reißt die Raumzeit: Der Führende und der Letzte tauschen die Plätze.',
    every: 3,
    accent: '#bf59ff',
  };
}

function sun(b) {
  const ring = b.loop(41, (t) => {
    const a = t * 2 * Math.PI;
    return [3000 * Math.cos(a), 2200 * Math.sin(a), 50 * Math.sin(2 * a)];
  });
  const start = ring[0];
  b.fix(start, 'start');
  b.fix(b.nearest(ring, polar(180, 3000, 2200)), 'shop');
  for (const [fp, tp, bx] of [
    [[1270, -1995, 0], [1270, 1995, 0], 250],
    [[-1270, 1995, 0], [-1270, -1995, 0], -250],
  ]) {
    for (const id of b.bridge(b.nearest(ring, fp), b.nearest(ring, tp), [bx, 0, 0], 90, 1)) b.nodes[id].sun = true;
  }
  b.assignTypes(7004, start);
  return {
    start,
    theme: 'sun',
    name: 'Sonnenschmiede Helios',
    desc: 'Eine Werft rund um eine kleine Sonne. Die Korona-Abkürzungen sind schnell – aber heiß.',
    event: 'Sonneneruption',
    eventDesc: 'Alle 4 Runden bricht die Sonne aus: Wer auf einer Korona-Abkürzung steht, verliert 5 Münzen.',
    every: 4,
    accent: '#ff8c26',
  };
}

const BUILDERS = [moon, asteroids, blackhole, sun];
export const BOARD_COUNT = BUILDERS.length;
const cache = new Map();

/** The board with id `id`: { id, name, ..., start, nodes: [{ pos: [x,y,z] (m), next, type, partner, zone, sun, fixed }] } */
export function getBoard(id) {
  id = ((id % BOARD_COUNT) + BOARD_COUNT) % BOARD_COUNT;
  if (cache.has(id)) return cache.get(id);
  const b = new Builder();
  const meta = BUILDERS[id](b);
  const nodes = b.nodes.map((n) => ({
    pos: [n.p[0] / 100, n.p[2] / 100, n.p[1] / 100],
    next: n.next,
    type: n.type,
    partner: n.partner,
    zone: n.zone,
    sun: n.sun,
    fixed: n.fixed,
  }));
  let cx = 0, cz = 0;
  for (const n of nodes) (cx += n.pos[0]), (cz += n.pos[2]);
  cx /= nodes.length;
  cz /= nodes.length;
  let r = 5;
  for (const n of nodes) r = Math.max(r, Math.hypot(n.pos[0] - cx, n.pos[2] - cz));
  const board = { id, ...meta, nodes, center: [cx, 0, cz], radius: r };
  board.prev = nodes.map(() => []);
  nodes.forEach((n, i) => n.next.forEach((j) => board.prev[j].push(i)));
  cache.set(id, board);
  return board;
}

export const SPACE_COUNTS = (type) => type !== 'shop';

/** Steps from a to b along the directed paths (shops are free). 9999 if unreachable. */
export function distance(board, types, a, b) {
  if (a === b) return 0;
  const N = board.nodes.length;
  if (a < 0 || b < 0 || a >= N || b >= N) return 9999;
  const dist = new Array(N).fill(9999);
  dist[a] = 0;
  const dq = [a];
  while (dq.length) {
    const u = dq.shift();
    for (const v of board.nodes[u].next) {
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
