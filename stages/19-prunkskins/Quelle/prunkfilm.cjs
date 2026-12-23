// NM=<node_modules mit three> node prunkfilm.cjs <Spielkopie> <Bilderordner> "Aldren,Kael,…" [Bilder je Sekunde=24] [nur Bild k]
// Je Magier ein Abschnitt: seine fünf Prunk-Skins nebeneinander mit Auftritt, Pose und Zauber – mit den echten Spieldateien (MageFigure, prunk.js)
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [, , RW, OUT, WER, FPS = '24', NUR] = process.argv, WZ = RW + '/v2', NM = process.env.NM; fs.mkdirSync(OUT, { recursive: true });
const T = { js: 'text/javascript', webp: 'image/webp', glb: 'model/gltf-binary', json: 'application/json', woff2: 'font/woff2' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') { r.writeHead(200, { 'Content-Type': 'text/html' }); return r.end('<script type="importmap">{"imports":{"three":"/nm/three/build/three.module.js","three/addons/":"/nm/three/examples/jsm/"}}</script><body>'); } const p = u.startsWith('/nm/') ? path.join(NM, u.slice(4)) : path.join(WZ, u); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': T[p.split('.').pop()] || 'application/octet-stream' }); r.end(d); }); }).listen(0, async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), pg = await b.newPage(); pg.on('pageerror', e => console.log('Fehler', e.message));
  await pg.goto(`http://localhost:${srv.address().port}/`);
  await pg.evaluate(async () => {
    const T = await import('three'), M = await import('/js/mages.js'), P = await import('/js/prunk.js'), PR = await import('/js/progress.js'), B = 1280, H = 500; let uhr = 10; performance.now = () => uhr * 1000; await P.ladePrunk(false);
    const R = new T.WebGLRenderer({ antialias: true }); R.setSize(B, H); R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.05; const C = document.createElement('canvas'); C.width = B; C.height = H; const g = C.getContext('2d');
    const sc = new T.Scene(); sc.background = new T.Color(0x141020); sc.fog = new T.Fog(0x141020, 11, 20); sc.add(new T.HemisphereLight(0x9a90c0, 0x4a3a5a, 1.3)); const d = new T.DirectionalLight(0xfff0dc, 1.6); d.position.set(3, 5, 6); sc.add(d); sc.add(new T.Mesh(new T.CircleGeometry(30, 48).rotateX(-Math.PI / 2), new T.MeshLambertMaterial({ color: 0x4a4058 })));
    const cam = new T.PerspectiveCamera(22, B / H, 0.05, 60); cam.position.set(0, 2.0, 11.1); cam.lookAt(0, 1.22, 0); let F = [], K = [], t = 0, los = [], N = '';
    window.lade = async (name) => { for (const f of F) { sc.remove(f.root); f.dispose(); } K = PR.SKINS.filter(k => k.prunk && k.char === name.toLowerCase()); N = name; t = 0; los = K.map(() => 0);
      F = K.map((k, i) => { const f = new M.MageFigure(0.9); f.boden = () => 0; f.root.position.set((i - 2) * 2.02, 0, 0); f.root.rotation.y = -(i - 2) * 0.10; f.root.visible = false; sc.add(f.root); return f; });
      await Promise.all(K.map(k => M.loadMage(k.file))); };
    window.bild = async (dt) => { t += dt; uhr += dt; const v = (i) => t - 0.25 - i * 0.28;
      for (let i = 0; i < F.length; i++) { const f = F[i]; if (v(i) >= 0 && !los[i]) { los[i] = 1; f.root.visible = true; f.set(K[i].file); for (let q = 0; q < 400 && !f.model; q++) await new Promise(r => setTimeout(r, 5)); } if (los[i] === 1 && v(i) > 2.7) { los[i] = 2; f.zeige('Pose'); } if (los[i] === 2 && v(i) > 4.5) { los[i] = 3; f.attack(); } f.root.updateMatrixWorld(true); f.update(dt, false); f.schau(dt, cam.position); }
      R.render(sc, cam); g.drawImage(R.domElement, 0, 0); g.textAlign = 'left'; g.fillStyle = '#ffe9c0'; g.font = 'bold 30px Georgia,serif'; g.fillText(N, 28, 44); g.textAlign = 'center';
      K.forEach((k, i) => { const a = Math.max(0, Math.min(1, v(i) - 0.4)); if (!a) return; g.globalAlpha = a; const x = B / 2 + (i - 2) * 2.02 * 114; g.font = 'bold 19px Georgia,serif'; g.fillStyle = '#fff6e2'; g.fillText(k.titel, x, H - 34); g.font = '15px sans-serif'; g.fillStyle = PR.SKIN_STUFE[k.slot].farbe; g.fillText(PR.SKIN_STUFE[k.slot].name, x, H - 13); g.globalAlpha = 1; });
      return C.toDataURL('image/jpeg', 0.93); };
  });
  const DAUER = 6.6, fps = +FPS, n = Math.round(DAUER * fps);
  for (const w of WER.split(',')) { await pg.evaluate((w) => lade(w), w); const t0 = Date.now(); for (let i = 0; i < n; i++) { const u = await pg.evaluate((dt) => bild(dt), 1 / fps); if (NUR == null || i === +NUR) fs.writeFileSync(`${OUT}/${w}_${String(i).padStart(4, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64')); if (NUR != null && i === +NUR) break; } console.log(w, n, 'Bilder', Math.round((Date.now() - t0) / 1000), 's'); }
  await b.close(); srv.close();
});
