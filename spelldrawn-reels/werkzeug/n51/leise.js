// Baum ohne Woerter: Namen am Rand leer, "STUFE" weg; danach die Scheibe neu bauen
F.KN??=(await import('/v2/js/faehigkeiten.js'));F.KN.ZWEIGE.forEach(z=>{z.name=''});
if(!F._leise){F._leise=1;for(const K of [globalThis.CanvasRenderingContext2D,globalThis.OffscreenCanvasRenderingContext2D]){if(!K)continue;const f=K.prototype.fillText;K.prototype.fillText=function(t,...r){if(t==='STUFE')return;return f.call(this,t,...r)}}}
const T=g.erf.tree;if(T.da){T.G.parent?.remove(T.G);T.da=false;T.mitteStufe=null}
T.baue();T.G.visible=false;return [T.da,F.KN.ZWEIGE.length,!!T.G.parent].join()
