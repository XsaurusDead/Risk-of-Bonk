// Lists the recordings in duo/voice/ into voice/manifest.json. Run after adding mp3s:
//   node duo/tools/voice-manifest.mjs
import { readdirSync, writeFileSync } from 'node:fs';
const dir = new URL('../voice/', import.meta.url);
const ids = readdirSync(dir).filter((f) => f.endsWith('.mp3')).map((f) => f.slice(0, -4)).sort();
writeFileSync(new URL('manifest.json', dir), JSON.stringify(ids, null, 0) + '\n');
console.log(`${ids.length} recordings listed`);
