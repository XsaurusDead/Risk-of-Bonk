import fs from 'fs'; import {pathToFileURL} from 'url';
const mo=await import(pathToFileURL(process.env.MESHOPT+'/index.js').href); const D=mo.MeshoptDecoder; await D.ready;
const b=fs.readFileSync(process.argv[2]); const l=b.readUInt32LE(12); const j=JSON.parse(b.subarray(20,20+l)); const bin=b.subarray(20+l+8);
const out=[]; let o=0; for(const v of j.bufferViews){const e=v.extensions?.EXT_meshopt_compression; let r; if(e){r=new Uint8Array(e.count*e.byteStride); D.decodeGltfBuffer(r,e.count,e.byteStride,bin.subarray(e.byteOffset||0,(e.byteOffset||0)+e.byteLength),e.mode,e.filter);}else r=bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);
 delete v.extensions; v.byteOffset=o; v.byteLength=r.length; const p=Buffer.alloc(Math.ceil(r.length/4)*4); p.set(r); out.push(p); o+=p.length;}
const J=Buffer.from(JSON.stringify(j)+'   '); const J4=J.subarray(0,J.length-J.length%4); const h=Buffer.alloc(20); h.writeUInt32LE(0x46546C67,0); h.writeUInt32LE(2,4); h.writeUInt32LE(28+J4.length+o,8); h.writeUInt32LE(J4.length,12); h.writeUInt32LE(0x4E4F534A,16); const h2=Buffer.alloc(8); h2.writeUInt32LE(o,0); h2.writeUInt32LE(0x004E4942,4);
fs.writeFileSync(process.argv[3],Buffer.concat([h,J4,h2,...out]));
