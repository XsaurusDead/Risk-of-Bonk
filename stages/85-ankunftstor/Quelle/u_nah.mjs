// Bildkoordinaten vor dem Packen an 0 heranrücken: node u_nah.mjs <kit.glb …>   (ungepackte Bausätze, ändert die Datei)
// Das Packen rundet alle Koordinaten eines Netzes auf eine gemeinsame Schrittweite. Liegt ein Stück bei u = 1100, bleiben nur 64 Bildpunkte Genauigkeit und die Textur zeigt Streifen.
// Der Atlas wiederholt sich waagerecht, also darf jedes zusammenhängende Stück um ganze Breiten verschoben werden.
import fs from 'fs';
for (const f of process.argv.slice(2)) {
  const b = fs.readFileSync(f), n = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + n)), o = 28 + n, fertig = new Set(); let vor = 0, nach = 0;
  for (const m of J.meshes) for (const p of m.primitives) {
    const ti = p.attributes.TEXCOORD_0; if (ti === undefined || fertig.has(ti)) continue; fertig.add(ti); const a = J.accessors[ti], v = J.bufferViews[a.bufferView]; if (a.componentType !== 5126 || v.extensions) continue;
    const st = v.byteStride || 8, q = o + (v.byteOffset || 0) + (a.byteOffset || 0), ix = J.accessors[p.indices], iv = J.bufferViews[ix.bufferView], io = o + (iv.byteOffset || 0) + (ix.byteOffset || 0), I = (k) => ix.componentType === 5125 ? b.readUInt32LE(io + k * 4) : b.readUInt16LE(io + k * 2);
    const V = Int32Array.from({ length: a.count }, (_, i) => i), w = (i) => { while (V[i] !== i) i = V[i] = V[V[i]]; return i; };
    for (let k = 0; k < ix.count; k += 3) { const x = w(I(k)), y = w(I(k + 1)); V[y] = x; V[w(I(k + 2))] = x; }
    const lo = new Float64Array(a.count).fill(Infinity), hi = new Float64Array(a.count).fill(-Infinity);
    for (let i = 0; i < a.count; i++) { const u = b.readFloatLE(q + i * st), r = w(i); vor = Math.max(vor, Math.abs(u)); lo[r] = Math.min(lo[r], u); hi[r] = Math.max(hi[r], u); }
    for (let i = 0; i < a.count; i++) { const r = w(i), u = b.readFloatLE(q + i * st) - Math.round((lo[r] + hi[r]) / 2); b.writeFloatLE(u, q + i * st); nach = Math.max(nach, Math.abs(u)); }
    delete a.min; delete a.max;
  }
  fs.writeFileSync(f, b); console.log(f.split('/').pop(), 'größtes u', vor.toFixed(1), '→', nach.toFixed(1));
}
