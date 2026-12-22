"""Änderungen der Reifkrone an der Spielkopie rw_2, immer vom Ausgangsstand (806bfc3) aus – beliebig oft wiederholbar."""
import subprocess
R='/tmp/claude-0/s/770833075347/scratchpad/rw_2'
def patch(f, reps):
    s = subprocess.run(['git', '-C', R, 'show', '806bfc3:v2/js/' + f], capture_output=True, text=True, check=True).stdout
    for a, b in reps:
        if s.count(a) != 1: print('ACHTUNG', f, s.count(a), a[:90])
        s = s.replace(a, b)
    open(f'{R}/v2/js/{f}', 'w').write(s)
patch('assets.js', [
 ("  if (/^RF_/.test(mat.name)) return mat;", "  if (/^R[FK]_/.test(mat.name)) return mat;"),
 ("rf = /^RF_/.test(mat.name);", "rf = /^R[FK]_/.test(mat.name);")])
patch('raureif.js', [
 ("export async function loadFrost({ loadCreature, loadKit, light = false }, preloadRunes) {", "export async function loadFrost({ loadCreature, loadKit, light = false }, preloadRunes) {\n  const hd = (k, f) => loadCreature(k, `assets/reifkrone/${f}${light ? '_mobil' : ''}.glb`).catch(() => loadCreature(k, `assets/creatures/${f}.glb`));   // Reifkrone-Fassung, sonst die bisherige"),
 ("map(([k, f]) => loadCreature(k, `assets/creatures/${f}.glb`)),", "map(([k, f]) => hd(k, f)),")])
patch('view.js', [
 ("if (d.boss) { const gy = this.L.heightAt(v.root.position.x, v.root.position.z), [t0, T]", "if (d.boss || v.look.fall) { const gy = this.L.heightAt(v.root.position.x, v.root.position.z), [t0, T]"),
 ("      else {\n        v.lastSt = v.st;", "      // look.ausklang: nach dem Treffer schwingt die Angriffsbewegung zu Ende, statt sofort in den Stand zu wechseln\n      else if (v.st === 4 && L.ausklang && v.lastSt === 2 && !(v.hitT > 0) && v.cur.time < v.cur.getClip().duration - 0.15) {}\n      else {\n        v.lastSt = v.st;"),
 ("dis0: B ? 1.5 : clip ? 0.9 : 0.36,", "dis0: (clip && v.look.liegen) || (B ? 1.5 : clip ? 0.9 : 0.36),"),
 ("v.run ? (L.runSpeed || 1) : 1);", "v.run ? (L.runSpeed || 1) : (L.walkSpeed || 1));"),
])
patch('level2.js', [
 ("import { lib, animated, loadAnimated } from './assets.js';", "import { creatures, lib, animated, loadAnimated } from './assets.js';"),
 ("sim.setWind(e, 0.8, () => { const fx0 = e.x, fz0 = e.z; let t = 0; sim.setActive(e, 0.8, (dt2) => { t += dt2 / 0.8;", "sim.setWind(e, 0.75, () => { const fx0 = e.x, fz0 = e.z; let t = 0; sim.setActive(e, 0.85, (dt2) => { t += dt2 / 0.85;"),
 ("looks[k] = { ...l, death: 'Death', ...LOOK_FX[k] };", "looks[k] = { ...l, death: 'Death', ausklang: true, ...LOOK_FX[k], ...FEIN[k] };"),
 ("// Für die Gegner mit eingebauter KI hängen", """// Feinabstimmung zu den Clips der Reifkrone. liegen: Sekunden bis zum Auflösen (Sterbeclip bis zum Ende, dann kurz still); runSpeed, walkSpeed:
// Tempo des Laufclips. Ohne Rutschen der Füße läuft der Clip bei Tempo 1 mit 1,25 (Wolf), 1,03 (Ritter), 1,29 (Riese), 1,49 (Koloss) und 0,40/1,94 m/s (Fuchs)
const FEIN = { frostwolf: { liegen: 1.7, runSpeed: 2.6 }, frostritter: { liegen: 1.9, runSpeed: 2.0 }, schneegeist: { liegen: 1.6, fall: [0.1, 0.7] }, frostlaterne: { liegen: 1.5 }, eisskorpion: { liegen: 1.6, runSpeed: 1.6 },
  frostriese: { liegen: 2.7, runSpeed: 1.8 }, koloss: { liegen: 3.5, runSpeed: 1.8 }, polarfuchs: { liegen: 1.4, runSpeed: 2.4, walkSpeed: 2.2 } };
// Für die Gegner mit eingebauter KI hängen"""),
 ("  frostwolf: { graze: 'Howl', fx:", "  frostwolf: { graze: 'Howl', alt: ['Attack', 'Attack2'], fx:"),
 ("  polarfuchs: { graze: 'Eating', run: 'Gallop' },\n", "  polarfuchs: { graze: 'Eating', run: 'Gallop', hit: 'Hit' },\n"),
 ("loadKit: lib.RF_Mauer ? async () => {} : loadKit, light }, preloadRunes),", "loadKit: lib.RF_Mauer ? async () => {} : loadKit, light }, ids => ladeFrosteffekte(ids, light, preloadRunes)),"),
 ("'phasensturm', 'area', e.x, e.z, { y: r2(e.y + 0.1), s: 9 });", "'phasensturm', 'area', e.x, e.z, { y: r2(e.y + 0.1), s: [9, 3, 9] });   // Säule 12 m hoch"),
 ("f.root.position.y = y + 0.5 + 24 * (1 - t * t); };", "f.root.position.y = y - 0.2 + 24 * (1 - t * t); };   // die Spitze liegt im Ursprung des Modells"),
 ("import { makeLayout2 } from './layout2.js';", "import { makeLayout2 } from './layout2.js';\nimport { ladeReifkrone, ladeFrosteffekte, ladeBewegt } from './reifkrone.js';"),
 ("export async function load({ loadCreature, loadKit, light }) {", "export async function load({ loadCreature, loadKit, light }) {\n  const kit = ladeReifkrone(loadKit, light), bewegt = (n) => kit.then(() => ladeBewegt(n, light, loadAnimated)).then(ok => ok || loadAnimated('NZ_' + n, `assets/nordlicht/NZ_${n}.glb`));"),
 ("  await Promise.all([loadFrost(", "  await Promise.all([kit, loadFrost("),
 ("animated['NZ_' + n] ? null : loadAnimated('NZ_' + n, `assets/nordlicht/NZ_${n}.glb`))]);", "animated['NZ_' + n] ? null : bewegt(n)),\n    creatures.stag ? null : loadCreature('stag', `assets/morgenhain/stag${light ? '_mobil' : ''}.glb`).catch(() => loadCreature('stag', 'assets/creatures/stag.glb'))]);   // der Hirsch lebt auch hier")])
