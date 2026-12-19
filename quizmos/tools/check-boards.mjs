// Geometry checks for the boards: spacing, clearance between spaces and paths, connectivity.
//   node quizmos/tools/check-boards.mjs
import { getBoard, BOARD_COUNT } from '../js/boards.js';

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
// "too close" = closer than 2.7 m sideways while less than 2.6 m apart in height
const clash = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]) < 2.7 && Math.abs(a[1] - b[1]) < 2.6;
function segPoint(p, a, b) {
  const ab = sub(b, a);
  const t = Math.max(0, Math.min(1, dot(sub(p, a), ab) / dot(ab, ab)));
  return [a[0] + ab[0] * t, a[1] + ab[1] * t, a[2] + ab[2] * t];
}
let bad = 0;
for (let id = 0; id < BOARD_COUNT; id++) {
  const b = getBoard(id);
  const N = b.nodes.length;
  const edges = [];
  b.nodes.forEach((n, i) => n.next.forEach((j) => edges.push([i, j])));
  const lens = edges.map(([i, j]) => Math.hypot(...sub(b.nodes[i].pos, b.nodes[j].pos)));
  const issues = [];
  for (let i = 0; i < N; i++)
    for (let j = i + 1; j < N; j++) {
      const linked = b.nodes[i].next.includes(j) || b.nodes[j].next.includes(i);
      if (linked ? Math.hypot(...sub(b.nodes[i].pos, b.nodes[j].pos)) < 2.6 : clash(b.nodes[i].pos, b.nodes[j].pos)) issues.push(`spaces ${i}/${j} too close`);
    }
  for (const [i, j] of edges)
    for (let k = 0; k < N; k++) {
      if (k === i || k === j) continue;
      const q = segPoint(b.nodes[k].pos, b.nodes[i].pos, b.nodes[j].pos);
      if (Math.hypot(q[0] - b.nodes[k].pos[0], q[2] - b.nodes[k].pos[2]) < 1.9 && Math.abs(q[1] - b.nodes[k].pos[1]) < 2.4) issues.push(`space ${k} on path ${i}->${j}`);
    }
  const reach = (src, rev) => {
    const seen = new Set([src]);
    const st = [src];
    while (st.length) {
      const u = st.pop();
      for (const v of rev ? b.prev[u] : b.nodes[u].next) if (!seen.has(v)) seen.add(v), st.push(v);
    }
    return seen.size;
  };
  const ys = b.nodes.map((n) => n.pos[1]);
  const junctions = b.nodes.map((n, i) => (n.next.length > 1 ? i : -1)).filter((i) => i >= 0);
  console.log(
    `${b.name}: ${N} spaces, steps ${Math.min(...lens).toFixed(1)}–${Math.max(...lens).toFixed(1)} m, height ${Math.min(...ys).toFixed(1)}…${Math.max(...ys).toFixed(1)} m, ` +
      `junctions ${junctions.length} (switches ${b.switches.length}, tolls ${b.nodes.filter((n) => n.toll).length}), connected ${reach(b.start) === N && reach(b.start, true) === N}`,
  );
  for (const s of issues.slice(0, 8)) console.log('   !', s);
  if (issues.length || reach(b.start) !== N || reach(b.start, true) !== N || Math.min(...lens) < 2.6 || Math.max(...lens) > 5.2) bad++;
}
process.exit(bad ? 1 : 0);
