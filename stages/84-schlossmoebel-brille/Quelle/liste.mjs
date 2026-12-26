import { lesen } from '../rw_d/tools/assets/packen.mjs';
const [f,re]=process.argv.slice(2); const B=lesen(f), l=B.readUInt32LE(0), K=JSON.parse(B.subarray(4,4+l)); for(const e of K) if(new RegExp(re).test(e[0])) console.log(e[0],e[1],'Ecken',e[2],[e[3],e[5],e[7],e[9]||0].map(x=>Math.round(x/3)).join('/'));