patch('ice2.js', [
 ("import { libMat, frostMaterial } from './assets.js';", "import { lib, libMat, frostMaterial } from './assets.js';\nimport { hatRK } from './reifkrone.js';"),
 ("const m = new THREE.Mesh(new THREE.RingGeometry(0.26, 0.4, 6), new", "const m = new THREE.Mesh(hatRK('Torrune') ? lib.RK_Torrune.parts[0].geo : new THREE.RingGeometry(0.26, 0.4, 6), new")])
patch('mood2.js', [
 ("clouds = cloudMesh(r, M.clouds);", "clouds = winterwolken(r, M.clouds, V(...M.sun[2])) || cloudMesh(r, M.clouds);"),
 ("import { NOISE, makeNightSky } from './hubsky.js';", "import { NOISE, makeNightSky } from './hubsky.js';\nimport { winterwolken } from './reifkrone.js';")])
patch('world2.js', [
 ("import { iceMaterial, Merger,", "import { RK, GRENZEN2, hatRK, schneeboden, bergkette } from './reifkrone.js';\nimport { iceMaterial, Merger,"),
 ("eigenesMat, StaticBatch, WIND,", "eigenesMat, StaticBatch, Scatter, WIND,"),
 ("  const mood = buildMood2(L, { group, scene, Q, r }), MD = mood.M;", "  const mood = buildMood2(L, { group, scene, Q, r }), MD = mood.M;\n  const HD = RK.an, GZ = GRENZEN2(); RK.eis.value = MD.eclipse ? 0.5 : MD.night ? 0.55 : MD.storm ? 0.8 : 1;   // Reifkrone-Kit: Umschaltgrenzen, Lichtkante des Eises je Stimmung"),
 ("        .replace('#include <map_fragment>', '#include <map_fragment>\\n  diffuseColor.rgb *= 0.82 + 0.36 * texture2D(uDet, vMapUv * 60.0).r;')", "        .replace('#include <map_fragment>', '#include <map_fragment>' + (RK.boden ? '' : '\\n  diffuseColor.rgb *= 0.82 + 0.36 * texture2D(uDet, vMapUv * 60.0).r;'))"),
 ("totalEmissiveRadiance += vec3(1.0, 0.98, 0.94) * glint * tw * uSpark * 1.6; }`); };", "totalEmissiveRadiance += vec3(1.0, 0.98, 0.94) * glint * tw * uSpark * 1.6; }`); if (RK.boden) schneeboden(sh); };"),
 ("groundMat.customProgramCacheKey = () => 'schnee'; }", "groundMat.customProgramCacheKey = () => 'schnee' + (RK.boden ? 'rk' : '') + (RK.relief ? 'r' : ''); }"),
 ("new THREE.RingGeometry(140, 330, 120, 14)", "new THREE.RingGeometry(140, 330, HD ? 220 : 120, HD ? 26 : 14)"),
 ("kacheln(group, ring, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }), 90);", "kacheln(group, ring, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: !HD }), 90);\n    if (HD) { const l = []; for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283 + r() * 0.2, d = 300 + r() * 90; l.push({ x: Math.cos(a) * d, z: Math.sin(a) * d, h: 70 + r() * 90, w: 46 + r() * 44 }); } group.add(new THREE.Mesh(bergkette(l, r, RK.leicht ? 0.6 : 1), new THREE.MeshLambertMaterial({ vertexColors: true }))); }\n    else {"),
 ("    group.add(new THREE.Mesh(pg, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }))); }", "    group.add(new THREE.Mesh(pg, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }))); } }"),
 ("  const fixed = new StaticBatch({ frost: true, frei: /^(fenster|laterne)$/ }), deko = new StaticBatch({ frost: true, lod: ['near', 48], range: 48 }), rail = new StaticBatch({ lod: ['near', 90], range: 90, cell: 12 });",
  "  const fixed = new StaticBatch(HD ? { stufen: GZ.fest } : { frost: true, frei: /^(fenster|laterne)$/ }), deko = new StaticBatch({ frost: !HD, lod: ['near', 48], range: 48, stufen: HD ? GZ.klein : undefined }), rail = new StaticBatch({ lod: ['near', 90], range: 90, cell: 12, stufen: HD ? GZ.klein : undefined });"),
 ("if (p.mat.name !== 'RF_Runen' || p.mov) continue;", "if (!/^(RF_Runen|RK_Fenster)$/.test(p.mat.name) || p.mov) continue;"),
 ("fixed.add(s.n, m, win ? 'fenster' : s.n === 'RF_Laterne' ? 'laterne' : ck(s.x, s.z));", "fixed.add(s.n, m, HD ? ck(s.x, s.z) : win ? 'fenster' : s.n === 'RF_Laterne' ? 'laterne' : ck(s.x, s.z));"),
 ("(n === 'RF_Treppe' ? fixed : rail).add(n, m, 'schloss');", "(n === 'RF_Treppe' ? fixed : rail).add(n, m, HD && n === 'RF_Treppe' ? 'treppe' : 'schloss');"),
 ("  const trees = new StaticBatch({ frost: true });\n  for (const t of L.trees) { if (!lib[t.n]) continue; trees.add(", "  // Reifkrone: nah und mittel als Instanzen (je Baum umgeschaltet, wiegen sich), dahinter die Fernfassung in großen Netzen\n  const trees = HD ? new StaticBatch({ lod: ['far', GZ.wald] }) : new StaticBatch({ frost: true }), waldNah = HD ? new Scatter(GZ.baum) : null, waldMitte = HD ? new Scatter(GZ.wald, GZ.baum) : null;\n  for (const t of L.trees) { if (!lib[t.n]) continue;\n    if (HD) { const y = low(t.x, t.z, 0.55 * t.s) - 0.12; waldNah.add(t.n, t.x, y, t.z, t.rot, t.s); waldMitte.add(lib[t.n + '_mittel'] ? t.n + '_mittel' : t.n, t.x, y, t.z, t.rot, t.s); trees.add(lib[t.n + '_fern'] ? t.n + '_fern' : t.n, mtx(t.x, y, t.z, t.rot, t.s), `${cell(t.x, 24)},${cell(t.z, 24)}`); continue; }\n    trees.add("),
 ("  for (const b of [deko, trees, rail]) b.build(group);", "  for (const b of [deko, trees, rail, ...(HD ? [waldNah, waldMitte] : [])]) b.build(group);"),
 ("  if (dark) { tint('fenster', MD.window, 0.9); tint('laterne', MD.lamp, 0.85); }", "  if (HD) { if (MD.eclipse) { const l = new Map(); group.traverse(o => { if (!o.isMesh || o.material.name !== 'RK_Fenster') return; let m = l.get(o.material); if (!m) { m = eigenesMat(o.material); m.color.set(MD.window); m.emissive.set(MD.window).multiplyScalar(0.9); l.set(o.material, m); } o.material = m; }); } }   // die Scheiben leuchten von sich aus warm, nur die Finsternis färbt sie violett\n  else if (dark) { tint('fenster', MD.window, 0.9); tint('laterne', MD.lamp, 0.85); }"),
 ("    const dark = new THREE.Mesh(new THREE.BoxGeometry(4.2, 3.4, 3.2)", "    const stollen = hatRK('Stollen') ? instantiate('RK_Stollen') : null; if (stollen) g.add(stollen);\n    const dark = new THREE.Mesh(new THREE.BoxGeometry(4.2, 3.4, 3.2)"),
])
print('fertig')
