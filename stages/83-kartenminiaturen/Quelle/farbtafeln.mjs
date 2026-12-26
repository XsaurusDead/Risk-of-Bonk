// Farbtafeln der fünf Bausätze als rohe Bildpunkte (1024×1024, RGB) für karteneu.mjs. Braucht python3 mit Pillow.
//   node farbtafeln.mjs <v2/assets> <Zielordner>      schreibt MH.rgb, RK.rgb, EH.rgb, DG.rgb, GT.rgb
import fs from 'fs'; import { execFileSync } from 'child_process'; import { lesen } from '../assets/packen.mjs';
const [assets, ziel] = process.argv.slice(2), KIT = { MH: 'morgenhain', RK: 'reifkrone', EH: 'erzherz', DG: 'duenenglanz', GT: 'glutthron' };
const PY = "import sys,io;from PIL import Image;sys.stdout.buffer.write(Image.open(io.BytesIO(sys.stdin.buffer.read())).convert('RGB').resize((1024,1024),Image.BOX).tobytes())";
for (const [n, kit] of Object.entries(KIT)) {
  const b = lesen(`${assets}/${kit}.glb`), l = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + l)), B = b.subarray(28 + l), v = J.bufferViews[J.images[0].bufferView];
  fs.writeFileSync(`${ziel}/${n}.rgb`, execFileSync('python3', ['-I', '-c', PY], { input: B.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength), maxBuffer: 1 << 24 })); console.log(n, J.images[0].name);
}
