const v=require('gltf-validator'), fs=require('fs'), path=require('path');
const files=process.argv.slice(2); let bad=0, warnTotal=0; const counts={};
(async()=>{ for(const f of files){ const r=await v.validateBytes(new Uint8Array(fs.readFileSync(f)),{uri:f,maxIssues:50,externalResourceFunction:async u=>new Uint8Array(fs.readFileSync(path.join(path.dirname(f),decodeURIComponent(u))))});
  const i=r.issues; warnTotal+=i.numWarnings; if(i.numErrors){bad++; console.log('ERR',path.basename(f),i.messages.filter(m=>m.severity===0).slice(0,4).map(m=>m.code+' '+m.message+' '+m.pointer).join(' | '));}
  for(const m of i.messages){ if(m.severity<=1) counts[m.code]=(counts[m.code]||0)+1; } }
  console.log('Dateien',files.length,'mit Fehlern',bad,'Warnungen',warnTotal, JSON.stringify(counts)); })();
