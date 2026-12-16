// Shrinks a map .glb for the web (meshopt geometry compression + WebP textures ≤ 1024 px), keeping the
// empty marker nodes and all extras the game reads.
//   node duo/tools/optimize.mjs duo/assets/maps/<id>.glb [out.glb]      (default: in place)
// Needs (once, anywhere): npm i @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer sharp
// and GLTF_TRANSFORM_MODULES=<that folder>/node_modules if it isn't next to this script.
import { createRequire } from 'node:module';
import path from 'node:path';
const base = process.env.GLTF_TRANSFORM_MODULES || path.join(process.cwd(), 'node_modules');
const require = createRequire(path.join(base, 'x.js'));
const { NodeIO, Logger } = require('@gltf-transform/core');
const { ALL_EXTENSIONS } = require('@gltf-transform/extensions');
const { dedup, prune, quantize, meshopt, textureCompress } = require('@gltf-transform/functions');
const { MeshoptEncoder, MeshoptDecoder } = require('meshoptimizer');
const sharp = require('sharp');

const [src, dst = src] = process.argv.slice(2);
await MeshoptEncoder.ready;
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
io.setLogger(new Logger(Logger.Verbosity.ERROR));
const doc = await io.read(src);
const before = (await import('node:fs')).statSync(src).size;
await doc.transform(
  dedup(),
  prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }),
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 82 }),
  quantize({ pattern: /^(POSITION|NORMAL|TANGENT|COLOR_0|JOINTS_0|WEIGHTS_0)$/ }), // UVs stay floats (world-space UVs go outside [0,1])
  meshopt({ encoder: MeshoptEncoder, level: 'medium' }),
);
await io.write(dst, doc);
const after = (await import('node:fs')).statSync(dst).size;
console.log(`${path.basename(src)}: ${(before / 1e6).toFixed(2)} MB → ${(after / 1e6).toFixed(2)} MB`);
