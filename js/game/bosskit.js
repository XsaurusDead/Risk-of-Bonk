// BossKit 2.0: every boss, the Apex Sovereign, the champion mini-bosses, the 17 survivors with their
// 85 skins (+ weapon show models), the 6 normal + 6 elite enemies of every stage and the Overtime
// Deathbringer, built procedurally in three.js (rigged groups, canvas textures, pose-function clips
// with timed effect events). Ported from the "Roguelike Boss Assets" design canvas into an ES module;
// the game adapter at the end of the first block turns a model into something the game's enemy and
// survivor code can drive (see makeKitModel / buildKitModel).
/* eslint-disable */
import * as THREE from 'three';
import { ring, particles, beam, shake as camShake } from './fx.js';

let BossKit;
const KitAPI = {};
// geometry detail: 1 = as designed; in-game enemies are built at ~0.4 (segment counts scaled)
let DET = 1;
const sc = (n, lo) => Math.max(lo, Math.round(n * DET));
const KT = Object.assign({}, THREE, {
  SphereGeometry: class extends THREE.SphereGeometry { constructor(r, w = 32, h = 16, ...a) { super(r, sc(w, 6), sc(h, 4), ...a); } },
  CylinderGeometry: class extends THREE.CylinderGeometry { constructor(rt, rb, h, rs = 32, hs = 1, ...a) { super(rt, rb, h, sc(rs, 5), hs, ...a); } },
  ConeGeometry: class extends THREE.ConeGeometry { constructor(r, h, rs = 32, hs = 1, ...a) { super(r, h, sc(rs, 4), hs, ...a); } },
  TorusGeometry: class extends THREE.TorusGeometry { constructor(r, t, rs = 12, ts = 48, ...a) { super(r, t, sc(rs, 3), sc(ts, 8), ...a); } },
  LatheGeometry: class extends THREE.LatheGeometry { constructor(p, seg = 12, ...a) { super(p, sc(seg, 6), ...a); } },
  CircleGeometry: class extends THREE.CircleGeometry { constructor(r, seg = 32, ...a) { super(r, sc(seg, 8), ...a); } },
  RingGeometry: class extends THREE.RingGeometry { constructor(i, o, ts = 32, ...a) { super(i, o, sc(ts, 8), ...a); } },
  CapsuleGeometry: class extends THREE.CapsuleGeometry { constructor(r, l, cs = 4, rs = 8, ...a) { super(r, l, sc(cs, 2), sc(rs, 5), ...a); } },
});
(function(){
'use strict';
var T=KT;
var TAU=Math.PI*2, PI=Math.PI, sin=Math.sin, cos=Math.cos, abs=Math.abs, max=Math.max, min=Math.min, pow=Math.pow, floor=Math.floor;
function clamp(x,a,b){return x<a?a:x>b?b:x;}
function lerp(a,b,t){return a+(b-a)*t;}
function sm(a,b,x){var t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);}
function env(x,a,b,c,d){return sm(a,b,x)*(1-sm(c,d,x));}
var LR=[['L',1],['R',-1]];

/* ---------------- noise ---------------- */
function h3(x,y,z){var h=(Math.imul(x|0,374761393)+Math.imul(y|0,668265263)+Math.imul(z|0,1442695041))|0;h=Math.imul(h^(h>>>13),1274126177);h^=h>>>16;return (h>>>0)/4294967296;}
function vn(x,y,z){var xi=floor(x),yi=floor(y),zi=floor(z),fx=x-xi,fy=y-yi,fz=z-zi;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 function c(a,b,d){return h3(xi+a,yi+b,zi+d);}
 return lerp(lerp(lerp(c(0,0,0),c(1,0,0),fx),lerp(c(0,1,0),c(1,1,0),fx),fy),lerp(lerp(c(0,0,1),c(1,0,1),fx),lerp(c(0,1,1),c(1,1,1),fx),fy),fz);}
function fbm(x,y,z,o){o=o||4;var a=.5,s=0,f=1;for(var i=0;i<o;i++){s+=a*vn(x*f,y*f,z*f);f*=2.03;a*=.5;}return s/(1-pow(.5,o));}
function vp(x,y,Px,Py,s){var xi=floor(x),yi=floor(y),fx=x-xi,fy=y-yi;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
 function c(a,b){return h3(((xi+a)%Px+Px)%Px,((yi+b)%Py+Py)%Py,s);}
 return lerp(lerp(c(0,0),c(1,0),fx),lerp(c(0,1),c(1,1),fx),fy);}
function fp(u,v,Px,Py,o,s){var a=.5,t=0,f=1;for(var i=0;i<o;i++){t+=a*vp(u*Px*f,v*Py*f,Px*f,Py*f,s+i*13);f*=2;a*=.5;}return t/(1-pow(.5,o));}
function vor(u,v,P,s){var x=u*P,y=v*P,xi=floor(x),yi=floor(y),f1=9,f2=9;for(var j=-1;j<=1;j++)for(var i=-1;i<=1;i++){var cx=xi+i,cy=yi+j,mx=(cx%P+P)%P,my=(cy%P+P)%P;var px=cx+h3(mx,my,s),py=cy+h3(mx,my,s+17);var d=Math.hypot(px-x,py-y);if(d<f1){f2=f1;f1=d;}else if(d<f2)f2=d;}return [f1,f2];}

/* ---------------- textures ---------------- */
var TEXC={};
function texBase(kind){
 if(TEXC[kind])return TEXC[kind];
 var N=256,cv=document.createElement('canvas');cv.width=cv.height=N;var g=cv.getContext('2d'),im=g.createImageData(N,N),D=im.data;
 for(var y=0;y<N;y++)for(var x=0;x<N;x++){var u=x/N,v=y/N,val=0,a,b,q;
  switch(kind){
   case 'skin':val=fp(u,v,6,6,5,1)*.65+fp(u,v,28,28,2,7)*.35;break;
   case 'scale':q=vor(u,v,16,3);val=clamp((q[1]-q[0])*2.4,0,1)*.8+fp(u,v,32,32,2,5)*.2;break;
   case 'rock':q=vor(u,v,7,9);val=clamp((q[1]-q[0])*1.7,0,1)*.55+fp(u,v,8,8,5,2)*.45;break;
   case 'bark':val=fp(u,v,28,3,4,11)*.65+fp(u,v,7,2,3,23)*.35;val=pow(val,1.3);break;
   case 'fur':val=fp(u,v,72,5,3,21)*.7+fp(u,v,9,3,3,31)*.3;break;
   case 'crack':q=vor(u,v,8,41);a=1-sm(0,.085,q[1]-q[0]);b=fp(u,v,6,6,3,44);val=clamp(a*(.55+.8*b),0,1);break;
   case 'rune':a=(v*10)%1;b=(u*24)%1;q=h3(floor(u*24),floor(v*10),5);val=((a<.07||a>.93)?.9:0)+((q>.55&&abs(b-.5)<.07&&a>.2&&a<.8)?1:0)+((q>.8&&abs(a-.5)<.06)?1:0);val=clamp(val,0,1);break;
   case 'stars':q=h3(x,y,77);val=q>.9965?1:(q>.992?.45:0);a=fp(u,v,4,4,4,61);val=clamp(val+pow(a,4)*.35,0,1);break;
   case 'gills':val=.5+.5*cos(u*TAU*72);val=pow(val,2)*.9+fp(u,v,40,6,2,3)*.1;break;
   case 'spots':q=vor(u,v,9,51);val=1-sm(.12,.2,q[0]);break;
   case 'feather':a=abs(u-.5)*2;val=pow(.5+.5*cos(v*TAU*60+a*8),2)*.6+(1-a)*.4;break;
   case 'radial':a=Math.hypot(u-.5,v-.5)*2;val=clamp(1-a,0,1);val=val*val*(3-2*val);break;
   default:val=.5;}
  var c=clamp(val,0,1)*255|0,k=(y*N+x)*4;D[k]=D[k+1]=D[k+2]=c;D[k+3]=255;}
 g.putImageData(im,0,0);TEXC[kind]=cv;return cv;}
var TEXT={};/* one texture per pattern + repeat (shared by every instance: uploaded once) */
function tex(kind,rep){var k=kind+'|'+(rep?rep[0]+'x'+rep[1]:'');if(TEXT[k])return TEXT[k];var t=new T.CanvasTexture(texBase(kind));t.wrapS=t.wrapT=T.RepeatWrapping;if(rep)t.repeat.set(rep[0],rep[1]);t.anisotropy=4;return TEXT[k]=t;}
var GLOWT=null;function glowTex(){if(GLOWT)return GLOWT;var cv=document.createElement('canvas');cv.width=cv.height=128;var g=cv.getContext('2d');var gr=g.createRadialGradient(64,64,0,64,64,64);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.18,'rgba(255,255,255,.75)');gr.addColorStop(.45,'rgba(255,255,255,.22)');gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(0,0,128,128);GLOWT=new T.CanvasTexture(cv);GLOWT.colorSpace=T.SRGBColorSpace;return GLOWT;}

/* ---------------- materials ---------------- */
var CUR=null;

var FXU={uTime:{value:0}};
var NZ='float h31(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}\nfloat vnz(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1.,0.,0.)),f.x),mix(h31(i+vec3(0.,1.,0.)),h31(i+vec3(1.,1.,0.)),f.x),f.y),mix(mix(h31(i+vec3(0.,0.,1.)),h31(i+vec3(1.,0.,1.)),f.x),mix(h31(i+vec3(0.,1.,1.)),h31(i+vec3(1.,1.,1.)),f.x),f.y),f.z);}\n';
var FXS={
 lava:'{float lf=vnz(vWP*1.7+vec3(0.,-uTime*.45,uTime*.2))*.65+vnz(vWP*4.5+vec3(uTime*.5,uTime*.2,0.))*.35;totalEmissiveRadiance*=(.3+1.9*smoothstep(.32,.82,lf))*(.92+.08*sin(uTime*7.+vWP.y*3.));}',
 sparkle:'{vec3 sp=vWP*22.;vec3 sc=floor(sp);float sh=h31(sc);float sd=length(fract(sp)-.5-(vec3(h31(sc+3.),h31(sc+7.),h31(sc+11.))-.5)*.5);float tw=pow(max(0.,sin(uTime*(1.5+sh*4.)+sh*60.)),20.);totalEmissiveRadiance+=vec3(1.,.97,.92)*step(.8,sh)*tw*smoothstep(.16,.0,sd)*9.;float sw=smoothstep(.96,1.,sin(vWP.x*1.3+vWP.y*.8-uTime*1.6));totalEmissiveRadiance+=vec3(1.,.95,.8)*sw*.16;}',
 stars:'{float tw=.45+.55*pow(.5+.5*sin(uTime*2.6+vnz(vWP*6.)*40.),2.);totalEmissiveRadiance*=tw;totalEmissiveRadiance+=vec3(.5,.25,1.)*vnz(vWP*1.2+vec3(uTime*.12,0.,0.))*.25;}',
 neon:'{float sc=fract(vWP.y*.9-uTime*.55);totalEmissiveRadiance*=(.45+1.8*smoothstep(.82,1.,sc)+.2*sin(uTime*9.));}',
 ghost:'{float fr=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.2);totalEmissiveRadiance+=emissive*fr*(2.2+.8*sin(uTime*5.+vWP.y*4.));}'
};
function fxPatch(m,fx){var U=CUR?CUR.U:null;if(!fx&&!U)return;
 m.onBeforeCompile=function(s){s.uniforms.uTime=FXU.uTime;if(U){s.uniforms.uDis=U.uDis;s.uniforms.uDisCol=U.uDisCol;s.uniforms.uHit=U.uHit;}
  s.vertexShader='varying vec3 vWP;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n vWP=(modelMatrix*vec4(transformed,1.0)).xyz;');
  var f='uniform float uTime;varying vec3 vWP;\n'+(U?'uniform float uDis;uniform vec3 uDisCol;uniform float uHit;\n':'')+NZ+s.fragmentShader;
  if(U)f=f.replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\n float dn=vnz(vWP*3.)*.7+vnz(vWP*9.)*.3;float dth=uDis*.95-.05;if(uDis>.001&&dn<dth)discard;');
  if(fx&&FXS[fx])f=f.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+FXS[fx]);
  if(U)f=f.replace('#include <dithering_fragment>','if(uDis>.001){float de=1.-smoothstep(dth,dth+.09,dn);gl_FragColor.rgb+=uDisCol*de*4.;}\ngl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(1.),uHit*.65);\n#include <dithering_fragment>');
  s.fragmentShader=f;};
 m.customProgramCacheKey=function(){return 'fx_'+(fx||'')+(U?'_U':'');};}
function mat(c,o){o=o||{};var phys=o.cc!==undefined||o.sheen!==undefined||o.irid;
 var m=new (phys?T.MeshPhysicalMaterial:T.MeshStandardMaterial)({color:c,roughness:o.r!==undefined?o.r:.65,metalness:o.m||0});
 if(o.b){m.bumpMap=tex(o.b,o.rep);m.bumpScale=o.bs!==undefined?o.bs:1.5;}
 if(o.rm){m.roughnessMap=tex(o.rm,o.rep);}
 if(o.e!==undefined){m.emissive=new T.Color(o.e);m.emissiveIntensity=o.ei!==undefined?o.ei:1.5;if(o.em)m.emissiveMap=tex(o.em,o.erep||o.rep);if(CUR)CUR.emis.push([m,m.emissiveIntensity]);}
 if(o.cc!==undefined){m.clearcoat=o.cc;m.clearcoatRoughness=o.ccr!==undefined?o.ccr:.25;}
 if(o.sheen!==undefined){m.sheen=1;m.sheenColor=new T.Color(o.sheen);m.sheenRoughness=.55;}
 if(o.irid){m.iridescence=1;m.iridescenceIOR=1.6;}
 if(o.op!==undefined){m.transparent=true;m.opacity=o.op;m.depthWrite=!!o.dw;}
 if(o.flat)m.flatShading=true;
 if(o.ds)m.side=T.DoubleSide;
 if(o.env!==undefined)m.envMapIntensity=o.env;
 var fx=o.fx;if(fx===undefined){if(o.em==='crack')fx='lava';else if(o.em==='stars')fx='stars';else if(o.em==='rune')fx='neon';else if(o.flat&&o.op!==undefined)fx='sparkle';else if((o.m||0)>=.8){var cc=new T.Color(c);if(cc.r>.45&&cc.g>.28&&cc.b<cc.g*.75)fx='sparkle';}}
 if(fx===false)fx=null;fxPatch(m,fx);
 return m;}
function emat(c,ei,fx){return mat(0x050505,{r:.4,e:c,ei:ei||3,fx:fx});}

/* ---------------- geometry ---------------- */
var SEED=1;
function seams(g){var p=g.attributes.position,n=g.attributes.normal,map=new Map();
 for(var i=0;i<p.count;i++){var k=Math.round(p.getX(i)*2e3)+','+Math.round(p.getY(i)*2e3)+','+Math.round(p.getZ(i)*2e3);var a=map.get(k);if(!a){a=[];map.set(k,a);}a.push(i);}
 map.forEach(function(a){if(a.length<2)return;var x=0,y=0,z=0;for(var j=0;j<a.length;j++){x+=n.getX(a[j]);y+=n.getY(a[j]);z+=n.getZ(a[j]);}var l=Math.hypot(x,y,z)||1;for(j=0;j<a.length;j++)n.setXYZ(a[j],x/l,y/l,z/l);});
 n.needsUpdate=true;return g;}
function blob(rx,ry,rz,o){o=o||{};var g=new T.SphereGeometry(1,o.ws||44,o.hs||30,o.ps||0,o.pl||TAU,o.ts||0,o.tl||PI);var p=g.attributes.position;var amp=o.n!==undefined?o.n:.05,f=o.f||2.2,s=o.seed!==undefined?o.seed:(SEED+=7.31);
 for(var i=0;i<p.count;i++){var x=p.getX(i),y=p.getY(i),z=p.getZ(i);var d=1+amp*(fbm(x*f+s,y*f+s*.7,z*f,4)-.5)*2;if(o.fn)d*=o.fn(x,y,z);p.setXYZ(i,x*d*rx,y*d*ry,z*d*rz);}
 g.computeVertexNormals();return seams(g);}
function limb(r0,r1,len,o){o=o||{};var pts=[],K=Math.max(2,Math.round(8*DET)),M=Math.max(3,Math.round((o.m||14)*DET)),i,a;
 for(i=0;i<=K;i++){a=PI/2*(1-i/K);pts.push(new T.Vector2(cos(a)*r0+1e-4,sin(a)*r0));}
 for(i=1;i<M;i++){var t=i/M;var r=lerp(r0,r1,t)*(1+(o.bulge||0)*sin(t*PI));pts.push(new T.Vector2(r,-len*t));}
 for(i=0;i<=K;i++){a=-PI/2*(i/K);pts.push(new T.Vector2(cos(a)*r1+1e-4,-len+sin(a)*r1));}
 pts.reverse();var g=new T.LatheGeometry(pts,o.rs||28);
 if(o.n){var p=g.attributes.position,s=(SEED+=3.7);for(i=0;i<p.count;i++){var x=p.getX(i),y=p.getY(i),z=p.getZ(i);var d=1+o.n*(fbm(x*3+s,y*3,z*3,3)-.5)*2;p.setXYZ(i,x*d,y,z*d);}}
 if(o.flat){g.scale(1,1,o.flat);}
 g.computeVertexNormals();return seams(g);}
function tube(pts,r0,r1,o){o=o||{};var c=new T.CatmullRomCurve3(pts.map(function(a){return new T.Vector3(a[0],a[1],a[2]);}));var ts=Math.max(6,Math.round((o.ts||36)*DET)),rs=Math.max(4,Math.round((o.rs||14)*DET));var g=new T.TubeGeometry(c,ts,1,rs,false);var p=g.attributes.position;
 for(var i=0;i<=ts;i++){var t=i/ts,C=c.getPointAt(t);var r=o.prof?o.prof(t):lerp(r0,r1,pow(t,o.pw||1));for(var j=0;j<=rs;j++){var k=i*(rs+1)+j;var dx=p.getX(k)-C.x,dy=p.getY(k)-C.y,dz=p.getZ(k)-C.z;if(o.flat){/* flatten along tube binormal approx: world-y squash */dy*=o.flat;}p.setXYZ(k,C.x+dx*r,C.y+dy*r,C.z+dz*r);}}
 g.computeVertexNormals();return seams(g);}
function cone(r,h,seg,o){o=o||{};var g=new T.ConeGeometry(r,h,seg||20,1,false);g.translate(0,h/2,0);if(o.n){var p=g.attributes.position;for(var i=0;i<p.count;i++){p.setX(i,p.getX(i)*(1+o.n*(h3(i,3,1)-.5)));}}g.computeVertexNormals();return g;}
function crystal(r,h){var g=new T.CylinderGeometry(r*.75,r,h*.72,6,1);g.translate(0,h*.36,0);var t=new T.ConeGeometry(r*.75,h*.28,6);t.translate(0,h*.72+h*.14,0);var m=mergeG([g,t]);m.computeVertexNormals();return m;}
function mergeG(gs){var pos=[],nor=[],uv=[];gs.forEach(function(g){g=g.index?g.toNonIndexed():g;var p=g.attributes.position.array,n=g.attributes.normal.array,u=g.attributes.uv?g.attributes.uv.array:null;for(var i=0;i<p.length;i++){pos.push(p[i]);nor.push(n[i]);}if(u)for(i=0;i<u.length;i++)uv.push(u[i]);else for(i=0;i<p.length/3*2;i++)uv.push(0);});var o=new T.BufferGeometry();o.setAttribute('position',new T.Float32BufferAttribute(pos,3));o.setAttribute('normal',new T.Float32BufferAttribute(nor,3));o.setAttribute('uv',new T.Float32BufferAttribute(uv,2));return o;}
function lathe(profile,seg,o){o=o||{};var pts=profile.map(function(a){return new T.Vector2(a[0],a[1]);});var g=new T.LatheGeometry(pts,seg||64);if(o.n){var p=g.attributes.position,s=(SEED+=2.1);for(var i=0;i<p.count;i++){var x=p.getX(i),y=p.getY(i),z=p.getZ(i);var ff=o.f||2;var d=1+o.n*(fbm(x*ff+s,y*ff,z*ff,3)-.5)*2;p.setXYZ(i,x*d,y*(o.ny?d:1),z*d);}}g.computeVertexNormals();return seams(g);}
/* skinned tube along -Y. returns {mesh,bones} */
function skinTube(len,n,prof,m,o){o=o||{};var hs=o.hs||n*6,rs=o.rs||20;var g=new T.CylinderGeometry(1,1,len,rs,hs,true);g.translate(0,-len/2,0);var p=g.attributes.position,si=[],sw=[];var s=(SEED+=5.3);
 for(var i=0;i<p.count;i++){var y=p.getY(i),t=clamp(-y/len,0,1),r=prof(t);var x=p.getX(i)*r,z=p.getZ(i)*r;if(o.flat)z*=o.flat;if(o.n){var dd=1+o.n*(fbm(x*3+s,y*2,z*3,3)-.5)*2;x*=dd;z*=dd;}p.setXYZ(i,x,y,z);
  t=clamp(t,0,1);var f=t*n,a=clamp(floor(f),0,n-1),fr=f-a,wb=.5*sm(.5,1,fr),wa=.5*(1-sm(0,.5,fr));
  if(fr>=.5){si.push(a,min(a+1,n),0,0);sw.push(1-wb,wb,0,0);}else{si.push(a,max(a-1,0),0,0);sw.push(1-wa,wa,0,0);}}
 g.setAttribute('skinIndex',new T.Uint16BufferAttribute(si,4));g.setAttribute('skinWeight',new T.Float32BufferAttribute(sw,4));g.computeVertexNormals();seams(g);
 var bones=[];for(var k=0;k<=n;k++){var b=new T.Bone();b.position.y=k===0?0:-len/n;if(k)bones[k-1].add(b);bones.push(b);}
 var mesh=new T.SkinnedMesh(g,m);mesh.add(bones[0]);mesh.updateMatrixWorld(true);mesh.bind(new T.Skeleton(bones));mesh.frustumCulled=false;mesh.castShadow=true;mesh.receiveShadow=true;return {mesh:mesh,bones:bones};}

/* ---------------- rig & pose ---------------- */
function Rig(){this.root=new T.Group();this.j={};this.emis=[];this.glows=[];this.rest=null;this.U={uDis:{value:0},uDisCol:{value:new T.Color(1,.6,.2)},uHit:{value:0}};}
Rig.prototype.P=function(p){return typeof p==='string'?this.j[p]:p;};
Rig.prototype.J=function(parent,name,x,y,z){var o=new T.Group();o.position.set(x||0,y||0,z||0);this.P(parent).add(o);if(name)this.j[name]=o;return o;};
Rig.prototype.add=function(parent,geo,m,x,y,z,rx,ry,rz,s){var me=new T.Mesh(geo,m);me.position.set(x||0,y||0,z||0);me.rotation.set(rx||0,ry||0,rz||0);if(s)me.scale.setScalar(s);me.castShadow=true;me.receiveShadow=true;this.P(parent).add(me);return me;};
Rig.prototype.reg=function(name,obj){this.j[name]=obj;return obj;};
Rig.prototype.glow=function(parent,color,size,x,y,z,op){var m=new T.SpriteMaterial({map:glowTex(),color:color,blending:T.AdditiveBlending,depthWrite:false,transparent:true,opacity:op!==undefined?op:.85});var s=new T.Sprite(m);s.scale.setScalar(size);s.position.set(x||0,y||0,z||0);this.P(parent).add(s);this.glows.push([s,size,m.opacity]);return s;};
Rig.prototype.snap=function(){this.rest={};for(var k in this.j){var o=this.j[k];this.rest[k]=[o.rotation.x,o.rotation.y,o.rotation.z,o.position.x,o.position.y,o.position.z,o.scale.x,o.scale.y,o.scale.z];}};
Rig.prototype.apply=function(p){for(var k in this.rest){var r=this.rest[k],o=this.j[k],q=p[k];if(q){o.rotation.set(r[0]+q[0],r[1]+q[1],r[2]+q[2]);o.position.set(r[3]+q[3],r[4]+q[4],r[5]+q[5]);var s=max(1e-3,1+q[6]);o.scale.set(r[6]*s,r[7]*s,r[8]*s);}else{o.rotation.set(r[0],r[1],r[2]);o.position.set(r[3],r[4],r[5]);o.scale.set(r[6],r[7],r[8]);}}};
var Z7=[0,0,0,0,0,0,0];
function A(p,n,rx,ry,rz,px,py,pz,s){var q=p[n];if(!q)q=p[n]=[0,0,0,0,0,0,0];q[0]+=rx||0;q[1]+=ry||0;q[2]+=rz||0;q[3]+=px||0;q[4]+=py||0;q[5]+=pz||0;q[6]+=s||0;}
function V(p,n){return p[n]?p[n][0]:0;}
function blend(a,b,w){var o={},k,x,y,i;var ks={};for(k in a)ks[k]=1;for(k in b)ks[k]=1;for(k in ks){x=a[k]||Z7;y=b[k]||Z7;var r=new Array(7);for(i=0;i<7;i++)r[i]=x[i]+(y[i]-x[i])*w;o[k]=r;}return o;}

/* ---------------- skeletons + generic clips ---------------- */
function biped(R,d){var base=R.J(R.root,'base');var hips=R.J(base,'hips',0,d.hip,0);var spine=R.J(hips,'spine',0,d.sp0||.12,0);var chest=R.J(spine,'chest',0,d.spine,d.chZ||0);var neck=R.J(chest,'neck',0,d.chest,d.neckZ||0);R.J(neck,'head',0,d.neck,d.headZ||0);
 LR.forEach(function(e){var n=e[0],s=e[1];var sh=R.J(chest,'sh'+n,s*d.sh,d.shY,d.shZ||0);var ua=R.J(sh,'ua'+n);ua.rotation.z=s*(d.armOut!==undefined?d.armOut:.12);var fa=R.J(ua,'fa'+n,0,-d.ua,0);fa.rotation.x=d.elb!==undefined?d.elb:-.18;R.J(fa,'hd'+n,0,-d.fa,0);
  if(!d.noLegs){var th=R.J(hips,'th'+n,s*d.hipW,-(d.hipD||0),0);R.J(th,'sn'+n,0,-d.th,0);R.J(R.j['sn'+n],'ft'+n,0,-d.sn,0);}});
 return R;}
function bipedClips(d){var H=d.hip;var two=!!d.two;
 return {
 idle:{d:4,loop:1,f:function(p,t){var b=sin(t*1.7);A(p,'chest',-.03*b,0,0,0,0,0,.006*b);A(p,'spine',.012*b);A(p,'hips',0,0,0,0,-.008*H*(b*.5+.5));A(p,'head',.04*sin(t*.9),.2*sin(t*.45));A(p,'jaw',.04+.03*b);
  LR.forEach(function(e){var n=e[0],s=e[1];A(p,'ua'+n,.04*b,0,s*.03*b);A(p,'fa'+n,-.06*b);if(!d.noLegs){A(p,'th'+n,-.06);A(p,'sn'+n,.12);A(p,'ft'+n,-.06);}});
  A(p,'hips',0,0,0,0,-.004*H);A(p,'$g',.18*sin(t*2.2));if(d.idleX)d.idleX(p,t);}},
 walk:{d:1/d.wf,loop:1,f:function(p,t){var w=t*TAU*d.wf;
  LR.forEach(function(e,i){var n=e[0],s=e[1],ph=i?PI:0;var c=sin(w+ph),k=cos(w+ph);if(!d.noLegs){A(p,'th'+n,-c*.46);A(p,'sn'+n,.1+.85*max(0,k));A(p,'ft'+n,c*.18-.12*max(0,k));}
   A(p,'ua'+n,c*.38*(d.armSw||1),0,s*.06);A(p,'fa'+n,-.25-.15*max(0,-c));});
  A(p,'hips',0,.09*sin(w),.035*sin(w),0,-H*.045*abs(sin(w)),0);A(p,'chest',.06,-.12*sin(w),-.03*sin(w));A(p,'head',-.04+.03*sin(2*w),.08*sin(w));A(p,'$g',.1*sin(2*w));if(d.walkX)d.walkX(p,t,w);},ev:d.noLegs?[]:[[.0,'dust',{at:'ftL'}],[.5,'dust',{at:'ftR'}]]},
 attack:{d:d.atkD||1.8,f:function(p,t,u){var wd=sm(0,.36,u)*(1-sm(.4,.5,u)),hit=sm(.4,.5,u)*(1-sm(.72,1,u));
  A(p,'uaR',-2.75*wd-.55*hit,0,-.15*wd);A(p,'faR',-.5*wd-.15*hit);
  if(two){A(p,'uaL',-2.75*wd-.55*hit,0,.15*wd);A(p,'faL',-.5*wd-.15*hit);}else{A(p,'uaL',.5*wd-.3*hit,0,.35*wd);A(p,'faL',-.6*wd);}
  A(p,'chest',-.3*wd+.48*hit,.28*wd*(two?0:1)-.12*hit*(two?0:1));A(p,'spine',-.1*wd+.22*hit);A(p,'head',.18*wd-.2*hit);A(p,'jaw',.4*hit);
  A(p,'hips',0,0,0,0,-.13*H*hit+.02*H*wd);if(!d.noLegs)LR.forEach(function(e){var n=e[0];A(p,'th'+n,-.4*hit);A(p,'sn'+n,.8*hit);A(p,'ft'+n,-.4*hit);});
  A(p,'$g',.35*wd+1.1*hit);if(d.atkX)d.atkX(p,t,u,wd,hit);},
  ev:[[.43,'slash',{at:d.hitAt||'hdR',r:.45,rot:.4}],[.48,'shock',{at:d.hitAt||'hdR',r:1}],[.48,'shake',{a:.3}],[.48,'burst',{at:d.hitAt||'hdR',n:70}],[.49,'dust',{at:d.hitAt||'hdR',n:20,size:2}]]},
 special:{d:2.6,f:function(p,t,u){var pre=env(u,0,.1,.12,.28),r=sm(.14,.3,u)*(1-sm(.8,1,u)),sh=sin(t*42)*.025*r;
  A(p,'chest',.32*pre-.38*r+sh);A(p,'spine',.1*pre-.12*r);A(p,'neck',-.2*r);A(p,'head',-.32*r+sh*2,sh);A(p,'jaw',.75*r);
  LR.forEach(function(e){var n=e[0],s=e[1];A(p,'ua'+n,-.45*r+.4*pre,0,s*1.05*r);A(p,'fa'+n,-.9*r-.3*pre);if(!d.noLegs){A(p,'th'+n,-.25*pre-.12*r,0,s*.1*r);A(p,'sn'+n,.5*pre+.2*r);A(p,'ft'+n,-.25*pre-.08*r);}});
  A(p,'hips',0,0,0,0,-.07*H*pre-.03*H*r);A(p,'$g',1.6*r);if(d.spX)d.spX(p,t,u,r);},
  ev:[[.27,'roar',{at:d.roarAt||'head'}],[.27,'shake',{a:.2,d:1.4}]]},
 death:{d:3.2,f:function(p,t,u){var k=sm(0,.32,u),f=sm(.3,.68,u),ff=f*f;
  if(!d.noLegs){LR.forEach(function(e){var n=e[0],s=e[1];A(p,'th'+n,-1.15*k,0,s*.08*k);A(p,'sn'+n,1.9*k);A(p,'ft'+n,-.7*k+.6*f);A(p,'ua'+n,-.3*f+.2*k,0,s*.35*f);A(p,'fa'+n,-.3*k);});
   A(p,'hips',.15*k,0,0,0,-H*.46*k);A(p,'base',1.2*ff,0,0,0,H*.05*f,-H*.12*f);}
  else{LR.forEach(function(e){var n=e[0],s=e[1];A(p,'ua'+n,.3*f,0,s*.5*f);A(p,'fa'+n,-.4*k);});A(p,'base',.25*k+.9*ff,0,0,0,-(d.dropY||H)*f,0);}
  A(p,'chest',.2*k+.25*f);A(p,'head',.35*k,0,.2*f);A(p,'jaw',.3*k);A(p,'$g',-1.05*f);if(d.dieX)d.dieX(p,t,u,k,f);},
  ev:[[.66,'shock',{at:'chest',r:.9,dust:1}],[.66,'shake',{a:.28}]]}
 };}
function quad(R,d){var base=R.J(R.root,'base');var body=R.J(base,'body',0,d.H,0);var ch=R.J(body,'chest',0,0,d.L*.35),pe=R.J(body,'pelvis',0,0,-d.L*.35);var ne=R.J(ch,'neck',0,d.ny,d.nz);var hd=R.J(ne,'head',0,d.hy,d.hz);R.J(hd,'jaw',0,d.jy||-.1,d.jz||.1);
 [['FL',1,ch,d.fz||.1],['FR',-1,ch,d.fz||.1],['HL',1,pe,d.hz2||-.05],['HR',-1,pe,d.hz2||-.05]].forEach(function(e){var n=e[0],s=e[1];var u=R.J(e[2],'u'+n,s*d.w,d.ly,e[3]);var l=R.J(u,'l'+n,0,-d.ul,0);R.J(l,'f'+n,0,-d.ll,0);});return R;}
function tailWave(p,t,a,fq,n){for(var k=0;k<(n||6);k++){A(p,'t'+k,.05*a*sin(t*fq*.7-k*.6),a*.35*sin(t*fq-k*.7),0);}}
function quadClips(d){var H=d.H,L=d.L,PL=L*.35;var legs=[['FL',1,0,1],['FR',-1,PI,1],['HL',1,PI,-1],['HR',-1,0,-1]];
 return {
 idle:{d:4,loop:1,f:function(p,t){var b=sin(t*1.5);A(p,'body',.012*b,0,0,0,.008*H*b,0,.006*b);A(p,'neck',.05*sin(t*.6),.12*sin(t*.37));A(p,'head',.05*sin(t*.8+1),.12*sin(t*.5));A(p,'jaw',.05+.04*b);tailWave(p,t,.35,1.4);A(p,'$g',.18*b);if(d.idleX)d.idleX(p,t);}},
 walk:{d:1/d.wf,loop:1,f:function(p,t){var w=t*TAU*d.wf;legs.forEach(function(e){var n=e[0],ph=e[2],fr=e[3];var c=sin(w+ph),k=cos(w+ph);A(p,'u'+n,-c*.42);A(p,'l'+n,fr*.8*max(0,k));A(p,'f'+n,c*.22-fr*.35*max(0,k));});
  A(p,'body',.02*sin(2*w),.03*sin(w),.03*sin(w),0,-.035*H*abs(cos(w)),0);A(p,'neck',-.06*sin(2*w+.5));A(p,'head',.05*sin(2*w+1));A(p,'jaw',.06);tailWave(p,t,.5,3.5);if(d.walkX)d.walkX(p,t,w);},ev:[[.0,'dust',{at:'fFL'}],[.0,'dust',{at:'fHR'}],[.5,'dust',{at:'fFR'}],[.5,'dust',{at:'fHL'}]]},
 attack:{d:d.atkD||1.7,f:function(p,t,u){var wd=sm(0,.34,u)*(1-sm(.38,.48,u)),l=sm(.38,.5,u)*(1-sm(.7,1,u)),up=env(u,.48,.56,.62,.86);
  A(p,'base',0,0,0,0,0,-.15*L*wd+.38*L*l);A(p,'body',.1*wd+.1*l,0,0,0,-.07*H*wd);A(p,'neck',.42*wd+.3*l-.55*up);A(p,'head',.25*wd+.2*l-.45*up);A(p,'jaw',.15+.45*l*(d.bite?1:.4));
  legs.forEach(function(e){var n=e[0],fr=e[3];if(fr>0){A(p,'u'+n,.25*wd-.55*l);A(p,'l'+n,.4*wd+.2*l);}else{A(p,'u'+n,-.3*wd+.55*l);A(p,'l'+n,-.4*wd);}});
  A(p,'$g',.3*wd+1.1*l);tailWave(p,t,.3+.5*l,7);if(d.atkX)d.atkX(p,t,u,wd,l);},
  ev:[[.47,'slash',{at:d.hitAt||'head',r:.35,rot:1.2}],[.5,'shock',{at:d.hitAt||'head',r:.9}],[.5,'shake',{a:.22}],[.5,'burst',{at:d.hitAt||'head',n:60}]]},
 special:{d:2.5,f:function(p,t,u){var r=sm(.05,.38,u)*(1-sm(.52,.6,u)),imp=env(u,.56,.6,.66,1),a=(d.rear||.62)*r;
  A(p,'body',-a+.06*imp,0,0,0,sin(a)*PL-.08*H*imp,-(1-cos(a))*PL);
  legs.forEach(function(e){var n=e[0],fr=e[3];if(fr>0){A(p,'u'+n,-.85*r+.25*sin(t*9)*r);A(p,'l'+n,1.15*r);}else{A(p,'u'+n,a);A(p,'l'+n,-.25*r);}});
  A(p,'neck',-.3*r+.3*imp);A(p,'head',-.32*r);A(p,'jaw',.15+.6*r);tailWave(p,t,.4+.6*r,6);A(p,'$g',1.4*r+1.4*imp);if(d.spX)d.spX(p,t,u,r,imp);},
  ev:[[.3,'roar',{at:'head'}],[.6,'shock',{at:'chest',r:1.6}],[.6,'shake',{a:.38}],[.6,'burst',{at:'chest',n:110}]]},
 death:{d:3,f:function(p,t,u){var k=sm(0,.35,u),f=sm(.3,.72,u);legs.forEach(function(e){var n=e[0],s=e[1],fr=e[3];A(p,'u'+n,(fr>0?-.35:.45)*k+(fr>0?-.4:.4)*f,0,0);A(p,'l'+n,fr*.7*k);});
  A(p,'base',0,0,1.32*f,-(d.br||H*.5)*.25*f,-H*.25*k+(d.br||H*.5)*.85*f,0);A(p,'neck',.35*k,0,.25*f);A(p,'head',.3*k,0,.2*f);A(p,'jaw',.35*k);tailWave(p,t*(1-f),.2*(1-f),2);A(p,'$g',-1.05*f);if(d.dieX)d.dieX(p,t,u,k,f);},
  ev:[[.7,'shock',{at:'body',r:1.1,dust:1}],[.7,'shake',{a:.25}]]}
 };}
function hex(R,d){var base=R.J(R.root,'base');var body=R.J(base,'body',0,d.h,0);R.J(body,'head',0,d.hy||0,d.hz);
 for(var i=0;i<3;i++)LR.forEach(function(e){var n=e[0],s=e[1];var m=new T.Group();m.position.set(s*d.w[i],d.ly,d.z[i]);m.scale.x=s;body.add(m);var c=R.J(m,'c'+i+n);c.rotation.y=d.yaw[i];var fe=R.J(c,'fe'+i+n);fe.rotation.z=d.fz;var ti=R.J(fe,'ti'+i+n,d.fl[i],0,0);ti.rotation.z=d.tz;});return R;}
function legSeg(R,parent,len,r0,r1,m,o){var g=limb(r0,r1,len,o);g.rotateZ(PI/2);return R.add(parent,g,m);}
function hexClips(d){var tri=[[0,'L',0],[1,'R',0],[2,'L',0],[0,'R',PI],[1,'L',PI],[2,'R',PI]];
 function gait(p,w,amp){tri.forEach(function(e){var c=e[0]+e[1],ph=e[2];A(p,'c'+c,amp*.34*cos(w+ph));A(p,'fe'+c,0,0,amp*.32*max(0,sin(w+ph)));A(p,'ti'+c,0,0,-amp*.12*max(0,sin(w+ph)));});}
 return {
 idle:{d:4,loop:1,f:function(p,t){var b=sin(t*1.6);A(p,'body',.015*b,0,0,0,.02*b);A(p,'head',.04*sin(t*.7),.1*sin(t*.4));A(p,'mL',0,.08+.06*sin(t*3),0);A(p,'mR',0,-.08-.06*sin(t*3),0);tri.forEach(function(e){A(p,'fe'+e[0]+e[1],0,0,.02*b);});A(p,'$g',.2*b);if(d.idleX)d.idleX(p,t);}},
 walk:{d:1/d.wf,loop:1,f:function(p,t){var w=t*TAU*d.wf;gait(p,w,1);A(p,'body',0,.04*sin(w),.02*sin(2*w),0,.03*abs(sin(w)));A(p,'head',0,-.05*sin(w));A(p,'mL',0,.08,0);A(p,'mR',0,-.08,0);if(d.walkX)d.walkX(p,t,w);}},
 death:{d:3,f:function(p,t,u){var k=sm(0,.25,u),f=sm(.2,.62,u);A(p,'base',0,0,PI*f,0,d.h*1.2*sin(PI*f)*(1-f*.4)+(d.flipY||d.h*.6)*f*f,0);tri.forEach(function(e){var c=e[0]+e[1];A(p,'c'+c,.1*sin(t*16)*(1-f)*k);A(p,'fe'+c,0,0,.7*k);A(p,'ti'+c,0,0,-.9*k-.2*sin(t*10+e[0])*(1-f));});A(p,'head',.3*k);A(p,'$g',-1.05*f);if(d.dieX)d.dieX(p,t,u,k,f);},
  ev:[[.62,'shock',{at:'body',r:1,dust:1}],[.62,'shake',{a:.25}]]},
 gait:gait};}

/* ---------------- THEMES ---------------- */
var THEMES={
 meadows:{top:0x6ea6dc,bot:0xf0e6c8,gr:0x5c7a36,fog:0xd6e3cf,key:0xfff0d4,ki:3.1,rim:0xffd08a,ri:2.2,ht:0xcfe4ff,hb:0x51632c,hi:.85,part:'pollen',pc:0xfff4b0,acc:0xffc84a,exp:1.0},
 dunes:{top:0xe7a25a,bot:0xf8dcaa,gr:0xc79856,fog:0xf0cf9a,key:0xffe2b4,ki:3.4,rim:0xff9c4a,ri:2.2,ht:0xffe2c0,hb:0x8a6234,hi:.9,part:'sand',pc:0xf6d6a0,acc:0xffd24a,exp:1.0},
 peaks:{top:0x5f82b2,bot:0xe3ecf6,gr:0xd7e2ee,fog:0xd8e4f1,key:0xeef4ff,ki:2.7,rim:0x8ad8ff,ri:2.6,ht:0xdbe9ff,hb:0x8c9cb0,hi:.9,part:'snow',pc:0xffffff,acc:0x7fe3ff,exp:.95},
 hollow:{top:0x140c26,bot:0x37264a,gr:0x2a2136,fog:0x231a33,key:0xd2b2ff,ki:1.7,rim:0x3affc8,ri:3.2,ht:0x6a4a9a,hb:0x1a3a2a,hi:.6,part:'spores',pc:0x8affd8,acc:0x4affc0,exp:1.15},
 caldera:{top:0x1a0907,bot:0x60200c,gr:0x2a1c18,fog:0x3c1609,key:0xffb47a,ki:1.9,rim:0xff5a1a,ri:3.4,ht:0x8a3a1a,hb:0x2a0a04,hi:.55,part:'embers',pc:0xff8a2a,acc:0xff6a1a,exp:1.1},
 'void':{top:0x06040e,bot:0x251144,gr:0x150d25,fog:0x130a24,key:0xbca4ff,ki:1.6,rim:0xa64aff,ri:3.4,ht:0x4a2a8a,hb:0x0a0614,hi:.55,part:'motes',pc:0xc08aff,acc:0xb46aff,exp:1.15},
 throne:{top:0x0b1234,bot:0x5a4a8a,gr:0xcfc6e6,fog:0x3a3468,key:0xfff2d8,ki:2.8,rim:0x8eaaff,ri:3.0,ht:0x9a9ad8,hb:0x2a2448,hi:.75,part:'stars',pc:0xfff2c0,acc:0xffe08a,exp:1.05}
};

/* =================================================================
   BOSSES
   ================================================================= */
var B={};

/* ---------- 1 MAIN · BRAMBLEHORN (Verdant Meadows) ---------- */
B.bramblehorn=function(R){var d={H:2.45,L:3.4,w:.78,ny:.55,nz:.95,hy:.62,hz:1.05,jy:-.28,jz:.35,ul:1.15,ll:1.05,ly:-.25,wf:.55,br:1.3,rear:.6};quad(R,d);
 var bark=mat(0x4e3826,{r:.88,b:'bark',bs:3,rep:[2,2]}),barkG=mat(0x4e3826,{r:.88,b:'bark',bs:3,rep:[2,2],e:0xff9a2a,em:'crack',ei:1.6}),moss=mat(0x55802a,{r:.95,b:'fur',bs:4,rep:[3,3],sheen:0xa8e070}),mossL=mat(0x7fb03c,{r:.9,b:'skin',bs:2,sheen:0xd0ff90}),
  bone=mat(0xd4c6a4,{r:.5,b:'skin',bs:1.2}),antl=mat(0xa88c66,{r:.62,b:'bark',bs:2,rep:[1,4]}),stone=mat(0x55524c,{r:.8,b:'rock',bs:3}),eye=emat(0xffb030,4),petal=mat(0xff9cc8,{r:.5,e:0xff5aa0,ei:.9}),cap=mat(0xc8322a,{r:.45,cc:.6}),dot=mat(0xfff4e0,{r:.6});
 R.add('body',blob(1.35,1.15,1.95,{n:.07}),bark);R.add('body',blob(1.46,1.02,2.06,{n:.13,tl:PI*.5}),moss,0,.1,0);
 R.add('chest',blob(1.16,1.22,1.02),barkG,0,.02,.22);R.add('chest',blob(1.2,1.0,1.0,{n:.16,tl:PI*.55}),moss,0,.42,.12);R.add('pelvis',blob(1.12,1.04,1.02),bark,0,0,-.2);R.add('pelvis',blob(1.15,.9,1.0,{n:.15,tl:PI*.5}),moss,0,.25,-.2);
 for(var k=0;k<11;k++){var z=-1.7+k*.32,yy=1.05*Math.sqrt(max(0,1-pow(z/2.1,2)))+.2;R.add('body',cone(.11+.04*sin(k),.5+.25*sin(k*1.3+1)),bone,0,yy,z,-.45,0,(k%2?.12:-.12));}
 for(k=0;k<26;k++){var a=h3(k,1,2)*TAU,rr=.35+h3(k,2,3)*.6,x=cos(a)*rr*1.2,zz=sin(a)*rr*1.8,yv=1.02*Math.sqrt(max(0,1-pow(x/1.46,2)-pow(zz/2.06,2)))+.12;R.add('body',blob(.07,.05,.07,{n:0}),k%3?petal:dot,x,yv,zz);}
 [[.9,1.1,.3],[-.7,1.0,-.8],[.4,.95,-1.3]].forEach(function(q,i){var st=R.J('body',null,q[0],q[1],q[2]);st.rotation.z=-q[0]*.3;R.add(st,limb(.07,.09,.35),dot);R.add(st,lathe([[0,.25],[.18,.22],[.3,.1],[.32,0],[0,.02]],32),cap,0,.02,0,0,0,0,.9+i*.25);});
 R.add('neck',limb(.64,.5,1.28,{n:.06}),bark,0,0,0,-2.09);R.add('neck',blob(.72,.62,.95,{n:.18,tl:PI*.6}),moss,0,.35,.35,-.5);
 var h=R.j.head;h.rotation.x=.28;R.add(h,blob(.56,.5,.85,{n:.06}),bone,0,.02,.28);R.add(h,blob(.38,.32,.52),bark,0,-.16,.88);R.add(h,blob(.4,.2,.5,{n:.1,tl:PI*.5}),moss,0,.25,.1);
 R.add('jaw',blob(.3,.14,.55,{n:.05}),bark,0,-.02,.35);R.add('jaw',blob(.36,.32,.4,{n:.2}),moss,0,-.15,.1);
 LR.forEach(function(e){var s=e[1];R.add(h,blob(.09,.09,.09,{n:0}),eye,s*.3,.1,.62);R.glow(h,0xffb040,.7,s*.32,.1,.66,.8);
  R.add(h,tube([[s*.25,.3,.1],[s*.9,1.15,-.25],[s*1.35,2.15,.05],[s*1.15,3.15,.55]],.17,.035),antl);
  R.add(h,tube([[s*.85,1.1,-.2],[s*1.25,1.65,.5],[s*1.55,2.0,1.0]],.1,.025),antl);
  R.add(h,tube([[s*1.28,1.95,0],[s*1.9,2.55,.15],[s*2.25,2.95,-.05]],.09,.02),antl);
  R.add(h,tube([[s*1.3,2.45,.18],[s*.95,3.0,-.3],[s*.8,3.35,-.45]],.08,.02),antl);
  [[s*1.55,2.0,1.0],[s*2.2,2.92,-.05],[s*1.15,3.1,.5]].forEach(function(q,i){R.add(h,blob(.32,.24,.32,{n:.25}),mossL,q[0],q[1]-.05,q[2]);R.add(h,blob(.08,.07,.08,{n:0}),petal,q[0]+.12,q[1]+.18,q[2]+.1);R.glow(h,0xff70b0,.45,q[0]+.12,q[1]+.2,q[2]+.1,.5);});
  for(var m=0;m<3;m++){var bx=s*(1.0+m*.25),by=1.4+m*.45;R.add(h,tube([[bx,by,-.1],[bx*1.02,by-.5,-.05],[bx*.98,by-1.0-m*.2,0]],.05,.015),moss);}
  R.add(h,cone(.09,.3),bark,s*.35,.35,-.05,-.6,0,s*-.6);});
 ['FL','FR','HL','HR'].forEach(function(n){R.add('u'+n,limb(.44,.31,d.ul,{bulge:.12,n:.05}),bark);R.add('u'+n,blob(.55,.5,.55,{n:.2}),moss,0,-.05,0);R.add('l'+n,limb(.3,.25,d.ll,{n:.05}),bark);R.add('f'+n,blob(.36,.25,.44,{n:.12}),stone,0,.12,.08);R.add('l'+n,blob(.34,.3,.34,{n:.25}),moss,0,-.75,0);});
 var tl=R.J('pelvis','t0',0,.3,-1.0);R.add(tl,blob(.5,.45,.7,{n:.3}),mossL,0,0,-.2);R.add(tl,blob(.08,.07,.08),petal,.2,.3,-.3);
 var c=quadClips(d);return {theme:'meadows',h:6.4,r:2.8,clips:c};};

/* ---------- 2 MAIN · SAHRAK (Scorched Dunes) ---------- */
B.sahrak=function(R){var d={h:1.35,hz:1.75,hy:.05,ly:-.25,w:[.95,1.05,.95],z:[1.0,.15,-.75],yaw:[-.6,0,.62],fz:.6,tz:-1.85,fl:[1.05,1.15,1.15],wf:.7};hex(R,d);
 var gold=mat(0xd8a238,{m:.9,r:.3,b:'scale',bs:.6,rep:[3,3],cc:.5}),chit=mat(0x15111c,{m:.35,r:.32,cc:1,b:'scale',bs:.8,rep:[4,4]}),lapis=mat(0x1b3c9e,{m:.35,r:.28,cc:1,ccr:.1,e:0x2affd8,em:'rune',ei:.9,rep:[1,2],ds:1}),
  eye=emat(0x3affe0,4),sunM=mat(0xfff0b0,{e:0xffc040,ei:4,fx:'lava'}),wing=mat(0xa8d8ff,{r:.2,op:.38,ds:1,irid:1,e:0x3a7aff,ei:.2});
 var b=R.j.body;R.add(b,blob(1.15,.62,1.75),chit,0,-.12,-.1);R.add(b,blob(1.28,.72,.95,{n:.03}),gold,0,.18,.95);R.add(b,blob(1.0,.4,.6),chit,0,-.25,1.3);
 LR.forEach(function(e){var n=e[0],s=e[1];var el=R.J(b,'ely'+n,s*.04,.3,-.35);R.add(el,blob(1.02,.8,1.85,{ps:s>0?PI/2:-PI/2,pl:PI,n:.02}),lapis,0,0,0);R.add(el,tube([[s*.02,.82,1.6],[s*.4,.75,.5],[s*.55,.6,-.9],[s*.05,.35,-1.7]],.05,.05,{rs:8}),gold,s*0,0,0);R.add(el,tube([[s*1.0,0,1.2],[s*1.02,.1,0],[s*.85,.05,-1.2]],.06,.05,{rs:8}),gold);
  var wg=R.J(b,'wg'+n,s*.25,.55,.3);var wgeo=new T.PlaneGeometry(1,1,1,1);wgeo.translate(.5,0,-.5);R.add(wg,blob(1.8,.02,1.1,{n:0}),wing,s*1.7,0,-.6);wg.scale.setScalar(.01);
  var mm=R.J('head','m'+n,s*.28,-.15,.42);R.add(mm,tube([[0,0,0],[s*.15,0,.35],[-s*.1,0,.62]],.1,.02),gold);});
 var h=R.j.head;R.add(h,blob(.62,.42,.55),chit,0,0,0);R.add(h,blob(.78,.16,.5,{n:.02,tl:PI*.55}),gold,0,.02,.38);for(var i=-3;i<=3;i++)R.add(h,cone(.07,.22,10),gold,i*.2,-.02,.85,PI/2,0,0);
 R.add(h,tube([[0,.15,.25],[0,.55,.8],[0,1.25,1.0],[0,1.75,.7]],.22,.03),gold);
 LR.forEach(function(e){var s=e[1];R.add(h,blob(.11,.11,.11,{n:0}),eye,s*.44,.1,.25);R.glow(h,0x3affe0,.6,s*.46,.1,.3,.7);});
 var sun=R.J(h,'sun',0,2.55,.7);R.add(sun,new T.SphereGeometry(.62,48,32),sunM);R.glow(sun,0xffc850,4.2,0,0,0,.9);var ring=R.J(sun,'sunR');R.add(ring,new T.TorusGeometry(1.0,.05,12,96),gold,0,0,0,PI/2);R.add(ring,new T.TorusGeometry(1.18,.025,8,96),gold,0,0,0,PI/2+.5,.4);
 for(i=0;i<12;i++){var a=i/12*TAU;R.add(ring,cone(.05,.32,8),gold,cos(a)*1.02,0,sin(a)*1.02,PI/2,0,-a+PI/2).rotation.set(0,-a,-PI/2);}
 for(i=0;i<3;i++)LR.forEach(function(e){var n=e[0];var c=i+n;legSeg(R,'fe'+c,d.fl[i],.16,.12,chit);R.add('fe'+c,new T.TorusGeometry(.15,.04,8,24),gold,d.fl[i]*.92,0,0,0,PI/2);legSeg(R,'ti'+c,1.75,.12,.05,chit);for(var q=0;q<3;q++)R.add('ti'+c,cone(.04,.2,8),gold,.4+q*.4,.08,0,0,0,-.5);if(i===0)R.add('ti'+c,blob(.3,.05,.18),gold,.8,-.05,0);});
 var c=hexClips(d);
 c.idle.f=(function(f0){return function(p,t){f0(p,t);};})(c.idle.f);
 c.attack={d:1.7,f:function(p,t,u){var wd=sm(0,.35,u)*(1-sm(.4,.5,u)),l=sm(.4,.52,u)*(1-sm(.72,1,u)),up=env(u,.48,.56,.64,.9);A(p,'base',0,0,0,0,0,-.4*wd+1.2*l);A(p,'body',.18*wd+.15*l-.25*up,0,0,0,-.15*wd);A(p,'head',.35*wd-.6*up);A(p,'mL',0,.4*l);A(p,'mR',0,-.4*l);c.gait(p,t*14*l,.4*l);A(p,'$g',1.2*l);},
  ev:[[.52,'shock',{at:'head',r:1}],[.52,'shake',{a:.25}],[.52,'burst',{at:'head',n:70,color:0xffd060}]]};
 c.special={d:3.2,f:function(p,t,u){var o=sm(.05,.3,u)*(1-sm(.82,1,u)),fl=env(u,.42,.55,.6,.85);LR.forEach(function(e){var n=e[0],s=e[1];A(p,'ely'+n,-.25*o,s*.15*o,s*1.0*o);A(p,'wg'+n,0,s*.2*sin(t*30)*o,s*(-.35+.25*sin(t*28))*o,0,0,0,99*o);});A(p,'body',-.28*o,0,0,0,.45*o);for(var i=0;i<3;i++)LR.forEach(function(e){A(p,'fe'+i+e[0],0,0,-.25*o);A(p,'ti'+i+e[0],0,0,.25*o);});
  A(p,'sun',0,0,0,0,1.2*o,-.3*o,.55*fl+.15*o);A(p,'head',-.3*o);A(p,'$g',2.2*fl+.6*o);},
  ev:[[.5,'flash',{color:0xffd070,a:3}],[.52,'shock',{at:'sun',r:2,color:0xffd060}],[.52,'burst',{at:'sun',n:160,color:0xffe080,spd:9}],[.52,'shake',{a:.3,d:1}]]};
 return {theme:'dunes',h:4.9,r:2.6,clips:c,tick:function(R,t,p){R.j.sunR.rotation.y=t*.6;R.j.sun.rotation.y=-t*.25;}};};

/* ---------- 3 MAIN · HRIMGAR (Frostfang Peaks) ---------- */
B.hrimgar=function(R){var d={hip:3.0,spine:.62,chest:.95,neck:.55,neckZ:.1,sh:1.32,shY:.62,ua:1.48,fa:1.38,hipW:.55,th:1.55,sn:1.45,wf:.5,armOut:.22,hitAt:'wtip',roarAt:'head'};biped(R,d);
 var skin=mat(0x8aa1b4,{r:.55,b:'skin',bs:2,rep:[2,2],sheen:0xcfe8ff}),fur=mat(0xe9eef3,{r:.98,b:'fur',bs:5,rep:[3,3],sheen:0xffffff}),furD=mat(0x5a4232,{r:.95,b:'fur',bs:4,rep:[3,3]}),iron=mat(0x3c434c,{m:.85,r:.38,b:'rock',bs:.8}),
  ice=mat(0x9fe6ff,{r:.08,op:.82,dw:1,cc:1,ccr:.05,e:0x2aa8ff,ei:.7,flat:1}),boneM=mat(0xe0d6c0,{r:.5}),eye=emat(0x6af0ff,4.5),wood=mat(0x4a3424,{r:.85,b:'bark',bs:2,rep:[1,3]}),leather=mat(0x3a2a20,{r:.8,b:'skin',bs:1.5});
 R.add('hips',blob(1.0,.72,.78),leather,0,.05,0);R.add('hips',new T.TorusGeometry(.98,.11,12,48),iron,0,.25,0,PI/2);R.add('hips',blob(.26,.3,.15),boneM,0,.25,.82);
 R.add('hips',blob(.55,.85,.12,{n:.2,f:3}),furD,0,-.55,.62,.15);R.add('hips',blob(.7,.85,.12,{n:.2,f:3}),furD,0,-.55,-.62,-.15);
 R.add('spine',blob(1.08,1.0,.92,{n:.03}),skin,0,.35,.05);R.add('chest',blob(1.42,1.08,1.0,{n:.03}),skin,0,.35,0);LR.forEach(function(e){R.add('chest',blob(.62,.45,.4),skin,e[1]*.5,.45,.55);});
 R.add('chest',blob(1.62,.72,1.25,{n:.22,f:2.5}),fur,0,.98,-.05);
 LR.forEach(function(e){var n=e[0],s=e[1];R.add('sh'+n,blob(.72,.48,.72,{n:.04,tl:PI*.6}),iron,0,.12,0);R.add('sh'+n,blob(.78,.4,.78,{n:.25,tl:PI*.5}),fur,0,.02,0);
  R.add('ua'+n,limb(.44,.37,d.ua,{bulge:.12}),skin);R.add('fa'+n,limb(.38,.42,d.fa,{bulge:.05}),skin);R.add('fa'+n,limb(.46,.48,.7),leather,0,-.55,0);R.add('fa'+n,new T.TorusGeometry(.47,.06,8,32),iron,0,-.58,0,PI/2);R.add('fa'+n,new T.TorusGeometry(.49,.06,8,32),iron,0,-1.15,0,PI/2);
  R.add('hd'+n,blob(.42,.4,.36),skin,0,-.25,.05);
  R.add('th'+n,limb(.56,.45,d.th,{bulge:.1,n:.08}),furD);R.add('sn'+n,limb(.46,.4,d.sn),leather);R.add('sn'+n,limb(.5,.48,.8),iron,0,-.2,0);R.add('ft'+n,blob(.55,.4,.78,{n:.2}),fur,0,.3,.22);});
 [[1.1,1.4,-.6,-.5,.4],[.5,1.6,-.9,-.9,.1],[-.2,1.7,-.95,-1.0,-.2],[-.9,1.45,-.7,-.6,-.6],[.1,1.25,-1.05,-1.3,0],[1.3,1.0,.1,-.2,.9],[1.15,1.2,.45,.3,1.2]].forEach(function(q,i){R.add('chest',crystal(.18+.06*(i%3),1.0+.5*((i*7)%3)),ice,q[0],q[1],q[2],q[3],0,-q[4]);});
 var h=R.j.head;R.add('neck',limb(.5,.55,.6),skin,0,.55,0);R.add(h,blob(.56,.62,.56,{n:.04}),skin,0,.45,.05);R.add(h,blob(.16,.2,.18),skin,0,.42,.56);R.add(h,blob(.5,.12,.2),skin,0,.62,.45);
 LR.forEach(function(e){var s=e[1];R.add(h,blob(.07,.06,.05,{n:0}),eye,s*.2,.58,.52);R.glow(h,0x6af0ff,.5,s*.2,.58,.6,.8);R.add(h,tube([[s*.5,.92,0],[s*1.1,1.2,-.1],[s*1.42,1.9,.12],[s*1.25,2.45,.42]],.18,.025),boneM);});
 R.add(h,blob(.63,.52,.63,{n:.02,tl:PI*.48}),iron,0,.72,0);R.add(h,new T.BoxGeometry(.1,.45,.12),iron,0,.78,.62);
 R.add(h,blob(.52,.55,.38,{n:.22,f:3}),fur,0,.08,.36);for(var i=0;i<7;i++){var x=(i-3)*.12;R.add(h,tube([[x,.15,.45],[x*1.25,-.4,.62],[x*1.1,-1.1-.15*(i%2),.55]],.12,.03),fur);R.add(h,cone(.05,.35,6),ice,x*1.1,-1.15-.15*(i%2),.55,PI,0,0);}
 var wp=R.J('hdR','weapon',0,-.25,.1);wp.rotation.set(-.55,0,0);R.reg('wtip',R.J(wp,null,0,-2.7,0));R.j.wtip=wp.children[0];
 R.add(wp,limb(.13,.17,2.2,{n:.08}),wood);R.add(wp,blob(.48,.55,.48,{n:.15}),ice,0,-2.3,0);
 [[0,-2.3,0,0,0,PI],[.2,-2.4,.1,.5,0,PI-.6],[-.25,-2.3,-.1,-.4,0,PI+.7],[0,-2.2,.3,1.1,0,PI],[.05,-2.35,-.3,-1.1,0,PI],[.3,-2.1,-.1,0,0,-2.0],[-.3,-2.1,.1,0,0,2.0]].forEach(function(q,i){R.add(wp,crystal(.2+.05*(i%2),1.1+.25*(i%3)),ice,q[0],q[1],q[2],q[3],q[4],q[5]);});
 R.glow(wp,0x6ad8ff,2.2,0,-2.4,0,.45);
 var c=bipedClips(d);c.attack.ev.push([.48,'burst',{at:'wtip',n:90,color:0xbff4ff,spd:7}]);
 return {theme:'peaks',h:7.6,r:2.4,clips:c};};

/* ---------- 4 MAIN · MYCELIA (Fungal Hollow) ---------- */
B.mycelia=function(R){var base=R.J(R.root,'base');var core=R.J(base,'core',0,4.3,0);var cap=R.J(core,'cap',0,.2,0);
 var capM=mat(0x7a2e9e,{r:.42,cc:.7,b:'skin',bs:2,rep:[4,2]}),gill=mat(0xd8c0f0,{r:.6,b:'gills',bs:2,e:0x3affc8,em:'gills',ei:.7,ds:1}),spot=mat(0x0a3a30,{r:.4,e:0x3affc0,ei:1.3}),skirt=mat(0xcaa6f0,{r:.4,op:.62,ds:1,e:0x8a5aff,ei:.25}),flesh=mat(0xe2cfea,{r:.45,sheen:0xffe0ff,b:'skin',bs:1.5}),
  tent=mat(0xc9a2e6,{r:.35,cc:.6,e:0x4affc8,ei:.22,b:'skin',bs:1}),heart=emat(0x7aff9a,4,'lava'),eyeM=emat(0x5affd8,4);
 var prof=[];for(var i=0;i<=24;i++){var t=i/24,a=t*PI/2;prof.push([2.85*cos(a)*(1+.04*sin(t*20)),-.25+1.55*sin(a)]);}prof.push([0,1.31]);
 R.add(cap,lathe(prof,96,{n:.04,f:1.5}),capM);
 var gp=[];for(i=0;i<=12;i++){t=i/12;gp.push([lerp(2.8,.45,t),-.25-.35*sin(t*PI*.9)]);}R.add(cap,lathe(gp,128),gill);
 var sk=[];for(i=0;i<=10;i++){t=i/10;sk.push([2.82-.35*t,-.2-.9*t]);}R.add(cap,lathe(sk,96,{n:.12,f:2,ny:0}),skirt);
 for(i=0;i<34;i++){var th=h3(i,4,1)*TAU,tt=.12+h3(i,5,2)*.8,an=tt*PI/2,rr=2.85*cos(an),yy=-.25+1.55*sin(an);var s=.12+h3(i,6,3)*.22;var m=R.add(cap,blob(s,s*.4,s,{n:.1}),spot,cos(th)*rr*1.01,yy*1.01,sin(th)*rr*1.01);m.lookAt(cos(th)*rr*3,yy*3+1.5,sin(th)*rr*3);m.rotateX(PI/2);}
 R.add(core,blob(.85,1.35,.8,{n:.06}),flesh,0,-1.35,0);R.add(core,blob(.4,.4,.35,{n:.08}),heart,0,-1.1,.62);R.glow(core,0x7aff9a,2.6,0,-1.1,.9,.8);
 for(i=0;i<5;i++){var aa=-.9+i*.45;R.add(core,tube([[0,-1.1,.6],[sin(aa)*.6,-1.1+cos(aa)*.5,.55],[sin(aa)*.85,-1.1+cos(aa)*.95,.3]],.035,.01),heart);}
 LR.forEach(function(e){var s=e[1];R.add(core,blob(.08,.11,.05,{n:0}),eyeM,s*.22,-.42,.72);R.glow(core,0x5affd8,.5,s*.22,-.42,.8,.8);});
 var N=10;for(i=0;i<N;i++){var ang=i/N*TAU+.3,g=R.J(core,'tg'+i,sin(ang)*1.45,-.55,cos(ang)*1.45);g.rotation.y=ang;var len=3.2+h3(i,9,9)*1.1;var st=skinTube(len,7,function(t){return .26*pow(1-t,.75)+.025;},tent,{rs:16});g.add(st.mesh);st.bones.forEach(function(b,k){R.reg('tb'+i+'_'+k,b);});R.glow(st.bones[7],0x5affd8,.55,0,0,0,.8);}
 LR.forEach(function(e,ii){var n=e[0],s=e[1];var g=R.J(core,'arm'+n,s*.55,-1.6,.6);g.rotation.y=s*.25;var st=skinTube(5.2,9,function(t){return .2*pow(1-t,.6)+.03;},tent,{rs:16});g.add(st.mesh);st.bones.forEach(function(b,k){R.reg('ab'+n+k,b);});R.glow(st.bones[9],0x7aff9a,.9,0,0,0,.9);});
 function waves(p,t,a,sp){for(var i=0;i<N;i++)for(var k=1;k<=7;k++)A(p,'tb'+i+'_'+k,a*.12*sin(t*sp-k*.75+i),0,a*.1*cos(t*sp*.8-k*.6+i*1.7));}
 function arms(p,t,a){LR.forEach(function(e,j){for(var k=1;k<=9;k++)A(p,'ab'+e[0]+k,a*.1*sin(t*1.6-k*.6+j*2),0,a*.08*cos(t*1.3-k*.5+j));});}
 var c={
  idle:{d:4,loop:1,f:function(p,t){var b=sin(t*1.25);A(p,'core',0,.15*sin(t*.4),0,0,.18*b,0);A(p,'cap',0,0,0,0,.05*b,0,.03*sin(t*2.5));waves(p,t,1,1.8);arms(p,t,1);A(p,'$g',.3*sin(t*2.5));}},
  walk:{d:2.4,loop:1,f:function(p,t){var w=t/2.4*TAU;A(p,'core',.18,0,.06*sin(w),0,.22*sin(w*2),0);A(p,'cap',0,0,0,0,0,0,.04*sin(w*2));waves(p,t,1.6,3);for(var i=0;i<N;i++)A(p,'tb'+i+'_1',.25*cos(i/N*TAU+.3));arms(p,t,1.4);A(p,'$g',.2*sin(w*2));}},
  attack:{d:1.8,f:function(p,t,u){var wd=sm(0,.35,u)*(1-sm(.38,.5,u)),hit=sm(.4,.52,u)*(1-sm(.75,1,u));A(p,'core',-.15*wd+.25*hit,0,0,0,.3*wd-.2*hit,-.3*wd+.4*hit);waves(p,t,1,2.5);
   LR.forEach(function(e,j){for(var k=1;k<=9;k++){var del=sm(.4+k*.012,.5+k*.012,u);A(p,'ab'+e[0]+k,.32*wd*(1-del)-(.42*del)*(1-sm(.75,1,u)),0,e[1]*.04*k*wd);}});A(p,'$g',.5*wd+1.4*hit);},
   ev:[[.52,'shock',{at:'abR9',r:1.2,color:0x7aff9a}],[.52,'burst',{at:'abL9',n:70,color:0x9affb0}],[.52,'shake',{a:.22}]]},
  special:{d:3.2,f:function(p,t,u){var con=env(u,0,.25,.3,.42),ex=sm(.38,.48,u)*(1-sm(.75,1,u));A(p,'cap',0,0,0,0,-.2*con+.25*ex,0,-.16*con+.24*ex);A(p,'core',0,t*.5*ex,0,0,.4*ex);waves(p,t,1+2*ex,4);for(var i=0;i<N;i++)A(p,'tb'+i+'_1',-.45*ex+.2*con);arms(p,t,1+ex);A(p,'$g',2.2*ex-.3*con);},
   ev:[[.44,'burst',{at:'cap',n:220,color:0x6affd0,spd:6,up:6,grav:-1,size:1.4,life:2.6}],[.44,'shock',{at:'core',r:2.2,color:0x6affd0}],[.44,'flash',{color:0x5affd8,a:2}],[.44,'shake',{a:.18,d:.8}]]},
  death:{d:3.6,f:function(p,t,u){var f=sm(.1,.8,u);A(p,'core',.35*f,0,.2*f,0,-3.4*f,0);A(p,'cap',.25*f,0,-.15*f,0,0,0,-.1*f);waves(p,t*(1-f),1-f,1);for(var i=0;i<N;i++)for(var k=1;k<=7;k++)A(p,'tb'+i+'_'+k,-.12*f*(k%2?1:-1));A(p,'$g',-1.05*f);},
   ev:[[.75,'shock',{at:'core',r:1.4,dust:1,color:0x6affd0}],[.75,'burst',{at:'cap',n:90,color:0x8affd8,up:3,grav:-.5,life:2.5}]]}
 };
 return {theme:'hollow',h:6.1,r:3.2,clips:c};};

/* ---------- 5 MAIN · IGNIVAR (Molten Caldera) ---------- */
B.ignivar=function(R){var base=R.J(R.root,'base');
 var lava=mat(0x200804,{r:.5,e:0xff5a10,em:'crack',ei:2.6,rep:[2,2]}),pool=mat(0x401004,{r:.35,e:0xff7a20,ei:2.2,b:'skin',bs:1,fx:'lava'}),rock=mat(0x2a2220,{r:.75,b:'rock',bs:3,rep:[3,6],e:0xff4a0a,em:'crack',ei:2.4,erep:[3,6]}),
  horn=mat(0x1a1412,{r:.4,cc:.6,b:'bark',bs:1}),tooth=mat(0xf0e0c8,{r:.35}),eye=emat(0xffd040,5),plate=mat(0x3a2e2a,{r:.55,m:.3,b:'scale',bs:1.5,rep:[2,2]});
 R.add(base,new T.CircleGeometry(2.6,64),pool,0,.04,0,-PI/2);R.add(base,new T.TorusGeometry(2.7,.38,16,64),rock,0,.02,0,PI/2);R.glow(base,0xff6020,6,0,.3,0,.5);
 var holder=R.J(base,'holder',0,-1.4,0);holder.rotation.z=PI;
 var BN=12,LEN=8.5;var st=skinTube(LEN,BN,function(t){return lerp(1.0,.52,t)*(1+.08*sin(t*30))+.0;},rock,{rs:28,hs:96,n:.05});holder.add(st.mesh);st.bones.forEach(function(b,k){R.reg('s'+k,b);});
 var rest=[0,-.12,-.2,-.22,-.18,-.05,.18,.32,.38,.34,.25,.12,0];st.bones.forEach(function(b,k){b.rotation.x=rest[k];});
 for(var k=1;k<BN;k++){var rr=lerp(1.0,.52,k/BN);R.add(st.bones[k],cone(.12+rr*.12,.5+rr*.4,10),horn,0,-.2,-rr*.92,-PI/2-.5,0,0);if(k%2)LR.forEach(function(e){R.add(st.bones[k],cone(.08,.3,8),horn,e[1]*rr*.85,-.3,-rr*.4,-PI/2,0,e[1]*.9);});R.add(st.bones[k],blob(rr*.75,.42,rr*.45,{n:.05,tl:PI*.5}),plate,0,-.4,rr*.62,PI/2+.2,0,0);}
 var hp=R.J(st.bones[BN],'head',0,0,0);hp.rotation.x=PI/2+.25;
 R.add(hp,blob(.78,.58,1.15,{n:.06}),rock,0,.05,.35);R.add(hp,blob(.55,.38,.75,{n:.05}),rock,0,-.05,1.25);R.add(hp,blob(.7,.22,.5,{n:.08,tl:PI*.5}),plate,0,.48,.5);
 var jaw=R.J(hp,'jaw',0,-.3,.4);R.add(jaw,blob(.5,.2,.9,{n:.05}),rock,0,-.1,.55);
 for(var i=0;i<7;i++){var a=(i/6-.5)*1.4;R.add(hp,cone(.05,.22,8),tooth,sin(a)*.42,-.3,1.25+cos(a)*.55-.4,PI,0,0);R.add(jaw,cone(.045,.2,8),tooth,sin(a)*.36,0,.55+cos(a)*.5-.3);}
 LR.forEach(function(e){var s=e[1];R.add(hp,blob(.1,.07,.12,{n:0}),eye,s*.5,.25,.9);R.glow(hp,0xffb030,.7,s*.52,.25,.98,.9);
  R.add(hp,tube([[s*.5,.45,.2],[s*1.0,.75,-.4],[s*1.2,.85,-1.3],[s*1.05,.8,-2.0]],.2,.02),horn);R.add(hp,tube([[s*.6,.1,0],[s*1.2,.05,-.5],[s*1.5,-.15,-1.2]],.13,.015),horn);R.add(hp,tube([[s*.25,.55,.6],[s*.4,1.0,.2],[s*.35,1.25,-.4]],.09,.01),horn);});
 R.glow(jaw,0xff6a20,1.4,0,.15,.6,.7);
 var bs=function(p,fn){for(var k=1;k<=BN;k++)fn(k/BN,k);};
 var c={
  idle:{d:5,loop:1,f:function(p,t){bs(p,function(q,k){A(p,'s'+k,.025*sin(t*.9-k*.35),0,.06*sin(t*1.1-k*.4)*q);});A(p,'head',.08*sin(t*.7),0,.1*sin(t*.5));A(p,'jaw',.08+.06*sin(t*1.8));A(p,'$g',.25*sin(t*1.6));}},
  walk:{d:2.6,loop:1,f:function(p,t){var w=t/2.6*TAU;bs(p,function(q,k){A(p,'s'+k,.04*sin(w*2-k*.5),0,.16*sin(w-k*.55));});A(p,'head',0,0,-.25*sin(w-7.5*.55));A(p,'jaw',.12);A(p,'$g',.15*sin(w*2));}},
  attack:{d:1.9,f:function(p,t,u){var wd=sm(0,.38,u)*(1-sm(.4,.5,u)),hit=sm(.4,.5,u)*(1-sm(.72,1,u));bs(p,function(q,k){A(p,'s'+k,(.12*wd-.2*hit)*(q>.35?1:.2));});A(p,'head',-.2*wd+.35*hit);A(p,'jaw',.7*wd+.2*hit);A(p,'$g',.6*wd+1.6*hit);},
   ev:[[.5,'shock',{at:'head',r:1.4,color:0xff7020}],[.5,'burst',{at:'head',n:120,color:0xffa040,spd:8,up:6}],[.5,'shake',{a:.35}]]},
  special:{d:3.6,f:function(p,t,u){var r=sm(0,.25,u)*(1-sm(.85,1,u)),br=env(u,.3,.36,.78,.86);bs(p,function(q,k){A(p,'s'+k,(.1*r)*(q>.5?1:-.3)-.04*br*sin(t*20-k));});A(p,'head',-.25*r+.25*br,0,.15*sin(t*3)*br);A(p,'jaw',.9*r);A(p,'$b',br);A(p,'$g',1.3*r+.8*br);},
   ev:[[.3,'roar',{at:'head',color:0xff7020}],[.3,'shake',{a:.25,d:2.2}]]},
  death:{d:3.6,f:function(p,t,u){var f=sm(.05,.7,u);bs(p,function(q,k){A(p,'s'+k,.15*f*(k>4?1:.3),0,.05*f);});A(p,'holder',0,0,0,0,-6*sm(.4,1,u),0);A(p,'head',.4*f);A(p,'jaw',.5*f);A(p,'$g',-.9*f);},
   ev:[[.55,'burst',{at:'s0',n:120,color:0xff8a2a,up:7,spd:4}],[.55,'shake',{a:.3,d:1.2}],[.6,'shock',{at:'s0',r:1.5,color:0xff6a1a}]]}
 };
 var mouth=new T.Vector3(),dir=new T.Vector3(),q=new T.Quaternion();
 return {theme:'caldera',h:7.4,r:3,clips:c,tick:function(R,t,p,dt,fx){var b=V(p,'$b');if(b>.05){R.j.jaw.getWorldPosition(mouth);R.j.head.getWorldQuaternion(q);dir.set(0,-.15,1).applyQuaternion(q).normalize();fx.stream(mouth,dir,b,0xff8a2a,dt);}}};};

/* ---------- 6 MAIN · THE HOLLOW CHOIR (Void Sanctum) ---------- */
B.choir=function(R){var base=R.J(R.root,'base');var core=R.J(base,'core',0,3.5,0);
 var obs=mat(0x17121f,{r:.22,m:.4,cc:1,ccr:.08,b:'rock',bs:.6}),robe=mat(0x231a33,{r:.7,b:'fur',bs:2,ds:1,sheen:0x8a5aff}),voidM=mat(0x000000,{r:1}),eye=emat(0xc070ff,5),halo=emat(0xb05aff,3.2),
  porc=mat(0xf1ebe3,{r:.22,cc:1,ccr:.1,ds:1}),tear=emat(0x9a4aff,2.5),rib=mat(0x2a1a46,{r:.5,ds:1,e:0x6a2aff,ei:.35,sheen:0xb08aff});
 R.add(core,blob(.85,1.35,.72,{n:.05}),obs,0,-.1,0);R.add(core,blob(1.0,.4,.8,{n:.08}),obs,0,.85,-.05);
 var hd=R.J(core,'head',0,1.35,.12);R.add(hd,blob(.78,.86,.78,{n:.05,ts:0,tl:PI*.8,ps:PI/2+.65,pl:TAU-1.3}),robe,0,0,0,-.35,0,0);R.add(hd,new T.SphereGeometry(.46,32,24),voidM,0,-.08,.18);
 [[0,.12],[-.17,-.12],[.17,-.12]].forEach(function(q){R.add(hd,new T.SphereGeometry(.055,16,12),eye,q[0],q[1]-.05,.6);R.glow(hd,0xc070ff,.45,q[0],q[1]-.05,.68,.9);});
 var hl=R.J(core,'halo',0,1.4,-.65);for(var i=0;i<3;i++)R.add(hl,new T.TorusGeometry(1.75,.06,10,80,1.7),halo,0,0,0,0,0,i*TAU/3);R.add(hl,new T.TorusGeometry(1.95,.02,6,96),halo);R.glow(hl,0xb05aff,4.5,0,0,0,.35);
 var mk=R.J(core,'masks',0,.6,0);for(i=0;i<6;i++){var a=i/6*TAU,g=R.J(mk,'mk'+i,sin(a)*2.4,0,cos(a)*2.4);g.rotation.y=a;var mm=R.J(g,'mf'+i);R.add(mm,blob(.36,.48,.22,{n:.01,ps:PI,pl:PI}),porc,0,0,0,0,PI,0);R.add(mm,new T.SphereGeometry(.07,16,12),voidM,-.13,.08,.2);R.add(mm,new T.SphereGeometry(.07,16,12),voidM,.13,.08,.2);R.add(mm,new T.BoxGeometry(.18,.02,.02),voidM,0,-.22,.2);R.add(mm,tube([[.13,.02,.21],[.15,-.15,.2],[.12,-.35,.18]],.012,.006),tear);R.add(mm,tube([[-.13,.02,.21],[-.15,-.15,.2],[-.12,-.35,.18]],.012,.006),tear);}
 [['0',.72,.75,1.75],['1',.6,.1,1.55]].forEach(function(q){LR.forEach(function(e){var n=e[0]+q[0],s=e[1];var sh=R.J(core,'sh'+n,s*q[1],q[2],0);var ua=R.J(sh,'ua'+n);ua.rotation.z=s*(q[0]==='0'?.55:.3);var fa=R.J(ua,'fa'+n,0,-q[3],0);fa.rotation.x=-.5;var hd2=R.J(fa,'hd'+n,0,-q[3],0);
  R.add(sh,blob(.22,.2,.22),obs);R.add(ua,limb(.13,.1,q[3]),obs);R.add(fa,limb(.1,.075,q[3]),obs);R.add(hd2,blob(.12,.1,.08),obs);for(var f=-1;f<=1;f++)R.add(hd2,tube([[f*.06,0,0],[f*.12,-.35,.08],[f*.1,-.7,.25]],.04,.005),obs);R.glow(hd2,0xb05aff,.5,0,-.6,.2,.6);});});
 for(i=0;i<11;i++){var a2=i/11*TAU,g2=R.J(core,'rb'+i,sin(a2)*.55,-1.1,cos(a2)*.45);g2.rotation.y=a2;var st=skinTube(2.6+h3(i,1,1)*1.2,6,function(t){return .26*(1-t*.75);},rib,{rs:10,flat:.25,n:.15});g2.add(st.mesh);st.bones.forEach(function(b,k){R.reg('r'+i+'_'+k,b);});}
 for(i=0;i<7;i++){var a3=i/7*TAU;R.add(core,crystal(.1,.5),obs,sin(a3)*1.6,-.9+h3(i,2,2)*1.6,cos(a3)*1.4,h3(i,3,3),0,h3(i,4,4)-.5);}
 function rbs(p,t,a,sp){for(var i=0;i<11;i++)for(var k=1;k<=6;k++)A(p,'r'+i+'_'+k,a*.13*sin(t*sp-k*.8+i),0,a*.08*cos(t*sp*.7-k*.6+i*2));}
 function arms(p,t,a){LR.forEach(function(e){var s=e[1];['0','1'].forEach(function(q,j){A(p,'ua'+e[0]+q,a*.08*sin(t*1.3+j+s),0,s*a*.06*sin(t*.9+j));A(p,'fa'+e[0]+q,a*-.1*sin(t*1.1+j*2));});});}
 var c={
  idle:{d:5,loop:1,f:function(p,t){A(p,'core',0,0,0,0,.16*sin(t*1.1));rbs(p,t,1,1.8);arms(p,t,1);A(p,'head',.05*sin(t*.6),.12*sin(t*.4));for(var i=0;i<6;i++)A(p,'mk'+i,0,0,0,0,.18*sin(t*1.3+i));A(p,'$g',.3*sin(t*2));}},
  walk:{d:2.6,loop:1,f:function(p,t){var w=t/2.6*TAU;A(p,'core',.14,0,.05*sin(w),0,.2*sin(w*2));rbs(p,t,1.6,3);for(var i=0;i<11;i++)A(p,'r'+i+'_1',.3*cos(i/11*TAU));arms(p,t,1.5);for(i=0;i<6;i++)A(p,'mk'+i,0,0,0,0,.12*sin(t*2+i));}},
  attack:{d:1.9,f:function(p,t,u){rbs(p,t,1.2,2.5);var A1=env(u,.05,.25,.35,.5),B1=env(u,.3,.45,.55,.7);var s1=sm(.25,.35,u)*(1-sm(.6,.9,u)),s2=sm(.45,.55,u)*(1-sm(.7,1,u));
   A(p,'uaL0',-1.6*A1-.4*s1,0,.6*A1-1.2*s1);A(p,'uaR0',-1.6*A1-.4*s1,0,-.6*A1+1.2*s1);A(p,'faL0',-.4*A1);A(p,'faR0',-.4*A1);A(p,'uaL1',-1.2*B1-.6*s2,0,.4*B1-.9*s2);A(p,'uaR1',-1.2*B1-.6*s2,0,-.4*B1+.9*s2);A(p,'core',.25*(s1+s2)*.6,0,0,0,0,.5*(s1+s2)*.5);A(p,'$g',.8*(A1+B1)+1.2*(s1+s2));},
   ev:[[.33,'burst',{at:'hdL0',n:50,color:0xc080ff}],[.33,'burst',{at:'hdR0',n:50,color:0xc080ff}],[.53,'shock',{at:'core',r:1.1,color:0xb46aff}],[.53,'shake',{a:.2}]]},
  special:{d:3.6,f:function(p,t,u){var g=sm(.05,.35,u)*(1-sm(.82,1,u)),bm=env(u,.4,.45,.75,.82);rbs(p,t,1+1.5*g,3.5);arms(p,t,1);LR.forEach(function(e){A(p,'ua'+e[0]+'0',-.6*g,0,e[1]*.9*g);});A(p,'head',-.3*g);A(p,'masks',0,0,0,0,.8*g,0,-.45*g);for(var i=0;i<6;i++)A(p,'mf'+i,0,PI*g*0,0);A(p,'halo',0,0,0,0,.3*g,0,.25*g);A(p,'core',0,0,0,0,.8*g);A(p,'$beam',bm);A(p,'$g',1.6*g+1.5*bm);},
   ev:[[.42,'flash',{color:0xb46aff,a:2.5}],[.42,'shock',{at:'core',r:2.4,color:0xc080ff}],[.5,'shock',{at:'core',r:2.0,color:0x8a4aff}],[.58,'shock',{at:'core',r:1.6,color:0xc080ff}],[.42,'shake',{a:.25,d:1.6}]]},
  death:{d:3.8,f:function(p,t,u){var f=sm(.05,.75,u);rbs(p,t*(1-f),1-f,1);for(var i=0;i<6;i++)A(p,'mk'+i,.8*f*(i%2?1:-1),0,.6*f,0,-(4.1)*sm(.1+i*.05,.45+i*.05,u),0);A(p,'core',.3*f,0,0,0,-2.2*f,0,-.6*sm(.4,.9,u));A(p,'halo',.8*f,0,.4*f,0,-.5*f);arms(p,t,1-f);A(p,'$g',-1.05*f);},
   ev:[[.5,'burst',{at:'core',n:160,color:0xb46aff,spd:6}],[.5,'shock',{at:'core',r:1.8,color:0xb46aff}],[.5,'shake',{a:.25}]]}
 };
 var beam=null;
 return {theme:'void',h:6.2,r:2.8,clips:c,tick:function(R,t,p,dt,fx){R.j.masks.rotation.y=t*.35;R.j.halo.rotation.z=t*.18;for(var i=0;i<6;i++)R.j['mf'+i].rotation.y=0;var b=V(p,'$beam');if(!beam){beam=new T.Mesh(new T.CylinderGeometry(.45,.7,14,24,1,true),new T.MeshBasicMaterial({color:0xc080ff,transparent:true,opacity:0,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide}));beam.rotation.x=PI/2;beam.position.set(0,1.3,7.5);R.j.core.add(beam);}beam.material.opacity=b*.6*(0.8+.2*sin(t*40));beam.scale.set(1+b*.3,b,1+b*.3);beam.visible=b>.01;}};};

/* ---------- FINAL · APEX SOVEREIGN (Celestial Throne) ---------- */
B.sovereign=function(R){var d={hip:5.6,spine:1.1,chest:1.7,neck:.95,neckZ:.15,sh:2.3,shY:1.05,ua:2.55,fa:2.35,hipW:.95,th:2.9,sn:2.7,wf:.38,armOut:.18,hitAt:'stip',roarAt:'head'};biped(R,d);
 var ivory=mat(0xefe9dc,{r:.28,m:.15,cc:1,ccr:.12,b:'skin',bs:.4}),gold=mat(0xe2b24c,{m:1,r:.26,b:'scale',bs:.3,rep:[4,4]}),cape=mat(0x121840,{r:.75,ds:1,e:0xffffff,em:'stars',ei:1.8,rep:[2,3],sheen:0x6a7aff}),capeIn=mat(0x6a1a2a,{r:.6,ds:1,sheen:0xff8a8a}),
  eye=emat(0xbfe8ff,6),sunE=emat(0xffd27a,4),blade=mat(0xdfe8ff,{m:1,r:.12,e:0x8ac8ff,ei:.6}),core=emat(0xd8f0ff,5),feath=mat(0xf6f2ff,{r:.45,b:'feather',bs:1,sheen:0xfff0c8,ds:1}),featG=mat(0xe8c470,{r:.3,m:.6,b:'feather',bs:.6,ds:1,e:0xffc860,ei:.25}),orbM=mat(0x0a1030,{r:.05,cc:1,e:0xffffff,em:'stars',ei:2.4});
 R.add('hips',blob(1.5,1.0,1.1),gold,0,.1,0);for(var i=0;i<9;i++){var a=(i/9)*TAU;var pl=R.add('hips',blob(.55,1.15,.12,{n:.01}),i%2?ivory:gold,sin(a)*1.35,-.75,cos(a)*1.05,0,a,0);pl.rotation.set(-.18*cos(a),a,.18*sin(a),'YXZ');}
 R.add('spine',blob(1.25,1.0,.95),gold,0,.45,0);for(i=0;i<4;i++)R.add('spine',new T.TorusGeometry(1.2-.03*i,.07,10,48),ivory,0,.05+i*.25,0,PI/2);
 R.add('chest',blob(1.95,1.55,1.25,{n:.015}),ivory,0,.55,0);R.add('chest',blob(1.4,1.0,.4,{n:.01}),gold,0,.55,.95);R.add('chest',new T.TorusGeometry(.5,.08,12,48),gold,0,.75,1.33);R.add('chest',new T.SphereGeometry(.3,32,24),sunE,0,.75,1.32);R.glow('chest',0xffd27a,2.4,0,.75,1.5,.7);
 for(i=0;i<10;i++){var a2=i/10*TAU;R.add('chest',cone(.06,.55,8),gold,sin(a2)*.65,.75+cos(a2)*.65,1.28,PI/2,0,0).rotation.set(0,0,-a2);}
 LR.forEach(function(e){var n=e[0],s=e[1];var sh=R.j['sh'+n];R.add(sh,blob(1.05,.75,1.05,{n:.01,tl:PI*.55}),ivory,0,.2,0);R.add(sh,blob(.95,.6,.95,{n:.01,tl:PI*.55}),gold,s*.15,-.15,0,0,0,s*.35);R.add(sh,blob(.85,.5,.85,{n:.01,tl:PI*.55}),ivory,s*.35,-.45,0,0,0,s*.6);
  for(var k=0;k<3;k++)R.add(sh,cone(.12,1.2-.25*k,10),gold,s*(-.2+.35*k),.7,-.1,-.2,0,-s*(.25+.2*k));
  R.add('ua'+n,limb(.55,.48,d.ua,{bulge:.08}),ivory);R.add('fa'+n,new T.SphereGeometry(.55,32,24),gold);R.add('fa'+n,limb(.5,.58,d.fa,{bulge:.05}),gold);R.add('fa'+n,limb(.62,.66,1.1),ivory,0,-1.1,0);R.add('hd'+n,blob(.55,.6,.45),gold,0,-.35,.05);
  R.add('th'+n,limb(.78,.62,d.th,{bulge:.06}),ivory);R.add('sn'+n,new T.SphereGeometry(.62,32,24),gold);R.add('sn'+n,limb(.6,.5,d.sn),ivory);R.add('sn'+n,blob(.68,.9,.5,{tl:PI*.6}),gold,0,-.3,.25,-.3);R.add('ft'+n,blob(.65,.42,1.1),gold,0,.35,.3);});
 var h=R.j.head;R.add('neck',limb(.6,.65,.8),gold,0,.7,0);R.add(h,blob(.82,1.0,.86,{n:.01}),gold,0,.75,0);R.add(h,blob(.7,.85,.4,{n:.005,ps:PI,pl:PI}),ivory,0,.7,.55,0,PI,0);
 LR.forEach(function(e){var s=e[1];R.add(h,new T.BoxGeometry(.3,.06,.06),eye,s*.28,.85,.93,0,0,s*.15);R.glow(h,0xbfe8ff,.9,s*.28,.85,1.0,.9);R.add(h,tube([[s*.75,1.0,-.1],[s*1.2,1.5,-.4],[s*1.35,2.3,-.5]],.16,.02),gold);});
 var crown=R.J(h,'crown',0,2.0,0);for(i=0;i<9;i++){var a3=i/9*TAU;R.add(crown,crystal(.12,.9+.5*(i%2)),gold,sin(a3)*1.0,0,cos(a3)*1.0);}R.add(crown,new T.TorusGeometry(1.0,.05,8,64),sunE,0,.1,0,PI/2);
 var halo=R.J(h,'halo',0,1.1,-1.0);R.add(halo,new T.TorusGeometry(2.4,.09,12,128),sunE);R.add(halo,new T.TorusGeometry(2.8,.03,8,128),sunE);for(i=0;i<16;i++){var a4=i/16*TAU;R.add(halo,new T.BoxGeometry(.06,.8+.6*(i%2),.04),sunE,sin(a4)*3.3,cos(a4)*3.3,0,0,0,-a4);}R.glow(halo,0xffd27a,8,0,0,0,.4);
 LR.forEach(function(e){var n=e[0],s=e[1];[[0,1.4,-.7,.5,6.5],[1,.3,-.75,-.25,4.8]].forEach(function(q){var wn='wg'+n+q[0];var wg=R.J('chest',wn,s*.7,q[1],q[2]);wg.rotation.set(-.1,s*.5,s*q[3]);var wb=R.J(wg,wn+'b',0,0,0);
  for(var f=0;f<9;f++){var ang=-.15+f*.2,L=q[4]*(1-f*.065);var fg=new T.Group();fg.rotation.z=s*(.35+ang);fg.rotation.y=s*f*.03;wb.add(fg);var geo=blob(.35*(1-f*.03),L*.5,.04,{n:0,ws:16,hs:24});var m=new T.Mesh(geo,f%3===0?featG:feath);m.position.set(s*0,L*.5,-.05*f);m.castShadow=true;fg.add(m);}
  for(f=0;f<6;f++){var fg2=new T.Group();fg2.rotation.z=s*(.5+f*.22);wb.add(fg2);var m2=new T.Mesh(blob(.3,q[4]*.25,.05,{n:0,ws:16,hs:20}),featG);m2.position.set(0,q[4]*.25,.08);m2.castShadow=true;fg2.add(m2);}});});
 var cp=R.J('chest','capeR',0,1.25,-1.15);cp.rotation.x=.12;var st=skinTube(8.6,7,function(t){return 1.7+t*1.1;},cape,{rs:24,flat:.12});cp.add(st.mesh);st.mesh.position.z=-.05;st.bones.forEach(function(b,k){R.reg('cp'+k,b);});
 var sw=R.J('hdR','sword',0,-.35,.25);sw.rotation.set(-.4,0,0);R.add(sw,limb(.12,.12,1.4),gold,0,.9,0);R.add(sw,new T.BoxGeometry(1.9,.22,.3),gold,0,-.5,0);R.add(sw,new T.SphereGeometry(.2,24,16),sunE,0,-.5,.18);
 var bl=new T.BoxGeometry(.6,7.6,.12,1,16,1);bl.translate(0,-3.8,0);var bp=bl.attributes.position;for(i=0;i<bp.count;i++){var yy=-bp.getY(i)/7.6;var w=yy>.88?(1-yy)/.12:1;bp.setX(i,bp.getX(i)*(1-.35*yy)*w);bp.setZ(i,bp.getZ(i)*(1-.5*yy));}bl.computeVertexNormals();R.add(sw,bl,blade,0,-.62,0);R.add(sw,new T.BoxGeometry(.08,6.6,.14),core,0,-4.1,0);R.reg('stip',R.J(sw,null,0,-7.6,0));R.glow(sw,0x9fd8ff,3,0,-4,0,.35);
 var orb=R.J('hdL','orb',0,-.6,.5);R.add(orb,new T.SphereGeometry(.62,48,32),orbM);R.add(orb,new T.TorusGeometry(.85,.04,8,64),gold,0,0,0,PI/2.4);R.glow(orb,0xbfd8ff,2.4,0,0,0,.6);
 var c=bipedClips(d);
 function capeW(p,t,a){for(var k=1;k<=7;k++)A(p,'cp'+k,a*.04*sin(t*1.3-k*.6),0,a*.03*sin(t*.9-k*.5));}
 function wings(p,t,o,fl){LR.forEach(function(e){var s=e[1];A(p,'wg'+e[0]+'0',.05*sin(t*1.2),-s*.35*o,s*(.12*sin(t*1.2)*(1-o)+.75*o+.25*fl*sin(t*6)));A(p,'wg'+e[0]+'1',.05*sin(t*1.2+.4),-s*.25*o,s*(.1*sin(t*1.2+.3)+.55*o));A(p,'wg'+e[0]+'0b',0,0,s*.2*o);});}
 var i0=c.idle.f;c.idle.f=function(p,t){i0(p,t);capeW(p,t,1);wings(p,t,0,0);};
 var w0=c.walk.f;c.walk.f=function(p,t){w0(p,t);capeW(p,t*2,1.8);wings(p,t,.05,0);};
 var a0=c.attack.f;c.attack.f=function(p,t,u){a0(p,t,u);capeW(p,t*2,2);var hit=sm(.4,.5,u)*(1-sm(.72,1,u));wings(p,t,.3*hit+.2*sm(0,.3,u)*(1-sm(.4,.5,u)),0);A(p,'uaL',-1.0*hit);};
 c.special={d:3.8,f:function(p,t,u){var up=sm(.05,.35,u)*(1-sm(.75,.92,u)),cast=env(u,.3,.42,.6,.8),land=env(u,.8,.88,.9,1);capeW(p,t*2,2.5);wings(p,t,up,up);
  A(p,'base',0,0,0,0,3.2*up,0);LR.forEach(function(e){var n=e[0],s=e[1];A(p,'ua'+n,-2.3*cast-.3*up,0,s*.5*up);A(p,'fa'+n,-.3*cast);A(p,'th'+n,-.35*up);A(p,'sn'+n,.7*up+.6*land);A(p,'ft'+n,.25*up-.3*land);});A(p,'hips',0,0,0,0,-.8*land);A(p,'chest',-.25*cast+.2*land);A(p,'head',-.3*cast);A(p,'$g',1.4*up+1.6*cast);},
  ev:[[.42,'flash',{color:0xfff0c0,a:3.5}],[.42,'burst',{at:'head',n:220,color:0xfff2c0,spd:14,size:1.6}],[.42,'shock',{at:'head',r:3,color:0xffe08a}],[.88,'shock',{at:'base',r:3.4,color:0xffe08a}],[.88,'shake',{a:.5,d:1.2}],[.88,'burst',{at:'base',n:140,color:0xfff2c0,spd:10,up:4}]]};
 c.enrage={d:3.4,f:function(p,t,u){var r=sm(.05,.3,u)*(1-sm(.85,1,u)),sh=sin(t*38)*.02*r;i0(p,t);capeW(p,t*3,3);wings(p,t,r,r);A(p,'chest',-.3*r+sh);A(p,'head',-.4*r+sh);LR.forEach(function(e){var n=e[0],s=e[1];A(p,'ua'+n,-.6*r,0,s*1.1*r);A(p,'fa'+n,-1.1*r);});A(p,'$e',r);A(p,'$g',2.2*r);},
  ev:[[.25,'roar',{at:'head',color:0xff5a3a}],[.25,'flash',{color:0xff6a4a,a:3}],[.25,'shake',{a:.35,d:2}]]};
 var d0=c.death.f;c.death.f=function(p,t,u){d0(p,t,u);var f=sm(.3,.68,u);wings(p,t*(1-f),-.2*f,0);capeW(p,t,1-f);A(p,'halo',.3*f,0,.4*f,0,-.6*f);};
 var cA=new T.Color(0xffd27a),cE=new T.Color(0xff4a2a),tmp=new T.Color();
 return {theme:'throne',h:15.5,r:6,clips:c,final:1,tick:function(R,t,p){R.j.crown.rotation.y=t*.3;R.j.halo.rotation.z=t*.08;var e=clamp(V(p,'$e'),0,1);tmp.copy(cA).lerp(cE,e);sunE.emissive.copy(tmp);eye.emissive.set(0xbfe8ff).lerp(cE,e);}};};

/* ---------- MINI 1 · BRIAR TUSK (Meadows) ---------- */
B.briartusk=function(R){var d={H:1.15,L:1.9,w:.42,ny:.25,nz:.45,hy:.0,hz:.42,jy:-.18,jz:.2,ul:.5,ll:.48,ly:-.17,wf:.95,br:.7,bite:1};quad(R,d);
 var hair=mat(0x4a3022,{r:.95,b:'fur',bs:4,rep:[4,4],sheen:0x9a6a4a}),hairD=mat(0x2a1a14,{r:.95,b:'fur',bs:5,rep:[5,5]}),vine=mat(0x3c5a22,{r:.7,b:'bark',bs:1.5}),thorn=mat(0xe2d6b8,{r:.4}),ivory=mat(0xf2e8d2,{r:.3,cc:.6}),eye=emat(0xff3a2a,5),petal=mat(0xff86c0,{r:.5,e:0xff4a9a,ei:1.1}),hoof=mat(0x2a2622,{r:.5,cc:.5}),snout=mat(0x8a5a4a,{r:.6,b:'skin',bs:1});
 R.add('body',blob(.78,.75,1.15,{n:.08}),hair,0,0,0);R.add('chest',blob(.72,.82,.65,{n:.08}),hair,0,.1,.05);R.add('pelvis',blob(.62,.66,.6,{n:.06}),hair,0,0,-.05);
 R.add('body',blob(.35,.38,1.25,{n:.25,f:4}),hairD,0,.6,.15);for(var i=0;i<16;i++){var z=-.9+i*.13;R.add('body',cone(.04,.32+.15*sin(i),6),hairD,(h3(i,1,1)-.5)*.2,.8+.15*cos(z*1.5),z,-.35,0,(h3(i,2,1)-.5)*.5);}
 [0,1,2].forEach(function(k){var pts=[];for(var j=0;j<=10;j++){var a=j/10*TAU*1.1+k*2,zz=-.8+k*.6+j*.03;pts.push([cos(a)*.82,sin(a)*.77,zz]);}R.add('body',tube(pts,.05,.05,{ts:80,rs:8}),vine);for(j=0;j<10;j++){var a2=j/10*TAU*1.1+k*2+.3;R.add('body',cone(.03,.14,6),thorn,cos(a2)*.86,sin(a2)*.81,-.8+k*.6+j*.03,0,0,a2-PI/2);}});
 R.add('body',blob(.12,.08,.12),petal,.3,.72,-.4);R.add('body',blob(.1,.07,.1),petal,-.25,.7,.3);R.glow('body',0xff6ab0,.5,.3,.8,-.4,.6);
 var h=R.j.head;R.add(h,blob(.46,.42,.55,{n:.06}),hair,0,0,.15);R.add(h,limb(.25,.28,.4),snout,0,-.05,.55,-PI/2);R.add(h,new T.CylinderGeometry(.27,.27,.06,32),snout,0,-.05,.97,PI/2);
 LR.forEach(function(e){var s=e[1];R.add(h,blob(.05,.05,.05,{n:0}),eye,s*.25,.16,.55);R.glow(h,0xff3a2a,.35,s*.26,.16,.6,.9);R.add(h,tube([[s*.18,-.15,.75],[s*.34,-.05,.95],[s*.38,.25,1.02],[s*.28,.42,.92]],.07,.015),ivory);R.add(h,cone(.12,.3,12),hair,s*.3,.38,.0,-.3,0,-s*.5);});
 R.add('jaw',blob(.3,.1,.4),hair,0,-.02,.25);
 ['FL','FR','HL','HR'].forEach(function(n){R.add('u'+n,limb(.2,.14,d.ul,{bulge:.15}),hair);R.add('l'+n,limb(.12,.1,d.ll),hairD);R.add('f'+n,blob(.12,.1,.15),hoof,0,.08,.04);});
 var t0=R.J('pelvis','t0',0,.25,-.55);R.add(t0,tube([[0,0,0],[0,-.1,-.2],[.05,-.3,-.25]],.04,.015),hairD);
 var c=quadClips(d);c.special.ev=[[.3,'roar',{at:'head',color:0x9aff6a}],[.6,'burst',{at:'body',n:120,color:0xa8e070,spd:8}],[.6,'shock',{at:'body',r:1.4,color:0x9aff6a}],[.6,'shake',{a:.25}]];
 var sp0=c.special.f;c.special.f=function(p,t,u){sp0(p,t,u);var imp=env(u,.56,.6,.66,1);A(p,'body',0,0,0,0,0,0,.12*imp);};
 return {theme:'meadows',h:2.5,r:1.4,clips:c};};

/* ---------- MINI 2 · DUNE REAPER (Dunes) ---------- */
B.dunereaper=function(R){var base=R.J(R.root,'base');var body=R.J(base,'body',0,1.25,0);var tho=R.J(body,'tho',0,.1,.55);tho.rotation.x=.45;var head=R.J(tho,'head',0,1.4,.05);head.rotation.x=-.2;
 var chit=mat(0xc8a666,{r:.42,cc:.7,b:'scale',bs:.6,rep:[4,4]}),dark=mat(0x5a4426,{r:.45,cc:.5}),pale=mat(0xe8d6a8,{r:.5}),eye=emat(0xffa52a,3.2),blade=mat(0xf0e6cc,{r:.25,cc:1,m:.2}),wing=mat(0xe8d8b0,{r:.3,op:.45,ds:1,irid:1});
 for(var i=0;i<6;i++){var r=.5-i*.05;R.add(body,blob(r*1.05,r*.85,.32,{n:.02}),i%2?chit:pale,0,.02+i*.02,-.15-i*.27);}R.add(body,blob(.55,.42,.7),chit,0,.06,.2);
 LR.forEach(function(e){var n=e[0],s=e[1];var wg=R.J(body,'wg'+n,s*.12,.38,0);R.add(wg,blob(.42,.04,1.25,{n:0}),wing,s*.18,0,-.75,0,s*.08,0);});
 R.add(tho,limb(.2,.26,1.35,{bulge:.1}),chit,0,0,0,PI);
 R.add(head,blob(.32,.34,.26,{n:.02}),chit,0,0,0);R.add(head,blob(.22,.15,.2),pale,0,-.25,.1);
 LR.forEach(function(e){var n=e[0],s=e[1];R.add(head,blob(.17,.21,.17,{n:0}),eye,s*.32,.08,.02);R.glow(head,0xffa52a,.6,s*.36,.08,.1,.6);R.add(head,tube([[s*.08,.3,.12],[s*.25,.75,.35],[s*.5,1.1,.2]],.018,.005),dark);R.add(head,blob(.05,.08,.05),dark,s*.07,-.37,.18);});
 [0,1].forEach(function(){});
 LR.forEach(function(e){var n=e[0],s=e[1];var sh=R.J(tho,'sh'+n,s*.25,1.1,.1);var ua=R.J(sh,'ua'+n);ua.rotation.set(-1.0,0,s*.12);var fa=R.J(ua,'fa'+n,0,-.95,0);fa.rotation.x=2.45;
  R.add(ua,limb(.12,.1,.95,{flat:.7}),chit);for(var k=0;k<5;k++)R.add(ua,cone(.03,.14,6),dark,0,-.25-k*.14,.09,PI/2+.4,0,0);
  R.add(fa,limb(.1,.06,.55),chit);R.add(fa,tube([[0,-.5,0],[0,-.9,.05],[0,-1.35,.3],[0,-1.55,.65]],.09,.01,{flat:1}),blade).scale.x=.35;R.reg('bt'+n,R.J(fa,null,0,-1.5,.6));});
 R.j.btL=R.j.faL.children[R.j.faL.children.length-1];R.j.btR=R.j.faR.children[R.j.faR.children.length-1];
 [[1,.12,.15,.15,-.05],[2,.12,-.25,.75,-.05]].forEach(function(q){LR.forEach(function(e){var n=e[0],s=e[1];var m=new T.Group();m.position.set(s*q[1],-.1,q[2]);m.scale.x=s;body.add(m);var c=R.J(m,'c'+q[0]+n);c.rotation.y=q[3];var fe=R.J(c,'fe'+q[0]+n);fe.rotation.z=.75;var ti=R.J(fe,'ti'+q[0]+n,1.0,0,0);ti.rotation.z=-1.95;legSeg(R,fe,1.0,.07,.05,chit);legSeg(R,ti,1.55,.05,.02,chit);});});
 var tri=[[1,'L',0],[2,'R',0],[1,'R',PI],[2,'L',PI]];
 function gait(p,w,a){tri.forEach(function(e){var c=e[0]+e[1];A(p,'c'+c,a*.3*cos(w+e[2]));A(p,'fe'+c,0,0,a*.3*max(0,sin(w+e[2])));});}
 var c={
  idle:{d:4,loop:1,f:function(p,t){var b=sin(t*1.4);A(p,'body',0,0,0,.05*sin(t*.9),.02*b);A(p,'tho',.03*b,.06*sin(t*.9));A(p,'head',.05*sin(t*.7),.25*sin(t*.35),.1*sin(t*.5));LR.forEach(function(e){A(p,'ua'+e[0],.04*b);});A(p,'$g',.2*b);}},
  walk:{d:.9,loop:1,f:function(p,t){var w=t/.9*TAU;gait(p,w,1);A(p,'body',0,.03*sin(w),0,0,.03*abs(sin(w)));A(p,'tho',.05*sin(2*w));A(p,'head',0,-.06*sin(w));}},
  attack:{d:1.4,f:function(p,t,u){var wd=sm(0,.35,u)*(1-sm(.38,.46,u)),hit=sm(.38,.48,u)*(1-sm(.7,1,u));A(p,'tho',-.35*wd+.45*hit);A(p,'base',0,0,0,0,0,-.2*wd+.6*hit);LR.forEach(function(e){var n=e[0],s=e[1];A(p,'ua'+n,-1.2*wd+.6*hit,0,s*.3*wd);A(p,'fa'+n,-1.4*wd-.9*hit);});A(p,'$g',1.1*hit);},
   ev:[[.47,'shock',{at:'btR',r:.8,color:0xffd090}],[.47,'burst',{at:'btL',n:60,color:0xf6d6a0}],[.47,'shake',{a:.18}]]},
  special:{d:2.6,f:function(p,t,u){var cr=sm(0,.25,u)*(1-sm(.75,1,u)),fl=env(u,.3,.38,.6,.8);A(p,'body',0,0,0,0,-.45*cr+.25*fl);A(p,'tho',.25*cr-.4*fl);LR.forEach(function(e){var n=e[0],s=e[1];A(p,'wg'+n,0,s*.6*fl,s*.9*fl+s*.15*sin(t*35)*fl);A(p,'ua'+n,-.6*fl,0,s*.5*fl);A(p,'fa'+n,-.6*fl);});[1,2].forEach(function(i){LR.forEach(function(e){A(p,'fe'+i+e[0],0,0,-.3*cr);A(p,'ti'+i+e[0],0,0,.2*cr);});});A(p,'head',-.3*fl);A(p,'$g',1.5*fl);},
   ev:[[.36,'burst',{at:'base',n:200,color:0xe8c890,spd:7,up:3,size:1.6,life:2}],[.36,'shock',{at:'base',r:1.6,color:0xffd090}],[.36,'shake',{a:.2,d:1}]]},
  death:{d:3,f:function(p,t,u){var k=sm(0,.25,u),f=sm(.2,.65,u);A(p,'base',0,0,1.45*f*f,0,-.5*f,0);A(p,'tho',.5*k);LR.forEach(function(e){A(p,'ua'+e[0],.6*k);A(p,'fa'+e[0],.4*k);});[1,2].forEach(function(i){LR.forEach(function(e){A(p,'fe'+i+e[0],0,0,.6*k);A(p,'ti'+i+e[0],0,0,-.7*k-.2*sin(t*12+i)*(1-f));});});A(p,'$g',-1.05*f);},
   ev:[[.6,'shock',{at:'body',r:.9,dust:1}],[.6,'shake',{a:.15}]]}
 };
 return {theme:'dunes',h:3.1,r:1.6,clips:c};};

/* ---------- MINI 3 · RIMEFANG (Peaks) ---------- */
B.rimefang=function(R){var d={H:1.2,L:1.85,w:.36,ny:.38,nz:.42,hy:.1,hz:.42,jy:-.12,jz:.25,ul:.55,ll:.5,ly:-.15,wf:1.0,br:.65,bite:1};quad(R,d);
 var fur=mat(0xe4edf5,{r:.95,b:'fur',bs:5,rep:[5,5],sheen:0xc8e8ff}),furB=mat(0x8aa4c0,{r:.95,b:'fur',bs:5,rep:[5,5],sheen:0xa8d0ff}),ice=mat(0xa8ecff,{r:.06,op:.85,dw:1,cc:1,e:0x3ab8ff,ei:.9,flat:1}),eye=emat(0x6af0ff,5),nose=mat(0x1a1c22,{r:.3,cc:1}),tooth=mat(0xf4f4f8,{r:.3});
 R.add('chest',blob(.62,.78,.72,{n:.12,f:3}),fur,0,.08,0);R.add('body',blob(.52,.55,.95,{n:.1,f:3}),furB,0,0,0);R.add('pelvis',blob(.48,.55,.55,{n:.1,f:3}),furB,0,0,-.05);R.add('chest',blob(.68,.65,.6,{n:.25,f:3}),fur,0,.32,.15);
 for(var i=0;i<8;i++){var z=.6-i*.2;R.add('body',crystal(.07+.03*(i<3?1:0),.55+.35*(i<3?1:.4)*(1-i/9)),ice,0,.5+(i<3?.15:0),z,-.4,0,(i%2?.18:-.18));}
 var h=R.j.head;R.add(h,blob(.38,.34,.42,{n:.08,f:3}),fur,0,0,.05);R.add(h,blob(.17,.15,.38,{n:.05}),fur,0,-.06,.45);R.add(h,blob(.07,.05,.06,{n:0}),nose,0,0,.82);
 LR.forEach(function(e){var s=e[1];R.add(h,blob(.05,.04,.04,{n:0}),eye,s*.17,.1,.38);R.glow(h,0x6af0ff,.35,s*.18,.1,.42,.9);R.add(h,cone(.1,.32,10),furB,s*.2,.25,-.05,-.2,0,-s*.25);R.add(h,crystal(.04,.28),ice,s*.15,.3,-.15,-.6,0,-s*.4);R.add(h,cone(.025,.12,8),tooth,s*.08,-.14,.72,PI,0,0);});
 R.add('jaw',blob(.15,.06,.32),furB,0,-.03,.22);LR.forEach(function(e){R.add('jaw',cone(.02,.09,8),tooth,e[1]*.07,0,.42);});
 ['FL','FR','HL','HR'].forEach(function(n){R.add('u'+n,limb(.17,.11,d.ul,{bulge:.15}),fur);R.add('l'+n,limb(.09,.075,d.ll),fur);R.add('f'+n,blob(.11,.07,.15),fur,0,.05,.05);for(var k=-1;k<=1;k++)R.add('f'+n,cone(.015,.08,6),ice,k*.05,.02,.19,PI/2,0,0);});
 var tg=R.J('pelvis','tailR',0,.25,-.45);tg.rotation.x=-2.1;var st=skinTube(1.2,5,function(t){return .16*(1-t*.7)*(1+.3*sin(t*PI));},fur,{rs:14,n:.2});tg.add(st.mesh);st.bones.forEach(function(b,k){R.reg('t'+k,b);});
 var c=quadClips(d);c.attack.d=1.4;
 var a0=c.attack.f;c.attack.f=function(p,t,u){a0(p,t,u);var l=sm(.38,.5,u)*(1-sm(.7,1,u));A(p,'base',0,0,0,0,.4*env(u,.38,.45,.5,.6));A(p,'jaw',.55*env(u,.3,.42,.48,.55));};
 c.special={d:2.6,f:function(p,t,u){var r=sm(.05,.28,u)*(1-sm(.8,1,u));A(p,'body',-.2*r,0,0,0,-.06*r);LR.forEach(function(e){A(p,'uH'+e[0],.2*r);});A(p,'neck',-.7*r);A(p,'head',-.5*r+.03*sin(t*30)*r);A(p,'jaw',.6*r);tailWave(p,t,.3,2);A(p,'$g',1.5*r);},
  ev:[[.3,'roar',{at:'head',color:0x8ae8ff}],[.3,'burst',{at:'head',n:120,color:0xdff8ff,spd:6,up:2}],[.3,'shake',{a:.15,d:1.2}]]};
 return {theme:'peaks',h:2.5,r:1.4,clips:c};};

/* ---------- MINI 4 · GLOWCAP BRUTE (Hollow) ---------- */
B.glowcap=function(R){var d={hip:1.25,spine:.45,chest:.6,neck:.25,neckZ:.35,sh:.82,shY:.35,ua:1.0,fa:1.0,hipW:.38,th:.65,sn:.6,wf:.7,armOut:.28,two:1,hitAt:'hdR',roarAt:'head'};biped(R,d);R.j.chest.rotation.x=.38;R.j.head.rotation.x=-.3;
 var flesh=mat(0xe6dac0,{r:.6,b:'skin',bs:2.5,rep:[2,2],sheen:0xfff0d8}),cap=mat(0xd04a26,{r:.38,cc:.7,b:'skin',bs:1.2}),gill=mat(0xf0d8a8,{r:.6,b:'gills',bs:2,e:0xd8ff4a,em:'gills',ei:.8,ds:1}),spot=mat(0x3a4a0a,{r:.4,e:0xc8ff3a,ei:1.2}),shelf=mat(0x7a5432,{r:.7,b:'bark',bs:1.5}),shelfE=emat(0x4affc0,2.2),eye=emat(0xd8ff5a,5),root=mat(0x5a4632,{r:.85,b:'bark',bs:2});
 R.add('hips',blob(.55,.45,.48),flesh);R.add('spine',blob(.62,.6,.55,{n:.06}),flesh,0,.25,0);R.add('chest',blob(.88,.72,.68,{n:.06}),flesh,0,.3,0);
 LR.forEach(function(e){var n=e[0],s=e[1];R.add('sh'+n,blob(.4,.36,.4),flesh);R.add('ua'+n,limb(.3,.26,d.ua,{bulge:.15}),flesh);R.add('fa'+n,limb(.3,.4,d.fa,{bulge:.1}),flesh);R.add('hd'+n,blob(.42,.38,.4,{n:.1}),flesh,0,-.2,0);
  R.add('th'+n,limb(.3,.26,d.th),flesh);R.add('sn'+n,limb(.26,.3,d.sn),root);R.add('ft'+n,blob(.32,.18,.4,{n:.15}),root,0,.12,.1);for(var k=0;k<3;k++){var a=(k-1)*.7;R.add('ft'+n,tube([[0,.1,0],[sin(a)*.4,.02,cos(a)*.45+.1],[sin(a)*.75,0,cos(a)*.7+.15]],.07,.015),root);}});
 [[.55,.55,-.45,.4],[-.5,.75,-.5,-.3],[.2,.9,-.6,.1]].forEach(function(q,i){var g=R.J('chest',null,q[0],q[1],q[2]);g.rotation.set(-.5,q[3],0);R.add(g,blob(.36,.07,.3,{n:.15,tl:PI*.5}),shelf);R.add(g,new T.TorusGeometry(.34,.02,6,32,PI),shelfE,0,.0,0,PI/2,0,0);});
 for(var i=0;i<6;i++){var x=(h3(i,1,1)-.5)*1.2,y=.3+h3(i,2,1)*.6;var g=R.J('chest',null,x,y,-.55);g.rotation.x=-.8;R.add(g,limb(.03,.04,.18),flesh,0,.18,0);R.add(g,blob(.08,.05,.08,{tl:PI*.5}),shelfE,0,.18,0);}
 var h=R.j.head;R.add(h,blob(.38,.35,.35),flesh,0,.15,.05);LR.forEach(function(e){var s=e[1];R.add(h,blob(.06,.05,.04,{n:0}),eye,s*.15,.18,.36);R.glow(h,0xd8ff5a,.4,s*.15,.18,.42,.8);});R.add(h,blob(.16,.05,.05),mat(0x2a1a10),0,.02,.36);
 var cp=R.J(h,'cap',0,.42,0);var prof=[];for(i=0;i<=20;i++){var t=i/20,a2=t*PI/2;prof.push([1.15*cos(a2)*(1+.05*sin(t*14)),-.1+.75*sin(a2)]);}prof.push([0,.66]);R.add(cp,lathe(prof,80,{n:.05,f:2}),cap);var gp=[];for(i=0;i<=8;i++){t=i/8;gp.push([lerp(1.12,.3,t),-.1-.18*sin(t*PI*.9)]);}R.add(cp,lathe(gp,96),gill);
 for(i=0;i<22;i++){var th=h3(i,7,1)*TAU,tt=.15+h3(i,8,2)*.75,an=tt*PI/2,rr=1.15*cos(an),yy=-.1+.75*sin(an);var s=.06+h3(i,9,3)*.1;var m=R.add(cp,blob(s,s*.45,s,{n:.1}),spot,cos(th)*rr,yy,sin(th)*rr);m.lookAt(cos(th)*rr*3,yy*3+.5,sin(th)*rr*3);m.rotateX(PI/2);}
 R.glow(cp,0xd8ff5a,1.6,0,-.25,0,.35);
 var c=bipedClips(d);c.special.ev=[[.3,'burst',{at:'cap',n:220,color:0xc8ff5a,spd:3,up:2.5,grav:-.6,size:2.2,life:2.8}],[.3,'shock',{at:'base',r:1.4,color:0xc8ff5a}],[.3,'shake',{a:.15,d:1}]];
 var s0=c.special.f;c.special.f=function(p,t,u,r){s0(p,t,u);var rr=sm(.14,.3,u)*(1-sm(.8,1,u));A(p,'cap',0,sin(t*30)*.05*rr,sin(t*26)*.06*rr,0,0,0,.08*rr);};
 return {theme:'hollow',h:3.3,r:1.6,clips:c};};

/* ---------- MINI 5 · CINDER GOLEM (Caldera) ---------- */
B.cinder=function(R){var d={hip:1.45,spine:.5,chest:.72,neck:.35,neckZ:.15,sh:1.05,shY:.38,ua:.95,fa:.95,hipW:.48,th:.75,sn:.7,wf:.55,armOut:.3,hitAt:'hdR',roarAt:'chest',elb:-.3};biped(R,d);
 var rock=mat(0x3a302a,{r:.85,b:'rock',bs:3,rep:[2,2],e:0xff4a0a,em:'crack',ei:1.8,erep:[2,2]}),rockD=mat(0x24201e,{r:.8,b:'rock',bs:3,rep:[2,2]}),core=emat(0xffa040,5,'lava'),eye=emat(0xffd060,6),fist=mat(0x3a2a22,{r:.7,b:'rock',bs:3,e:0xff6a1a,em:'crack',ei:3,rep:[2,2]});
 function rk(p,rx,ry,rz,x,y,z,m){return R.add(p,blob(rx,ry,rz,{n:.2,f:1.6}),m||rock,x,y,z,h3(x*9,y*9,1)*2,h3(y*9,z*9,2)*2,0);}
 rk('hips',.6,.42,.5,0,0,0);rk('spine',.6,.48,.5,0,.2,0,rockD);
 R.add('chest',blob(1.0,.82,.72,{n:.12,f:1.4,fn:function(x,y,z){return z>.55&&abs(x)<.45&&abs(y-.1)<.45?.75:1;}}),rock,0,.35,0);R.add('chest',new T.SphereGeometry(.34,32,24),core,0,.4,.52);R.glow('chest',0xff8a2a,2.2,0,.4,.8,.85);
 for(var i=0;i<6;i++){var a=i/6*TAU;rk('chest',.16,.14,.14,sin(a)*.5,.4+cos(a)*.48,.6,rockD);}
 rk('chest',.55,.4,.5,0,.95,-.15,rockD);
 var h=R.j.head;rk(h,.36,.3,.34,0,.15,.05);R.add(h,blob(.4,.1,.2,{n:.1}),rockD,0,.28,.25);LR.forEach(function(e){var s=e[1];R.add(h,new T.BoxGeometry(.14,.035,.04),eye,s*.13,.18,.36,0,0,-s*.25);R.glow(h,0xffc040,.4,s*.13,.18,.42,.9);});
 LR.forEach(function(e){var n=e[0],s=e[1];rk('sh'+n,.55,.5,.5,s*.1,.1,0,rockD);rk('sh'+n,.28,.25,.25,s*.3,.55,-.1);R.add('ua'+n,limb(.3,.26,d.ua,{n:.15}),rock);rk('fa'+n,.36,.42,.36,0,-.4,0);R.add('hd'+n,blob(.52,.48,.5,{n:.18,f:1.6}),fist,0,-.25,0);R.glow('hd'+n,0xff6a1a,1.1,0,-.25,.3,.4);
  R.add('th'+n,limb(.32,.3,d.th,{n:.15}),rock);rk('sn'+n,.34,.42,.34,0,-.3,0,rockD);R.add('ft'+n,blob(.4,.26,.5,{n:.2}),rockD,0,.15,.1);});
 var orb=R.J('chest','orbit',0,.6,0);for(i=0;i<5;i++){var a3=i/5*TAU;rk(orb,.1+.04*(i%2),.09,.1,sin(a3)*1.6,cos(a3*2)*.2,cos(a3)*1.1);}
 var c=bipedClips(d);c.attack.d=1.5;var a0=c.attack.f;c.attack.f=function(p,t,u){a0(p,t,u);};
 c.special={d:2.8,f:function(p,t,u){var r=sm(.05,.35,u)*(1-sm(.8,1,u)),sh=sin(t*50)*.02*r;LR.forEach(function(e){var n=e[0],s=e[1];A(p,'ua'+n,-.3*r,0,s*.7*r);A(p,'fa'+n,-1.2*r);A(p,'th'+n,-.25*r);A(p,'sn'+n,.5*r);A(p,'ft'+n,-.25*r);});A(p,'chest',-.3*r+sh,0,sh);A(p,'head',-.3*r);A(p,'hips',0,0,0,0,-.1*r);A(p,'orbit',0,t*3*r,0,0,0,0,.35*r);A(p,'$g',2.6*r);},
  ev:[[.38,'flash',{color:0xff7a2a,a:2.4}],[.38,'burst',{at:'chest',n:180,color:0xffa040,spd:9,up:4}],[.38,'shock',{at:'base',r:1.8,color:0xff6a1a}],[.38,'shake',{a:.3,d:1.2}]]};
 var d0=c.death.f;c.death.f=function(p,t,u){d0(p,t,u);var f=sm(.4,.9,u);A(p,'orbit',0,0,0,0,-1.4*f,0,-.5*f);};
 return {theme:'caldera',h:3.5,r:1.7,clips:c,tick:function(R,t){R.j.orbit.rotation.y+=.008;}};};

/* ---------- MINI 6 · NULL WARDEN (Void) ---------- */
B.warden=function(R){var d={hip:2.0,spine:.4,chest:.6,neck:.35,neckZ:.05,sh:.62,shY:.35,ua:.8,fa:.75,hipW:.3,th:.9,sn:.9,wf:.4,armOut:.25,noLegs:1,hitAt:'gtip',roarAt:'eye',dropY:1.4};biped(R,d);
 var armor=mat(0x231a33,{m:.9,r:.28,b:'scale',bs:.3,rep:[3,3],cc:.6}),trim=mat(0x8a6ad8,{m:1,r:.3}),voidM=mat(0x000000,{r:1}),visor=emat(0xc06aff,5),sclera=mat(0xd8c8f0,{r:.25,cc:1,e:0x6a3aaa,ei:.5}),iris=emat(0xff4ad8,3.5),rib=mat(0x1e1430,{r:.6,ds:1,e:0x6a2aff,ei:.3}),glaiveE=emat(0xc06aff,3.4),shaft=mat(0x15101e,{m:.6,r:.35});
 R.add('hips',blob(.5,.35,.42),armor);R.add('spine',blob(.55,.42,.45),armor,0,.2,0);R.add('chest',blob(.78,.68,.55,{n:.01}),armor,0,.3,0);R.add('chest',new T.TorusGeometry(.32,.05,12,48),trim,0,.32,.5);
 var ey=R.J('chest','eye',0,.32,.45);R.add(ey,new T.SphereGeometry(.3,40,30),sclera);R.add(ey,new T.SphereGeometry(.15,32,24),iris,0,0,.2);R.add(ey,new T.SphereGeometry(.07,24,16),voidM,0,0,.31);R.glow(ey,0xff4ad8,1.2,0,0,.4,.6);
 LR.forEach(function(e){var n=e[0],s=e[1];var sh=R.j['sh'+n];R.add(sh,blob(.42,.32,.42,{tl:PI*.6}),armor,s*.05,.12,0);R.add(sh,cone(.07,.6,8),trim,s*.15,.3,0,0,0,-s*.5);R.add(sh,cone(.05,.4,8),trim,s*.3,.2,0,0,0,-s*.9);
  R.add('ua'+n,limb(.16,.13,d.ua),armor);R.add('fa'+n,limb(.15,.2,d.fa),armor);R.add('hd'+n,blob(.18,.2,.16),armor,0,-.12,0);});
 var h=R.j.head;R.add(h,limb(.32,.3,.7),armor,0,.75,0);R.add(h,new T.BoxGeometry(.42,.05,.1),visor,0,.42,.27);R.glow(h,0xc06aff,.9,0,.42,.35,.7);R.add(h,tube([[0,.75,0],[0,1.05,-.15],[0,1.1,-.6],[0,.85,-.95]],.06,.01),trim);LR.forEach(function(e){R.add(h,tube([[e[1]*.25,.6,0],[e[1]*.6,.8,-.1],[e[1]*.75,1.15,-.25]],.07,.01),trim);});
 var gl=R.J('hdR','glaive',0,-.15,0);gl.rotation.set(-1.45,0,0);R.add(gl,limb(.05,.05,3.4),shaft,0,1.5,0);R.add(gl,tube([[0,-1.85,0],[0,-2.4,.25],[0,-2.85,.15],[0,-3.1,-.25]],.15,.01,{flat:1}),glaiveE).scale.x=.25;R.add(gl,tube([[0,-1.9,0],[0,-2.35,-.2],[0,-2.6,-.15]],.08,.01),trim).scale.x=.4;R.reg('gtip',R.J(gl,null,0,-2.9,.1));
 for(var i=0;i<8;i++){var a=i/8*TAU,g=R.J('hips','rb'+i,sin(a)*.35,-.2,cos(a)*.3);g.rotation.y=a;var st=skinTube(1.7+h3(i,3,3)*.6,5,function(t){return .2*(1-t*.8);},rib,{rs:10,flat:.25,n:.2});g.add(st.mesh);st.bones.forEach(function(b,k){R.reg('r'+i+'_'+k,b);});}
 var ring=R.J('base','ring',0,.25,0);R.add(ring,new T.TorusGeometry(1.1,.035,8,96),visor,0,0,0,PI/2);R.add(ring,new T.TorusGeometry(.85,.015,6,96),visor,0,0,0,PI/2);
 function rbs(p,t,a){for(var i=0;i<8;i++)for(var k=1;k<=5;k++)A(p,'r'+i+'_'+k,a*.14*sin(t*2.2-k*.8+i),0,a*.08*cos(t*1.6-k*.6+i*2));}
 var c=bipedClips(d);
 var i0=c.idle.f;c.idle.f=function(p,t){i0(p,t);A(p,'base',0,0,0,0,.12*sin(t*1.2));rbs(p,t,1);};
 c.walk={d:2.4,loop:1,f:function(p,t){var w=t/2.4*TAU;A(p,'base',0,0,0,0,.15*sin(2*w));A(p,'hips',.12,0,.05*sin(w));A(p,'uaL',.15*sin(w));A(p,'uaR',-.1*sin(w));rbs(p,t*1.6,1.6);for(var i=0;i<8;i++)A(p,'r'+i+'_1',.3*cos(i/8*TAU));}};
 c.attack={d:1.7,f:function(p,t,u){var wd=sm(0,.35,u)*(1-sm(.4,.5,u)),sw=sm(.4,.55,u)*(1-sm(.75,1,u));rbs(p,t,1.2);A(p,'chest',0,.9*wd-1.0*sw);A(p,'spine',0,.3*wd-.4*sw);A(p,'uaR',-1.3*wd-1.3*sw,0,-.3*wd+.5*sw);A(p,'faR',-.5*wd);A(p,'uaL',-.8*wd-.6*sw,0,.2);A(p,'faL',-.9*wd);A(p,'glaive',0,0,1.0*wd-.5*sw);A(p,'$g',1.3*sw);},
  ev:[[.5,'shock',{at:'gtip',r:1,color:0xc06aff}],[.5,'burst',{at:'gtip',n:70,color:0xc06aff}],[.5,'shake',{a:.18}]]};
 c.special={d:2.8,f:function(p,t,u){var ch=sm(.05,.35,u)*(1-sm(.4,.48,u)),pu=env(u,.42,.48,.6,.9);rbs(p,t,1+2*pu);A(p,'chest',-.25*ch+.15*pu);LR.forEach(function(e){A(p,'ua'+e[0],-.5*ch,0,e[1]*1.1*pu);});A(p,'eye',0,0,0,0,0,.05*pu,.15*ch+.3*pu);A(p,'ring',0,0,0,0,.6*pu,0,.6*pu);A(p,'$g',.8*ch+2.4*pu);},
  ev:[[.46,'flash',{color:0xc06aff,a:2.4}],[.46,'shock',{at:'base',r:2,color:0xc06aff}],[.53,'shock',{at:'base',r:1.6,color:0xff4ad8}],[.46,'burst',{at:'eye',n:140,color:0xd08aff,spd:7}],[.46,'shake',{a:.22}]]};
 var d0=c.death.f;c.death.f=function(p,t,u){d0(p,t,u);var f=sm(.3,.7,u);rbs(p,t*(1-f),1-f);A(p,'ring',0,0,0,0,0,0,-.95*f);};
 return {theme:'void',h:3.6,r:1.6,clips:c,tick:function(R,t){R.j.ring.rotation.y=t*.5;}};};

/* =================================================================
   VIEWER
   ================================================================= */
function gradSky(top,bot){var g=new T.SphereGeometry(400,32,16);var m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{a:{value:new T.Color(top)},b:{value:new T.Color(bot)}},vertexShader:'varying vec3 vp;void main(){vp=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 a;uniform vec3 b;varying vec3 vp;void main(){float h=clamp(vp.y*1.4+.25,0.,1.);gl_FragColor=vec4(mix(b,a,pow(h,.8)),1.);}'});return new T.Mesh(g,m);}
var DPR=function(){return Math.min(window.devicePixelRatio||1,1.75);};
function outlineMat(color,w){var m=new T.MeshBasicMaterial({color:color,side:T.BackSide});m.onBeforeCompile=function(s){s.uniforms.uTime=FXU.uTime;s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','vec3 transformed = vec3( position ) + normal * '+w.toFixed(4)+';');s.fragmentShader='uniform float uTime;\n'+s.fragmentShader.replace('vec4 diffuseColor = vec4( diffuse, opacity );','vec4 diffuseColor = vec4( diffuse*(.75+.6*pow(.5+.5*sin(uTime*4.),2.)), opacity );');};m.customProgramCacheKey=function(){return 'ol'+w;};return m;}
function addOutline(root,color,w){var list=[];root.traverse(function(o){if(o.isMesh&&!o.isSkinnedMesh&&!o.userData.noOutline&&o.material&&!o.material.transparent&&o.geometry&&o.geometry.attributes.normal)list.push(o);});var m=outlineMat(color,w);list.forEach(function(o){var c=new T.Mesh(o.geometry,m);c.userData.noOutline=1;c.castShadow=false;o.add(c);});}
function mount(canvas,id,opt){opt=opt||{};
 var renderer;try{renderer=new T.WebGLRenderer({canvas:canvas,antialias:true,alpha:false,powerPreference:'high-performance',preserveDrawingBuffer:true});}catch(e){console.error(e);return null;}
 renderer.setPixelRatio(DPR());renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 var cam=new T.PerspectiveCamera(30,1,.05,1500);var yaw=opt.yaw!==undefined?opt.yaw:.55,pitch=.1,auto=!!opt.auto,zoom=1,refOn=opt.scaleRef!==false,onClip=opt.onClip||null;
 var st=null,tv=new T.Vector3();
 function disposeScene(sc){sc.traverse(function(o){if(o.geometry)o.geometry.dispose();if(o.material){(Array.isArray(o.material)?o.material:[o.material]).forEach(function(m){for(var k in m){if(m[k]&&m[k].isTexture&&m[k]!==GLOWT)m[k].dispose();}m.dispose();});}});}
 function setup(id,o){o=o||{};var build=B[id];if(!build){console.error('BossKit: unknown model',id);return false;}
  if(st){disposeScene(st.scene);if(st.envTex)st.envTex.dispose();}
  var R=new Rig();CUR=R;SEED=1;var boss=build(R,o)||{};CUR=null;
  if(boss.outline)addOutline(R.root,boss.outline,boss.outlineW||.012);
  R.snap();R.apply({});R.root.updateMatrixWorld(true);var bb=new T.Box3().setFromObject(R.root);
  if(isFinite(bb.max.y)&&bb.max.y>0){boss.h=bb.max.y;boss.r=max(.35,max(abs(bb.min.x),bb.max.x,abs(bb.min.z),bb.max.z)*.8);}
  var th=THEMES[o.theme||boss.theme||'meadows'];renderer.toneMappingExposure=th.exp;var S=boss.h;
  R.U.uDisCol.value.set(boss.disColor||th.acc);R.meshes=[];R.root.traverse(function(m){if(m.isMesh&&m.castShadow)R.meshes.push(m);});
  if(boss.clips.death&&!boss.clips.death._wrapped){var dc=boss.clips.death,df=dc.f;dc.f=function(p,t,u){df(p,t,u);A(p,'$dis',sm(.42,1,u));A(p,'$hit',.6*env(u,0,.02,.04,.14));};dc._wrapped=1;dc.ev=(dc.ev||[]).concat([[.02,'burst',{at:[0,S*.5,0],n:24,color:0xffffff,spd:3,up:1,life:.4,size:.7}],[.52,'burst',{at:[0,S*.45,0],n:90,color:boss.disColor||th.acc,spd:1.6,up:2.5,grav:-1.8,life:1.8,size:.9}],[.7,'soul',{at:[0,S*.5,0],color:boss.disColor||th.acc}]]);}
  if(!boss.clips.hit&&!boss.noHit)boss.clips.hit={d:.5,f:function(p,t,u){var k=env(u,0,.08,.15,1);A(p,'base',-.14*k,.06*k*Math.sin(t*50),0,0,0,-S*.03*k);A(p,'$hit',env(u,0,.03,.06,.35));A(p,'$g',.8*k);},ev:[[0,'burst',{at:[0,S*.55,S*.15],n:16,color:0xffffff,spd:2.5,up:.5,life:.35,size:.6}]]};
  var scene=new T.Scene();scene.add(gradSky(th.top,th.bot));scene.fog=new T.Fog(th.fog,max(S,2.5)*3.2,max(S,2.5)*9);
  var es=new T.Scene();es.add(gradSky(th.top,th.bot));var pan=new T.Mesh(new T.PlaneGeometry(60,30),new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide}));pan.position.set(60,90,80);pan.lookAt(0,0,0);es.add(pan);var pan2=new T.Mesh(new T.PlaneGeometry(40,60),new T.MeshBasicMaterial({color:th.rim,side:T.DoubleSide}));pan2.position.set(-80,40,-90);pan2.lookAt(0,0,0);es.add(pan2);
  var pm=new T.PMREMGenerator(renderer);var envTex=pm.fromScene(es,.03).texture;scene.environment=envTex;scene.environmentIntensity=.75;pm.dispose();disposeScene(es);
  var hemi=new T.HemisphereLight(th.ht,th.hb,th.hi);scene.add(hemi);
  var key=new T.DirectionalLight(th.key,th.ki);key.position.set(S*.9,S*1.6,S*1.2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);var sc=key.shadow.camera,ex=max(S,boss.r*2)*.95;sc.left=-ex;sc.right=ex;sc.top=ex;sc.bottom=-ex;sc.near=S*.2;sc.far=S*5;sc.updateProjectionMatrix();key.shadow.bias=-.0004;key.shadow.normalBias=.02*S/4;key.shadow.radius=4;scene.add(key);scene.add(key.target);key.target.position.set(0,S*.35,0);
  var rim=new T.DirectionalLight(th.rim,th.ri);rim.position.set(-S*1.2,S*.9,-S*1.4);scene.add(rim);
  var fill=new T.PointLight(th.acc,0,S*3,2);fill.position.set(0,S*.5,S);scene.add(fill);
  var gMat=mat(th.gr,{r:.95,b:'rock',bs:2.2,rep:[10,10]});gMat.alphaMap=tex('radial');gMat.transparent=true;gMat.depthWrite=false;var ground=new T.Mesh(new T.CircleGeometry(boss.r*7+S*.8,96),gMat);ground.rotation.x=-PI/2;ground.receiveShadow=true;scene.add(ground);
  var cMat=new T.MeshBasicMaterial({color:0x000000,transparent:true,opacity:.42,depthWrite:false});cMat.alphaMap=tex('radial');var contact=new T.Mesh(new T.PlaneGeometry(boss.r*2.6,boss.r*2.6),cMat);R.cMat=cMat;contact.rotation.x=-PI/2;contact.position.y=.01;scene.add(contact);
  scene.add(R.root);
  var refG=new T.Group();var refM=new T.MeshStandardMaterial({color:0xffffff,roughness:.6,transparent:true,opacity:.55});var rb=new T.Mesh(new T.CapsuleGeometry(.24,.95,6,16),refM);rb.position.y=.75;refG.add(rb);var rh=new T.Mesh(new T.SphereGeometry(.2,20,14),refM);rh.position.y=1.58;refG.add(rh);refG.position.set(boss.r*1.2+.45,0,boss.r*.3);refG.visible=refOn&&!boss.noRef;scene.add(refG);
  var PN=220,pg=new T.BufferGeometry(),pp=new Float32Array(PN*3),pv=[],SP=boss.r*4+max(S,2.5);for(var i=0;i<PN;i++){pp[i*3]=(Math.random()-.5)*SP;pp[i*3+1]=Math.random()*max(S,2.5)*1.4;pp[i*3+2]=(Math.random()-.5)*SP;pv.push(Math.random());}pg.setAttribute('position',new T.BufferAttribute(pp,3));
  var PS=max(S,2.5);var pMat=new T.PointsMaterial({color:th.pc,size:PS*(th.part==='sand'?.012:th.part==='snow'?.018:.022),map:glowTex(),transparent:true,depthWrite:false,blending:T.AdditiveBlending,opacity:.8});var pts=new T.Points(pg,pMat);scene.add(pts);
  /* skin aura */
  var aura=null;if(boss.aura){var AN=boss.aura.n||70,ag=new T.BufferGeometry(),ap=new Float32Array(AN*3),av=[];for(i=0;i<AN;i++){var a=Math.random()*TAU,rr=boss.r*(.4+Math.random()*.8);ap[i*3]=cos(a)*rr;ap[i*3+1]=Math.random()*S*1.1;ap[i*3+2]=sin(a)*rr;av.push(Math.random());}ag.setAttribute('position',new T.BufferAttribute(ap,3));var dark=boss.aura.type==='smoke';var am=new T.PointsMaterial({color:boss.aura.color,size:S*(boss.aura.size||(dark?.16:.045)),map:glowTex(),transparent:true,depthWrite:false,blending:dark?T.NormalBlending:T.AdditiveBlending,opacity:dark?.35:.9});var apo=new T.Points(ag,am);scene.add(apo);aura={g:ag,p:ap,v:av,n:AN,type:boss.aura.type,m:am};}
  st={scene:scene,R:R,boss:boss,th:th,S:S,envTex:envTex,key:key,rim:rim,fill:fill,refG:refG,pg:pg,pv:pv,PN:PN,SP:SP,PS:PS,pMat:pMat,aura:aura,fxs:[],tgt:new T.Vector3(0,S*(boss.tgtY||.46),0),
   cur:'idle',ct:0,from:{},bw:1,last:{},fired:{},cyc:0,shake:0,shakeD:0,flashI:0,flashC:new T.Color(),time:0,streamAcc:0};
  if(onClip)onClip('idle');return true;}
 /* fx */
 function addFx(o,life,u){st.scene.add(o);st.fxs.push({o:o,t:0,life:life,u:u});}
 function pts1(pos,color,size){var g=new T.BufferGeometry(),P=new Float32Array(3);P[0]=pos.x;P[1]=pos.y;P[2]=pos.z;g.setAttribute('position',new T.BufferAttribute(P,3));var m=new T.PointsMaterial({color:color,size:size,map:glowTex(),transparent:true,depthWrite:false,blending:T.AdditiveBlending});return {o:new T.Points(g,m),P:P,g:g,m:m};}
 function burst(pos,o){o=o||{};var S=st.S,n=o.n||60,g=new T.BufferGeometry(),P=new Float32Array(n*3),Vv=[];var spd=(o.spd||5)*S/6;for(var i=0;i<n;i++){P[i*3]=pos.x;P[i*3+1]=pos.y;P[i*3+2]=pos.z;var a=Math.random()*TAU,u=Math.random()*2-1,r=Math.sqrt(1-u*u),s=spd*(.3+Math.random()*.7);Vv.push([cos(a)*r*s,abs(u)*s*.7+(o.up!==undefined?o.up:2)*S/6*Math.random(),sin(a)*r*s]);}g.setAttribute('position',new T.BufferAttribute(P,3));var m=new T.PointsMaterial({color:o.color||st.th.acc,size:S*.035*(o.size||1),map:glowTex(),transparent:true,depthWrite:false,blending:o.dark?T.NormalBlending:T.AdditiveBlending});
  addFx(new T.Points(g,m),o.life||1.3,function(dt,k){for(var i=0;i<n;i++){var v=Vv[i];v[1]-=(o.grav!==undefined?o.grav:6)*S/6*dt;v[0]*=.985;v[2]*=.985;P[i*3]+=v[0]*dt;P[i*3+1]=max(.02,P[i*3+1]+v[1]*dt);P[i*3+2]+=v[2]*dt;}g.attributes.position.needsUpdate=true;m.opacity=(o.dark?.6:1)*(1-k);});}
 function shock(pos,o){o=o||{};var S=st.S;var m=new T.MeshBasicMaterial({color:o.dust?0xd8c8b0:(o.color||st.th.acc),transparent:true,depthWrite:false,blending:o.dust?T.NormalBlending:T.AdditiveBlending,side:T.DoubleSide});var ring=new T.Mesh(new T.RingGeometry(.86,1,96),m);ring.rotation.x=-PI/2;ring.position.set(pos.x,.05,pos.z);var R0=(o.r||1)*S*.55;addFx(ring,.85,function(dt,k){var e=1-pow(1-k,3);ring.scale.setScalar(.1+R0*e);m.opacity=(1-k)*(o.dust?.5:.95);});
  if(!o.dust){var m2=new T.MeshBasicMaterial({map:glowTex(),color:o.color||st.th.acc,transparent:true,depthWrite:false,blending:T.AdditiveBlending});var disc=new T.Mesh(new T.PlaneGeometry(1,1),m2);disc.rotation.x=-PI/2;disc.position.set(pos.x,.06,pos.z);addFx(disc,.5,function(dt,k){disc.scale.setScalar(R0*1.2*(.3+k));m2.opacity=1-k;});}}
 function stream(pos,dir,a,color,dt){var S=st.S;st.streamAcc+=dt*a*90;var n=floor(st.streamAcc);st.streamAcc-=n;for(var i=0;i<n;i++){(function(){var q=pts1(pos,Math.random()<.3?0xffe080:color,S*(.05+Math.random()*.06));var sp=S*(1.1+Math.random()*.6),v=[dir.x*sp+(Math.random()-.5)*S*.25,dir.y*sp+(Math.random()-.5)*S*.2,dir.z*sp+(Math.random()-.5)*S*.25];addFx(q.o,.9,function(dt,k){q.P[0]+=v[0]*dt;q.P[1]=max(.05,q.P[1]+v[1]*dt);q.P[2]+=v[2]*dt;v[1]+=S*.15*dt;q.g.attributes.position.needsUpdate=true;q.m.opacity=1-k;q.m.size=S*.07*(1+k*2.5);});})();}}
 /* projectile: travels, leaves a trail, optional impact */
 function shot(pos,dir,o){o=o||{};var S=max(st.S,1.6),c=o.color||st.th.acc,sp=(o.spd||12)*S/2,life=o.life||.7;var q=pts1(pos,c,S*(o.size||.09));var v=new T.Vector3(dir.x,dir.y,dir.z).normalize().multiplyScalar(sp);var gv=(o.grav||0)*S/2;var tr=0;
  addFx(q.o,life,function(dt,k){v.y-=gv*dt;q.P[0]+=v.x*dt;q.P[1]+=v.y*dt;q.P[2]+=v.z*dt;q.g.attributes.position.needsUpdate=true;tr+=dt;if(tr>.016){tr=0;var t2=pts1(new T.Vector3(q.P[0],q.P[1],q.P[2]),c,S*(o.size||.09)*.7);addFx(t2.o,.28,function(dt,k){t2.m.opacity=.7*(1-k);});}
   if(q.P[1]<=.02&&!q.hit){q.hit=1;k=1;}if((k>=1||q.hit===1)&&!q.done){q.done=1;if(o.impact!==false){var ip=new T.Vector3(q.P[0],max(.05,q.P[1]),q.P[2]);burst(ip,{n:o.big?60:18,color:c,spd:o.big?5:2.5,up:1,life:.7,size:o.big?1.2:.7});if(o.big)shock(ip,{color:c,r:.8});}}});}
 function bolt(pos,o){o=o||{};var S=max(st.S,1.6),c=o.color||0xbfe8ff,pts=[],top=pos.y+S*2.6;for(var i=0;i<=14;i++){var t=i/14;pts.push(new T.Vector3(pos.x+(i&&i<14?(Math.random()-.5)*S*.3:0),lerp(top,pos.y,t),pos.z+(i&&i<14?(Math.random()-.5)*S*.3:0)));}var g=new T.BufferGeometry().setFromPoints(pts);var m=new T.LineBasicMaterial({color:c,transparent:true,blending:T.AdditiveBlending,depthWrite:false});addFx(new T.Line(g,m),.3,function(dt,k){m.opacity=(1-k)*(.6+.4*Math.random());});burst(pos,{n:30,color:c,spd:4,up:2,life:.6});shock(pos,{color:c,r:.7});st.flashI=max(st.flashI,1.2);st.flashC.set(c);}
 function at(o){if(!o||!o.at)return tv.set(0,st.S*.4,0);if(Array.isArray(o.at))return tv.set(o.at[0],o.at[1],o.at[2]);var j=st.R.j[o.at];if(!j)return tv.set(0,st.S*.4,0);j.getWorldPosition(tv);return tv;}
 var FWD=new T.Vector3(0,0,1);
 function fire(type,o){o=o||{};var p=at(o).clone(),S=st.S;
  if(type==='shock')shock(p,o);else if(type==='burst')burst(p,o);else if(type==='shake'){st.shake=max(st.shake,o.a||.2);st.shakeD=o.d||.6;}else if(type==='flash'){st.flashI=o.a||2;st.flashC.set(o.color||st.th.acc);}
  else if(type==='roar'){var c=o.color||st.th.acc;[0,.18,.36].forEach(function(dl,i){setTimeout(function(){if(st)shock(p,{color:c,r:1.4+i*.5});},dl*1000);});burst(p,{n:90,color:c,spd:6,up:1,grav:0,life:1.2});}
  else if(type==='slash'){var sc2=st.S*(o.r||.5),m3=new T.MeshBasicMaterial({color:o.color||st.th.acc,transparent:true,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide});m3.opacity=.6;var arc=new T.Mesh(new T.RingGeometry(.84,1,48,1,0,2.4),m3);arc.position.copy(p);arc.rotation.set(o.flat?-PI/2:0,0,(o.rot!==undefined?o.rot:-.6));arc.scale.setScalar(sc2);addFx(arc,.32,function(dt,k){arc.rotation.z-=dt*(o.flat?0:9);if(o.flat)arc.rotation.z-=dt*9;arc.scale.setScalar(sc2*(.7+.5*k));m3.opacity=.6*(1-k)*(1-k);});var m4=m3.clone();m4.color.set(0xffffff);var arc2=new T.Mesh(new T.RingGeometry(.96,1,48,1,0,2.0),m4);arc2.position.copy(p);arc2.rotation.copy(arc.rotation);arc2.scale.setScalar(sc2);addFx(arc2,.22,function(dt,k){arc2.rotation.z-=dt*9;arc2.scale.setScalar(sc2*(.75+.5*k));m4.opacity=.8*(1-k);});}
  else if(type==='dust'){p.y=.05;burst(p,{n:o.n||8,color:o.color||0xc8bca8,dark:1,spd:.8,up:.6,grav:.5,life:.6,size:o.size||1.1});}
  else if(type==='soul'){for(var sI=0;sI<3;sI++)(function(sI){var q=pts1(p.clone(),o.color||st.th.acc,st.S*.18);var ph=sI*2.1;addFx(q.o,1.6,function(dt,k){q.P[0]=p.x+Math.cos(ph+k*7)*st.S*.15*(1-k);q.P[2]=p.z+Math.sin(ph+k*7)*st.S*.15*(1-k);q.P[1]=p.y+k*st.S*1.1;q.g.attributes.position.needsUpdate=true;q.m.opacity=Math.sin(k*PI);});})(sI);}
  else if(type==='shot'){var n=o.n||1;if(o.flash!==false){var mq=pts1(p.clone(),0xffffff,st.S*.2*(o.size?o.size*8:1));addFx(mq.o,.12,function(dt,k){mq.m.opacity=1-k;mq.m.size=st.S*.25*(1+k);});var mq2=pts1(p.clone(),o.color||st.th.acc,st.S*.35);addFx(mq2.o,.18,function(dt,k){mq2.m.opacity=.8*(1-k);});}for(var i=0;i<n;i++){var sp=o.spread||0,a=(n>1?(i/(n-1)-.5):0)*sp+(Math.random()-.5)*(o.jit||0);var d=o.dir?new T.Vector3(o.dir[0],o.dir[1],o.dir[2]):FWD.clone();d.applyAxisAngle(new T.Vector3(0,1,0),a);if(o.up)d.y+=o.up;shot(p,d,o);}}
  else if(type==='radial'){for(var k=0;k<(o.n||12);k++){var an=k/(o.n||12)*TAU;shot(p,new T.Vector3(sin(an),o.up||0,cos(an)),o);}}
  else if(type==='rain'){var cnt=o.n||10;for(var r=0;r<cnt;r++)(function(r){setTimeout(function(){if(!st)return;var x=(Math.random()-.5)*S*3+(o.fwd?0:0),z=S*(.6+Math.random()*1.8)*(o.fwd===false?0:1)+(Math.random()-.5)*S;shot(new T.Vector3(x,S*2.4,z),new T.Vector3(.15,-1,-.1),{color:o.color,spd:o.spd||9,size:o.size||.12,life:1.4,big:1});},r*(o.dt||90));})(r);}
  else if(type==='bolt'){var cntb=o.n||1;for(var b=0;b<cntb;b++)(function(b){setTimeout(function(){if(!st)return;var bp=o.at&&cntb===1?p:new T.Vector3((Math.random()-.5)*S*3,0,(Math.random()-.2)*S*2.4);bp.y=o.at&&cntb===1?p.y:0;bolt(bp,o);},b*(o.dt||140));})(b);}
  else if(type==='beam'){var m=new T.MeshBasicMaterial({color:o.color||st.th.acc,transparent:true,blending:T.AdditiveBlending,depthWrite:false});var L=S*(o.len||4);var cyl=new T.Mesh(new T.CylinderGeometry(S*.03,S*.05,L,12,1,true),m);cyl.rotation.x=PI/2;cyl.position.set(p.x,p.y,p.z+L/2);addFx(cyl,o.life||.35,function(dt,k){m.opacity=1-k;cyl.scale.x=cyl.scale.z=1+k*2;});burst(p,{n:20,color:o.color,spd:2,up:0,grav:0,life:.4});}
 }
 var api={burst:function(a,b){burst(a,b);},shock:function(a,b){shock(a,b);},stream:function(a,b,c,d,e){stream(a,b,c,d,e);},shot:function(a,b,c){shot(a,b,c);},fire:fire};
 function play(n){if(!st||!st.boss.clips[n]||!st.boss.clips[n].f)return;st.from=st.last;st.bw=0;st.cur=n;st.ct=0;st.fired={};st.cyc=0;if(onClip)onClip(n);}
 var drag=null;canvas.style.touchAction='none';canvas.style.cursor='grab';
 function pd(e){drag={x:e.clientX,y:e.clientY,yaw:yaw,pitch:pitch};canvas.style.cursor='grabbing';try{canvas.setPointerCapture(e.pointerId);}catch(_){}}
 function pmv(e){if(!drag)return;yaw=drag.yaw-(e.clientX-drag.x)*.008;pitch=clamp(drag.pitch+(e.clientY-drag.y)*.005,-.05,.75);}
 function pu(){drag=null;canvas.style.cursor='grab';}
 function wh(e){e.preventDefault();zoom=clamp(zoom*(1+e.deltaY*.0012),.45,1.6);}
 canvas.addEventListener('pointerdown',pd);canvas.addEventListener('pointermove',pmv);canvas.addEventListener('pointerup',pu);canvas.addEventListener('pointercancel',pu);canvas.addEventListener('wheel',wh,{passive:false});
 var running=true,visible=true,raf=0,lastT=performance.now(),W=0,H=0;
 function size(){var w=canvas.clientWidth|0,h=canvas.clientHeight|0;if(w<2||h<2)return;if(w!==W||h!==H){W=w;H=h;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();}}
 var io=null;if(window.IntersectionObserver){io=new IntersectionObserver(function(es){visible=es[0].isIntersecting;if(visible&&running&&!raf){lastT=performance.now();raf=requestAnimationFrame(loop);}});io.observe(canvas);}
 function fitDist(){var S=st.S,a=cam.aspect,vf=T.MathUtils.degToRad(cam.fov)/2;var hh=max(S,st.refG.visible?1.9:0)*.62,hw=(st.boss.r*1.25+(st.refG.visible?.75:0));return max(hh/Math.tan(vf),hw/(Math.tan(vf)*a),.8)*1.15;}
 function loop(now){raf=0;if(!running||!visible)return;var dt=min(.05,(now-lastT)/1000);lastT=now;size();if(st)step(dt);raf=requestAnimationFrame(loop);}
 function step(dt){var R=st.R,boss=st.boss,S=st.S,th=st.th,i;st.time+=dt;var time=st.time;
  var c=boss.clips[st.cur];st.ct+=dt;var u;if(c.loop){var cc=floor(st.ct/c.d);if(cc!==st.cyc){st.cyc=cc;st.fired={};}u=(st.ct/c.d)%1;}else{u=min(1,st.ct/c.d);if(st.ct>=c.d){if(st.cur==='death'){if(st.ct>c.d+1.6)play(boss.after||'idle');}else play(boss.after||'idle');c=boss.clips[st.cur];u=c.loop?0:min(1,st.ct/c.d);}}
  if(c.ev)for(i=0;i<c.ev.length;i++){if(!st.fired[i]&&u>=c.ev[i][0]){st.fired[i]=1;R.apply(st.last);R.root.updateMatrixWorld(true);fire(c.ev[i][1],c.ev[i][2]);}}
  var p={};c.f(p,st.ct,u);var pHit=p['$hit'];if(st.bw<1){st.bw=min(1,st.bw+dt/(c.d<.8?.1:.25));var e=st.bw*st.bw*(3-2*st.bw);p=blend(st.from,p,e);if(pHit)p['$hit']=pHit.slice();}st.last=p;R.apply(p);
  FXU.uTime.value=time;var dsv=clamp(V(p,'$dis'),0,1);R.U.uDis.value=dsv;R.U.uHit.value=clamp(V(p,'$hit'),0,1);if(R.cMat)R.cMat.opacity=.42*(1-sm(.2,.85,dsv));var csh=dsv<.55;if(R.meshes&&R._csh!==csh){R._csh=csh;R.meshes.forEach(function(m){m.castShadow=csh;});}
  var g=V(p,'$g');for(i=0;i<R.emis.length;i++){R.emis[i][0].emissiveIntensity=max(0,R.emis[i][1]*(1+g*.75));}for(i=0;i<R.glows.length;i++){var gl=R.glows[i];gl[0].scale.setScalar(gl[1]*max(.05,1+g*.35));gl[0].material.opacity=clamp(gl[2]*(1+g*.4),0,1);}
  if(boss.tick)boss.tick(R,time,p,dt,api);
  var P=st.pg.attributes.position.array,ty=th.part,PS=st.PS,SP=st.SP;for(i=0;i<st.PN;i++){var k=i*3,v=st.pv[i];if(ty==='snow'){P[k+1]-=dt*PS*.04*(1+v);P[k]+=dt*PS*.02*sin(time+v*9);}else if(ty==='sand'){P[k]+=dt*PS*.25*(1+v);}else if(ty==='embers'){P[k+1]+=dt*PS*.08*(1+v);P[k]+=dt*PS*.02*sin(time*2+v*20);}else if(ty==='motes'){var a=dt*.15*(1+v),x=P[k],z=P[k+2];P[k]=x*cos(a)-z*sin(a);P[k+2]=x*sin(a)+z*cos(a);}else if(ty==='stars'){P[k+1]+=dt*PS*.015*(1+v);}else{P[k+1]+=dt*PS*.012*(1+v);P[k]+=dt*PS*.015*sin(time*.7+v*9);}
   if(P[k+1]>PS*1.4)P[k+1]=0;if(P[k+1]<0)P[k+1]=PS*1.4;if(P[k]>SP/2)P[k]=-SP/2;if(P[k]<-SP/2)P[k]=SP/2;}st.pg.attributes.position.needsUpdate=true;
  var au=st.aura;if(au){var A2=au.p,rr=boss.r;for(i=0;i<au.n;i++){k=i*3;v=au.v[i];var t=au.type;if(t==='snow'||t==='petals'){A2[k+1]-=dt*S*.12*(.5+v);A2[k]+=dt*S*.05*sin(time*2+v*20);if(A2[k+1]<0)A2[k+1]=S*1.15;}else if(t==='embers'||t==='holo'){A2[k+1]+=dt*S*(t==='holo'?.25:.35)*(.5+v);if(t==='embers')A2[k]+=dt*S*.05*sin(time*4+v*20);if(A2[k+1]>S*1.15)A2[k+1]=0;}else if(t==='smoke'){A2[k+1]+=dt*S*.12*(.5+v);if(A2[k+1]>S*1.0)A2[k+1]=0;}else if(t==='wisp'||t==='streak'){var an=dt*(t==='streak'?2.2:1.0)*(1+v),x2=A2[k],z2=A2[k+2];A2[k]=x2*cos(an)-z2*sin(an);A2[k+2]=x2*sin(an)+z2*cos(an);A2[k+1]+=dt*S*.04*sin(time+v*9);}else{A2[k+1]+=dt*S*.03*sin(time*3+v*30);}}
   au.g.attributes.position.needsUpdate=true;au.m.opacity=(au.type==='smoke'?.3:.75)+.25*sin(time*(au.type==='sparkle'?9:3));}
  for(i=st.fxs.length-1;i>=0;i--){var f=st.fxs[i];f.t+=dt;var kk=min(1,f.t/f.life);f.u(dt,kk);if(kk>=1){st.scene.remove(f.o);f.o.geometry.dispose();f.o.material.dispose();st.fxs.splice(i,1);}}
  st.flashI=max(0,st.flashI-dt*3);st.fill.intensity=st.flashI*S*S*.6;st.fill.color.copy(st.flashC);st.rim.intensity=th.ri*(1+st.flashI*.3);
  if(auto&&!drag)yaw+=dt*.25;var dist=fitDist()*zoom;st.shakeD=max(0,st.shakeD-dt);var sk=st.shakeD>0?st.shake*st.shakeD/(st.shakeD+.3)*S*.04:0;var tg=st.tgt;
  cam.position.set(tg.x+sin(yaw)*cos(pitch)*dist,tg.y+sin(pitch)*dist,tg.z+cos(yaw)*cos(pitch)*dist);cam.lookAt(tg);if(sk>0){cam.position.x+=(Math.random()-.5)*sk;cam.position.y+=(Math.random()-.5)*sk;}
  renderer.render(st.scene,cam);}
 if(!setup(id,opt.model||opt)){return null;}
 raf=requestAnimationFrame(loop);
 return {play:play,clip:function(){return st&&st.cur;},clips:function(){return st?Object.keys(st.boss.clips).filter(function(k){return st.boss.clips[k]&&st.boss.clips[k].f;}):[];},
  setModel:function(id,o){var ok=setup(id,o);return ok;},
  setAuto:function(v){auto=!!v;},setScaleRef:function(v){refOn=!!v;if(st)st.refG.visible=refOn&&!st.boss.noRef;},
  step:function(dt){if(st){size();step(dt);}},
  dispose:function(){running=false;if(raf)cancelAnimationFrame(raf);if(io)io.disconnect();canvas.removeEventListener('pointerdown',pd);canvas.removeEventListener('pointermove',pmv);canvas.removeEventListener('pointerup',pu);canvas.removeEventListener('wheel',wh);if(st){disposeScene(st.scene);}renderer.dispose();}};}

BossKit={mount:mount,bosses:Object.keys(B),version:'2.0',
 _:{T:T,B:B,addOutline:addOutline,THEMES:THEMES,mat:mat,emat:emat,tex:tex,blob:blob,limb:limb,tube:tube,cone:cone,crystal:crystal,lathe:lathe,skinTube:skinTube,mergeG:mergeG,Rig:Rig,A:A,V:V,blend:blend,sm:sm,env:env,clamp:clamp,lerp:lerp,h3:h3,fbm:fbm,biped:biped,bipedClips:bipedClips,quad:quad,quadClips:quadClips,hex:hex,hexClips:hexClips,legSeg:legSeg,tailWave:tailWave,LR:LR,glowTex:glowTex}};

// =====================================================================================
// Game adapter (Risk of Bonk): models for the game's enemy / survivor code
// =====================================================================================
/** Fraction (0..1) of a clip at which its first impact event (shock / roar / burst) fires. */
function impactU(c) {
  if (!c || !c.ev) return 0.5;
  var e = c.ev.find(function (x) { return x[1] === 'shock' || x[1] === 'roar'; }) || c.ev.find(function (x) { return x[1] === 'burst'; });
  return e ? e[0] : 0.5;
}
/** Which clip plays for each enemy state / boss attack pattern (impact timing from the clip's own events). */
function kitCfg(boss) {
  var c = boss.clips, atk = c.attack || c.idle, sp = c.special || atk;
  var anims = {};
  Object.keys(c).forEach(function (k) { if (c[k] && c[k].f) anims[k] = k; });
  return {
    kit: true, anims: anims, runAbove: 6,
    patterns: {
      slam: { windup: 'idle', windupTs: 1, anim: c.special ? 'special' : 'attack', impact: impactU(sp) * sp.d },
      swipe: { anim: 'attack', impact: impactU(atk) * atk.d },
      charge: { windup: c.special ? 'special' : 'attack', windupTs: 1.6, windupUntil: 0.8, anim: 'walk', ts: 2, loop: true },
      spin: { anim: 'attack', ts: 1.2, loop: true },
      'default': { anim: c.special ? 'special' : 'attack', ts: 1 },
    },
  };
}
// joints that keep following the base clip (legs, hips, cape) while an upper-body layer plays
var LOWER = /^(base|hips|th[LR]|sn[LR]|ft[LR]|cp\d+|capeJ)$/;
var _p = new T.Vector3(), _s = new T.Vector3(), _c = new T.Color();
var _p2 = new T.Vector3(), _q = new T.Quaternion();

// ---- baked enemies: the whole model merged into ONE skinned mesh (rigidly bound to the rig's joints),
// colours in vertex colours: 2-3 draw calls per enemy instead of ~25, built once per enemy type and
// cloned for every spawn
var TEMPL = {};
function bakeTemplate(id, opts) {
  var key = id + (opts.elite ? '|e' + (opts.affix || '') : '');
  if (TEMPL[key]) return TEMPL[key];
  var R = new Rig();
  CUR = R;
  SEED = 1;
  DET = opts.detail || 0.32;
  var boss;
  try { boss = B[id](R, opts) || {}; } finally { DET = 1; CUR = null; }
  R.snap();
  R.apply({});
  R.root.updateMatrixWorld(true);
  var bb = new T.Box3().setFromObject(R.root);
  var meshes = [], sprites = [];
  R.root.traverse(function (o) { if (o.isMesh && !o.userData.noOutline) meshes.push(o); else if (o.isSprite) sprites.push(o); });
  var bones = [], bIdx = new Map();
  var boneOf = function (o) { if (!bIdx.has(o)) { bIdx.set(o, bones.length); bones.push(o); } return bIdx.get(o); };
  var parts = { lit: [], glow: [], trans: [] };
  var v = new T.Vector3(), n = new T.Vector3(), nm = new T.Matrix3(), col = new T.Color();
  meshes.forEach(function (o) {
    var m = Array.isArray(o.material) ? o.material[0] : o.material;
    if (!m) return;
    var g = o.geometry, pos = g.attributes.position, nor = g.attributes.normal;
    if (!pos || !nor) return;
    var em = m.emissive ? (m.emissive.r + m.emissive.g + m.emissive.b) * (m.emissiveIntensity || 1) : 0;
    var lum = m.color ? m.color.r + m.color.g + m.color.b : 1;
    var kind = m.transparent && (m.opacity === undefined || m.opacity < 0.95) ? 'trans' : em > 0.9 && lum < 0.6 && !m.emissiveMap ? 'glow' : 'lit';
    if (kind === 'glow') col.copy(m.emissive).multiplyScalar(Math.min(2.2, m.emissiveIntensity || 1));
    else col.copy(m.color || col.setRGB(1, 1, 1));
    if (kind === 'lit' && em > 0.3 && !m.emissiveMap) col.lerp(m.emissive, 0.35); // partly glowing surfaces keep a hint of their glow
    nm.getNormalMatrix(o.matrixWorld);
    var skin = o.isSkinnedMesh ? o : null;
    var si = skin && g.attributes.skinIndex, sw = skin && g.attributes.skinWeight;
    var rigid = skin ? -1 : boneOf(o.parent);
    var P = { pos: [], nor: [], col: [], si: [], sw: [], idx: [] };
    for (var i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
      n.fromBufferAttribute(nor, i).applyMatrix3(nm).normalize();
      P.pos.push(v.x, v.y, v.z);
      P.nor.push(n.x, n.y, n.z);
      P.col.push(col.r, col.g, col.b);
      if (skin) {
        for (var k = 0; k < 4; k++) {
          var w = sw.getComponent(i, k);
          P.si.push(w > 0 ? boneOf(skin.skeleton.bones[si.getComponent(i, k)]) : 0);
          P.sw.push(w);
        }
      } else { P.si.push(rigid, 0, 0, 0); P.sw.push(1, 0, 0, 0); }
    }
    if (g.index) for (var q = 0; q < g.index.count; q++) P.idx.push(g.index.getX(q));
    else for (var q2 = 0; q2 < pos.count; q2++) P.idx.push(q2);
    parts[kind].push(P);
  });
  // one geometry, one group per material kind
  var POS = [], NOR = [], COL = [], SI = [], SW = [], IDX = [], groups = [], kinds = [];
  ['lit', 'glow', 'trans'].forEach(function (kind) {
    if (!parts[kind].length) return;
    var start = IDX.length;
    parts[kind].forEach(function (P) {
      var base = POS.length / 3;
      Array.prototype.push.apply(POS, P.pos); Array.prototype.push.apply(NOR, P.nor); Array.prototype.push.apply(COL, P.col);
      Array.prototype.push.apply(SI, P.si); Array.prototype.push.apply(SW, P.sw);
      for (var q = 0; q < P.idx.length; q++) IDX.push(P.idx[q] + base);
    });
    groups.push([start, IDX.length - start, kinds.length]);
    kinds.push(kind);
  });
  var geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.Float32BufferAttribute(POS, 3));
  geo.setAttribute('normal', new T.Float32BufferAttribute(NOR, 3));
  geo.setAttribute('color', new T.Float32BufferAttribute(COL, 3));
  geo.setAttribute('skinIndex', new T.Uint16BufferAttribute(SI, 4));
  geo.setAttribute('skinWeight', new T.Float32BufferAttribute(SW, 4));
  geo.setIndex(POS.length / 3 > 65535 ? new T.Uint32BufferAttribute(IDX, 1) : new T.Uint16BufferAttribute(IDX, 1));
  groups.forEach(function (g) { geo.addGroup(g[0], g[1], g[2]); });
  geo.computeBoundingSphere();
  var inverses = bones.map(function (b) { return new T.Matrix4().copy(b.matrixWorld).invert(); });
  // strip the original meshes (keep the bones of skinned parts in the hierarchy)
  meshes.forEach(function (o) {
    if (o.isSkinnedMesh && o.skeleton) o.skeleton.bones.forEach(function (b) { if (b.parent === o) o.parent.attach(b); });
    if (o.parent) o.parent.remove(o);
  });
  if (!opts.elite) sprites.forEach(function (o) { if (o.parent) o.parent.remove(o); });
  var hi = opts.quality === 'high';
  var materials = kinds.map(function (k) {
    if (k === 'glow') return new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false });
    if (k === 'trans') return new T.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: 0.6, depthWrite: false, roughness: 0.6 });
    return hi ? new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0.05 }) : new T.MeshLambertMaterial({ vertexColors: true });
  });
  return (TEMPL[key] = { R: R, boss: boss, geo: geo, bones: bones, inverses: inverses, kinds: kinds, materials: materials, h0: bb.max.y > 0 ? bb.max.y : 1, bb: bb });
}
function cloneBaked(t) {
  var root = t.R.root.clone(true);
  var a = [], b = [];
  t.R.root.traverse(function (o) { a.push(o); });
  root.traverse(function (o) { b.push(o); });
  var map = new Map();
  a.forEach(function (o, i) { map.set(o, b[i]); });
  var R = new Rig();
  R.root = root;
  R.j = {};
  for (var k in t.R.j) R.j[k] = map.get(t.R.j[k]);
  R.rest = t.R.rest;
  R.glows = t.R.glows.map(function (g) { return [map.get(g[0]), g[1], g[2]]; }).filter(function (g) { return g[0]; });
  var bones = t.bones.map(function (o) { return map.get(o); });
  var mats = t.materials.map(function (m, i) { return t.kinds[i] === 'lit' ? m.clone() : m; });
  var mesh = new T.SkinnedMesh(t.geo, mats.length === 1 ? mats[0] : mats);
  root.add(mesh);
  mesh.bind(new T.Skeleton(bones, t.inverses), new T.Matrix4());
  mesh.frustumCulled = false;
  return { R: R, mesh: mesh, lit: mats[t.kinds.indexOf('lit')] || null };
}

function makeKitModel(id, opts) {
  opts = opts || {};
  var R, boss, h0, r0, baked = null;
  if (opts.bake) {
    var t = bakeTemplate(id, opts);
    var c0 = cloneBaked(t);
    R = c0.R; boss = t.boss; h0 = t.h0;
    r0 = Math.max(0.35, Math.max(Math.abs(t.bb.min.x), t.bb.max.x, Math.abs(t.bb.min.z), t.bb.max.z) * 0.8);
    baked = c0;
  } else {
    R = new Rig();
    CUR = R;
    SEED = 1;
    DET = opts.detail || 1;
    try { boss = B[id](R, opts) || {}; } finally { DET = 1; CUR = null; }
    if (boss.outline) addOutline(R.root, boss.outline, boss.outlineW || 0.012);
    // as in the BossKit viewer: the death clip dissolves the model (shader uDis) with a flash and a rising soul
    if (R.U) R.U.uDisCol.value.set(boss.disColor || (THEMES[boss.theme] || THEMES.meadows).acc);
    if (R.U && boss.clips && boss.clips.death && !boss.clips.death._wrapped) {
      var dc = boss.clips.death, df = dc.f, Sd = boss.h || 1;
      dc.f = function (p, t, u) { df(p, t, u); A(p, '$dis', sm(0.42, 1, u)); A(p, '$hit', 0.6 * env(u, 0, 0.02, 0.04, 0.14)); };
      dc._wrapped = 1;
      dc.ev = (dc.ev || []).concat([[0.52, 'burst', { at: [0, Sd * 0.45, 0], n: 90, color: boss.disColor, spd: 1.6, grav: -1.8, life: 1.8 }], [0.7, 'soul', { at: [0, Sd * 0.5, 0], color: boss.disColor }]]);
    }
    R.snap();
    R.apply({});
    R.root.updateMatrixWorld(true);
    var bb = new T.Box3().setFromObject(R.root);
    h0 = isFinite(bb.max.y) && bb.max.y > 0 ? bb.max.y : boss.h || 1;
    r0 = Math.max(0.35, Math.max(Math.abs(bb.min.x), bb.max.x, Math.abs(bb.min.z), bb.max.z) * 0.8);
  }
  var inner = new T.Group();
  inner.add(R.root);
  var group = new T.Group();
  group.add(inner);
  // every material with an emissive channel: hit flashes / elite tints are copied onto them
  var mats = new Set();
  R.root.traverse(function (o) {
    if (o.isMesh || o.isSprite) {
      o.frustumCulled = false;
      if (o.isMesh) o.castShadow = !!opts.shadows;
      (Array.isArray(o.material) ? o.material : [o.material]).forEach(function (m) { if (m && m.emissive) mats.add(m); });
    }
  });
  if (baked && baked.lit) { mats.clear(); mats.add(baked.lit); }
  var baseEm = new Map();
  mats.forEach(function (m) { baseEm.set(m, m.emissive.clone()); });
  var carrier = new T.MeshStandardMaterial({ color: 0xffffff, emissive: 0x000000 });
  var emisBase = new Map(baked ? [] : R.emis.map(function (e) { return [e[0], e[1]]; }));
  var S = h0;
  var scaleW = function () { return inner.getWorldScale(_s).x; };
  var at = function (o) {
    if (o && Array.isArray(o.at)) return inner.localToWorld(_p.set(o.at[0], o.at[1], o.at[2]));
    var j = o && o.at ? R.j[o.at] : null;
    if (!j) return inner.localToWorld(_p.set(0, S * 0.4, 0));
    return j.getWorldPosition(_p);
  };
  var theme = THEMES[boss.theme] || THEMES.meadows;
  var api = {
    shock: function (pos, o) {
      o = o || {};
      ring(_p.copy(pos).setY(pos.y + 0.1), Math.max(1.2, (o.r || 1) * S * 0.55 * scaleW()), o.dust ? 0xd8c8b0 : o.color || theme.acc, 0.6);
    },
    burst: function (pos, o) {
      o = o || {};
      var sw = scaleW();
      particles(pos, o.color || theme.acc, Math.min(30, Math.round((o.n || 60) / 3)), (o.spd || 5) * S * sw / 6, o.life || 0.9, 0.22 * Math.max(1, S * sw / 8), o.grav !== undefined ? o.grav * 2 : 12);
    },
    // a sword-swing arc of glowing particles across the model's front
    slash: function (pos, o) {
      o = o || {};
      var r = (o.r || 0.5) * S * scaleW(), rot = o.rot !== undefined ? o.rot : -0.6;
      inner.getWorldQuaternion(_q);
      for (var k = 0; k < 9; k++) {
        var a = rot - 1.2 + k * 0.3;
        _p2.set(Math.cos(a) * r, Math.sin(a) * r, 0);
        if (o.flat) _p2.set(_p2.x, 0, _p2.y);
        _p2.applyQuaternion(_q).add(pos);
        particles(_p2, k % 3 ? o.color || theme.acc : 0xffffff, 1, 1.5, 0.28, 0.16 * Math.max(1, S * scaleW() / 4), 0);
      }
    },
    stream: function (pos, dir, a, color) {
      if (Math.random() < a * 0.8) particles(_p.copy(pos).addScaledVector(dir, Math.random() * S * scaleW() * 0.6), color, 2, S * scaleW() * 0.6, 0.6, 0.3, -2);
    },
  };
  // which events this model may fire: survivors only during their ultimate / emote (not every shot)
  var evFilter = opts.events || function () { return true; };
  var fire = function (type, o, clip) {
    o = o || {};
    if (!evFilter(clip, type)) return;
    // effects the model won't show are dropped before any work (normal enemies fire these on every step / swing)
    if ((type === 'slash' || type === 'soul') && baked) return;
    if ((type === 'dust' || type === 'shake') && !opts.boss) return;
    var p = at(o).clone();
    if (type === 'shock') api.shock(p, o);
    else if (type === 'burst') api.burst(p, o);
    // animation shakes: bosses only, as a rate-limited heavy hit (hundreds of normal enemies attacking used to shake nonstop)
    else if (type === 'shake') { if (opts.boss && !opts.noShake) camShake(Math.min(0.5, (o.a || 0.2) * 1.2), 'heavy'); }
    // slash arcs and footstep dust: bosses and survivors only (hundreds of normal enemies would flood the screen)
    else if (type === 'slash') { if (!baked) api.slash(p, o); }
    else if (type === 'dust') { if (opts.boss) api.burst(p, { n: (o.n || 8) * 2, color: o.color || 0xc8bca8, spd: 0.8, grav: 0.5, life: 0.6 }); }
    else if (type === 'soul') { if (!baked) api.burst(p, { n: 30, color: o.color || theme.acc, spd: 1.2, grav: -2.5, life: 1.6 }); }
    else if (type === 'roar') {
      var c = o.color || theme.acc;
      [0, 0.18, 0.36].forEach(function (dl, i) { setTimeout(function () { api.shock(p, { color: c, r: 1.4 + i * 0.5 }); }, dl * 1000); });
      api.burst(p, { n: 90, color: c, spd: 6, grav: 0, life: 1 });
    } else if (type === 'bolt') {
      var top = p.clone().setY(p.y + S * scaleW() * 2.6);
      beam(top, p, o.color || 0xbfe8ff, 0.18, 0.25);
      api.burst(p, { n: 30, color: o.color || 0xbfe8ff, spd: 4 });
    }
  };

  // ---- clip player: base clip + optional upper-body layer, cross-fade blending, events
  var st = { cur: 'idle', ct: 0, from: {}, bw: 1, last: {}, fired: {}, cyc: 0, ts: 1, once: false, time: 0, fade: 0.3, layer: null };
  var clipOf = function (n) { return boss.clips[n] && boss.clips[n].f ? n : 'idle'; };
  var play = function (name, o) {
    o = o || {};
    name = clipOf(name);
    st.ts = o.timeScale || 1;
    if (st.cur === name && !o.restart) return;
    st.from = st.last;
    st.bw = (o.fade === undefined ? 0.25 : o.fade) > 0 ? 0 : 1;
    st.fade = Math.max(0.05, o.fade === undefined ? 0.25 : o.fade);
    st.cur = name;
    st.ct = 0;
    st.fired = {};
    st.cyc = 0;
    st.once = !!o.once;
  };
  /** Play a clip on the upper body only (the base clip keeps the legs moving). */
  var playLayer = function (name, o) {
    o = o || {};
    if (!boss.clips[name] || !boss.clips[name].f) return 0;
    st.layer = { name: name, ct: 0, ts: o.timeScale || 1, fired: {} };
    return boss.clips[name].d / (o.timeScale || 1);
  };
  var auraT = 0;
  var update = function (dt) {
    st.time += dt;
    var c = boss.clips[st.cur];
    st.ct += dt * st.ts;
    var u, i;
    if (c.loop && !st.once) {
      var cc = Math.floor(st.ct / c.d);
      if (cc !== st.cyc) { st.cyc = cc; st.fired = {}; }
      u = (st.ct / c.d) % 1;
    } else u = Math.min(1, st.ct / c.d);
    if (c.ev && dt > 0) for (i = 0; i < c.ev.length; i++) {
      if (!st.fired[i] && u >= c.ev[i][0]) {
        st.fired[i] = 1;
        R.apply(st.last); R.root.updateMatrixWorld(true); fire(c.ev[i][1], c.ev[i][2], st.cur);
      }
    }
    var p = {};
    c.f(p, c.loop && !st.once ? st.ct : Math.min(st.ct, c.d), u);
    if (st.bw < 1) {
      st.bw = Math.min(1, st.bw + dt / st.fade);
      var e = st.bw * st.bw * (3 - 2 * st.bw);
      p = blend(st.from, p, e);
    }
    // upper-body layer (attacks while running)
    if (st.layer) {
      var L = st.layer, lc = boss.clips[L.name];
      L.ct += dt * L.ts;
      var lu = Math.min(1, L.ct / lc.d);
      if (lc.ev && dt > 0) for (i = 0; i < lc.ev.length; i++) {
        if (!L.fired[i] && lu >= lc.ev[i][0]) { L.fired[i] = 1; fire(lc.ev[i][1], lc.ev[i][2], L.name); }
      }
      var pl = {};
      lc.f(pl, Math.min(L.ct, lc.d), lu);
      // fade the layer in and out a little so it doesn't pop
      var w = Math.min(1, L.ct / 0.06, (lc.d - L.ct) / 0.12);
      for (var k in pl) {
        if (LOWER.test(k)) continue;
        if (w >= 1 || !p[k]) p[k] = w >= 1 ? pl[k] : blend({ x: p[k] || Z7 }, { x: pl[k] }, w).x;
        else p[k] = blend({ x: p[k] }, { x: pl[k] }, w).x;
      }
      if (L.ct >= lc.d) st.layer = null;
    }
    st.last = p;
    R.apply(p);
    // shader effects of the kit's materials (flowing lava, sparkle, stars, neon, ghost) run on one shared
    // clock; dissolve + hit flash are per model
    FXU.uTime.value = (performance.now() / 1000) % 3600;
    if (R.U && !baked) {
      R.U.uDis.value = clamp(V(p, '$dis'), 0, 1);
      R.U.uHit.value = clamp(V(p, '$hit'), 0, 1);
    }
    var g = V(p, '$g');
    emisBase.forEach(function (ei, m) { m.emissiveIntensity = Math.max(0, ei * (1 + g * 0.75)); });
    for (i = 0; i < R.glows.length; i++) {
      var gl = R.glows[i];
      gl[0].scale.setScalar(gl[1] * Math.max(0.05, 1 + g * 0.35));
      gl[0].material.opacity = clamp(gl[2] * (1 + g * 0.4), 0, 1);
    }
    if (boss.tick) boss.tick(R, st.time, p, dt, api);
    // skin / elite aura: particles drifting around the model
    if (boss.aura && dt > 0 && !opts.noAura) {
      auraT -= dt;
      if (auraT <= 0) {
        auraT = 1.2 / Math.max(8, boss.aura.n || 50);
        var sw2 = scaleW(), a = Math.random() * TAU, rr = r0 * sw2 * (0.4 + Math.random() * 0.8);
        var pos = inner.localToWorld(_p.set(0, 0, 0)).add(new T.Vector3(Math.cos(a) * rr, Math.random() * S * sw2 * 1.05, Math.sin(a) * rr));
        var dark = boss.aura.type === 'smoke', up = boss.aura.type === 'snow' ? 2 : -2.5;
        particles(pos, boss.aura.color, 1, 0.4, dark ? 1.2 : 0.9, (dark ? 0.32 : 0.1) * Math.max(1, S * sw2 / 2.5), up);
      }
    }
    // hit flash / elite tint from the carrier material
    var ce = carrier.emissive;
    if (ce.r + ce.g + ce.b > 0.001 || st.tinted) {
      st.tinted = ce.r + ce.g + ce.b > 0.001;
      mats.forEach(function (m) {
        var b0 = baseEm.get(m);
        m.emissive.copy(b0).add(_c.copy(ce).multiplyScalar(1 / (m.emissiveIntensity || 1)));
      });
    }
  };
  var actions = {};
  Object.keys(boss.clips).forEach(function (name) { var c = boss.clips[name]; if (c && c.f) actions[name] = { getClip: function () { return { duration: c.d }; } }; });
  var anim = { kit: { play: play, layer: playLayer, update: update, state: st }, mixer: { update: update }, actions: actions, cur: null, speed: {}, cfg: kitCfg(boss) };
  play('idle', { fade: 0 });
  update(0);
  return { group: group, mat: carrier, anim: anim, boss: boss, rig: R, inner: inner, h0: h0, baked: !!baked };
}

var prebuilt = {}; // key -> [ready instances built ahead of time]
function warmUp(obj) {
  var g = globalThis.__G, r = g && g.renderer;
  if (!r) return;
  try {
    var seen = new Set();
    obj.traverse(function (o) {
      (o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []).forEach(function (m) {
        ['map', 'bumpMap', 'roughnessMap', 'emissiveMap', 'alphaMap'].forEach(function (k) {
          var t = m[k];
          if (t && !seen.has(t)) { seen.add(t); r.initTexture(t); }
        });
      });
    });
    if (g.scene && g.camera) r.compile(obj, g.camera, g.scene);
  } catch (_) {}
}
var keyOf = function (id, o) { return id + (o && o.elite ? '|e' + (o.affix || '') : '') + (o && o.skin ? '|s' + o.skin : '') + (o && o.bake ? '|b' : ''); };
/** Build one instance of `id` in idle time (models take 20-260 ms to build). */
function prewarmKit(id, opts) {
  if (!B[id]) return;
  var key = keyOf(id, opts);
  if (prebuilt[key] && prebuilt[key].length) return;
  (prebuilt[key] = prebuilt[key] || []).push(null);
  var go = function () {
    var m = makeKitModel(id, opts);
    prebuilt[key] = prebuilt[key].filter(Boolean);
    prebuilt[key].push(m);
    warmUp(m.group);
  };
  if (typeof requestIdleCallback === 'function') requestIdleCallback(go, { timeout: 1500 }); else setTimeout(go, 50);
}
/** A ready model `height` metres tall: { group, mat, anim, boss, rig, inner }. */
function buildKitModel(id, height, opts) {
  if (!B[id]) return null;
  var key = keyOf(id, opts), list = prebuilt[key];
  var ready = list && list.length && list[list.length - 1];
  var m = ready ? list.pop() : makeKitModel(id, opts);
  if (ready && !(opts && opts.noSpare)) prewarmKit(id, opts);
  m.inner.scale.setScalar((height || m.h0) / m.h0);
  m.anim.kit.play('idle', { fade: 0, restart: true });
  return m;
}
KitAPI.buildKitModel = buildKitModel;
KitAPI.prewarmKit = prewarmKit;
KitAPI.makeKitModel = makeKitModel;

})();
/* BossKit — survivors, weapons, skins */
(function(){'use strict';
var K=BossKit._,T=K.T,B=K.B,mat=K.mat,emat=K.emat,blob=K.blob,limb=K.limb,tube=K.tube,cone=K.cone,crystal=K.crystal,lathe=K.lathe,skinTube=K.skinTube,A=K.A,V=K.V,sm=K.sm,env=K.env,clamp=K.clamp,lerp=K.lerp,h3=K.h3,LR=K.LR;
var PI=Math.PI,TAU=PI*2,sin=Math.sin,cos=Math.cos,abs=Math.abs,max=Math.max,min=Math.min,floor=Math.floor;
K.THEMES.studio={top:0x1c2236,bot:0x4a5068,gr:0x3a3e4e,fog:0x2e3446,key:0xfff4e8,ki:2.8,rim:0x8ab4ff,ri:2.6,ht:0xc8d4ff,hb:0x2a2a34,hi:.8,part:'motes',pc:0xbfd0ff,acc:0x8ab4ff,exp:1.05};
K.THEMES.bloom={top:0xf0b8d0,bot:0xfff0e8,gr:0x9ac87a,fog:0xf8e0e8,key:0xfff4e8,ki:2.8,rim:0xffb0d0,ri:2.2,ht:0xffe0f0,hb:0x6a8a4a,hi:.9,part:'pollen',pc:0xffc8e0,acc:0xff8ac0,exp:1.0};
K.THEMES.neon={top:0x07061a,bot:0x2a0a3a,gr:0x120c22,fog:0x140a28,key:0xd0c8ff,ki:1.6,rim:0x2affe8,ri:3.4,ht:0x5a2a8a,hb:0x0a1a2a,hi:.6,part:'motes',pc:0x2affe8,acc:0xff3ad8,exp:1.15};
K.THEMES.spectral={top:0x0a1a22,bot:0x2a4a50,gr:0x1a2a30,fog:0x1a3038,key:0xd8fff8,ki:1.8,rim:0x9affe8,ri:3,ht:0x4a8a88,hb:0x0a1416,hi:.7,part:'motes',pc:0x9affe8,acc:0x9affe8,exp:1.1};

/* ---------------- skin styles ---------------- */
var STY={
 classic:{theme:'studio'},
 rival:{theme:'studio',swap:1,outline:0xff2a3a,aura:'streak',auraC:0xff4a5a,emote:'rival'},
 frost:{theme:'peaks',pal:{main:0xeaf6ff,sec:0xa8dcff,cloth:0xd2eaff,cloth2:0x8ac8f0,metal:0xc8ecff,metal2:0x9fd8ff,leather:0x6a9ac8,acc:0x6ad8ff,glow:0x8ae8ff,skin:0xcfe4f4,hair:0xf4fbff,wood:0xa8d0f0,eye:0x8ae8ff},surf:'frost',attach:'icecrown',aura:'snow',auraC:0xffffff,emote:'frost'},
 inferno:{theme:'caldera',pal:{main:0x2a1a16,sec:0x3a2420,cloth:0x241614,cloth2:0x3a1a10,metal:0x3a2a24,metal2:0x4a2a1a,leather:0x1a100c,acc:0xff6a1a,glow:0xff7a20,skin:0x2a1a14,hair:0xff5a10,wood:0x2a1a12,eye:0xffc040},surf:'lava',attach:'flames',aura:'embers',auraC:0xff8a2a,emote:'inferno'},
 'void':{theme:'void',pal:{main:0x140c28,sec:0x221640,cloth:0x0e0820,cloth2:0x1a1030,metal:0x2a1a4a,metal2:0x3a2a5a,leather:0x0e0a18,acc:0xb46aff,glow:0xc08aff,skin:0x1a1030,hair:0x2a1a4a,wood:0x1a1030,eye:0xd8a8ff},surf:'stars',attach:'orbs',aura:'smoke',auraC:0x3a1a6a,outline:0xa64aff,emote:'void'},
 gold:{theme:'throne',pal:{main:0xe8b84a,sec:0xf4d27a,cloth:0xc89a3a,cloth2:0xf0d890,metal:0xf0c860,metal2:0xffe8a0,leather:0xa87a2a,acc:0xfff0b0,glow:0xffe08a,skin:0xe8b84a,hair:0xffd870,wood:0xc89a3a,eye:0xfff8e0},surf:'gold',attach:'crown',aura:'sparkle',auraC:0xffe08a,emote:'gold'},
 neon:{theme:'neon',pal:{main:0x12142a,sec:0x1c2038,cloth:0x161a2c,cloth2:0x22264a,metal:0x22263a,metal2:0x2a2e4a,leather:0x0e1020,acc:0x2affe8,glow:0xff3ad8,eye:0x2affe8,hair:0xff3ad8,wood:0x1a1c30},surf:'neon',attach:'holo',aura:'holo',auraC:0x2affe8,outline:0xff3ad8,emote:'neon'},
 bloom:{theme:'bloom',pal:{main:0xf6cada,sec:0xb8e08a,cloth:0xfbe6ee,cloth2:0x9ad070,metal:0xe8d0b0,metal2:0xf0b8c8,leather:0x8aa860,acc:0xff7ab0,glow:0xff9ad0,hair:0xffb0d0,wood:0x8a6a4a,eye:0xff5aa0},surf:'soft',attach:'flowers',aura:'petals',auraC:0xff9ac8,emote:'bloom'},
 spectral:{theme:'spectral',pal:{main:0x8ae8d8,sec:0x5ac8c0,cloth:0x6ad0c8,cloth2:0x4ab0a8,metal:0xa8f0e8,metal2:0xc8fff8,leather:0x3a9890,acc:0xd8fff8,glow:0xbffff4,skin:0x9af0e0,hair:0xd8fff8,wood:0x6ad0c8,eye:0xffffff},surf:'ghost',attach:'wisps',aura:'wisp',auraC:0x9affe8,emote:'spectral'}
};
function palette(base,style){var s=STY[style]||{},P={};for(var k in base)P[k]=base[k];if(s.swap){var t=P.main;P.main=P.sec;P.sec=t;t=P.cloth;P.cloth=P.cloth2!==undefined?P.cloth2:P.cloth;P.cloth2=t;P.acc=0xff3a4a;P.glow=0xff3a4a;P.eye=0xff3a4a;}if(s.pal)for(k in s.pal)P[k]=s.pal[k];return P;}
function MF(P,style){var cache={},s=STY[style]||{};
 return function(role){if(cache[role])return cache[role];var c=P[role]!==undefined?P[role]:(role==='cloth2'?P.cloth:role==='metal2'?P.metal:0x888888),o;
  switch(role){case 'skin':o={r:.55,sheen:0xffd8c8,b:'skin',bs:.3};break;case 'cloth':case 'cloth2':o={r:.85,b:'fur',bs:.6,rep:[3,3],sheen:c};break;case 'leather':o={r:.6,b:'skin',bs:.6};break;
   case 'metal':case 'metal2':o={m:.85,r:.3,b:'scale',bs:.12,rep:[3,3]};break;case 'main':case 'sec':o={r:.42,cc:.4,b:'skin',bs:.25};break;case 'hair':o={r:.5,b:'fur',bs:1,rep:[2,4],sheen:c};break;case 'wood':o={r:.75,b:'bark',bs:1,rep:[1,3]};break;
   case 'glow':return cache[role]=emat(P.glow,3.2);case 'acc':o={r:.35,m:.3,e:P.acc,ei:.6};break;case 'eye':return cache[role]=emat(P.eye!==undefined?P.eye:P.glow,4);case 'dark':o={r:.55};c=P.dark!==undefined?P.dark:0x141218;break;case 'white':o={r:.4};c=0xf4f2ee;break;default:o={r:.5};}
  var sf=s.surf;if(sf&&role!=='glow'&&role!=='eye'){if(sf==='lava'&&role!=='dark'){o.e=0xff5a10;o.em='crack';o.ei=1.5;o.rep=[2,2];o.erep=[2,2];o.m=0;o.r=.8;o.cc=undefined;o.sheen=undefined;}else if(sf==='stars'){o.e=0xffffff;o.em='stars';o.ei=1.3;o.r=.5;o.m=0;}else if(sf==='gold'&&role!=='dark'){o.m=.8;o.r=.3;o.cc=.6;o.sheen=undefined;o.e=0x7a5410;o.ei=.55;o.fx='sparkle';}else if(sf==='frost'){o.cc=1;o.ccr=.1;o.r=.25;o.e=0x6ad8ff;o.em='spots';o.ei=.3;o.fx='sparkle';}else if(sf==='neon'&&role!=='skin'&&role!=='white'){o.e=P.acc;o.em='rune';o.ei=1.4;o.erep=[2,2];}else if(sf==='ghost'){o.op=.62;o.e=P.glow;o.ei=.35;o.dw=1;o.cc=undefined;o.sheen=undefined;o.fx='ghost';}else if(sf==='soft'&&role!=='dark'){o.sheen=0xffffff;o.e=P.glow;o.ei=.1;o.fx='ghost';}}
  return cache[role]=mat(c,o);};}

/* ---------------- body ---------------- */
function heroBody(R,M,o){o=o||{};var bk=o.bulk||1;var d={hip:.9,sp0:.05,spine:.22,chest:.27,neck:.06,sh:.2*bk,shY:.22,ua:.29,fa:.27,hipW:.1*bk,th:.45,sn:.45,armOut:.1,elb:-.15};if(o.dims)for(var k in o.dims)d[k]=o.dims[k];
 K.biped(R,d);
 R.add('hips',blob(.16*bk,.12,.12,{n:.02}),M(o.hipsM||'cloth'));R.add('spine',blob(.155*bk,.17,.115,{n:.02}),M(o.bellyM||o.torsoM||'main'),0,.1,0);R.add('chest',blob(.2*bk,.19,.135,{n:.02}),M(o.torsoM||'main'),0,.11,0);R.add('hips',blob(.15*bk,.1,.11,{n:.01}),M(o.bellyM||o.torsoM||'main'),0,.1,0);
 R.add('neck',limb(.045,.05,.1),M('skin'),0,.08,0);
 if(!o.noHead){R.add('head',blob(.13,.145,.13,{n:.01}),M(o.headM||'skin'),0,.13,.01);}
 if(o.eyes!==false)LR.forEach(function(e){var s=e[1];R.add('head',blob(.021,.027,.012,{n:0}),M(o.eyeM||'dark'),s*.05,.145,.124);if(!o.eyeM)R.add('head',new T.SphereGeometry(.006,8,6),M('white'),s*.044,.155,.134);R.add('head',new T.BoxGeometry(.04,.009,.012),M('hair'),s*.052,.188,.122,0,0,-s*.15);});if(!o.noHead&&o.eyes!==false){R.add('head',blob(.016,.02,.018,{n:0}),M(o.headM||'skin'),0,.115,.135);R.add('head',new T.BoxGeometry(.035,.006,.01),M('dark'),0,.075,.125);}
 LR.forEach(function(e){var n=e[0];R.add('sh'+n,blob(.062*bk,.062,.062),M(o.armM||'main'));R.add('ua'+n,limb(.05*bk,.044*bk,d.ua,{bulge:.1}),M(o.armM||'main'));R.add('fa'+n,limb(.043*bk,.038*bk,d.fa),M(o.foreM||o.armM||'main'));R.add('fa'+n,new T.SphereGeometry(.045*bk,16,12),M(o.armM||'main'));R.add('hd'+n,blob(.045*bk,.052,.04),M(o.handM||'skin'),0,-.03,0);
  R.add('th'+n,limb(.068*bk,.055*bk,d.th,{bulge:.08}),M(o.legM||'sec'));R.add('sn'+n,limb(.053*bk,.045*bk,d.sn),M(o.legM||'sec'));R.add('sn'+n,limb(.062*bk,.058*bk,.2),M(o.bootM||'leather'),0,-.26,0);R.add('ft'+n,blob(.06*bk,.05,.105),M(o.bootM||'leather'),0,.045,.035);});
 return d;}
function cape(R,M,role,len,w,y){var cp=R.J('chest','capeJ',0,y||.24,-.13);cp.rotation.x=.1;var st=skinTube(len||.95,5,function(t){return (w||.17)+t*.1;},M(role||'cloth'),{rs:20,flat:.18});cp.add(st.mesh);st.bones.forEach(function(b,k){R.reg('cp'+k,b);});return st;}
function capeAnim(p,t,a,run){for(var k=1;k<=5;k++)A(p,'cp'+k,(run?.18:0)+a*.05*sin(t*(run?9:1.6)-k*.7),0,a*.03*sin(t*1.1-k*.5));}
function hood(R,M,role,o){o=o||{};R.add('head',blob(.165,.175,.17,{n:.03,ps:PI/2+.75,pl:TAU-1.5,tl:PI*.78}),M(role),0,.14,-.005,-.15,0,0);if(o.tip)R.add('head',tube([[0,.28,-.08],[0,.3,-.2],[0,.2,-.3]],.05,.01),M(role));}

/* ---------------- weapons (forward = -Y in hand space, hand +Z = up when aiming) ---------------- */
var WP={
 pistol:function(R,M,par,mz){var g=R.J(par,null,0,-.02,0);R.add(g,new T.BoxGeometry(.055,.28,.085),M('metal'),0,-.12,.07);R.add(g,new T.BoxGeometry(.065,.12,.06),M('main'),0,-.2,.115);R.add(g,new T.BoxGeometry(.045,.07,.13),M('dark'),0,.0,0,.25,0,0);for(var i=0;i<3;i++)R.add(g,new T.TorusGeometry(.034,.008,6,16),M('glow'),0,-.06-i*.05,.07,PI/2,0,0);R.add(g,new T.CylinderGeometry(.018,.022,.05,12),M('glow'),0,-.285,.075);R.reg(mz,R.J(g,null,0,-.32,.075));},
 club:function(R,M,par){var g=R.J(par,'wpn',0,-.03,.02);g.rotation.x=-.5;R.add(g,limb(.035,.05,.25),M('leather'),0,.08,0);R.add(g,limb(.05,.11,.78,{n:.12}),M('wood'),0,-.05,0);for(var i=0;i<9;i++){var a=i*2.3,y=-.45-i*.04;R.add(g,cone(.018,.1,8),M('metal'),cos(a)*.09,y,sin(a)*.09,0,0,0).lookAt(cos(a)*3,y,sin(a)*3);}R.add(g,new T.TorusGeometry(.1,.016,8,24),M('metal'),0,-.35,0,PI/2);R.add(g,new T.TorusGeometry(.115,.016,8,24),M('metal'),0,-.62,0,PI/2);R.reg('tipW',R.J(g,null,0,-.85,0));},
 hammer:function(R,M,par){var g=R.J(par,'wpn',0,-.03,.02);g.rotation.x=-.5;R.add(g,limb(.025,.025,.75),M('wood'),0,.15,0);var hd=R.J(g,null,0,-.62,0);R.add(hd,new T.CylinderGeometry(.1,.1,.32,24),M('metal'),0,0,0,0,0,PI/2);R.add(hd,new T.CylinderGeometry(.115,.115,.04,24),M('main'),.14,0,0,0,0,PI/2);R.add(hd,new T.CylinderGeometry(.115,.115,.04,24),M('main'),-.14,0,0,0,0,PI/2);R.add(hd,new T.SphereGeometry(.05,16,12),M('glow'),0,0,.1);R.glow(hd,0xffd27a,.35,0,0,.12,.7);R.reg('tipW',hd);},
 shield:function(R,M,par){var g=R.J(par,'shld',.07,-.14,0);R.add(g,blob(.03,.24,.24,{n:0}),M('metal'),0,0,0);R.add(g,new T.TorusGeometry(.235,.02,8,40),M('main'),.01,0,0,0,PI/2,0);R.add(g,new T.SphereGeometry(.06,20,14),M('glow'),.035,0,0);for(var i=0;i<8;i++){var a=i/8*TAU;R.add(g,cone(.018,.1,6),M('main'),.03,cos(a)*.11,sin(a)*.11).rotation.set(a+PI/2,0,0);}},
 staff:function(R,M,par,head){var g=R.J(par,'wpn',0,-.02,.02);g.rotation.x=1.0;R.add(g,limb(.022,.026,1.45,{n:.08}),M('wood'),0,.85,0);R.reg('tipW',R.J(g,null,0,.98,0));head(R,M,R.j.tipW);},
 bow:function(R,M,par){var g=R.J(par,'wpn',0,-.02,0);R.add(g,tube([[0,.07,.62],[0,-.03,.45],[0,-.06,.25],[0,-.02,.08],[0,-.02,-.08],[0,-.06,-.25],[0,-.03,-.45],[0,.07,-.62]],.022,.022,{prof:function(t){return .012+.014*sin(t*PI);}}),M('wood'));R.add(g,new T.CylinderGeometry(.004,.004,1.24,6),M('white'),0,.07,0,PI/2,0,0);R.add(g,new T.CylinderGeometry(.03,.03,.14,12),M('leather'),0,-.02,0,PI/2,0,0);
  var ar=R.J(g,'arrow',0,.07,0);R.add(ar,new T.CylinderGeometry(.006,.006,.72,6),M('wood'),0,-.36,0);R.add(ar,cone(.016,.07,8),M('metal'),0,-.72,0,PI,0,0);R.add(ar,new T.BoxGeometry(.002,.08,.04),M('acc'),0,-.02,0);R.reg('mzB',R.J(g,null,0,-.75,0));},
 launcher:function(R,M,par){var g=R.J(par,'wpn',0,-.04,.06);R.add(g,new T.CylinderGeometry(.06,.06,.5,20),M('metal'),0,-.18,.08);R.add(g,new T.CylinderGeometry(.075,.075,.06,20),M('acc'),0,-.43,.08);R.add(g,new T.CylinderGeometry(.11,.11,.14,8),M('main'),0,-.02,.07,0,0,0);for(var i=0;i<6;i++){var a=i/6*TAU;R.add(g,new T.SphereGeometry(.03,10,8),M('glow'),cos(a)*.08,-.02,.07+sin(a)*.08);}R.add(g,new T.BoxGeometry(.05,.08,.16),M('dark'),0,.06,-.02,.3,0,0);R.add(g,new T.BoxGeometry(.06,.25,.05),M('leather'),0,.2,.08);R.reg('mz',R.J(g,null,0,-.47,.08));},
 gauntlet:function(R,M,par){var g=R.J(par,null,0,-.04,0);R.add(g,blob(.065,.06,.055,{n:0}),M('metal'));for(var i=-1;i<=2;i++)R.add(g,new T.SphereGeometry(.018,10,8),M('metal2'),(i-.5)*.03,-.055,.035);R.add(g,limb(.055,.05,.14),M('cloth2'),0,.15,0);R.glow(g,0xbff0ff,.18,0,-.05,.04,.4);},
 minigun:function(R,M,par){var g=R.J(par,'wpn',0,-.04,.05);R.add(g,new T.BoxGeometry(.16,.3,.16),M('metal'),0,0,.06);var sp=R.J(g,'spin',0,-.2,.06);for(var i=0;i<6;i++){var a=i/6*TAU;R.add(sp,new T.CylinderGeometry(.018,.018,.55,10),M('metal2'),cos(a)*.045,-.27,sin(a)*.045);}R.add(sp,new T.TorusGeometry(.065,.012,8,24),M('acc'),0,-.45,0,PI/2);R.add(sp,new T.TorusGeometry(.065,.012,8,24),M('acc'),0,-.15,0,PI/2);R.add(g,new T.BoxGeometry(.12,.18,.12),M('main'),.12,.02,.05);R.add(g,tube([[.12,.08,.05],[.2,.25,-.05],[.15,.45,-.15]],.03,.03,{rs:8}),M('glow'));R.reg('mz',R.J(sp,null,0,-.56,0));},
 dagger:function(R,M,par,mz){var g=R.J(par,null,0,-.03,0);R.add(g,limb(.016,.016,.11),M('leather'),0,.06,0);R.add(g,new T.BoxGeometry(.1,.018,.025),M('metal2'),0,-.05,0);R.add(g,tube([[0,-.05,0],[0,-.2,.02],[0,-.34,-.01],[0,-.42,-.06]],.03,.002,{flat:1}),M('metal')).scale.x=.25;R.add(g,new T.BoxGeometry(.004,.3,.004),M('glow'),.008,-.22,.02);R.reg(mz,R.J(g,null,0,-.4,0));},
 rifle:function(R,M,par){var g=R.J(par,'wpn',0,-.04,.06);R.add(g,new T.BoxGeometry(.06,.5,.1),M('main'),0,-.1,.06);R.add(g,new T.CylinderGeometry(.018,.018,.55,12),M('metal'),0,-.62,.08);R.add(g,new T.CylinderGeometry(.032,.032,.2,14),M('dark'),0,-.95,.08);R.add(g,new T.CylinderGeometry(.03,.03,.28,14),M('metal'),0,-.2,.16);R.add(g,new T.CircleGeometry(.026,16),M('glow'),0,-.06,.16,PI/2,0,0);R.add(g,new T.BoxGeometry(.05,.22,.12),M('leather'),0,.24,.02);R.add(g,new T.BoxGeometry(.04,.06,.1),M('dark'),0,-.12,-.02);R.reg('mz',R.J(g,null,0,-1.06,.08));},
 flask:function(R,M,par){var g=R.J(par,'wpn',0,-.08,.02);R.add(g,new T.SphereGeometry(.07,24,18),mat(0x7aff5a,{r:.1,op:.55,cc:1,e:0x5aff3a,ei:.6}));R.add(g,new T.SphereGeometry(.05,16,12),emat(0x7aff3a,2.5));R.add(g,new T.CylinderGeometry(.02,.025,.06,10),mat(0xd8ffd0,{r:.1,op:.6}),0,.08,0);R.add(g,new T.CylinderGeometry(.022,.022,.025,10),M('wood'),0,.115,0);R.glow(g,0x7aff5a,.35,0,0,0,.6);R.reg('mz',g);},
 spear:function(R,M,par){var g=R.J(par,'wpn',0,-.02,.02);g.rotation.x=-.25;R.add(g,limb(.02,.02,1.7),M('wood'),0,.55,0);R.add(g,cone(.05,.25,10),M('white'),0,-1.15,0,PI,0,0);R.add(g,new T.TorusGeometry(.028,.01,6,16),M('leather'),0,-1.12,0,PI/2);for(var i=0;i<3;i++)R.add(g,new T.BoxGeometry(.006,.12,.04),M('acc'),.04*cos(i*2),-1.05,.04*sin(i*2),0,i*2,.3);R.reg('tipW',R.J(g,null,0,-1.4,0));},
 coin:function(R,M,par){var g=R.J(par,'wpn',0,-.07,.04);var c=R.J(g,'coin');R.add(c,new T.CylinderGeometry(.06,.06,.012,32),mat(0xffcc3a,{m:1,r:.2}),0,0,0,PI/2,0,0);R.add(c,new T.TorusGeometry(.06,.006,8,32),mat(0xffe08a,{m:1,r:.15}));R.glow(c,0xffe08a,.25,0,0,.02,.6);R.reg('mz',g);}
};
var HEADS={
 fire:function(R,M,p){R.add(p,tube([[0,-.05,0],[.07,.05,0],[.05,.14,0]],.02,.006),M('metal'));R.add(p,tube([[0,-.05,0],[-.07,.05,0],[-.05,.14,0]],.02,.006),M('metal'));R.add(p,tube([[0,-.05,0],[0,.05,.07],[0,.14,.05]],.02,.006),M('metal'));R.add(p,new T.SphereGeometry(.065,24,18),emat(0xff7a20,4,'lava'),0,.08,0);R.glow(p,0xff7a20,.55,0,.08,0,.9);},
 ice:function(R,M,p){var ice=mat(0xa8ecff,{r:.06,op:.85,dw:1,cc:1,e:0x3ab8ff,ei:.9,flat:1});R.add(p,crystal(.05,.32),ice,0,-.02,0);R.add(p,crystal(.03,.18),ice,.05,-.03,0,0,0,-.5);R.add(p,crystal(.03,.18),ice,-.05,-.03,0,0,0,.5);var fl=R.J(p,'floatC',0,.36,0);R.add(fl,crystal(.04,.12),ice,0,0,0);R.glow(p,0x8ae8ff,.6,0,.2,0,.6);},
 skull:function(R,M,p){R.add(p,blob(.07,.075,.075,{n:.04}),M('white'),0,.04,0);LR.forEach(function(e){R.add(p,new T.SphereGeometry(.018,10,8),emat(0x7aff7a,4),e[1]*.025,.05,.06);});R.add(p,new T.BoxGeometry(.05,.02,.02),M('dark'),0,0,.065);R.glow(p,0x7aff7a,.45,0,.06,.04,.7);R.add(p,tube([[0,.09,0],[.04,.18,-.02],[0,.26,0]],.025,.004),emat(0x5aff5a,2.5));},
 hourglass:function(R,M,p){var hg=R.J(p,'hg',0,.06,0);R.add(hg,new T.CylinderGeometry(.06,.06,.015,24),M('metal'),0,.09,0);R.add(hg,new T.CylinderGeometry(.06,.06,.015,24),M('metal'),0,-.09,0);var gl=mat(0xd8f0ff,{r:.05,op:.4,cc:1});R.add(hg,lathe([[0,-.085],[.045,-.07],[.05,-.04],[.012,0],[.05,.04],[.045,.07],[0,.085]],24),gl);R.add(hg,cone(.035,.04,16),emat(0x8ab4ff,3),0,-.08,0);for(var i=0;i<3;i++)R.add(hg,new T.CylinderGeometry(.006,.006,.18,6),M('metal'),cos(i*2.1)*.055,0,sin(i*2.1)*.055);R.glow(hg,0x8ab4ff,.4,0,0,0,.6);},
 rod:function(R,M,p){R.add(p,new T.CylinderGeometry(.035,.05,.05,16),M('metal'),0,0,0);for(var i=0;i<4;i++)R.add(p,new T.TorusGeometry(.045-i*.008,.008,6,20),mat(0xc87a3a,{m:1,r:.3}),0,.04+i*.03,0,PI/2);R.add(p,new T.SphereGeometry(.05,20,14),emat(0x8ad8ff,4),0,.2,0);R.glow(p,0x8ad8ff,.6,0,.2,0,.8);}
};

/* ---------------- holds & attacks ---------------- */
var HOLD={
 pistols:function(p,k){LR.forEach(function(e){A(p,'ua'+e[0],-1.35*k,0,e[1]*.12*k);A(p,'fa'+e[0],-.25*k);});},
 gun2:function(p,k){A(p,'uaR',-1.15*k,0,.12*k);A(p,'faR',-.35*k);A(p,'uaL',-1.2*k,0,-.5*k);A(p,'faL',-.6*k);A(p,'chest',0,.15*k);},
 bow:function(p,k){A(p,'uaL',-1.5*k,0,.05*k);A(p,'uaR',-1.35*k,0,.25*k);A(p,'faR',-1.5*k);A(p,'chest',0,.35*k);A(p,'head',0,-.3*k);},
 staff:function(p,k){A(p,'uaR',-.25*k,0,-.08*k);A(p,'faR',-.6*k);},
 melee:function(p,k){A(p,'uaR',-.2*k);A(p,'faR',-.5*k);},
 dual:function(p,k){LR.forEach(function(e){A(p,'ua'+e[0],-.45*k,0,e[1]*.15*k);A(p,'fa'+e[0],-1.0*k);});},
 fists:function(p,k){LR.forEach(function(e){A(p,'ua'+e[0],-.7*k,0,e[1]*.2*k);A(p,'fa'+e[0],-1.9*k);});},
 light:function(p,k){A(p,'faR',-.5*k);A(p,'uaR',-.15*k);}
};
function legsRun(p,t,f,a){var w=t*TAU*f;LR.forEach(function(e,i){var n=e[0],ph=i?PI:0,c=sin(w+ph),k=cos(w+ph);A(p,'th'+n,-c*.75*a);A(p,'sn'+n,.15+1.25*max(0,k)*a);A(p,'ft'+n,c*.25*a-.15*max(0,k));});A(p,'hips',0,.15*sin(w)*a,0,0,-.05*abs(sin(w))*a+.02,0);A(p,'chest',.18*a,-.18*sin(w)*a);return w;}
function ATK(type,c){var acc=c.P.glow;switch(type){
 case 'pistols':return {d:.9,f:function(p,t,u){HOLD.pistols(p,1);var r=env(u,.08,.12,.16,.4),l=env(u,.5,.54,.58,.82);A(p,'uaR',-.3*r);A(p,'faR',-.35*r);A(p,'uaL',-.3*l);A(p,'faL',-.35*l);A(p,'chest',0,.08*(r-l));A(p,'$g',r+l);},ev:[[.1,'shot',{at:'mzR',color:acc,spd:16,size:.06}],[.1,'burst',{at:'mzR',n:8,color:acc,spd:1.2,up:0,life:.25,size:.5}],[.52,'shot',{at:'mzL',color:acc,spd:16,size:.06}],[.52,'burst',{at:'mzL',n:8,color:acc,spd:1.2,up:0,life:.25,size:.5}]]};
 case 'overhead':return {d:1.15,f:function(p,t,u){var wd=sm(0,.36,u)*(1-sm(.4,.5,u)),hit=sm(.4,.5,u)*(1-sm(.75,1,u));A(p,'uaR',-.2-2.7*wd-.5*hit,0,-.1*wd);A(p,'faR',-.5-.3*wd);if(c.two){A(p,'uaL',-2.7*wd-.5*hit,0,.1*wd);A(p,'faL',-.3*wd);}else HOLD.light(p,0);A(p,'chest',-.3*wd+.45*hit);A(p,'hips',0,0,0,0,-.08*hit);LR.forEach(function(e){A(p,'th'+e[0],-.35*hit);A(p,'sn'+e[0],.7*hit);A(p,'ft'+e[0],-.35*hit);});A(p,'$g',hit);},ev:[[.42,'slash',{at:'chest',r:.55,rot:.5,color:acc}],[.47,'shock',{at:'tipW',r:.9,color:acc}],[.47,'burst',{at:'tipW',n:40,color:acc}],[.47,'dust',{at:'tipW',n:22,size:1.6}],[.47,'shake',{a:.2}]]};
 case 'cast':return {d:1.1,f:function(p,t,u){var up=sm(0,.35,u)*(1-sm(.38,.5,u)),th=sm(.38,.5,u)*(1-sm(.75,1,u));HOLD.staff(p,1-up-th);A(p,'uaR',-2.2*up-1.4*th);A(p,'faR',-.2*up);A(p,'wpn',-.6*th);A(p,'uaL',-.8*up,0,.4*up);A(p,'chest',-.15*up+.15*th);A(p,'$g',up+1.5*th);},ev:[[.46,'shot',{at:'tipW',color:acc,spd:9,size:.16,big:1}],[.46,'burst',{at:'tipW',n:30,color:acc,spd:2}]]};
 case 'bow':return {d:1.2,f:function(p,t,u){HOLD.bow(p,1);var dr=sm(.05,.5,u)*(1-sm(.58,.62,u));A(p,'faR',-.3*dr);A(p,'uaR',.15*dr);A(p,'arrow',0,0,0,0,.12*dr);A(p,'$g',dr);},ev:[[.6,'shot',{at:'mzB',color:acc,spd:22,size:.05}]]};
 case 'launcher':return {d:1.0,f:function(p,t,u){HOLD.gun2(p,1);var r=env(u,.12,.16,.2,.55);A(p,'chest',-.2*r);A(p,'uaR',-.25*r);A(p,'uaL',-.25*r);A(p,'base',0,0,0,0,0,-.05*r);},ev:[[.14,'shot',{at:'mz',color:acc,spd:7,size:.12,grav:5,up:.35,big:1,life:1.2}],[.14,'burst',{at:'mz',n:16,color:0xd8d0c0,spd:1.5,up:.5,life:.6,dark:1,size:1.2}]]};
 case 'rifle':return {d:1.1,f:function(p,t,u){HOLD.gun2(p,1);var r=env(u,.15,.18,.22,.6);A(p,'chest',-.12*r);A(p,'uaR',-.18*r);A(p,'uaL',-.18*r);A(p,'head',0,0,.1);},ev:[[.17,'beam',{at:'mz',color:acc,len:3.5}],[.17,'shot',{at:'mz',color:acc,spd:30,size:.05}]]};
 case 'minigun':var ev=[];for(var i=0;i<12;i++)ev.push([.08+i*.07,'shot',{at:'mz',color:acc,spd:18,size:.045,jit:.12}]);return {d:1.2,f:function(p,t,u){HOLD.gun2(p,1);var on=env(u,0,.06,.85,.95);A(p,'chest',.02*sin(t*70)*on,.02*sin(t*55)*on);A(p,'$spin',on);A(p,'$g',on);},ev:ev};
 case 'palm':return {d:.95,f:function(p,t,u){HOLD.fists(p,1-env(u,.3,.4,.55,.8));var s=env(u,.3,.42,.55,.85);A(p,'uaR',-.85*s,0,-.2*s);A(p,'faR',1.9*s);A(p,'chest',.15*s,-.4*s);A(p,'base',0,0,0,0,0,.15*s);A(p,'thR',-.5*s);A(p,'snR',.4*s);A(p,'$g',1.5*s);},ev:[[.4,'slash',{at:'hdR',r:.35,rot:1.8,color:acc}],[.42,'burst',{at:'hdR',n:30,color:acc,spd:3,up:0,grav:0,life:.5}],[.42,'shot',{at:'hdR',color:acc,spd:8,size:.22,life:.3}],[.42,'shake',{a:.12}]]};
 case 'throw':return {d:1.0,f:function(p,t,u){HOLD[c.dual?'dual':'light'](p,1);var wd=sm(0,.35,u)*(1-sm(.38,.48,u)),rl=sm(.38,.48,u)*(1-sm(.7,1,u));A(p,'uaR',-2.6*wd-1.1*rl,0,-.2*wd);A(p,'faR',-.6*wd);A(p,'chest',-.2*wd+.25*rl,.3*wd-.3*rl);if(c.dual){var l2=env(u,.55,.65,.7,.95);A(p,'uaL',-1.8*l2);}},ev:[[.45,'shot',{at:'mz',color:acc,spd:12,size:.08,grav:c.dual?0:4,up:c.dual?0:.25}]].concat(c.dual?[[.66,'shot',{at:'mzL',color:acc,spd:14,size:.07}]]:[])};
 case 'thrust':return {d:1.0,f:function(p,t,u){HOLD.melee(p,1);var wd=sm(0,.32,u)*(1-sm(.36,.45,u)),th=sm(.36,.46,u)*(1-sm(.7,1,u));A(p,'uaR',-.5*wd-1.3*th);A(p,'faR',-.4*wd+.4*th);A(p,'wpn',-1.0*th-.6*wd);A(p,'uaL',-1.2*th,0,-.3*th);A(p,'base',0,0,0,0,0,-.1*wd+.35*th);A(p,'chest',.25*th,-.3*th);A(p,'$g',th);},ev:[[.44,'slash',{at:'tipW',r:.3,rot:2.4,color:acc}],[.46,'shock',{at:'tipW',r:.6,color:acc}],[.46,'burst',{at:'tipW',n:25,color:acc}]]};
 case 'flick':return {d:.95,f:function(p,t,u){var r=sm(0,.3,u)*(1-sm(.7,1,u)),f=env(u,.35,.4,.45,.6);A(p,'uaR',-1.2*r,0,.2*r);A(p,'faR',-1.0*r+.4*f);A(p,'coin',0,0,0,0,0,0,-.0);A(p,'uaL',.1,0,.6*r);A(p,'faL',-1.4*r);},ev:[[.4,'shot',{at:'mz',color:0xffd24a,spd:7,size:.1,grav:5,up:.7}],[.4,'burst',{at:'mz',n:10,color:0xffe08a,spd:1,life:.4}]]};
 }}
function ULT(type,c){var acc=c.P.glow,ev,f;var U=function(fn,e,d){return {d:d||2.6,f:fn,ev:e};};
 function up(p,u,k){var r=sm(.05,.3,u)*(1-sm(.82,1,u))*(k||1);LR.forEach(function(e){A(p,'ua'+e[0],-2.7*r,0,e[1]*.3*r);A(p,'fa'+e[0],-.2*r);});A(p,'chest',-.25*r);A(p,'head',-.3*r);A(p,'$g',2*r);return r;}
 function jump(p,u,h){var j=env(u,.15,.4,.45,.6);A(p,'base',0,0,0,0,(h||1.2)*j*j);var c2=env(u,0,.12,.13,.2)+env(u,.58,.62,.7,.9);LR.forEach(function(e){A(p,'th'+e[0],-.8*c2-.4*j);A(p,'sn'+e[0],1.4*c2+.5*j);A(p,'ft'+e[0],-.6*c2);});A(p,'hips',0,0,0,0,-.25*c2);return j;}
 function spin(p,u,a,b){var s=sm(a||.1,b||.8,u);A(p,'base',0,s*TAU*2);return s;}
 switch(type){
 case 'barrage':ev=[];for(var i=0;i<14;i++)ev.push([.15+i*.05,'shot',{at:i%2?'mzL':'mzR',color:acc,spd:16,size:.06,jit:.4}]);ev.push([.12,'flash',{color:acc,a:1.5}]);return U(function(p,t,u){HOLD.pistols(p,1);var r=env(u,.1,.15,.85,.95);A(p,'chest',0,.5*sin(t*6)*r);A(p,'uaR',-.2*abs(sin(t*30))*r);A(p,'uaL',-.2*abs(cos(t*30))*r);A(p,'$g',r);},ev);
 case 'slam':return U(function(p,t,u){var j=jump(p,u,1.5);LR.forEach(function(e){A(p,'ua'+e[0],-2.8*j,0,e[1]*.2);});var hit=env(u,.58,.62,.7,.95);LR.forEach(function(e){A(p,'ua'+e[0],-.6*hit);});A(p,'chest',.4*hit);A(p,'$g',2*hit);},[[.6,'shock',{at:'base',r:2.2,color:acc}],[.6,'shock',{at:'base',r:1.4,color:0xffffff}],[.6,'burst',{at:'base',n:120,color:0xd8c8a8,spd:6,up:4,dark:1,size:1.6}],[.6,'shake',{a:.5,d:1}]]);
 case 'meteor':return U(function(p,t,u){HOLD.staff(p,0);up(p,u);},[[.25,'flash',{color:acc,a:2}],[.3,'rain',{color:acc,n:12,dt:110,size:.16}],[.3,'shake',{a:.15,d:1.6}]]);
 case 'rain':return U(function(p,t,u){HOLD.bow(p,1-sm(.05,.2,u));var r=sm(.05,.2,u)*(1-sm(.85,1,u));A(p,'uaL',-2.5*r);A(p,'uaR',-2.3*r,0,.2*r);A(p,'faR',-1.2*r);A(p,'chest',-.4*r);},[[.3,'shot',{at:'mzB',dir:[0,1,.2],color:acc,spd:20,size:.06,life:.4,impact:false}],[.45,'rain',{color:acc,n:16,dt:60,size:.07,spd:14}]]);
 case 'orbital':return U(function(p,t,u){var r=sm(.05,.25,u)*(1-sm(.8,1,u));A(p,'uaL',-2.9*r,0,-.1*r);A(p,'faL',-.1*r);A(p,'head',-.4*r);A(p,'chest',-.15*r);},[[.4,'bolt',{at:[0,0,2.2],color:0xff9a3a}],[.5,'bolt',{at:[0,0,2.2],color:0xffd08a}],[.55,'shock',{at:[0,0,2.2],r:2,color:0xff8a3a}],[.55,'burst',{at:[0,0,2.2],n:120,color:0xffa04a,spd:6,up:4}],[.55,'shake',{a:.4,d:.8}]]);
 case 'blizzard':return U(function(p,t,u){var s=spin(p,u,.1,.75);HOLD.staff(p,1);LR.forEach(function(e){A(p,'ua'+e[0],-.3,0,e[1]*1.1*sm(.05,.2,u)*(1-sm(.8,1,u)));});A(p,'$g',1.5*(1-abs(s-.5)*2));},[[.2,'shock',{at:'base',r:1.6,color:0xbff4ff}],[.4,'shock',{at:'base',r:2.2,color:0x8ae8ff}],[.6,'shock',{at:'base',r:2.8,color:0xbff4ff}],[.3,'burst',{at:'chest',n:160,color:0xffffff,spd:6,up:2,life:1.8}],[.4,'rain',{color:0xbff4ff,n:10,dt:80,size:.1}]]);
 case 'fists':ev=[];for(i=0;i<10;i++)ev.push([.15+i*.065,'burst',{at:i%2?'hdL':'hdR',n:10,color:acc,spd:2.5,up:0,grav:0,life:.35}]);ev.push([.85,'shock',{at:'hdR',r:1.2,color:acc}]);return U(function(p,t,u){var r=env(u,.08,.14,.82,.95);LR.forEach(function(e,i){var ph=sin(t*38+i*PI);A(p,'ua'+e[0],(-.7-.85*max(0,ph))*r,0,e[1]*.1);A(p,'fa'+e[0],(-1.9+1.9*max(0,ph))*r);});A(p,'chest',.15*r,.25*sin(t*38)*r);A(p,'base',0,0,0,0,0,.2*r);A(p,'thR',-.5*r);A(p,'snR',.4*r);A(p,'$g',1.4*r);},ev);
 case 'summon':return U(function(p,t,u){HOLD.staff(p,0);up(p,u,.8);},[[.25,'shock',{at:'base',r:1.6,color:0x7aff7a}],[.35,'shock',{at:'base',r:2.4,color:0x5aff8a}],[.3,'burst',{at:'base',n:200,color:0x7aff7a,spd:2,up:8,grav:-.5,life:2.2,size:1.2}],[.5,'burst',{at:[1.2,0,1.2],n:40,color:0xe8ffe0,spd:2,up:4,life:1.2}],[.6,'burst',{at:[-1.2,0,1.0],n:40,color:0xe8ffe0,spd:2,up:4,life:1.2}]]);
 case 'nuke':return U(function(p,t,u){var k=sm(.05,.25,u)*(1-sm(.85,1,u));A(p,'hips',0,0,0,0,-.3*k);A(p,'thL',-1.4*k);A(p,'snL',1.4*k);A(p,'thR',.2*k);A(p,'snR',1.8*k);A(p,'ftR',-.8*k);A(p,'uaL',-2.0*k);HOLD.gun2(p,1-k);A(p,'head',-.4*k);},[[.4,'flash',{color:0xffd08a,a:4}],[.42,'bolt',{at:[0,0,3.2],color:0xff8a3a}],[.45,'shock',{at:[0,0,3.2],r:3.4,color:0xff7a2a}],[.47,'shock',{at:[0,0,3.2],r:2.2,color:0xffffff}],[.45,'burst',{at:[0,.5,3.2],n:220,color:0xffa04a,spd:8,up:7,life:2,size:1.6}],[.45,'shake',{a:.7,d:1.5}]],3);
 case 'lotus':return U(function(p,t,u){var s=spin(p,u,.1,.8);HOLD.dual(p,1);LR.forEach(function(e){A(p,'ua'+e[0],-1.0,0,e[1]*1.3*sm(.05,.2,u)*(1-sm(.85,1,u)));});A(p,'base',0,0,0,0,.3*sin(s*PI));A(p,'$g',1.5*sin(s*PI));},[[.3,'radial',{at:'chest',n:16,color:acc,spd:10,size:.06}],[.55,'radial',{at:'chest',n:16,color:acc,spd:10,size:.06}],[.3,'burst',{at:'chest',n:60,color:0x2a1a3a,dark:1,spd:2,size:2,life:1.2}]]);
 case 'flare':return U(function(p,t,u){var r=up(p,u);A(p,'base',0,0,0,0,.25*env(u,.2,.4,.6,.8));},[[.4,'flash',{color:0xffe08a,a:3.5}],[.4,'roar',{at:'base',color:0xffd27a}],[.4,'radial',{at:'chest',n:20,color:0xffe08a,spd:8,size:.08}],[.4,'burst',{at:'tipW',n:120,color:0xfff2c0,spd:7}],[.4,'shake',{a:.3,d:1}]]);
 case 'snipe':return U(function(p,t,u){var k=sm(.05,.25,u)*(1-sm(.85,1,u));HOLD.gun2(p,1);A(p,'hips',0,0,0,0,-.3*k);A(p,'thL',-1.3*k);A(p,'snL',1.3*k);A(p,'thR',.25*k);A(p,'snR',1.7*k);A(p,'ftR',-.7*k);A(p,'head',.1*k,0,.12*k);var r=env(u,.55,.58,.62,.85);A(p,'chest',-.3*r);A(p,'$g',2*r);},[[.57,'flash',{color:acc,a:2.5}],[.57,'beam',{at:'mz',color:acc,len:7,life:.6}],[.57,'shot',{at:'mz',color:acc,spd:34,size:.1,big:1}],[.57,'shake',{a:.25}]]);
 case 'pandemic':return U(function(p,t,u){var wd=sm(0,.3,u)*(1-sm(.33,.42,u)),rl=sm(.33,.42,u)*(1-sm(.7,1,u));A(p,'uaR',-2.6*wd-2.9*rl,0,.2*rl);A(p,'chest',-.3*rl);A(p,'head',-.5*rl);},[[.4,'shot',{at:'mz',dir:[0,1,.35],color:0x7aff5a,spd:7,size:.14,grav:3,life:1.1}],[.75,'burst',{at:[0,.4,1.6],n:240,color:0x7aff5a,spd:3,up:1.5,grav:-.3,life:2.4,size:2}],[.75,'shock',{at:[0,0,1.6],r:2.2,color:0x7aff5a}]]);
 case 'timestop':return U(function(p,t,u){HOLD.staff(p,0);var r=up(p,u,.9);A(p,'hg',0,t*3*r);},[[.3,'flash',{color:0x8ab4ff,a:3}],[.3,'shock',{at:'base',r:3,color:0x8ab4ff}],[.45,'shock',{at:'base',r:2.2,color:0xd8e8ff}],[.6,'shock',{at:'base',r:1.4,color:0x8ab4ff}],[.3,'burst',{at:'tipW',n:140,color:0xbfd8ff,spd:1.5,up:0,grav:0,life:2.2}]]);
 case 'stampede':return U(function(p,t,u){HOLD.melee(p,1);var r=sm(.05,.25,u)*(1-sm(.85,1,u));A(p,'chest',-.35*r);A(p,'head',-.4*r);A(p,'uaL',-2.4*r,0,.3*r);},[[.25,'roar',{at:'head',color:0xd8a86a}],[.35,'shock',{at:[0,0,1.2],dust:1,r:1}],[.45,'shock',{at:[.6,0,2.2],dust:1,r:1}],[.55,'shock',{at:[-.5,0,3.2],dust:1,r:1.2}],[.65,'shock',{at:[.3,0,4.2],dust:1,r:1.3}],[.4,'burst',{at:[0,0,2.5],n:120,color:0xc8a878,dark:1,spd:3,up:2,size:2}],[.5,'shake',{a:.3,d:1.2}]]);
 case 'storm':return U(function(p,t,u){HOLD.staff(p,0);up(p,u);A(p,'base',0,0,0,0,.2*env(u,.2,.35,.7,.9));},[[.3,'bolt',{n:7,color:0x9ad8ff,dt:150}],[.3,'flash',{color:0x8ad8ff,a:2}],[.3,'shake',{a:.2,d:1.6}]]);
 case 'jackpot':return U(function(p,t,u){var r=sm(.05,.3,u)*(1-sm(.82,1,u));A(p,'uaR',-2.8*r);A(p,'head',-.5*r);A(p,'uaL',.1,0,.6*r);A(p,'faL',-1.5*r);A(p,'base',0,0,0,0,.25*env(u,.5,.58,.62,.75));},[[.3,'shot',{at:'mz',dir:[0,1,0],color:0xffd24a,spd:8,size:.12,life:.5,impact:false}],[.55,'burst',{at:[0,2.2,0],n:180,color:0xffd24a,spd:5,up:2,life:2,size:1.3}],[.55,'flash',{color:0xffd24a,a:2.5}],[.6,'shock',{at:'base',r:2,color:0xffe08a}]]);
 }}
function EMOTE(style,P){var g=P.glow;switch(style){
 case 'rival':return {d:2.6,f:function(p,t,u){var s=sm(0,.15,u)*(1-sm(.85,1,u));A(p,'base',0,-.7*s);A(p,'uaL',-1.3*s,0,.1*s);A(p,'faL',(-.4-.6*max(0,sin(t*9)))*s*(1-sm(.6,.65,u)));var pf=env(u,.62,.7,.75,.85);A(p,'chest',-.25*pf,0,0,0,0,0,.08*pf);A(p,'uaR',.2*s,0,-.4*s);A(p,'faR',-1.6*s);A(p,'head',.1*s,.6*s);},ev:[[.7,'shock',{at:'base',r:1.4,color:0xff3a4a}],[.7,'burst',{at:'chest',n:30,color:0xff4a5a,spd:3}]]};
 case 'frost':return {d:2.8,f:function(p,t,u){var hg=sm(0,.12,u)*(1-sm(.5,.58,u)),wd=sm(.55,.62,u)*(1-sm(.88,1,u)),sh=sin(t*55)*.03*hg;LR.forEach(function(e){A(p,'ua'+e[0],-1.0*hg-.3*wd,0,-e[1]*.6*hg+e[1]*1.3*wd);A(p,'fa'+e[0],-1.9*hg);});A(p,'chest',.15*hg+sh-.2*wd,sh);A(p,'head',.2*hg-.3*wd);A(p,'hips',0,0,0,0,-.04*hg);},ev:[[.6,'burst',{at:'head',n:90,color:0xffffff,spd:3,up:1,grav:0,life:1.4}],[.6,'shock',{at:'base',r:1.4,color:0xbff4ff}]]};
 case 'inferno':return {d:2.4,f:function(p,t,u){var cr=sm(0,.3,u)*(1-sm(.42,.48,u)),j=env(u,.45,.55,.6,.8);A(p,'hips',0,0,0,0,-.3*cr);LR.forEach(function(e){A(p,'th'+e[0],-1.2*cr);A(p,'sn'+e[0],2.0*cr);A(p,'ft'+e[0],-.8*cr);A(p,'ua'+e[0],.3*cr-2.8*j,0,e[1]*.3*j);A(p,'fa'+e[0],-1.2*cr);});A(p,'chest',.4*cr-.3*j);A(p,'base',0,0,0,0,.5*j);A(p,'$g',2*j+.8*cr);},ev:[[.48,'burst',{at:'base',n:160,color:0xff7a20,spd:3,up:9,grav:1,life:1.4,size:1.3}],[.48,'shock',{at:'base',r:1.6,color:0xff6a1a}],[.48,'flash',{color:0xff7a2a,a:2}]]};
 case 'void':return {d:3,f:function(p,t,u){var sw=env(u,0,.12,.15,.25),s=sm(.1,.45,u),sk=sm(.45,.6,u)*(1-sm(.7,.92,u));A(p,'uaR',-1.4*sw,0,-1.0*sw);A(p,'base',0,s*TAU,0,0,-1.9*sk,0);A(p,'chest',.3*sk);LR.forEach(function(e){A(p,'ua'+e[0],0,0,e[1]*.9*sm(.15,.4,u)*(1-sm(.5,.6,u)));});},ev:[[.47,'burst',{at:'base',n:90,color:0x1a0a2a,dark:1,spd:2,up:3,size:2.4,life:1.4}],[.78,'burst',{at:'base',n:90,color:0xb46aff,spd:2,up:4,life:1.2}]]};
 case 'gold':return {d:2.4,f:function(p,t,u){var r=sm(0,.12,u)*(1-sm(.88,1,u)),h=env(u,.05,.15,.2,.3),pm=max(0,sin(t*12))*sm(.3,.4,u)*(1-sm(.85,.95,u));A(p,'base',0,0,0,0,.25*h);A(p,'uaR',-2.9*r+.4*pm);A(p,'faR',-.2*r-.5*pm);A(p,'uaL',.2*r,0,.7*r);A(p,'faL',-1.7*r);A(p,'head',-.3*r);A(p,'chest',-.15*r);A(p,'$g',r);},ev:[[.15,'burst',{at:'hdR',n:80,color:0xffe08a,spd:3,up:3,life:1.6}],[.5,'burst',{at:'head',n:60,color:0xfff2c0,spd:2,up:4,life:1.5}]]};
 case 'neon':return {d:2.8,f:function(p,t,u){var r=sm(0,.08,u)*(1-sm(.9,1,u)),q=floor(t*6),a=h3(q,1,1)-.5,b=h3(q,2,1)-.5,c=h3(q,3,1)-.5;A(p,'uaR',(-1.5+a*2.5)*r,0,b*1.5*r);A(p,'uaL',(-1.5+b*2.5)*r,0,-c*1.5*r);A(p,'faR',-a*2*r);A(p,'faL',-c*2*r);A(p,'chest',.2*c*r,a*.8*r);A(p,'hips',0,b*.6*r,0,c*.1*r,-.04*abs(a)*r);A(p,'head',b*.3*r,c*.6*r);A(p,'$g',r*(1+sin(t*20)));},ev:[[.2,'shock',{at:'base',r:1.2,color:0x2affe8}],[.5,'shock',{at:'base',r:1.4,color:0xff3ad8}],[.8,'shock',{at:'base',r:1.6,color:0x2affe8}]]};
 case 'bloom':return {d:2.6,f:function(p,t,u){var s=sm(.1,.8,u),r=sm(0,.12,u)*(1-sm(.88,1,u));A(p,'base',0,s*TAU,0,0,.08*sin(s*PI));LR.forEach(function(e){A(p,'ua'+e[0],-.3*r,0,e[1]*1.25*r);A(p,'fa'+e[0],-.3*r);});A(p,'head',-.2*r,0,.15*sin(t*4)*r);},ev:[[.3,'burst',{at:'chest',n:120,color:0xff9ac8,spd:3,up:2,grav:.6,life:2,size:1.2}],[.6,'burst',{at:'head',n:60,color:0xfff0b0,spd:2,up:2,grav:.4,life:1.6}]]};
 case 'spectral':return {d:3,f:function(p,t,u){var r=sm(0,.25,u)*(1-sm(.75,1,u));A(p,'base',.1*r,0,0,0,.45*r+.05*sin(t*3)*r);LR.forEach(function(e,i){A(p,'ua'+e[0],-.5*r+.2*sin(t*2+i),0,e[1]*.9*r);A(p,'th'+e[0],-.2*r);A(p,'sn'+e[0],.4*r);});A(p,'head',-.2*r);A(p,'$g',r);},ev:[[.3,'burst',{at:'chest',n:70,color:0xbffff4,spd:1.5,up:2,grav:-.5,life:2}],[.65,'shock',{at:'base',r:1.4,color:0x9affe8}]]};
 default:return {d:2.4,f:function(p,t,u){var r=sm(0,.15,u)*(1-sm(.85,1,u));A(p,'uaR',-.3*r,0,-2.5*r);A(p,'faR',0,0,-.5*sin(t*10)*r);A(p,'head',0,-.2*r,.1*r);A(p,'chest',0,-.15*r);},ev:[]};
 }}
function attach(R,M,style,P,headTop){var hj=R.j.head;switch(style){
 case 'frost':var ice=mat(0xbff0ff,{r:.05,op:.88,dw:1,cc:1,e:0x5ac8ff,ei:1,flat:1});for(var i=0;i<7;i++){var a=(i/7-.5)*PI*1.1;R.add(hj,crystal(.022,.09+.07*(i===3?1:.5-abs(i-3)*.1)),ice,sin(a)*.12,headTop,cos(a)*.12-.02,-cos(a)*.25,0,sin(a)*.4);}break;
 case 'inferno':var fl=R.J('chest','flm',0,.25,0);for(i=0;i<3;i++){var g=R.J(fl,null,cos(i*2.1)*.38,.05*i,sin(i*2.1)*.38);R.add(g,cone(.04,.14,12),emat(0xff7a20,4));R.glow(g,0xff7a20,.4,0,.06,0,.9);}break;
 case 'void':var ob=R.J('chest','orb',0,.15,0);for(i=0;i<3;i++){var g2=R.J(ob,null,cos(i*2.1)*.42,.08*sin(i*2),sin(i*2.1)*.42);R.add(g2,new T.SphereGeometry(.055,20,14),mat(0x08040f,{r:.1,cc:1}));R.glow(g2,0xb46aff,.35,0,0,0,.8);}break;
 case 'gold':var cr=R.J(hj,null,0,headTop,0);for(i=0;i<8;i++){var a2=i/8*TAU;R.add(cr,cone(.02,.07+.03*(i%2),6),M('metal'),sin(a2)*.1,0,cos(a2)*.1);}R.add(cr,new T.TorusGeometry(.1,.015,8,32),M('metal'),0,0,0,PI/2);for(i=0;i<4;i++){var a3=i/4*TAU;R.add(cr,new T.SphereGeometry(.016,12,8),emat([0xff3a5a,0x3a8aff,0x3aff8a,0xffffff][i],2),sin(a3)*.105,.015,cos(a3)*.105);}var ha=R.J(hj,'haloS',0,headTop+.12,0);R.add(ha,new T.TorusGeometry(.14,.008,6,48),emat(0xffe08a,3),0,0,0,PI/2);R.glow(ha,0xffe08a,.5,0,0,0,.35);break;
 case 'neon':var hr=R.J('hips','holo',0,.05,0);R.add(hr,new T.TorusGeometry(.42,.006,6,64),emat(0x2affe8,3),0,0,0,PI/2);R.add(hr,new T.TorusGeometry(.48,.004,6,64),emat(0xff3ad8,3),0,.12,0,PI/2);R.add(hj,new T.BoxGeometry(.24,.025,.02),emat(0x2affe8,4),0,.15,.13);break;
 case 'bloom':var fc=R.J(hj,null,0,headTop-.02,0);for(i=0;i<9;i++){var a4=i/9*TAU;R.add(fc,blob(.035,.025,.035,{n:.2}),mat([0xff7ab0,0xfff0b0,0xffb0d8][i%3],{r:.5,e:0xff5aa0,ei:.25}),sin(a4)*.12,0,cos(a4)*.12);R.add(fc,blob(.03,.008,.05,{n:0}),mat(0x7ac85a,{r:.6}),sin(a4+.35)*.13,-.01,cos(a4+.35)*.13,0,a4,0);}break;
 case 'spectral':var wo=R.J('chest','wsp',0,.1,0);for(i=0;i<3;i++){var g3=R.J(wo,null,cos(i*2.1)*.45,.1*i,sin(i*2.1)*.45);R.glow(g3,0x9affe8,.35,0,0,0,.9);R.add(g3,new T.SphereGeometry(.025,12,8),emat(0xd8fff8,3));}break;
 }}

/* ---------------- survivors ---------------- */
var CH={
 vanguard:{name:'Vanguard',role:'Gunner',pal:{main:0x2858d0,sec:0xe6eaf2,cloth:0x1a2440,cloth2:0x2a3458,leather:0x262830,metal:0x8a96ac,metal2:0xc8d2e0,skin:0xd8a888,hair:0x2a1a10,acc:0x3ae0ff,glow:0x3ae0ff,eye:0x3ae0ff},hold:'pistols',atk:'pistols',ult:'barrage',
  skins:[['rival','Crimson Protocol'],['neon','Neon Vanguard'],['frost','Polar Unit'],['void','Leerenläufer'],['gold','Goldkommandant']],
  build:function(R,M){heroBody(R,M,{torsoM:'main',armM:'sec',foreM:'main',legM:'cloth',bootM:'metal',handM:'metal',eyes:false});var h=R.j.head;R.add(h,blob(.155,.165,.16,{n:.01}),M('main'),0,.14,0);R.add(h,blob(.12,.06,.05,{n:0,ps:PI,pl:PI}),M('glow'),0,.14,.13,0,PI,0);R.add(h,new T.BoxGeometry(.03,.1,.05),M('sec'),.15,.17,-.02);R.add(h,cone(.01,.12,6),M('glow'),.16,.22,-.02);LR.forEach(function(e){R.add('sh'+e[0],blob(.1,.07,.1,{tl:PI*.55}),M('main'),e[1]*.02,.03,0);R.add('sh'+e[0],new T.TorusGeometry(.085,.008,6,24),M('glow'),e[1]*.02,0,0,PI/2);});R.add('chest',new T.BoxGeometry(.2,.22,.1),M('metal'),0,.12,-.16);LR.forEach(function(e){R.add('chest',new T.CylinderGeometry(.03,.04,.08,14),M('dark'),e[1]*.06,.0,-.2);R.glow('chest',0x3ae0ff,.22,e[1]*.06,-.05,-.2,.8);});R.add('chest',new T.BoxGeometry(.12,.04,.02),M('glow'),0,.18,.13);WP.pistol(R,M,'hdR','mzR');WP.pistol(R,M,'hdL','mzL');}},
 bonker:{name:'Bonker',role:'Brute',pal:{main:0xd86a2a,sec:0x4a3a2a,cloth:0x6a4a2a,cloth2:0xc83a2a,leather:0x3a2618,metal:0x6a6a70,metal2:0x9a9aa0,skin:0xc88a68,hair:0x2a1a10,acc:0xffa040,glow:0xffa040,wood:0x6a4428},hold:'melee',atk:'overhead',ult:'slam',two:0,
  skins:[['rival','Blauer Bonker'],['inferno','Lavafaust'],['frost','Yeti-Bonker'],['bloom','Blumenkind'],['gold','Champion des Rings']],
  build:function(R,M){heroBody(R,M,{bulk:1.45,torsoM:'skin',bellyM:'skin',armM:'skin',legM:'cloth',hipsM:'leather',dims:{sh:.27,hipW:.13}});R.add('chest',blob(.3,.16,.17,{n:.03,ts:0,tl:PI*.6}),M('main'),0,.12,-.01);R.add('chest',blob(.24,.18,.15,{n:.03}),M('skin'),0,.12,.04);R.add('spine',new T.TorusGeometry(.2,.035,8,32),M('leather'),0,0,0,PI/2);R.add('spine',new T.BoxGeometry(.08,.06,.03),M('metal'),0,0,.2);var h=R.j.head;R.add(h,blob(.14,.04,.14,{n:.02,tl:PI*.5}),M('cloth2'),0,.21,0);R.add(h,tube([[0,.2,-.13],[.03,.15,-.2],[.06,.08,-.24]],.03,.01),M('cloth2'));R.add(h,blob(.08,.04,.06),M('skin'),0,.08,.11);R.add(h,new T.BoxGeometry(.06,.01,.01),M('dark'),.04,.2,.13,0,0,.4);WP.club(R,M,'hdR');LR.forEach(function(e){R.add('fa'+e[0],new T.TorusGeometry(.055,.02,8,20),M('leather'),0,-.2,0,PI/2);});}},
 pyra:{name:'Pyra',role:'Feuermagierin',pal:{main:0xb8242a,sec:0x3a1a1a,cloth:0x9a1a22,cloth2:0xffa040,leather:0x2a1410,metal:0xd8a040,metal2:0xffd070,skin:0xf0c0a0,hair:0xff6a2a,acc:0xff7a20,glow:0xff7a20,wood:0x2a1a14},hold:'staff',atk:'cast',ult:'meteor',
  skins:[['rival','Azurflamme'],['frost','Eisfeuer'],['void','Sternenbrand'],['bloom','Phönixblüte'],['gold','Sonnenkönigin']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'cloth',legM:'cloth',hipsM:'cloth',bootM:'leather',eyeM:'eye'});R.add('hips',lathe([[.17,.02],[.2,-.2],[.26,-.55],[.3,-.8],[0,-.8]].reverse(),40,{n:.04,f:4}),M('cloth'),0,0,0);R.add('hips',new T.TorusGeometry(.295,.02,8,48),M('glow'),0,-.79,0,PI/2);var h=R.j.head;R.add(h,blob(.14,.12,.12,{n:.2,f:3}),M('hair'),0,.16,-.04);for(var i=0;i<5;i++)R.add(h,tube([[(i-2)*.05,.12,-.08],[(i-2)*.07,-.02,-.14],[(i-2)*.08,-.18,-.12]],.03,.01),M('hair'));R.add(h,lathe([[.25,.0],[.24,.02],[.12,.04],[.09,.15],[.06,.26],[.02,.34],[0,.36]],40),M('cloth'),0,.24,0);R.add(h,new T.TorusGeometry(.12,.015,8,32),M('metal'),0,.27,0,PI/2);var tip=R.J(h,null,0,.6,-.08);R.add(h,tube([[0,.58,0],[0,.64,-.06],[0,.6,-.14]],.025,.008),M('cloth'));R.add(tip,new T.SphereGeometry(.025,12,8),M('glow'),0,0,-.06);R.glow(tip,0xff7a20,.25,0,0,-.06,.9);cape(R,M,'cloth',.9,.15);WP.staff(R,M,'hdR',HEADS.fire);}},
 kestrel:{name:'Kestrel',role:'Waldläuferin',pal:{main:0x3a6a3a,sec:0x6a4a30,cloth:0x2e5a34,cloth2:0x8ab04a,leather:0x5a3a22,metal:0x8a8a80,metal2:0xb0b0a0,skin:0xe8b898,hair:0xb06a2a,acc:0xc8ff6a,glow:0xc8ff6a,wood:0x7a5232},hold:'bow',atk:'bow',ult:'rain',
  skins:[['rival','Rotfeder'],['frost','Schneefalke'],['spectral','Geisterjägerin'],['bloom','Hainhüterin'],['gold','Sonnenpfeil']],
  build:function(R,M){heroBody(R,M,{torsoM:'leather',armM:'cloth',foreM:'leather',legM:'sec',hipsM:'leather'});R.add('chest',blob(.21,.12,.14,{n:.02,ts:PI*.45,tl:PI*.55}),M('cloth'),0,.12,0);hood(R,M,'cloth',{tip:1});cape(R,M,'cloth',.85,.16);var q=R.J('chest',null,.07,.15,-.17);q.rotation.z=-.4;R.add(q,new T.CylinderGeometry(.05,.045,.42,16,1,true),M('leather'));for(var i=0;i<5;i++){R.add(q,new T.CylinderGeometry(.004,.004,.2,4),M('wood'),(i-2)*.018,.28,0);R.add(q,new T.BoxGeometry(.002,.06,.03),M('acc'),(i-2)*.018,.36,0);}R.add('spine',new T.TorusGeometry(.155,.015,6,32),M('leather'),0,0,0,PI/2);WP.bow(R,M,'hdL');}},
 tinker:{name:'Tinker',role:'Ingenieur',small:1,pal:{main:0x3a6ac8,sec:0x7a5a3a,cloth:0x3a6ac8,cloth2:0xe8a83a,leather:0x4a3020,metal:0xb88a4a,metal2:0xe0b060,skin:0x8ac86a,hair:0x3a2a1a,acc:0xffd24a,glow:0x5aff8a,wood:0x5a3a22,eye:0xffd24a},hold:'gun2',atk:'launcher',ult:'orbital',
  skins:[['rival','Schrottkönig'],['neon','Cyber-Tüftler'],['inferno','Dampfkessel'],['frost','Kühlaggregat'],['gold','Patent in Gold']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'skin',legM:'cloth',hipsM:'cloth',bootM:'leather',eyes:false,dims:{hip:.6,th:.3,sn:.3,spine:.18,chest:.22,ua:.22,fa:.2}});var h=R.j.head;R.add(h,blob(.17,.15,.16,{n:.02}),M('skin'),0,.12,.01);LR.forEach(function(e){var s=e[1];R.add(h,blob(.11,.035,.05,{n:.05}),M('skin'),s*.19,.15,-.01,0,0,-s*.35);R.add(h,new T.TorusGeometry(.045,.012,8,20),M('metal'),s*.06,.18,.14);R.add(h,new T.CircleGeometry(.038,20),mat(0xffd24a,{r:.05,m:.2,e:0xffa02a,ei:.6}),s*.06,.18,.145);});R.add(h,new T.TorusGeometry(.15,.015,6,32),M('leather'),0,.18,0,PI/2.2);R.add(h,blob(.16,.08,.15,{n:.02,tl:PI*.5}),M('cloth2'),0,.2,0);R.add(h,blob(.1,.02,.08,{n:0}),M('cloth2'),0,.2,.15);
   var pk=R.J('chest',null,0,.1,-.17);R.add(pk,new T.CylinderGeometry(.08,.08,.28,20),M('metal'),-.06,0,0);R.add(pk,new T.CylinderGeometry(.06,.06,.22,20),M('metal2'),.08,-.02,0);R.add(pk,tube([[-.06,.14,0],[0,.24,.02],[.1,.2,.05],[.14,.05,.1]],.015,.015,{rs:8}),M('metal'));R.add(pk,new T.SphereGeometry(.03,12,8),M('glow'),.08,.1,0);R.glow(pk,0x5aff8a,.2,.08,.1,0,.8);WP.launcher(R,M,'hdR');}},
 glacia:{name:'Glacia',role:'Frostmagierin',pal:{main:0x6ab8e8,sec:0xe8f4ff,cloth:0x3a7ab8,cloth2:0xbfe8ff,leather:0x2a4a6a,metal:0xc8e8ff,metal2:0xffffff,skin:0xf0dcd0,hair:0xe8f4ff,acc:0x8ae8ff,glow:0x8ae8ff,wood:0xa8d0f0,eye:0x8ae8ff},hold:'staff',atk:'cast',ult:'blizzard',
  skins:[['rival','Glutglacia'],['void','Polarnacht'],['spectral','Nordlicht'],['bloom','Kirschfrost'],['gold','Diamantkrone']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth2',armM:'cloth',legM:'cloth',hipsM:'cloth',eyeM:'eye'});R.add('hips',lathe([[.17,.02],[.21,-.25],[.28,-.6],[.32,-.82],[0,-.82]].reverse(),40,{n:.03,f:3}),M('cloth'),0,0,0);var ice=mat(0xbff0ff,{r:.05,op:.88,dw:1,cc:1,e:0x5ac8ff,ei:.8,flat:1});for(var i=0;i<10;i++){var a=i/10*TAU;R.add('hips',crystal(.025,.12),ice,sin(a)*.31,-.82,cos(a)*.31,PI,0,0);}var h=R.j.head;R.add(h,blob(.15,.16,.15,{n:.05,ts:0,tl:PI*.65}),M('hair'),0,.15,-.03);for(i=0;i<4;i++)R.add(h,tube([[(i-1.5)*.08,.08,-.1],[(i-1.5)*.1,-.12,-.13],[(i-1.5)*.09,-.35,-.1]],.035,.01),M('hair'));for(i=0;i<5;i++){var a2=(i/4-.5)*1.4;R.add(h,crystal(.016,.06+.06*(i===2?1:.4)),ice,sin(a2)*.13,.25,cos(a2)*.13,-.2,0,-a2*.3);}LR.forEach(function(e){for(var k=0;k<3;k++)R.add('sh'+e[0],crystal(.03,.12+.04*k),ice,e[1]*(.02+k*.03),.04,-.02+k*.02,0,0,-e[1]*(.3+k*.25));});WP.staff(R,M,'hdR',HEADS.ice);}},
 kaze:{name:'Kaze',role:'Mönch',pal:{main:0xf4f0e6,sec:0x2a2a30,cloth:0xf4f0e6,cloth2:0xc8302a,leather:0x3a2a1e,metal:0x9aa4b0,metal2:0xd0d8e0,skin:0xe0b090,hair:0x1a1410,acc:0x9affe8,glow:0x9affe8,wood:0x6a4a2a},hold:'fists',atk:'palm',ult:'fists',
  skins:[['rival','Schwarzer Gürtel'],['spectral','Windgeist'],['inferno','Drachenfaust'],['neon','Neon-Dojo'],['gold','Großmeister']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'skin',foreM:'skin',legM:'cloth',hipsM:'cloth',bootM:'leather'});R.add('chest',blob(.215,.16,.14,{n:.04,ps:-.4,pl:PI+.8}),M('cloth'),0,.12,0);R.add('spine',new T.TorusGeometry(.155,.03,8,32),M('cloth2'),0,0,0,PI/2);R.add('spine',tube([[.12,0,.1],[.18,-.15,.12],[.16,-.35,.1]],.025,.02),M('cloth2'));var h=R.j.head;R.add(h,blob(.135,.06,.135,{n:.02,tl:PI*.45}),M('hair'),0,.2,-.01);R.add(h,new T.SphereGeometry(.05,16,12),M('hair'),0,.33,-.04);R.add(h,new T.TorusGeometry(.135,.015,6,40),M('cloth2'),0,.21,0,PI/2);R.add(h,tube([[0,.21,-.13],[.05,.15,-.22],[.1,.05,-.27]],.02,.008),M('cloth2'));R.add(h,tube([[0,.21,-.13],[-.03,.1,-.22],[-.02,-.02,-.28]],.02,.008),M('cloth2'));WP.gauntlet(R,M,'hdR');WP.gauntlet(R,M,'hdL');}},
 morrow:{name:'Morrow',role:'Nekromant',pal:{main:0x2a2434,sec:0x1a1620,cloth:0x241e2e,cloth2:0x4a3a5a,leather:0x1a1418,metal:0xd8d0c0,metal2:0xe8e0d0,skin:0xd8d0c0,hair:0x1a1418,acc:0x7aff7a,glow:0x7aff7a,wood:0x2a2018,eye:0x7aff7a},hold:'staff',atk:'cast',ult:'summon',
  skins:[['rival','Blutmesser'],['frost','Lich des Nordens'],['inferno','Höllenfürst'],['spectral','Seelenwanderer'],['gold','Pharaonenfluch']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'cloth',legM:'cloth',hipsM:'cloth',headM:'metal',eyeM:'eye'});R.add('hips',lathe([[.17,.02],[.2,-.3],[.24,-.6],[.26,-.85],[0,-.85]].reverse(),40,{n:.08,f:5}),M('cloth'),0,0,0);var h=R.j.head;R.add(h,new T.BoxGeometry(.07,.02,.02),M('dark'),0,.06,.12);R.add(h,blob(.035,.03,.02),M('dark'),0,.1,.125);hood(R,M,'cloth2');for(var i=0;i<6;i++)R.add('chest',new T.TorusGeometry(.15-abs(i-2.5)*.012,.012,6,24,PI),M('metal'),0,.02+i*.04,.0,0,0,0).rotation.set(0,PI/2,PI/2);cape(R,M,'cloth',1.0,.18);LR.forEach(function(e){R.add('sh'+e[0],blob(.09,.06,.09,{tl:PI*.5}),M('metal'),e[1]*.02,.03,0);for(var k=0;k<2;k++)R.add('sh'+e[0],cone(.015,.08,6),M('metal'),e[1]*(.03+k*.04),.07,0,0,0,-e[1]*.4);});WP.staff(R,M,'hdR',HEADS.skull);}},
 bulwark:{name:'Bulwark',role:'Schwere Einheit',pal:{main:0x5a6a3a,sec:0x3a3e34,cloth:0x3a4230,cloth2:0x6a7a4a,leather:0x2a2a22,metal:0x6a6e70,metal2:0x9aa0a4,skin:0xc89a78,hair:0x2a1a10,acc:0xffb03a,glow:0xffb03a,wood:0x4a3a2a,eye:0xffb03a},hold:'gun2',atk:'minigun',ult:'nuke',
  skins:[['rival','Roter Sturm'],['frost','Arktis-Panzer'],['inferno','Höllenschmiede'],['neon','Mech-Protokoll'],['gold','Goldene Festung']],
  build:function(R,M){heroBody(R,M,{bulk:1.5,torsoM:'main',armM:'main',foreM:'metal',legM:'cloth',hipsM:'cloth',bootM:'metal',handM:'metal',eyes:false,dims:{sh:.28,hipW:.13}});R.add('chest',blob(.32,.22,.2,{n:.01}),M('main'),0,.14,0);R.add('spine',blob(.24,.16,.17),M('metal'),0,.08,0);var h=R.j.head;R.add(h,blob(.16,.17,.17,{n:.01}),M('main'),0,.14,0);R.add(h,new T.BoxGeometry(.2,.025,.05),M('eye'),0,.16,.15);R.glow(h,0xffb03a,.25,0,.16,.18,.8);R.add(h,new T.BoxGeometry(.22,.05,.1),M('metal'),0,.07,.11);LR.forEach(function(e){R.add('sh'+e[0],blob(.15,.1,.15,{tl:PI*.55}),M('main'),e[1]*.03,.04,0);R.add('sh'+e[0],blob(.15,.1,.15,{tl:PI*.55}),M('metal'),e[1]*.05,-.03,0,0,0,e[1]*.4);});var pk=R.J('chest',null,0,.12,-.24);R.add(pk,new T.BoxGeometry(.32,.32,.16),M('cloth2'));for(var i=0;i<5;i++)R.add(pk,new T.CylinderGeometry(.018,.018,.05,8),mat(0xd8a040,{m:1,r:.3}),-.12+i*.06,.18,0);R.add(pk,tube([[.12,.1,.08],[.25,.0,.2],[.3,-.2,.35],[.28,-.45,.5]],.025,.025,{rs:8}),mat(0xd8a040,{m:1,r:.3}));WP.minigun(R,M,'hdR');}},
 nyx:{name:'Nyx',role:'Assassine',pal:{main:0x2a1a3a,sec:0x1a1424,cloth:0x24183a,cloth2:0x6a3a8a,leather:0x1a1220,metal:0x8a8aa0,metal2:0xc8c8e0,skin:0xd8b0a0,hair:0x1a1020,acc:0xd85aff,glow:0xd85aff,wood:0x2a1a2a,eye:0xd85aff},hold:'dual',atk:'throw',ult:'lotus',dual:1,
  skins:[['rival','Scharlachklinge'],['void','Nachtschwinge'],['neon','Glitch'],['spectral','Phantom'],['gold','Goldene Viper']],
  build:function(R,M){heroBody(R,M,{torsoM:'main',armM:'main',legM:'main',hipsM:'leather',bootM:'leather',handM:'leather',eyeM:'eye'});hood(R,M,'cloth',{tip:1});var h=R.j.head;R.add(h,blob(.135,.08,.135,{n:.01,ts:PI*.5,tl:PI*.5}),M('cloth'),0,.13,.01);R.add('neck',tube([[-.1,.08,.05],[0,.1,.1],[.1,.08,.05],[.15,.0,-.1],[.2,-.15,-.3],[.18,-.3,-.45]],.03,.015,{prof:function(t){return t<.4?.035:.035-(t-.4)*.04;}}),M('cloth2'));R.add('spine',new T.TorusGeometry(.15,.015,6,32),M('leather'),0,-.02,0,PI/2);LR.forEach(function(e){R.add('th'+e[0],new T.BoxGeometry(.03,.12,.06),M('metal'),e[1]*.07,-.15,0);});WP.dagger(R,M,'hdR','mz');WP.dagger(R,M,'hdL','mzL');}},
 sol:{name:'Sol',role:'Sonnenpaladin',pal:{main:0xe8c050,sec:0xf4f0e4,cloth:0xf4f0e4,cloth2:0xc8302a,leather:0x6a4a2a,metal:0xe0b84a,metal2:0xfff0c0,skin:0xe0b090,hair:0xd8a040,acc:0xffd27a,glow:0xffd27a,wood:0x6a4a2a,eye:0xfff4d0},hold:'melee',atk:'overhead',ult:'flare',
  skins:[['rival','Mondpaladin'],['void','Sonnenfinsternis'],['frost','Wintersonnenwende'],['inferno','Sonnenbrand'],['spectral','Heiliger Geist']],
  build:function(R,M){heroBody(R,M,{bulk:1.15,torsoM:'metal',armM:'metal',legM:'metal',hipsM:'cloth',bootM:'metal',handM:'metal',eyeM:'eye',eyes:false});R.add('chest',blob(.16,.22,.05,{n:0}),M('cloth'),0,-.05,.13);R.add('chest',new T.CircleGeometry(.06,24),M('glow'),0,.05,.185);R.add('hips',blob(.15,.3,.04,{n:0}),M('cloth'),0,-.25,.12);var h=R.j.head;R.add(h,blob(.15,.17,.15,{n:.01}),M('metal'),0,.14,0);R.add(h,new T.BoxGeometry(.16,.02,.04),M('eye'),0,.15,.14);R.add(h,new T.BoxGeometry(.02,.1,.04),M('metal2'),0,.1,.15);LR.forEach(function(e){var s=e[1];for(var k=0;k<4;k++)R.add(h,blob(.02,.08-k*.012,.06,{n:0}),M('metal2'),s*(.15+k*.018),.18+k*.03,-.04-k*.03,-.5,0,-s*(.6+k*.15));R.add('sh'+e[0],blob(.1,.07,.1,{tl:PI*.55}),M('metal'),s*.02,.04,0);R.add('sh'+e[0],new T.TorusGeometry(.09,.01,6,24),M('metal2'),s*.02,0,0,PI/2);});cape(R,M,'cloth2',.95,.17);WP.hammer(R,M,'hdR');WP.shield(R,M,'faL');}},
 rook:{name:'Rook',role:'Scharfschütze',pal:{main:0x6a6a4a,sec:0x4a4a3a,cloth:0x5a5a3e,cloth2:0x8a8a6a,leather:0x3a3024,metal:0x3a3e44,metal2:0x7a8088,skin:0xd8a888,hair:0x3a2a1a,acc:0xff4a3a,glow:0xff4a3a,wood:0x4a3a2a},hold:'gun2',atk:'rifle',ult:'snipe',
  skins:[['rival','Wüstenfuchs'],['frost','Schneegeist'],['neon','Ghost-Ops'],['void','Nachtsicht'],['gold','Goldenes Visier']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'cloth',legM:'cloth2',hipsM:'cloth',bootM:'leather',handM:'leather'});R.add('chest',blob(.22,.15,.15,{n:.01}),M('main'),0,.1,0);for(var i=0;i<3;i++)R.add('chest',new T.BoxGeometry(.05,.07,.03),M('leather'),-.08+i*.08,.02,.15);var h=R.j.head;R.add(h,lathe([[.24,.0],[.23,.02],[.15,.03],[.14,.11],[.1,.15],[0,.155]],32,{n:.03,f:5}),M('cloth'),0,.16,0);R.add(h,new T.TorusGeometry(.145,.02,6,32),M('leather'),0,.2,0,PI/2);LR.forEach(function(e){R.add(h,new T.CylinderGeometry(.035,.035,.03,16),M('metal'),e[1]*.055,.2,.13,PI/2,0,0);R.add(h,new T.CircleGeometry(.028,16),mat(0xff6a3a,{r:.05,e:0xff4a2a,ei:.6}),e[1]*.055,.2,.146);});R.add(h,blob(.1,.04,.08,{n:.1}),M('hair'),0,.0,.07);var bp=R.J('chest',null,0,.1,-.18);R.add(bp,blob(.15,.17,.08,{n:.02}),M('cloth2'));R.add(bp,new T.CylinderGeometry(.04,.04,.3,12),M('cloth'),0,-.18,0,0,0,PI/2);WP.rifle(R,M,'hdR');}},
 vex:{name:'Vex',role:'Pestdoktor',pal:{main:0x2a2a26,sec:0x1a1a18,cloth:0x2a2824,cloth2:0x5a4a2a,leather:0x4a3622,metal:0xa88a4a,metal2:0xd8b86a,skin:0xe8e0cc,hair:0x1a1a18,acc:0x7aff5a,glow:0x7aff5a,wood:0x3a2a1a,eye:0x7aff5a},hold:'light',atk:'throw',ult:'pandemic',
  skins:[['rival','Rote Pest'],['frost','Kältekur'],['inferno','Seuchenfeuer'],['spectral','Totenvogel'],['gold','Alchemistengold']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'cloth',legM:'cloth',hipsM:'cloth',bootM:'leather',handM:'leather',eyes:false});R.add('hips',lathe([[.17,.02],[.19,-.3],[.22,-.62],[.23,-.78],[0,-.78]].reverse(),36,{n:.04,f:4}),M('cloth'),0,0,0);var h=R.j.head;R.add(h,blob(.135,.14,.135,{n:.01}),M('skin'),0,.13,.0);R.add(h,tube([[0,.1,.1],[0,.04,.25],[0,-.04,.38],[0,-.1,.44]],.065,.008),M('skin'));LR.forEach(function(e){R.add(h,new T.CylinderGeometry(.035,.035,.025,16),M('metal'),e[1]*.055,.16,.12,PI/2,0,0);R.add(h,new T.CircleGeometry(.03,16),M('eye'),e[1]*.055,.16,.135);R.glow(h,0x7aff5a,.12,e[1]*.055,.16,.15,.8);});R.add(h,lathe([[.28,0],[.27,.015],[.14,.02],[.13,.16],[0,.17]],36),M('cloth'),0,.22,0);R.add(h,new T.TorusGeometry(.135,.015,6,32),M('leather'),0,.25,0,PI/2);R.add('chest',new T.TorusGeometry(.2,.015,6,32),M('leather'),0,.05,0,PI/2,0,.6);for(var i=0;i<4;i++){var a=-.5+i*.3;R.add('chest',new T.CylinderGeometry(.018,.018,.06,10),mat([0x7aff5a,0xff5a7a,0x5ac8ff,0xffd24a][i],{r:.1,op:.7,e:[0x7aff5a,0xff5a7a,0x5ac8ff,0xffd24a][i],ei:1}),sin(a)*.21,.05+a*.12,cos(a)*.21);}WP.flask(R,M,'hdR');}},
 echo:{name:'Echo',role:'Chronomantin',pal:{main:0x3a4a8a,sec:0xd8d0b8,cloth:0x2a3470,cloth2:0xd8c890,leather:0x2a2440,metal:0xd8b86a,metal2:0xf0e0a0,skin:0xe8c8b0,hair:0xe8e0f0,acc:0x8ab4ff,glow:0x8ab4ff,wood:0x3a2a4a,eye:0x8ab4ff},hold:'staff',atk:'cast',ult:'timestop',
  skins:[['rival','Rostzeit'],['void','Ereignishorizont'],['spectral','Zeitgeist'],['neon','Chrono-Glitch'],['gold','Goldene Stunde']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'cloth',legM:'cloth',hipsM:'cloth',eyeM:'eye'});R.add('hips',lathe([[.17,.02],[.2,-.3],[.25,-.62],[.28,-.84],[0,-.84]].reverse(),40,{n:.03}),M('cloth'),0,0,0);for(var i=0;i<12;i++){var a=i/12*TAU;R.add('hips',new T.BoxGeometry(.015,.04,.005),M('metal'),sin(a)*.27,-.75,cos(a)*.27,0,a,0);}hood(R,M,'cloth');var bd=R.J('head','beads',0,.4,0);for(i=0;i<8;i++){var a2=i/8*TAU;R.add(bd,new T.SphereGeometry(.022,12,8),M('glow'),sin(a2)*.2,0,cos(a2)*.2);}R.glow(bd,0x8ab4ff,.5,0,0,0,.3);var dk=R.J('chest','clock',0,.15,-.22);R.add(dk,new T.CylinderGeometry(.2,.2,.02,48),M('cloth2'),0,0,0,PI/2,0,0);R.add(dk,new T.TorusGeometry(.2,.015,8,48),M('metal'));for(i=0;i<12;i++){var a3=i/12*TAU;R.add(dk,new T.BoxGeometry(.01,.03,.01),M('metal'),sin(a3)*.17,cos(a3)*.17,-.015);}var hnd=R.J(dk,'hands',0,0,-.02);R.add(hnd,new T.BoxGeometry(.01,.14,.008),M('metal'),0,.07,0);R.add(hnd,new T.BoxGeometry(.012,.1,.008),M('metal'),.04,.02,0,0,0,-1);WP.staff(R,M,'hdR',HEADS.hourglass);}},
 grizzle:{name:'Grizzle',role:'Bestienbändiger',pal:{main:0x6a4a2e,sec:0x4a3a2a,cloth:0x5a3e28,cloth2:0x8a6a48,leather:0x4a3020,metal:0x8a8070,metal2:0xd8c8a8,skin:0xc8906a,hair:0x3a2414,acc:0xd8a86a,glow:0xffc86a,wood:0x6a4a2a},hold:'melee',atk:'thrust',ult:'stampede',
  skins:[['rival','Schwarzbär'],['frost','Eisbär-Schamane'],['bloom','Waldläufer'],['spectral','Ahnengeist'],['gold','Goldmähne']],
  build:function(R,M){heroBody(R,M,{bulk:1.2,torsoM:'leather',armM:'skin',foreM:'leather',legM:'leather',hipsM:'cloth',bootM:'cloth'});var h=R.j.head;R.add(h,blob(.19,.15,.2,{n:.08,f:4}),M('cloth'),0,.24,-.02);R.add(h,blob(.1,.07,.11,{n:.05}),M('cloth'),0,.22,.17);R.add(h,new T.SphereGeometry(.025,10,8),M('dark'),0,.24,.27);LR.forEach(function(e){R.add(h,new T.SphereGeometry(.05,14,10),M('cloth'),e[1]*.13,.36,-.02);R.add(h,new T.SphereGeometry(.018,10,8),M('glow'),e[1]*.07,.3,.17);for(var k=0;k<3;k++)R.add(h,new T.BoxGeometry(.015,.008,.06),mat(0xd83a2a,{r:.6}),e[1]*.07,.12-k*.02,.12,0,e[1]*.3,0);});var cp=cape(R,M,'cloth',.85,.19,.28);R.add('chest',blob(.28,.1,.18,{n:.25,f:5}),M('cloth'),0,.27,-.02);for(var i=0;i<5;i++)R.add('neck',cone(.012,.05,6),M('white'),(i-2)*.03,.0,.06+.01*abs(i-2),PI,0,0);WP.spear(R,M,'hdR');
   var wolf=R.J('base','wolf',.75,0,.25);var wm=M('hair'),wc=M('cloth2');R.add(wolf,blob(.15,.15,.32,{n:.1,f:3}),wc,0,.42,0);R.add(wolf,blob(.17,.18,.16,{n:.15,f:3}),wc,0,.47,.2);var wh=R.J(wolf,'wh',0,.55,.36);R.add(wh,blob(.1,.09,.12),wc);R.add(wh,blob(.05,.045,.11),wc,0,-.03,.12);R.add(wh,new T.SphereGeometry(.015,8,6),M('dark'),0,-.02,.23);LR.forEach(function(e){R.add(wh,cone(.03,.08,8),wc,e[1]*.05,.07,-.02);R.add(wh,new T.SphereGeometry(.012,8,6),M('glow'),e[1]*.045,.02,.1);});[[.08,.2],[-.08,.2],[.08,-.2],[-.08,-.2]].forEach(function(q,i){var lg=R.J(wolf,'wl'+i,q[0],.35,q[1]);R.add(lg,limb(.035,.028,.33),wc);});var tl=R.J(wolf,'wt',0,.47,-.3);R.add(tl,tube([[0,0,0],[0,.05,-.12],[0,.02,-.26]],.05,.015),wc);}},
 spark:{name:'Spark',role:'Sturmruferin',pal:{main:0x2a3a6a,sec:0x1a1e2a,cloth:0x2a3a6a,cloth2:0xffd23a,leather:0x1a1a24,metal:0x8a94a8,metal2:0xc87a3a,skin:0xe8c0a0,hair:0x8ad8ff,acc:0x8ad8ff,glow:0x8ad8ff,wood:0x2a2a3a,eye:0x8ad8ff},hold:'staff',atk:'cast',ult:'storm',
  skins:[['rival','Rote Spannung'],['neon','Synthwave'],['void','Gewitternacht'],['frost','Polarlicht'],['gold','Goldener Blitz']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'cloth',legM:'sec',hipsM:'leather',bootM:'leather',eyeM:'eye'});R.add('chest',new T.BoxGeometry(.04,.18,.01),M('cloth2'),0,.1,.13,0,0,.4);var h=R.j.head;var hairM=mat(0x8ad8ff,{r:.3,e:0x5ab8ff,ei:.8});for(var i=0;i<11;i++){var a=(i/10-.5)*2.4,b=h3(i,1,1);R.add(h,cone(.04,.18+.08*b,8),hairM,sin(a)*.1,.22,cos(a)*.05-.04,-.4-.3*cos(a),0,-sin(a)*.8);}R.add(h,blob(.14,.09,.14,{n:.1,tl:PI*.5}),hairM,0,.17,-.01);R.add(h,new T.TorusGeometry(.15,.015,8,40,PI),M('leather'),0,.15,0,0,0,0).rotation.set(0,PI/2,0);LR.forEach(function(e){R.add(h,new T.CylinderGeometry(.05,.05,.04,20),M('leather'),e[1]*.15,.15,0,0,0,PI/2);R.add(h,new T.CircleGeometry(.03,16),M('glow'),e[1]*.172,.15,0,0,e[1]*PI/2,0);});var pk=R.J('chest','coil',0,.12,-.18);R.add(pk,new T.CylinderGeometry(.06,.07,.25,16),M('leather'));for(i=0;i<5;i++)R.add(pk,new T.TorusGeometry(.07,.012,6,20),M('metal2'),0,-.1+i*.05,0,PI/2);R.add(pk,new T.SphereGeometry(.05,16,12),M('glow'),0,.18,0);R.glow(pk,0x8ad8ff,.4,0,.18,0,.8);WP.staff(R,M,'hdR',HEADS.rod);}},
 mimic:{name:'Mimic',role:'Spieler',pal:{main:0x4a1a3a,sec:0x1a1a1e,cloth:0x3a1430,cloth2:0xe8e0d0,leather:0x1a1418,metal:0xd8b04a,metal2:0xffe08a,skin:0xe8c4a8,hair:0x1a1418,acc:0xffd24a,glow:0xffd24a,wood:0x2a1a14},hold:'light',atk:'flick',ult:'jackpot',
  skins:[['rival','Pik-Ass'],['neon','Casino Nights'],['void','Falsches Spiel'],['spectral','Gespensterbluff'],['gold','Jackpot']],
  build:function(R,M){heroBody(R,M,{torsoM:'cloth',armM:'cloth',legM:'sec',hipsM:'sec',bootM:'leather'});R.add('chest',blob(.1,.14,.03,{n:0}),M('cloth2'),0,.08,.12);R.add('chest',new T.BoxGeometry(.06,.03,.02),mat(0xc8302a,{r:.4}),0,.2,.14);R.add('spine',tube([[-.1,.08,.12],[0,.02,.15],[.1,.08,.12]],.006,.006,{rs:6}),M('metal'));var h=R.j.head;R.add(h,new T.CylinderGeometry(.1,.1,.2,32),M('sec'),0,.33,0);R.add(h,new T.CylinderGeometry(.2,.2,.015,40),M('sec'),0,.235,0);R.add(h,new T.CylinderGeometry(.102,.102,.04,32),M('cloth'),0,.26,0);R.add(h,new T.TorusGeometry(.035,.006,6,20),M('metal'),.05,.15,.125);R.add(h,new T.CircleGeometry(.03,16),mat(0xd8f0ff,{r:.02,op:.4,cc:1}),.05,.15,.128);R.add(h,tube([[.08,.12,.12],[.1,.05,.1],[.11,0,.08]],.003,.003,{rs:4}),M('metal'));R.add(h,blob(.05,.01,.02,{n:0}),M('hair'),0,.07,.125);WP.coin(R,M,'hdR');var cn=R.J('base','coins',0,0,0);for(var i=0;i<5;i++){var a=i/5*TAU;R.add(cn,new T.CylinderGeometry(.04,.04,.008,20),mat(0xffcc3a,{m:1,r:.2}),cos(a)*.5,.9+.1*sin(i),sin(a)*.5,PI/2,0,a);}}}
};
function buildChar(id,R,o){var c=CH[id],si=o.skin||0,style=si?c.skins[si-1][0]:'classic',s=STY[style];var P=palette(c.pal,style);var M=MF(P,style);c.build(R,M);var cfg={P:P,two:c.two,dual:c.dual};
 var top={pyra:.62,tinker:.3,bulwark:.34,sol:.34,mimic:.45,grizzle:.4,rook:.32,vex:.4,spark:.42}[id]||.33;attach(R,M,style,P,top);
 if(c.small)R.root.scale.setScalar(1);
 var hold=HOLD[c.hold];
 var clips={
  idle:{d:4,loop:1,f:function(p,t){var b=sin(t*2);hold(p,1);A(p,'chest',-.03*b,0,0,0,0,0,.01*b);A(p,'head',.04*sin(t*.9),.22*sin(t*.45));A(p,'hips',0,0,0,0,-.008*(b*.5+.5));LR.forEach(function(e){A(p,'ua'+e[0],.03*b);A(p,'th'+e[0],-.05);A(p,'sn'+e[0],.1);A(p,'ft'+e[0],-.05);});capeAnim(p,t,1);A(p,'$g',.25*sin(t*2.4));}},
  run:{d:.62,loop:1,f:function(p,t){var w=legsRun(p,t,1/.62,1);hold(p,1);var sw=c.hold==='melee'||c.hold==='light'||c.hold==='staff'?1:.25;LR.forEach(function(e,i){A(p,'ua'+e[0],sin(w+(i?PI:0))*.6*sw);A(p,'fa'+e[0],-.6*sw);});A(p,'head',-.1);capeAnim(p,t,2,1);A(p,'$g',.1);},ev:[[.0,'dust',{at:'ftL',n:6}],[.5,'dust',{at:'ftR',n:6}]]},
  attack:ATK(c.atk,cfg),
  ult:ULT(c.ult,cfg),
  emote:EMOTE(s.emote||'classic',P)
 };
 clips.walk=clips.run;
 var spinJ=R.j.spin,orb=R.j.orb,flm=R.j.flm,wsp=R.j.wsp,halo=R.j.haloS,holo=R.j.holo,beads=R.j.beads,hands=R.j.hands,fc=R.j.floatC,wolf=R.j.wolf,coins=R.j.coins,coin=R.j.coin;
 return {theme:s.theme,clips:clips,outline:s.outline,outlineW:.006,aura:s.aura?{type:s.aura,color:s.auraC,n:60}:null,tgtY:.5,noRef:1,
  tick:function(R,t,p){if(spinJ)spinJ.rotation.y+=.02+V(p,'$spin')*.6;[orb,flm,wsp].forEach(function(j){if(j)j.rotation.y=t*1.6;});if(halo)halo.rotation.z=t;if(holo)holo.rotation.y=t*.8;if(beads)beads.rotation.y=t*.9;if(hands)hands.rotation.z=-t*.5;if(fc){fc.rotation.y=t*2;fc.position.y=.36+.03*sin(t*3);}if(coin)coin.rotation.z=t*2;if(coins){coins.rotation.y=t*.6;}
   if(wolf){var w=t*2;R.j.wh.rotation.x=.05*sin(t*1.3);R.j.wt.rotation.y=.4*sin(t*5);wolf.position.y=.01*sin(t*2);for(var i=0;i<4;i++)R.j['wl'+i].rotation.x=0;}}};}
function buildWeaponShow(id,R,o){var c=CH[id],si=o.skin||0,style=si?c.skins[si-1][0]:'classic',s=STY[style];var P=palette(c.pal,style);var M=MF(P,style);
 var base=R.J(R.root,'base');var hold=R.J(base,'hold',0,1.0,0);var pv=R.J(hold,'pv');var w=R.J(pv,'hdR');var L=R.J(pv,'hdL',.35,0,0);var fa=R.J(pv,'faL',-.35,.15,0);var hasL=false;
 var t=c.atk,acc=P.glow,ev=[],zoomRot=-PI/2;
 if(t==='pistols'){WP.pistol(R,M,w,'mzR');WP.pistol(R,M,L,'mzL');hasL=true;ev=[[.15,'shot',{at:'mzR',color:acc,spd:14,size:.06}],[.55,'shot',{at:'mzL',color:acc,spd:14,size:.06}]];}
 else if(t==='overhead'){if(id==='sol'){WP.hammer(R,M,w);WP.shield(R,M,fa);}else WP.club(R,M,w);ev=[[.42,'slash',{at:'hold',r:.6,rot:.6,color:acc}],[.5,'shock',{at:'tipW',r:.9,color:acc}],[.5,'burst',{at:'tipW',n:40,color:acc}]];}
 else if(t==='cast'){var hd={pyra:HEADS.fire,glacia:HEADS.ice,morrow:HEADS.skull,echo:HEADS.hourglass,spark:HEADS.rod}[id];WP.staff(R,M,w,hd);ev=[[.45,'shot',{at:'tipW',color:acc,spd:8,size:.16,big:1}],[.45,'burst',{at:'tipW',n:30,color:acc}]];}
 else if(t==='bow'){WP.bow(R,M,w);ev=[[.6,'shot',{at:'mzB',color:acc,spd:20,size:.05}]];}
 else if(t==='launcher'){WP.launcher(R,M,w);ev=[[.2,'shot',{at:'mz',color:acc,spd:7,size:.12,grav:5,up:.35,big:1,life:1.2}]];}
 else if(t==='rifle'){WP.rifle(R,M,w);ev=[[.2,'beam',{at:'mz',color:acc,len:3}],[.2,'shot',{at:'mz',color:acc,spd:28,size:.05}]];}
 else if(t==='minigun'){WP.minigun(R,M,w);for(var i=0;i<12;i++)ev.push([.08+i*.07,'shot',{at:'mz',color:acc,spd:16,size:.045,jit:.12}]);}
 else if(t==='palm'){WP.gauntlet(R,M,w);WP.gauntlet(R,M,L);hasL=true;ev=[[.45,'burst',{at:'hdR',n:40,color:acc,spd:3,up:0,grav:0}],[.45,'shot',{at:'hdR',color:acc,spd:7,size:.2,life:.35}]];}
 else if(t==='throw'){if(c.dual){WP.dagger(R,M,w,'mz');WP.dagger(R,M,L,'mzL');hasL=true;}else WP.flask(R,M,w);ev=[[.45,'shot',{at:'mz',color:acc,spd:11,size:.08,grav:c.dual?0:3,up:c.dual?0:.2}]];}
 else if(t==='thrust'){WP.spear(R,M,w);ev=[[.48,'shock',{at:'tipW',r:.6,color:acc}],[.48,'burst',{at:'tipW',n:25,color:acc}]];}
 else if(t==='flick'){WP.coin(R,M,w);ev=[[.4,'shot',{at:'mz',color:0xffd24a,spd:6,size:.1,grav:4,up:.8}]];}
 var vertical=(t==='cast');if(!vertical)pv.rotation.x=zoomRot;if(t==='overhead'||t==='thrust'){pv.rotation.x=0;R.j.wpn&&(R.j.wpn.rotation.x=-PI/2);}
 if(t==='bow'){pv.rotation.set(0,0,0);w.rotation.x=-PI/2;}
 if(R.j.wpn&&t==='cast')R.j.wpn.rotation.x=0;
 var sc=t==='minigun'||t==='rifle'||t==='launcher'?1.6:t==='cast'?1.25:t==='thrust'?1.1:t==='overhead'?1.5:2.4;hold.scale.setScalar(sc);
 var clips={idle:{d:6,loop:1,f:function(p,tt){A(p,'hold',0,tt/6*TAU,0,0,.06*sin(tt*1.5));A(p,'$g',.3*sin(tt*2));}},
  attack:{d:1.2,f:function(p,tt,u){var k=env(u,.1,.2,.3,.7);if(t==='overhead'||t==='thrust'){A(p,'pv',t==='thrust'?0:-1.2*env(u,0,.35,.4,.5)+.6*env(u,.42,.5,.6,.9),0,0,0,0,t==='thrust'?.4*env(u,.35,.46,.55,.9)-.15*env(u,0,.3,.35,.45):0);}else{A(p,'pv',-.15*k,0,0,0,0,-.08*k);}A(p,'$spin',t==='minigun'?env(u,0,.06,.85,.95):0);A(p,'$g',1.5*k);},ev:ev}};
 if(t==='bow'){var a0=clips.attack.f;clips.attack.f=function(p,tt,u){a0(p,tt,u);A(p,'arrow',0,0,0,0,.12*sm(.05,.5,u)*(1-sm(.58,.62,u)));};}
 var spinJ=R.j.spin,fc=R.j.floatC,coin=R.j.coin,hg=R.j.hg;
 return {theme:s.theme,clips:clips,outline:s.outline,outlineW:.006,aura:s.aura?{type:s.aura,color:s.auraC,n:40}:null,noRef:1,after:'idle',tgtY:.55,
  tick:function(R,tt,p){if(spinJ)spinJ.rotation.y+=.02+V(p,'$spin')*.6;if(fc){fc.rotation.y=tt*2;}if(coin)coin.rotation.z=tt*2;if(hg)hg.rotation.y=tt;}};}
Object.keys(CH).forEach(function(id){B['c_'+id]=function(R,o){return buildChar(id,R,o||{});};B['w_'+id]=function(R,o){return buildWeaponShow(id,R,o||{});};});
BossKit.chars=CH;BossKit.STY=STY;
})();
/* BossKit — stage enemies (6 normal + 6 elite per stage) and the Overtime Deathbringer */
(function(){'use strict';
var K=BossKit._,T=K.T,B=K.B,mat=K.mat,emat=K.emat,blob=K.blob,limb=K.limb,tube=K.tube,cone=K.cone,crystal=K.crystal,lathe=K.lathe,skinTube=K.skinTube,A=K.A,V=K.V,sm=K.sm,env=K.env,clamp=K.clamp,lerp=K.lerp,h3=K.h3,LR=K.LR;
var PI=Math.PI,TAU=PI*2,sin=Math.sin,cos=Math.cos,abs=Math.abs,max=Math.max,min=Math.min,floor=Math.floor;
var AFFIX={blazing:{c:0xff6a1a,aura:'embers',n:'Blazing'},glacial:{c:0x7fe3ff,aura:'snow',n:'Glacial'},overload:{c:0xffe84a,aura:'holo',n:'Overloading'},vampiric:{c:0xff2a4a,aura:'smoke',n:'Vampiric'}};
function MS(e,el){var c=el?AFFIX[e.affix].c:e.c;var cache={};var surf=e.surf||'skin';
 return function(k){if(cache[k])return cache[k];var m;switch(k){
  case 'a':m=mat(e.a,{fx:e.sparkle?'sparkle':undefined,r:e.ra!==undefined?e.ra:.55,b:surf,bs:e.bs||1.5,rep:[2,2],cc:e.cc,sheen:e.sheen,m:e.ma,e:e.lava?0xff5a10:e.stars?0xffffff:undefined,em:e.lava?'crack':e.stars?'stars':undefined,ei:e.lava?1.8:e.stars?1.4:undefined});break;
  case 'b':m=mat(e.b,{r:.6,b:e.surfB||'skin',bs:1.2,rep:[2,2],cc:e.ccB});break;
  case 'd':m=mat(e.d!==undefined?e.d:0x1a1618,{r:.5,cc:.4});break;
  case 's':m=mat(e.s!==undefined?e.s:0xe8dcc0,{r:.45,b:'skin',bs:.6});break;
  case 'm':m=mat(e.m!==undefined?e.m:0x8a8e96,{m:.85,r:.32,b:'scale',bs:.15,rep:[3,3]});break;
  case 'w':m=mat(e.wd!==undefined?e.wd:0x5a3e28,{r:.8,b:'bark',bs:1.2,rep:[1,3]});break;
  case 'g':m=emat(c,3.2);break;
  case 'eye':m=emat(el?c:(e.eye!==undefined?e.eye:c),el?5:4);break;
  case 'ice':m=mat(0xa8ecff,{r:.06,op:.85,dw:1,cc:1,e:0x3ab8ff,ei:.8,flat:1});break;
  case 'el':m=mat(0x24181c,{m:.9,r:.28,cc:.8});break;}
  return cache[k]=m;};}
function eliteGear(R,M,e,joint,y,r,n){var c=AFFIX[e.affix].c;var g=R.J(joint,null,0,y,0);for(var i=0;i<(n||5);i++){var a=(i/(n||5)-.5)*PI*.9;R.add(g,cone(r*.12,r*.55*(1-abs(a)*.25),8),M('el'),sin(a)*r*.5,0,-r*.2,-.35,0,-a*.8);R.add(g,cone(r*.05,r*.14,6),M('g'),sin(a)*r*.5,r*.48*(1-abs(a)*.25),-r*.2-r*.18,-.35,0,-a*.8);}}
function eliteRing(R,M,e,rad){var c=AFFIX[e.affix].c;var g=R.J('base','eRing',0,.03,0);var rm=emat(c,1.4);R.add(g,new T.TorusGeometry(rad,.012,6,96),rm,0,0,0,PI/2);R.add(g,new T.TorusGeometry(rad*.82,.006,6,96),rm,0,0,0,PI/2);for(var i=0;i<6;i++){var a=i/6*TAU;R.add(g,new T.BoxGeometry(rad*.12,.006,.02),rm,cos(a)*rad*.91,0,sin(a)*rad*.91,0,-a,0);}R.glow(g,c,rad*2,0,.08,0,.15);}

/* ---------- heads & weapons for bipeds ---------- */
function headPart(R,M,e,h,el){var t=e.head,s;switch(t){
 case 'goblin':R.add(h,blob(.17,.15,.16,{n:.04}),M('a'),0,.12,.02);LR.forEach(function(q){s=q[1];R.add(h,tube([[s*.13,.15,0],[s*.25,.2,-.03],[s*.36,.27,-.06]],.06,.008),M('a'));R.add(h,new T.SphereGeometry(.03,12,8),M('eye'),s*.06,.15,.15);});R.add(h,blob(.04,.05,.07),M('a'),0,.1,.18);R.add(h,new T.BoxGeometry(.1,.012,.02),M('d'),0,.05,.15);LR.forEach(function(q){R.add(h,cone(.012,.04,6),M('s'),q[1]*.035,.055,.15,PI,0,0);});break;
 case 'skull':R.add(h,blob(.13,.14,.14,{n:.03}),M('s'),0,.13,0);R.add(h,blob(.1,.05,.09,{n:.03}),M('s'),0,.04,.05);LR.forEach(function(q){R.add(h,new T.SphereGeometry(.035,12,8),M('d'),q[1]*.05,.14,.11);R.add(h,new T.SphereGeometry(.015,8,6),M('eye'),q[1]*.05,.14,.13);});for(var i=-2;i<=2;i++)R.add(h,new T.BoxGeometry(.016,.025,.01),M('s'),i*.02,.04,.135);if(e.helm)R.add(h,blob(.15,.12,.15,{tl:PI*.5,n:.02}),M('m'),0,.16,0);break;
 case 'imp':R.add(h,blob(.15,.14,.14,{n:.04}),M('a'),0,.12,.02);LR.forEach(function(q){s=q[1];R.add(h,tube([[s*.08,.22,0],[s*.16,.32,-.04],[s*.18,.44,-.12]],.035,.005),e.iceHorn?M('ice'):M('d'));R.add(h,new T.SphereGeometry(.025,12,8),M('eye'),s*.055,.14,.13);R.add(h,cone(.04,.12,8),M('a'),s*.15,.13,-.02,0,0,-s*1.3);});R.add(h,new T.BoxGeometry(.08,.01,.01),M('d'),0,.06,.14);break;
 case 'leafy':R.add(h,blob(.14,.16,.14,{n:.12,f:3}),M('a'),0,.13,0);for(var j=0;j<6;j++){var a=j/6*TAU;R.add(h,blob(.07,.02,.14,{n:.1}),M('b'),sin(a)*.12,.27,cos(a)*.12,.6*cos(a),a,0).rotation.set(-.7,a,0,'YXZ');}R.add(h,new T.SphereGeometry(.05,16,12),M('g'),0,.3,0);LR.forEach(function(q){R.add(h,new T.SphereGeometry(.024,10,8),M('eye'),q[1]*.05,.15,.12);});break;
 case 'mush':R.reg('tipW',R.J(h,null,0,.2,.15));R.add(h,blob(.1,.1,.1),M('s'),0,.08,0);var cp=[];for(var k=0;k<=12;k++){var tt=k/12,an=tt*PI/2;cp.push([e.capR*cos(an),-.02+e.capR*.6*sin(an)]);}cp.push([0,e.capR*.6]);R.add(h,lathe(cp,48,{n:.04,f:3}),M('a'),0,.15,0);for(k=0;k<9;k++){var th=h3(k,1,2)*TAU,tt2=.2+h3(k,2,2)*.6,an2=tt2*PI/2;R.add(h,blob(.03,.012,.03,{n:0}),M('g'),cos(th)*e.capR*cos(an2),.15+e.capR*.6*sin(an2),sin(th)*e.capR*cos(an2));}LR.forEach(function(q){R.add(h,new T.SphereGeometry(.02,10,8),M('eye'),q[1]*.04,.08,.09);});break;
 case 'cactus':R.add(h,limb(.13,.14,.25),M('a'),0,.28,0);for(k=0;k<14;k++){var a2=h3(k,3,1)*TAU,y2=h3(k,4,1)*.2;R.add(h,cone(.006,.05,4),M('s'),cos(a2)*.13,y2+.05,sin(a2)*.13,0,0,0).rotation.set(PI/2,0,-a2+PI/2);}R.add(h,new T.SphereGeometry(.05,12,10),mat(0xff5a8a,{r:.5,e:0xff3a6a,ei:.4}),0,.33,0);LR.forEach(function(q){R.add(h,new T.SphereGeometry(.022,10,8),M('eye'),q[1]*.05,.16,.13);});R.add(h,new T.TorusGeometry(.04,.01,6,16,PI),M('d'),0,.08,.13,0,0,PI);break;
 case 'mummy':R.add(h,blob(.13,.15,.14,{n:.08,f:6}),M('a'),0,.13,0);for(k=0;k<5;k++)R.add(h,new T.TorusGeometry(.135,.012,6,32),M('a'),0,.06+k*.045,0,PI/2+(k%2?.15:-.15));R.add(h,new T.SphereGeometry(.03,12,8),M('eye'),.05,.15,.12);R.glow(h,e.c,.2,.05,.15,.14,.9);break;
 case 'yeti':R.add(h,blob(.2,.18,.18,{n:.15,f:4}),M('a'),0,.12,.04);R.add(h,blob(.1,.08,.06),M('b'),0,.09,.17);LR.forEach(function(q){R.add(h,new T.SphereGeometry(.025,10,8),M('eye'),q[1]*.06,.14,.19);R.add(h,tube([[q[1]*.14,.2,0],[q[1]*.26,.25,-.05],[q[1]*.28,.38,-.1]],.04,.008),M('s'));});LR.forEach(function(q){R.add(h,cone(.015,.05,6),M('s'),q[1]*.04,.04,.19,PI,0,0);});break;
 case 'rock':R.add(h,blob(.16,.13,.15,{n:.2,f:1.6}),M('a'),0,.1,0);R.add(h,new T.BoxGeometry(.16,.025,.02),M('eye'),0,.1,.14);R.glow(h,e.c,.3,0,.1,.17,.8);break;
 case 'crystal':R.add(h,crystal(.12,.35),M('a'),0,0,0);R.add(h,new T.SphereGeometry(.04,12,8),M('eye'),0,.15,.09);R.glow(h,e.c,.35,0,.15,.12,.9);break;
 case 'hoodvoid':R.add(h,blob(.16,.18,.17,{n:.03,ps:PI/2+.8,pl:TAU-1.6,tl:PI*.8}),M('b'),0,.12,0,-.15,0,0);R.add(h,new T.SphereGeometry(.12,20,14),mat(0,{r:1}),0,.11,.03);LR.forEach(function(q){R.add(h,new T.SphereGeometry(.02,10,8),M('eye'),q[1]*.04,.12,.13);});R.glow(h,e.c,.3,0,.12,.16,.7);break;
 case 'seraph':R.add(h,blob(.14,.17,.15,{n:.01}),M('m'),0,.14,0);R.add(h,new T.BoxGeometry(.14,.025,.03),M('eye'),0,.15,.14);LR.forEach(function(q){for(var w=0;w<3;w++)R.add(h,blob(.02,.08-w*.015,.05,{n:0}),M('s'),q[1]*(.15+w*.02),.2+w*.03,-.04-w*.03,-.5,0,-q[1]*(.6+w*.2));});var hl=R.J(h,'hl',0,.42,-.05);R.add(hl,new T.TorusGeometry(.14,.01,6,40),M('g'),0,0,0,PI/2);break;
 }}
function weapon(R,M,e,el){var w=e.weap;if(!w)return;var hd='hdR';switch(w){
 case 'club':var g=R.J(hd,'wpn',0,-.03,.02);g.rotation.x=-.5;R.add(g,limb(.04,.08,.6,{n:.1}),M('w'),0,0,0);for(var i=0;i<5;i++)R.add(g,cone(.015,.07,6),M('m'),cos(i*2.4)*.07,-.4-i*.04,sin(i*2.4)*.07,0,0,0).lookAt(cos(i*2.4)*5,-.4,sin(i*2.4)*5);R.reg('tipW',R.J(g,null,0,-.62,0));break;
 case 'sword':g=R.J(hd,'wpn',0,-.03,.02);g.rotation.x=-.4;R.add(g,new T.BoxGeometry(.04,.12,.04),M('w'),0,.04,0);R.add(g,new T.BoxGeometry(.18,.03,.04),M('m'),0,-.03,0);var bl=new T.BoxGeometry(.06,.62,.015,1,8,1);bl.translate(0,-.35,0);R.add(g,bl,e.voidBlade?M('g'):M('m'));R.reg('tipW',R.J(g,null,0,-.66,0));break;
 case 'spear':g=R.J(hd,'wpn',0,-.02,.02);g.rotation.x=-.35;R.add(g,limb(.018,.018,1.3),M('w'),0,.4,0);R.add(g,e.iceTip?crystal(.04,.25):cone(.04,.22,8),e.iceTip?M('ice'):M('m'),0,-.88,0,PI,0,0);R.reg('tipW',R.J(g,null,0,-1.1,0));break;
 case 'staff':g=R.J(hd,'wpn',0,-.02,.02);g.rotation.x=.9;R.add(g,limb(.02,.025,1.0,{n:.1}),M('w'),0,.6,0);R.add(g,new T.SphereGeometry(.06,16,12),M('g'),0,.66,0);R.glow(g,el?AFFIX[e.affix].c:e.c,.4,0,.66,0,.8);R.reg('tipW',R.J(g,null,0,.66,0));break;
 case 'bow':g=R.J('hdL','wpn',0,-.02,0);R.add(g,tube([[0,.05,.45],[0,-.05,.25],[0,-.03,0],[0,-.05,-.25],[0,.05,-.45]],.016,.016),M('w'));R.add(g,new T.CylinderGeometry(.003,.003,.9,4),M('s'),0,.05,0,PI/2,0,0);R.reg('tipW',R.J(g,null,0,-.2,0));break;
 case 'blades':LR.forEach(function(q){var gg=R.J('fa'+q[0],null,q[1]*.03,-.1,0);R.add(gg,tube([[0,0,0],[q[1]*.05,-.25,.08],[q[1]*.02,-.5,.2],[-q[1]*.02,-.7,.15]],.05,.004),M('g')).scale.z=.4;});R.reg('tipW',R.j.hdR);break;
 case 'claws':LR.forEach(function(q){for(var c=-1;c<=1;c++)R.add('hd'+q[0],tube([[c*.03,-.04,0],[c*.04,-.12,.05],[c*.03,-.18,.1]],.018,.003),M('s'));});R.reg('tipW',R.j.hdR);break;
 case 'fists':LR.forEach(function(q){R.add('hd'+q[0],blob(.13,.12,.12,{n:.2,f:2}),M('a'),0,-.08,0);});R.reg('tipW',R.j.hdR);break;
 }
 if(e.shield){var sg=R.J('faL',null,.06,-.15,0);R.add(sg,blob(.025,.18,.18,{n:0}),M('m'));R.add(sg,new T.TorusGeometry(.175,.015,6,32),M('d'),.01,0,0,0,PI/2,0);R.add(sg,new T.SphereGeometry(.04,12,8),M('g'),.025,0,0);}}

/* ---------- kinds ---------- */
var KIND={};
KIND.biped=function(R,e,el,M){var bk=e.bulk||1,H=e.hip||.6;var d={hip:H,sp0:.04,spine:H*.3,chest:H*.38,neck:H*.08,sh:H*.26*bk,shY:H*.3,ua:H*.38,fa:H*.36,hipW:H*.13*bk,th:H*.5,sn:H*.5,armOut:.15,wf:e.wf||1.1,two:e.two,hitAt:'tipW',atkD:1.2,elb:-.2};K.biped(R,d);
 var bm=M(e.bodyM||'a'),lm=M(e.legM||e.bodyM||'a');
 if(e.bone){R.add('hips',blob(.11*bk,.06,.08),M('s'));R.add('spine',limb(.025,.025,d.spine),M('s'),0,d.spine,0);for(var i=0;i<4;i++)R.add('chest',new T.TorusGeometry(H*(.17-i*.015)*bk,.018,6,24,PI*1.3),M('s'),0,H*(.08+i*.075),0,PI/2,0,PI*.85);R.add('chest',blob(H*.16*bk,H*.05,H*.1),M('s'),0,H*.38,0);}
 else{R.add('hips',blob(H*.25*bk,H*.17,H*.19,{n:.05}),M(e.hipM||'b'));R.add('spine',blob(H*.24*bk,H*.25,H*.18,{n:.05}),bm,0,H*.15,0);R.add('chest',blob(H*.32*bk,H*.28,H*.22,{n:.05}),bm,0,H*.18,0);}
 LR.forEach(function(q){var n=q[0];var r1=e.bone?.022:H*.085*bk,r2=e.bone?.02:H*.07*bk;R.add('ua'+n,limb(r1,r2,d.ua,{bulge:.1}),e.bone?M('s'):bm);R.add('fa'+n,limb(r2,r2*.9,d.fa),e.bone?M('s'):bm);R.add('hd'+n,blob(H*.07*bk,H*.08,H*.06),e.bone?M('s'):M(e.handM||'a'),0,-.03,0);R.add('th'+n,limb(e.bone?.026:H*.1*bk,e.bone?.022:H*.08*bk,d.th),e.bone?M('s'):lm);R.add('sn'+n,limb(e.bone?.022:H*.08*bk,e.bone?.02:H*.065*bk,d.sn),e.bone?M('s'):lm);R.add('ft'+n,blob(H*.09*bk,H*.06,H*.15),e.bone?M('s'):M(e.footM||'b'),0,H*.05,H*.05);});
 var h=R.j.head;R.J(h,'jaw',0,.05,.1);if(e.hs)h.scale.setScalar(e.hs);headPart(R,M,e,h,el);weapon(R,M,e,el);
 if(e.armor){LR.forEach(function(q){R.add('sh'+q[0],blob(H*.14,H*.1,H*.14,{tl:PI*.55}),M('m'),q[1]*.02,.02,0);});R.add('chest',blob(H*.3*bk,H*.24,H*.2,{n:.01,ts:0,tl:PI*.62}),M('m'),0,H*.2,0);}
 if(e.wings)LR.forEach(function(q){var wg=R.J('chest','wg'+q[0],q[1]*H*.12,H*.3,-H*.18);wg.rotation.set(0,q[1]*.4,q[1]*.5);for(var f=0;f<5;f++){var fg=new T.Group();fg.rotation.z=q[1]*(.2+f*.25);wg.add(fg);var m=new T.Mesh(blob(.06,H*.45*(1-f*.1),.015,{n:0}),M('s'));m.position.y=H*.45*(1-f*.1);m.castShadow=true;fg.add(m);}});
 if(e.spines)for(i=0;i<6;i++)R.add('chest',e.iceSp?crystal(.03,.18+.05*(i%2)):cone(.03,.14,6),e.iceSp?M('ice'):M('b'),(h3(i,1,1)-.5)*H*.4,H*(.2+h3(i,2,1)*.25),-H*.18,-.7,0,(h3(i,3,1)-.5));
 if(e.fur)R.add('chest',blob(H*.36*bk,H*.16,H*.25,{n:.25,f:4}),M('b'),0,H*.38,0);
 if(el){eliteGear(R,M,e,'chest',H*.42,H*.55,5);LR.forEach(function(q){R.add('sh'+q[0],blob(H*.13*bk,H*.08,H*.13,{tl:PI*.5}),M('el'),q[1]*.02,.03,0);R.add('sh'+q[0],cone(.025,H*.25,8),M('el'),q[1]*.05,H*.08,0,0,0,-q[1]*.5);});}
 var c=K.bipedClips(d);if(e.ranged){var acol=el?AFFIX[e.affix].c:e.c;c.attack={d:1.1,f:function(p,t,u){var r=sm(0,.35,u)*(1-sm(.4,.5,u)),th=sm(.4,.5,u)*(1-sm(.75,1,u));if(e.weap==='bow'){A(p,'uaL',-1.5*(r+th));A(p,'uaR',-1.3*(r+th),0,.3*(r+th));A(p,'faR',-1.5*r);A(p,'chest',0,.35*(r+th));}else{A(p,'uaR',-2.2*r-1.4*th);A(p,'chest',-.15*r+.2*th);}A(p,'$g',r+th);},ev:[[.45,'shot',{at:e.weap==='bow'||e.weap==='staff'?'tipW':'head',color:acol,spd:9,size:.12,big:1,grav:e.lob?4:0,up:e.lob?.3:0}]]};}
 return c;};
KIND.quad=function(R,e,el,M){var H=e.H||.55,L=e.L||1.0;var d={H:H,L:L,w:L*.22,ny:H*.25,nz:L*.25,hy:H*.12,hz:L*.2,jy:-H*.1,jz:L*.06,ul:(H-H*.15)*.52,ll:(H-H*.15)*.48,ly:-H*.15,wf:e.wf||1.2,br:H*.55,bite:1};K.quad(R,d);var bm=M('a');
 R.add('body',blob(L*.3,H*.42,L*.55,{n:.08}),bm);R.add('chest',blob(L*.3,H*.46,L*.3,{n:.08}),bm,0,H*.03,0);R.add('pelvis',blob(L*.26,H*.38,L*.26,{n:.08}),bm);
 var h=R.j.head;R.add('neck',limb(H*.2,H*.18,H*.45),bm,0,0,0,-2.0);var ht=e.head;
 R.add(h,blob(H*.28,H*.25,H*.34,{n:.06}),bm,0,0,H*.1);
 if(ht==='hound'||ht==='lion'||ht==='lizard'){R.add(h,blob(H*.14,H*.12,H*.3,{n:.04}),bm,0,-H*.04,H*.4);R.add('jaw',blob(H*.12,H*.05,H*.26),M('b'),0,-H*.02,H*.22);for(var i=0;i<4;i++)R.add(h,cone(.012,.05,6),M('s'),(i-1.5)*H*.06,-H*.1,H*.55,PI,0,0);}
 if(ht==='hound'||ht==='lion')LR.forEach(function(q){R.add(h,cone(H*.07,H*.2,8),bm,q[1]*H*.15,H*.22,0,-.3,0,-q[1]*.3);});
 if(ht==='ram')LR.forEach(function(q){var s=q[1],pts=[];for(var k=0;k<=12;k++){var a=k/12*TAU*.85;pts.push([s*(H*.18+H*.12*k/12),H*.15+sin(a)*H*.2,-cos(a)*H*.2+H*.02]);}R.add(h,tube(pts,H*.08,H*.02),M('s'));});
 if(ht==='tortoise'){R.add('body',blob(L*.42,H*.5,L*.62,{n:.05,tl:PI*.5}),M('b'),0,H*.05,0);for(i=0;i<7;i++){var a2=i/7*TAU;R.add('body',blob(L*.12,H*.08,L*.12,{n:.1}),M('b'),sin(a2)*L*.22,H*.45,cos(a2)*L*.35);}R.add('body',blob(L*.36,H*.18,L*.5,{n:.3,f:3,tl:PI*.4}),M('s'),0,H*.35,0);}
 if(ht==='lion'){R.add(h,blob(H*.45,H*.42,H*.3,{n:.25,f:3}),M('b'),0,H*.02,-H*.08);}
 if(ht==='lizard'){for(i=0;i<8;i++)R.add('body',cone(.025,H*.25,6),M('b'),0,H*.35,L*(.45-i*.13),-.4,0,0);}
 LR.forEach(function(q){R.add(h,new T.SphereGeometry(H*.04,12,8),M('eye'),q[1]*H*.15,H*.07,H*.35);});
 ['FL','FR','HL','HR'].forEach(function(n){R.add('u'+n,limb(H*.13,H*.09,d.ul,{bulge:.15}),bm);R.add('l'+n,limb(H*.08,H*.065,d.ll),bm);R.add('f'+n,blob(H*.09,H*.06,H*.12),M('b'),0,H*.05,H*.04);});
 var tg=R.J('pelvis','tailR',0,H*.1,-L*.25);tg.rotation.x=-2.0;var st=skinTube(L*(ht==='lizard'?.9:.5),4,function(t){return H*.09*(1-t*.8);},bm,{rs:12});tg.add(st.mesh);st.bones.forEach(function(b,k){R.reg('t'+k,b);});
 if(e.lavaVents)for(i=0;i<5;i++)R.add('body',cone(.04,.12,8),M('g'),(h3(i,1,1)-.5)*L*.3,H*.38,L*(.3-i*.15));
 if(e.stars)for(i=0;i<6;i++)R.add('body',new T.SphereGeometry(.025,8,6),M('g'),(h3(i,1,1)-.5)*L*.4,H*.42,L*(.4-i*.15));
 if(el){eliteGear(R,M,e,'body',H*.38,H*.9,6);R.add(h,tube([[0,H*.25,H*.1],[0,H*.45,H*.2],[0,H*.55,H*.05]],H*.06,.005),M('el'));}
 return K.quadClips(d);};
KIND.bug=function(R,e,el,M){var S=e.S||.5;var d={h:S*.9,hz:S*1.0,hy:S*.05,ly:-S*.1,w:[S*.45,S*.5,S*.45],z:[S*.45,0,-S*.45],yaw:[-.6,0,.6],fz:.7,tz:-1.9,fl:[S*.7,S*.75,S*.75],wf:1.3,flipY:S*.7};K.hex(R,d);
 var b=R.j.body;R.add(b,blob(S*.48,S*.32,S*.55,{n:.03}),M('b'),0,0,0);
 if(e.spider){R.add(b,blob(S*.65,S*.55,S*.75,{n:.04}),M('a'),0,S*.15,-S*.9);for(var i=0;i<4;i++)R.add(b,new T.SphereGeometry(S*.05,10,8),M('g'),(i%2?1:-1)*S*.18,S*.4,-S*.8-floor(i/2)*S*.3);}
 else{LR.forEach(function(q){R.add(b,blob(S*.5,S*.42,S*.78,{ps:q[1]>0?PI/2:-PI/2,pl:PI,n:.02}),M('a'),q[1]*.01,S*.12,-S*.25);});}
 if(e.glowAbd)R.add(b,blob(S*.35,S*.3,S*.4),M('g'),0,0,-S*.8);
 var h=R.j.head;R.add(h,blob(S*.3,S*.22,S*.25),M('b'));LR.forEach(function(q){var s=q[1];R.add(h,new T.SphereGeometry(S*.07,12,8),M('eye'),s*S*.18,S*.08,S*.15);var m=R.J(h,'m'+q[0],s*S*.12,-S*.05,S*.2);R.add(m,tube([[0,0,0],[s*S*.08,0,S*.18],[-s*S*.05,0,S*.3]],S*.06,S*.008),M('d'));if(!e.spider)R.add(h,tube([[s*S*.08,S*.15,S*.1],[s*S*.2,S*.45,S*.3],[s*S*.35,S*.55,S*.2]],S*.015,S*.005),M('d'));});
 if(e.horn)R.add(h,tube([[0,S*.15,S*.1],[0,S*.4,S*.3],[0,S*.6,S*.2]],S*.08,S*.01),M('a'));
 if(e.rift){for(i=0;i<5;i++)R.add(b,crystal(S*.06,S*.35),M('g'),(h3(i,1,1)-.5)*S*.6,S*.35,(h3(i,2,1)-.5)*S,-.3,0,(h3(i,3,1)-.5));}
 for(i=0;i<3;i++)LR.forEach(function(q){var c=i+q[0];K.legSeg(R,'fe'+c,d.fl[i],S*.06,S*.05,M('d'));K.legSeg(R,'ti'+c,S*1.05,S*.05,S*.015,M('d'));});
 if(el){eliteGear(R,M,e,'body',S*.35,S*.9,6);}
 var c=K.hexClips(d);var acol=el?AFFIX[e.affix].c:e.c;
 c.attack={d:1.1,f:function(p,t,u){var wd=sm(0,.35,u)*(1-sm(.4,.5,u)),l=sm(.4,.52,u)*(1-sm(.75,1,u));A(p,'base',0,0,0,0,0,-S*.3*wd+S*.6*l);A(p,'body',.15*wd-.1*l);A(p,'head',.3*wd-.3*l);A(p,'mL',0,.5*wd-.3*l);A(p,'mR',0,-.5*wd+.3*l);c.gait(p,t*14*l,.5*l);A(p,'$g',l);},ev:[[.47,'slash',{at:'head',r:.3,rot:1.6,color:acol}],[.5,'burst',{at:'head',n:30,color:acol}]].concat(e.spit?[[.5,'shot',{at:'head',color:acol,spd:8,size:.1,grav:3,up:.2,big:1}]]:[])};
 c.special={d:1.5,f:function(p,t,u){var r=sm(0,.3,u)*(1-sm(.7,1,u));A(p,'body',-.4*r,0,0,0,S*.3*r);for(var i=0;i<3;i++)LR.forEach(function(q){A(p,'fe0'+q[0],0,0,.5*r);});A(p,'$g',1.5*r);},ev:[[.4,'shock',{at:'body',r:.8,color:acol}]]};
 return c;};
KIND.slime=function(R,e,el,M){var S=e.S||.5;var base=R.J(R.root,'base');var b=R.J(base,'body',0,0,0);var m=mat(e.a,{r:.12,cc:1,ccr:.05,op:.82,dw:1,e:e.c,ei:.25,irid:e.irid});
 R.add(b,lathe((function(){var a=[];for(var i=0;i<=16;i++){var t=i/16,an=t*PI;a.push([S*sin(an)*(1+.15*(1-t)),S*(1-cos(an))*.82]);}return a;})(),48,{n:.03,f:2}),m);R.add(b,new T.SphereGeometry(S*.28,24,18),e.core?M('g'):mat(e.b,{r:.3}),0,S*.6,-S*.05);
 LR.forEach(function(q){R.add(b,blob(S*.14,S*.18,S*.08,{n:0}),M('s'),q[1]*S*.3,S*.95,S*.82);R.add(b,new T.SphereGeometry(S*.08,12,8),M('d'),q[1]*S*.3,S*.93,S*.88);});R.add(b,new T.TorusGeometry(S*.15,S*.025,6,20,PI),M('d'),0,S*.65,S*.92,0,0,PI);
 if(e.snow){R.add(b,blob(S*.9,S*.35,S*.9,{n:.15,tl:PI*.5}),M('s'),0,S*1.15,0);for(var i=0;i<4;i++)R.add(b,crystal(S*.08,S*.4),M('ice'),(i-1.5)*S*.35,S*1.3,-S*.2);}
 if(e.bubbles)for(i=0;i<6;i++)R.add(b,new T.SphereGeometry(S*(.06+h3(i,1,1)*.06),12,8),M('g'),(h3(i,2,1)-.5)*S*1.2,S*(.4+h3(i,3,1)*.9),(h3(i,4,1)-.5)*S);
 if(e.crown||el){var cr=R.J(b,null,0,S*1.62,0);for(i=0;i<6;i++){var a=i/6*TAU;R.add(cr,cone(S*.06,S*.25,6),el?M('el'):mat(0xffcc3a,{m:1,r:.25}),sin(a)*S*.28,0,cos(a)*S*.28);}R.add(cr,new T.TorusGeometry(S*.28,S*.04,8,32),el?M('el'):mat(0xffcc3a,{m:1,r:.25}),0,0,0,PI/2);if(el)R.add(cr,new T.SphereGeometry(S*.08,12,8),M('g'),0,S*.12,S*.28);}
 var acol=el?AFFIX[e.affix].c:e.c;
 return {idle:{d:2,loop:1,f:function(p,t){var b2=sin(t*3.2);A(p,'body',0,0,0,0,0,0,0);var s=.05*b2;p.body[6]=s;A(p,'$g',.3*b2);}},
  walk:{d:.8,loop:1,f:function(p,t,u){var j=sin(u*PI);A(p,'body',0,0,0,0,S*.7*j*j);var sq=env(u,0,.06,.1,.2)+env(u,.85,.92,.95,1);p.body[6]=-.12*sq+.05*j;}},
  attack:{d:1.2,f:function(p,t,u){var c2=env(u,0,.25,.3,.38),j=env(u,.35,.5,.55,.65),l=env(u,.62,.66,.7,.9);A(p,'body',0,0,0,0,S*1.4*j,S*.6*j,-.2*c2+.1*j-.2*l);A(p,'$g',l*2);},ev:[[.65,'shock',{at:'body',r:.9,color:acol}],[.65,'burst',{at:'body',n:40,color:e.a}]]},
  special:{d:1.6,f:function(p,t,u){var r=env(u,0,.3,.5,1);A(p,'body',0,t*4*r,0,0,0,0,.25*r);A(p,'$g',2*r);},ev:[[.4,'radial',{at:'body',n:10,color:acol,spd:7,size:.08}]]},
  death:{d:2,f:function(p,t,u){var f=sm(0,.7,u);A(p,'body',0,0,0,0,-S*.3*f,0,-.6*f);A(p,'$g',-1*f);},ev:[[.1,'burst',{at:'body',n:60,color:e.a,spd:3}]]}};};
KIND.orb=function(R,e,el,M){var S=e.S||.35;var base=R.J(R.root,'base');var core=R.J(base,'core',0,e.fy||1.3,0);var t=e.orb,acol=el?AFFIX[e.affix].c:e.c;
 if(t==='wisp'||t==='star'){R.add(core,new T.SphereGeometry(S*.5,24,18),M('g'));R.glow(core,acol,S*4,0,0,0,.8);var sh=R.J(core,'shell');for(var i=0;i<(t==='star'?8:5);i++){var a=i/(t==='star'?8:5)*TAU;if(t==='star')R.add(sh,cone(S*.12,S*.6,8),M('a'),cos(a)*S*.45,sin(a)*S*.45,0,0,0,a-PI/2);else R.add(sh,tube([[0,0,0],[cos(a)*S*.5,S*.3,sin(a)*S*.5],[cos(a+.6)*S*.8,S*.9,sin(a+.6)*S*.8]],S*.12,S*.01),mat(e.a,{r:.3,op:.6,e:acol,ei:1}));}LR.forEach(function(q){R.add(core,new T.SphereGeometry(S*.07,10,8),M('d'),q[1]*S*.16,S*.05,S*.45);});}
 if(t==='eye'){R.add(core,new T.SphereGeometry(S,40,30),mat(e.a,{r:.25,cc:1,b:'skin',bs:.5}));R.add(core,new T.SphereGeometry(S*.45,32,24),M('g'),0,0,S*.62);R.add(core,new T.SphereGeometry(S*.22,24,16),M('d'),0,0,S*.95);var lid=R.J(core,'lid');R.add(lid,blob(S*1.08,S*1.08,S*1.08,{ts:0,tl:PI*.38,n:.02}),M('b'));for(i=0;i<7;i++){var a2=i/7*TAU;var st=skinTube(S*1.6,4,function(tt){return S*.12*(1-tt*.85);},M('b'),{rs:10});var g=R.J(core,'st'+i,cos(a2)*S*.6,-S*.5,sin(a2)*S*.6-S*.3);g.rotation.set(.4,a2,0);g.add(st.mesh);st.bones.forEach(function(bb,k){R.reg('sb'+i+'_'+k,bb);});}}
 if(t==='bomb'){R.add(core,new T.SphereGeometry(S,40,30),mat(e.a,{r:.3,m:.4,cc:1,b:'rock',bs:.6}));for(i=0;i<8;i++){var a3=i/8*TAU;R.add(core,cone(S*.12,S*.35,8),M('d'),cos(a3)*S*.9,sin(a3)*S*.2,sin(a3)*S*.9).lookAt(cos(a3)*9,sin(a3)*2+(e.fy||1.3),sin(a3)*9);}R.add(core,new T.TorusGeometry(S*1.02,S*.05,8,48),M('g'),0,0,0,PI/2);R.add(core,new T.SphereGeometry(S*.2,16,12),M('g'),0,S*.2,S*.88);R.glow(core,acol,S*2.5,0,0,0,.4);}
 if(t==='drone'){R.add(core,new T.OctahedronGeometry(S*.6,0),mat(e.a,{r:.2,m:.6,cc:1,flat:1}));R.add(core,new T.SphereGeometry(S*.22,20,14),M('g'),0,0,S*.45);for(i=0;i<3;i++){var rg=R.J(core,'rg'+i);rg.rotation.set(i*1.0,i*.7,0);R.add(rg,new T.TorusGeometry(S*(1+i*.18),S*.04,8,64),i===1?M('g'):M('a'));}R.glow(core,acol,S*3,0,0,0,.4);}
 if(t==='crystal'){R.add(core,crystal(S*.4,S*1.4),M('ice'),0,-S*.7,0);R.add(core,crystal(S*.25,S*.9),M('ice'),0,S*.6,0,PI,0,0);var sh2=R.J(core,'shell');for(i=0;i<6;i++){var a4=i/6*TAU;R.add(sh2,crystal(S*.12,S*.5),M('ice'),cos(a4)*S*1.1,0,sin(a4)*S*1.1,0,0,PI/2).rotation.set(0,-a4,PI/2);}R.add(core,new T.SphereGeometry(S*.2,16,12),M('g'));R.glow(core,acol,S*3,0,0,0,.5);}
 if(el){var ec=R.J(core,'eliteR');for(i=0;i<4;i++){var a5=i/4*TAU;R.add(ec,cone(S*.1,S*.4,8),M('el'),cos(a5)*S*1.5,0,sin(a5)*S*1.5,0,0,0).rotation.set(0,-a5,-PI/2);}R.add(ec,new T.TorusGeometry(S*1.5,S*.03,6,48),M('g'),0,0,0,PI/2);}
 var fy=e.fy||1.3;function ten(p,tt,a){for(var i=0;i<7;i++)for(var k=1;k<=4;k++)A(p,'sb'+i+'_'+k,a*.18*sin(tt*3-k*.8+i),0,a*.1*cos(tt*2.4-k*.6+i));}
 return {idle:{d:4,loop:1,f:function(p,tt){A(p,'core',0,0,0,0,.08*sin(tt*1.6));A(p,'shell',0,tt*1.2,tt*.6);A(p,'lid',.1+.08*sin(tt*.8));A(p,'eliteR',0,tt*1.5);ten(p,tt,1);A(p,'$g',.3*sin(tt*3));}},
  walk:{d:2,loop:1,f:function(p,tt){A(p,'core',.25,0,.1*sin(tt*3),0,.1*sin(tt*6));A(p,'shell',0,tt*2.5);A(p,'eliteR',0,tt*2);ten(p,tt,1.5);}},
  attack:{d:1.2,f:function(p,tt,u){var ch=sm(0,.4,u)*(1-sm(.45,.55,u));A(p,'core',-.2*ch,0,0,0,0,-.15*ch,.2*ch);A(p,'shell',0,tt*8*ch);A(p,'lid',-.15*ch);ten(p,tt,1+ch);A(p,'$g',2.5*ch);},ev:t==='bomb'?[[.5,'shock',{at:'core',r:1.4,color:acol}],[.5,'burst',{at:'core',n:80,color:acol,spd:5}],[.5,'flash',{color:acol,a:2}]]:t==='eye'?[[.45,'beam',{at:'core',color:acol,len:4}]]:[[.48,'shot',{at:'core',color:acol,spd:9,size:.14,big:1}]]},
  special:{d:1.6,f:function(p,tt,u){var r=env(u,0,.3,.6,1);A(p,'core',0,tt*6*r,0,0,.2*r);A(p,'$g',2*r);},ev:[[.4,'radial',{at:'core',n:12,color:acol,spd:7,size:.08}]]},
  death:{d:2,f:function(p,tt,u){var f=sm(0,.6,u);A(p,'core',.5*f,0,.8*f,0,-fy*.9*f,0,-.5*f);A(p,'$g',-f);},ev:[[.05,'burst',{at:'core',n:70,color:acol,spd:4}]]}};};
KIND.flyer=function(R,e,el,M){var S=e.S||.4;var base=R.J(R.root,'base');var b=R.J(base,'body',0,e.fy||1.4,0);var t=e.fly,acol=el?AFFIX[e.affix].c:e.c;
 if(t==='bat'){R.add(b,blob(S*.4,S*.45,S*.38,{n:.12,f:3}),M('a'));var h=R.J(b,'head',0,S*.45,S*.12);R.add(h,blob(S*.28,S*.25,S*.26,{n:.1,f:3}),M('a'));LR.forEach(function(q){R.add(h,cone(S*.1,S*.35,8),M('a'),q[1]*S*.16,S*.25,0,0,0,-q[1]*.3);R.add(h,new T.SphereGeometry(S*.05,10,8),M('eye'),q[1]*S*.1,S*.05,S*.22);R.add(h,cone(S*.02,S*.08,6),M('s'),q[1]*S*.05,-S*.1,S*.22,PI,0,0);});}
 if(t==='fish'){R.add(b,blob(S*.38,S*.48,S*1.0,{n:.04}),M('a'));R.add(b,blob(S*.3,S*.25,S*.8),M('s'),0,-S*.15,S*.05);var h=R.J(b,'head',0,0,S*.85);R.add(h,blob(S*.3,S*.35,S*.35),M('a'));R.J(h,'jaw',0,-S*.12,S*.05);R.add('jaw',blob(S*.25,S*.08,S*.3),M('s'),0,0,S*.1);for(var i=0;i<6;i++)R.add(h,cone(S*.02,S*.08,6),M('s'),(i-2.5)*S*.07,-S*.08,S*.3,PI,0,0);LR.forEach(function(q){R.add(h,new T.SphereGeometry(S*.07,12,8),M('eye'),q[1]*S*.22,S*.1,S*.15);});var tl=R.J(b,'tail',0,0,-S*.9);R.add(tl,blob(S*.05,S*.5,S*.35,{n:0}),M('b'),0,0,-S*.25);R.add(b,blob(S*.04,S*.4,S*.4,{n:0}),M('b'),0,S*.5,-S*.1,-.5,0,0);}
 if(t==='wasp'){R.add(b,blob(S*.3,S*.3,S*.35),M('d'));var abd=R.J(b,'abd',0,-S*.05,-S*.35);for(var j=0;j<4;j++)R.add(abd,blob(S*(.32-j*.04),S*(.3-j*.04),S*.18),j%2?M('d'):M('a'),0,0,-S*(.1+j*.2));R.add(abd,cone(S*.05,S*.3,8),M('d'),0,0,-S*.85,-PI/2,0,0);var h=R.J(b,'head',0,S*.05,S*.35);R.add(h,blob(S*.25,S*.22,S*.2),M('a'));LR.forEach(function(q){R.add(h,blob(S*.1,S*.14,S*.1),M('eye'),q[1]*S*.16,S*.03,S*.08);R.add(h,tube([[q[1]*S*.05,S*.15,S*.1],[q[1]*S*.15,S*.4,S*.25]],S*.015,S*.005),M('d'));});for(j=0;j<3;j++)LR.forEach(function(q){R.add(b,tube([[q[1]*S*.15,-S*.15,(1-j)*S*.15],[q[1]*S*.35,-S*.35,(1-j)*S*.2],[q[1]*S*.3,-S*.6,(1-j)*S*.25]],S*.03,S*.01),M('d'));});}
 LR.forEach(function(q){var s=q[1],wg=R.J(b,'wg'+q[0],s*S*.2,S*.15,0);if(t==='bat'){var pts=[[0,0,0],[s*S*.6,S*.25,-S*.05],[s*S*1.3,S*.1,-S*.1]];R.add(wg,tube(pts,S*.04,S*.02,{rs:8}),M('a'));var sh=new T.Shape();sh.moveTo(0,0);sh.lineTo(s*S*1.3,S*.1);sh.quadraticCurveTo(s*S*1.1,-S*.25,s*S*.9,-S*.35);sh.quadraticCurveTo(s*S*.65,-S*.15,s*S*.5,-S*.4);sh.quadraticCurveTo(s*S*.3,-S*.2,0,-S*.35);var g=new T.ShapeGeometry(sh,12);R.add(wg,g,mat(e.b,{r:.6,ds:1,op:.92,dw:1}),0,0,0,0,0,0);}
  else if(t==='fish'){R.add(wg,blob(S*.6,S*.04,S*.4,{n:0}),mat(e.b,{r:.3,op:.75,ds:1,irid:1}),s*S*.55,0,0);}
  else{R.add(wg,blob(S*.7,S*.02,S*.22,{n:0}),mat(0xe8f4ff,{r:.1,op:.45,ds:1,irid:1}),s*S*.65,S*.05,-S*.1,0,s*.3,0);}});
 if(el){eliteGear(R,M,e,'body',S*.35,S*.8,5);}
 var flap=t==='bat'?7:t==='wasp'?30:3,amp=t==='fish'?.25:t==='wasp'?.5:.9;
 function wings(p,tt,a){LR.forEach(function(q){A(p,'wg'+q[0],0,t==='fish'?q[1]*amp*sin(tt*flap):0,t==='fish'?0:q[1]*a*amp*sin(tt*flap));});if(t==='fish')A(p,'tail',0,.4*sin(tt*4));}
 return {idle:{d:3,loop:1,f:function(p,tt){wings(p,tt,1);A(p,'body',0,0,0,0,.08*sin(tt*flap*.5));A(p,'abd',.2*sin(tt*2));A(p,'$g',.3*sin(tt*3));}},
  walk:{d:2,loop:1,f:function(p,tt){wings(p,tt*1.3,1.2);A(p,'body',.3,0,.2*sin(tt*3),0,.1*sin(tt*6));}},
  attack:{d:1.1,f:function(p,tt,u){var wd=sm(0,.35,u)*(1-sm(.4,.5,u)),dv=sm(.4,.52,u)*(1-sm(.75,1,u));wings(p,tt,1+wd);A(p,'body',-.3*wd+.6*dv,0,0,0,.3*wd-.6*dv,-.3*wd+1.0*dv);A(p,'jaw',.5*dv);A(p,'abd',-.8*dv);A(p,'$g',dv);},ev:[[.48,'slash',{at:'body',r:.35,rot:1,color:acol}],[.5,'burst',{at:'head',n:25,color:acol}]].concat(e.spit?[[.5,'shot',{at:t==='wasp'?'abd':'head',color:acol,spd:9,size:.08}]]:[])},
  special:{d:1.5,f:function(p,tt,u){var r=env(u,0,.25,.6,1);wings(p,tt*1.5,1.3);A(p,'body',0,tt*6*r,0,0,.4*r);A(p,'$g',2*r);},ev:[[.4,'radial',{at:'body',n:10,color:acol,spd:6,size:.07}]]},
  death:{d:2,f:function(p,tt,u){var f=sm(0,.5,u);wings(p,tt,1-f);A(p,'body',1.2*f,0,2*f,0,-(e.fy||1.4)*sm(0,.55,u)+.15*f);A(p,'$g',-f);},ev:[[.55,'shock',{at:'body',r:.6,dust:1}]]}};};
KIND.worm=function(R,e,el,M){var S=e.S||.35;var base=R.J(R.root,'base');var hole=R.J(base,'hole');R.add(hole,new T.TorusGeometry(S*1.5,S*.35,12,40),M('b'),0,0,0,PI/2);R.add(hole,new T.CircleGeometry(S*1.4,32),M('d'),0,.01,0,-PI/2);
 var hold=R.J(base,'holder',0,-.4,0);hold.rotation.z=PI;var BN=8,L=S*7;var st=skinTube(L,BN,function(t){return S*(1-t*.3)*(1+.12*sin(t*40));},M('a'),{rs:20,hs:64});hold.add(st.mesh);st.bones.forEach(function(b,k){R.reg('s'+k,b);});var rest=[0,-.08,-.14,-.12,-.02,.15,.28,.3,.2];st.bones.forEach(function(b,k){b.rotation.x=rest[k];});
 for(var k=1;k<BN;k++){R.add(st.bones[k],cone(S*.1,S*.4,8),e.crystals?M('ice'):M('b'),0,-S*.3,-S*.85,-PI/2-.4,0,0);if(e.stars||e.lava)R.add(st.bones[k],new T.SphereGeometry(S*.08,8,6),M('g'),0,-S*.4,S*.8);}
 var h=R.J(st.bones[BN],'head',0,0,0);h.rotation.x=PI/2+.3;R.add(h,blob(S*1.05,S*.9,S*1.1,{n:.05}),M('a'),0,0,S*.3);for(var i=0;i<4;i++){var a=i/4*TAU+PI/4;var m=R.J(h,'mj'+i,cos(a)*S*.6,sin(a)*S*.6,S*1.1);R.add(m,tube([[0,0,0],[cos(a)*S*.3,sin(a)*S*.3,S*.4],[0,0,S*.75]],S*.2,S*.02),M('s'));}R.add(h,new T.SphereGeometry(S*.5,20,14),M('g'),0,0,S*.9);LR.forEach(function(q){R.add(h,new T.SphereGeometry(S*.12,12,8),M('eye'),q[1]*S*.6,S*.5,S*.6);});
 if(el)eliteGear(R,M,e,h,S*.6,S*1.8,5);var acol=el?AFFIX[e.affix].c:e.c;
 function bs(fn){for(var k=1;k<=BN;k++)fn(k/BN,k);}function maw(p,a){for(var i=0;i<4;i++)A(p,'mj'+i,0,0,0,0,0,0,0),p['mj'+i]=null;}
 return {idle:{d:4,loop:1,f:function(p,t){bs(function(q,k){A(p,'s'+k,.04*sin(t*1.2-k*.4),0,.08*sin(t*1.4-k*.5)*q);});A(p,'$g',.3*sin(t*2));}},
  walk:{d:2,loop:1,f:function(p,t){bs(function(q,k){A(p,'s'+k,.05*sin(t*6-k*.6),0,.2*sin(t*3.2-k*.6));});}},
  attack:{d:1.3,f:function(p,t,u){var wd=sm(0,.38,u)*(1-sm(.4,.5,u)),hit=sm(.4,.5,u)*(1-sm(.72,1,u));bs(function(q,k){A(p,'s'+k,(.15*wd-.24*hit)*(q>.4?1:.2));});for(var i=0;i<4;i++){var a=i/4*TAU+PI/4;A(p,'mj'+i,-sin(a)*.5*wd,cos(a)*.5*wd);}A(p,'$g',hit*2);},ev:[[.5,'shock',{at:'head',r:1,color:acol}],[.5,'burst',{at:'head',n:50,color:e.dust||acol,dark:!!e.dust}]]},
  special:{d:1.6,f:function(p,t,u){var r=env(u,0,.3,.6,1);bs(function(q,k){A(p,'s'+k,-.05*r,0,.3*sin(t*10-k)*r);});A(p,'$g',2*r);},ev:[[.4,'shot',{at:'head',color:acol,spd:8,size:.14,big:1,grav:3,up:.4,n:3,spread:.6}]]},
  death:{d:2.4,f:function(p,t,u){var f=sm(.05,.7,u);bs(function(q,k){A(p,'s'+k,.12*f);});A(p,'holder',0,0,0,0,-L*sm(.3,1,u));A(p,'$g',-f);},ev:[[.3,'burst',{at:'s0',n:60,color:e.dust||acol,dark:!!e.dust,spd:3,up:4}]]}};};
KIND.ghost=function(R,e,el,M){var S=e.S||.6;var base=R.J(R.root,'base');var core=R.J(base,'core',0,S*1.7,0);var robe=mat(e.a,{r:.6,op:.85,dw:1,ds:1,e:e.c,ei:.25,sheen:e.c});
 R.add(core,blob(S*.42,S*.55,S*.38,{n:.06}),robe,0,0,0);var hd=R.J(core,'head',0,S*.62,S*.05);R.add(hd,blob(S*.36,S*.4,S*.38,{n:.04,ps:PI/2+.8,pl:TAU-1.6,tl:PI*.8}),robe,0,0,0,-.2,0,0);R.add(hd,new T.SphereGeometry(S*.27,20,14),mat(0,{r:1}),0,-S*.03,S*.06);LR.forEach(function(q){R.add(hd,blob(S*.05,S*.07,S*.02,{n:0}),M('eye'),q[1]*S*.1,0,S*.32);});R.glow(hd,el?AFFIX[e.affix].c:e.c,S*.9,0,0,S*.35,.6);
 for(var i=0;i<8;i++){var a=i/8*TAU,g=R.J(core,'rbg'+i,sin(a)*S*.3,-S*.4,cos(a)*S*.25);g.rotation.y=a;var st=skinTube(S*(1.2+h3(i,1,1)*.5),5,function(t){return S*.2*(1-t*.8);},robe,{rs:10,flat:.3,n:.2});g.add(st.mesh);st.bones.forEach(function(b,k){R.reg('r'+i+'_'+k,b);});}
 LR.forEach(function(q){var n=q[0],s=q[1];var sh=R.J(core,'sh'+n,s*S*.4,S*.3,0);var ua=R.J(sh,'ua'+n);ua.rotation.z=s*.4;var fa=R.J(ua,'fa'+n,0,-S*.5,0);fa.rotation.x=-.6;R.add(ua,limb(S*.1,S*.07,S*.5),robe);R.add(fa,limb(S*.07,S*.05,S*.45),robe);for(var c=-1;c<=1;c++)R.add(fa,tube([[c*S*.03,-S*.45,0],[c*S*.05,-S*.62,S*.06],[c*S*.03,-S*.75,S*.14]],S*.03,S*.004),M('s'));});
 if(e.chains)for(i=0;i<8;i++)R.add(core,new T.TorusGeometry(S*.05,S*.015,6,12),M('m'),S*.3,-S*.1-i*S*.08,S*.25,i%2?PI/2:0,0,0);
 if(el)eliteGear(R,M,e,'core',S*.5,S*1.0,5);var acol=el?AFFIX[e.affix].c:e.c;
 function rb(p,t,a){for(var i=0;i<8;i++)for(var k=1;k<=5;k++)A(p,'r'+i+'_'+k,a*.15*sin(t*2.4-k*.8+i),0,a*.08*cos(t*1.7-k*.6+i*2));}
 return {idle:{d:4,loop:1,f:function(p,t){A(p,'core',0,0,0,0,.12*sin(t*1.4));rb(p,t,1);LR.forEach(function(q){A(p,'ua'+q[0],.1*sin(t*1.3+q[1]));});A(p,'$g',.3*sin(t*2));}},
  walk:{d:2,loop:1,f:function(p,t){A(p,'core',.2,0,.05*sin(t*3),0,.12*sin(t*6));rb(p,t*1.6,1.6);for(var i=0;i<8;i++)A(p,'r'+i+'_1',.3*cos(i/8*TAU));}},
  attack:{d:1.3,f:function(p,t,u){var wd=sm(0,.35,u)*(1-sm(.4,.5,u)),sl=sm(.4,.52,u)*(1-sm(.75,1,u));rb(p,t,1.3);LR.forEach(function(q){A(p,'ua'+q[0],-1.6*wd-.6*sl,0,q[1]*(.6*wd-1.0*sl));});A(p,'core',.3*sl,0,0,0,0,.5*sl);A(p,'$g',1.5*sl);},ev:[[.46,'slash',{at:'core',r:.5,rot:.3,color:acol}],[.5,'burst',{at:'core',n:40,color:acol}]].concat(e.spit?[[.5,'shot',{at:'head',color:acol,spd:8,size:.12,big:1}]]:[])},
  special:{d:1.8,f:function(p,t,u){var r=env(u,0,.3,.6,1);rb(p,t,1+2*r);A(p,'core',0,t*5*r,0,0,.3*r,0,.15*r);A(p,'$g',2*r);},ev:[[.4,'shock',{at:'core',r:1.4,color:acol}],[.4,'radial',{at:'core',n:10,color:acol,spd:6,size:.08}]]},
  death:{d:2.4,f:function(p,t,u){var f=sm(0,.8,u);rb(p,t*(1-f),1-f);A(p,'core',.3*f,t*2*f,0,0,-S*1.2*f,0,-.7*f);A(p,'$g',-f);},ev:[[.2,'burst',{at:'core',n:60,color:acol,spd:2,up:3}]]}};};

/* ---------- rosters ---------- */
var ST={
 meadows:[
  {id:'goblin',kind:'biped',n:'Goblin Scrapper',en:'Goblin-Kriegsboss',affix:'blazing',hip:.42,hs:1.3,head:'goblin',weap:'club',a:0x6aa04a,b:0x6a4a2a,c:0xffd24a,eye:0xffd24a,bodyM:'a',hipM:'b',footM:'b',info:'Nahkampf, rennt in Gruppen'},
  {id:'thornling',kind:'biped',n:'Thornling',en:'Dornenältester',affix:'vampiric',hip:.5,head:'leafy',weap:'claws',a:0x5a4a2a,b:0x7ab040,c:0xff7ab0,surf:'bark',spines:1,info:'Krallen, Dornen am Rücken'},
  {id:'slime_m',kind:'slime',n:'Bouncy Slime',en:'Gelee-Monarch',affix:'overload',S:.45,a:0x6ad84a,b:0x2a8a2a,c:0x9aff6a,s:0xffffff,d:0x10200a,info:'Hüpft auf den Spieler'},
  {id:'wasp',kind:'flyer',fly:'wasp',n:'Meadow Wasp',en:'Wespenkönigin',affix:'overload',S:.45,a:0xf0c02a,b:0xffffff,d:0x1a1410,c:0xffe84a,eye:0x2a1a0a,spit:1,fy:1.2,info:'Fliegt, schießt Stacheln'},
  {id:'pollen',kind:'orb',orb:'wisp',n:'Pollen Wisp',en:'Blüten-Irrlicht',affix:'blazing',S:.35,a:0xfff0a0,c:0xffe86a,d:0x2a2010,info:'Fernkampf-Kugeln'},
  {id:'mossback',kind:'quad',head:'tortoise',n:'Mossback',en:'Moospanzer-Ältester',affix:'glacial',H:.5,L:1.2,a:0x6a7a4a,b:0x4a6a2a,s:0x7aa040,c:0xc8ff6a,wf:.6,info:'Langsam, sehr robust'}],
 dunes:[
  {id:'bonewarrior',kind:'biped',bone:1,n:'Bone Warrior',en:'Grabchampion',affix:'blazing',hip:.85,head:'skull',weap:'sword',shield:1,a:0xd8c8a0,s:0xe8dcc0,m:0x8a7a5a,c:0xffa040,d:0x1a1410,info:'Schwert & Schild'},
  {id:'scarab',sparkle:1,kind:'bug',n:'Scarab',en:'Goldskarabäus',affix:'overload',S:.45,horn:1,a:0x2a8a8a,b:0x1a1420,c:0x3affe0,d:0x14101a,cc:1,ma:.4,info:'Schnell, beißt'},
  {id:'ram',kind:'quad',head:'ram',n:'Dune Ram',en:'Sturmwidder',affix:'overload',H:.7,L:1.2,a:0xc8a06a,b:0x6a4a2a,s:0xe8dcc0,c:0xffd24a,surf:'fur',bs:2.5,info:'Sturmangriff'},
  {id:'sandwurm',kind:'worm',n:'Sand Wurm',en:'Dünen-Leviathan',affix:'vampiric',S:.3,a:0xc8a06a,b:0x8a6a3a,s:0xf0e0c0,c:0xff8a3a,d:0x2a1a0a,dust:0xd8c090,surf:'scale',info:'Taucht aus dem Sand'},
  {id:'cactus',kind:'biped',n:'Cactus Spitter',en:'Saguaro-Koloss',affix:'blazing',hip:.55,head:'cactus',a:0x4a8a3a,b:0x3a6a2a,s:0xf0e8c8,c:0xff5a8a,ranged:1,lob:1,info:'Spuckt Stacheln im Bogen'},
  {id:'mummy',kind:'biped',n:'Mummy Archer',en:'Auge des Pharao',affix:'vampiric',hip:.85,head:'mummy',weap:'bow',a:0xd8c8a0,b:0x8a7a5a,c:0x3affe0,surf:'fur',ranged:1,info:'Bogenschütze'}],
 peaks:[
  {id:'frostimp',kind:'biped',n:'Frost Imp',en:'Raureif-Teufel',affix:'glacial',hip:.45,hs:1.2,head:'imp',iceHorn:1,weap:'staff',a:0x6a9ad8,b:0x2a3a6a,c:0x8ae8ff,ranged:1,info:'Wirft Eiskugeln'},
  {id:'yeti',kind:'biped',n:'Yeti',en:'Yeti-Häuptling',affix:'glacial',hip:.95,bulk:1.5,head:'yeti',weap:'fists',two:1,a:0xe8eef4,b:0x6a7a8a,s:0xf4f4f8,c:0x8ae8ff,surf:'fur',bs:3,fur:1,info:'Wuchtige Faustschläge'},
  {id:'icelurker',kind:'flyer',fly:'fish',n:'Ice Lurker',en:'Gletscherhai',affix:'vampiric',S:.45,a:0x8ab8d8,b:0xbfe8ff,s:0xe8f4ff,c:0x8ae8ff,fy:1.3,info:'Sturzflug, verlangsamt'},
  {id:'snowslime',kind:'slime',snow:1,n:'Snowball Slime',en:'Lawinenschleim',affix:'glacial',S:.45,a:0xd8ecff,b:0x8ac8f0,c:0x8ae8ff,s:0xffffff,d:0x1a2a3a,info:'Rollt, friert ein'},
  {id:'frostskel',kind:'biped',bone:1,n:'Frost Skeleton',en:'Frostritter',affix:'overload',hip:.85,head:'skull',helm:1,weap:'spear',iceTip:1,a:0xbfd8f0,s:0xd8ecff,m:0x6a8aa8,c:0x8ae8ff,iceSp:1,spines:1,info:'Speer, Eisstacheln'},
  {id:'frostwisp',kind:'orb',orb:'crystal',n:'Frost Wisp',en:'Blizzard-Auge',affix:'glacial',S:.3,a:0xbfe8ff,c:0x8ae8ff,info:'Eissplitter-Salven'}],
 hollow:[
  {id:'sporeling',kind:'biped',n:'Sporeling',en:'Sporen-Schamane',affix:'vampiric',hip:.35,hs:1.3,head:'mush',capR:.22,a:0xb84a8a,b:0xe8dcc0,s:0xf0e4d0,c:0x4affc0,bodyM:'s',hipM:'s',footM:'s',info:'Klein, schnell, platzt'},
  {id:'glowbeetle',kind:'bug',glowAbd:1,n:'Glow Beetle',en:'Laternenkäfer',affix:'overload',S:.45,a:0x3a2a5a,b:0x1a1428,c:0x4affc0,cc:1,info:'Leuchtender Hinterleib'},
  {id:'cavebat',kind:'flyer',fly:'bat',n:'Cave Bat',en:'Vampirfürst',affix:'vampiric',S:.45,a:0x4a3a4a,b:0x6a4a5a,s:0xf0e0e0,c:0xff4a6a,surf:'fur',fy:1.5,info:'Schwarm-Flieger'},
  {id:'shaman',kind:'biped',n:'Shroom Shaman',en:'Myzel-Prophet',affix:'blazing',hip:.6,head:'mush',capR:.3,weap:'staff',a:0x6a3a9a,b:0xd8c8b0,s:0xe8dcc0,c:0x4affc0,bodyM:'b',hipM:'b',ranged:1,info:'Heilt andere, zaubert'},
  {id:'spider',kind:'bug',spider:1,n:'Cave Spider',en:'Brutmutter',affix:'vampiric',S:.5,a:0x2a1a3a,b:0x1a1024,c:0xc84aff,spit:1,surf:'fur',info:'Spinnt Netze'},
  {id:'toxslime',kind:'slime',bubbles:1,core:1,n:'Toxic Slime',en:'Schlamm-Koloss',affix:'overload',S:.5,a:0x7aff3a,b:0x3a8a1a,c:0xb84aff,s:0xffffff,d:0x10200a,info:'Gift-Pfützen'}],
 caldera:[
  {id:'fireimp',kind:'biped',n:'Fire Imp',en:'Höllenfeuer-Imp',affix:'blazing',hip:.45,hs:1.2,head:'imp',weap:'staff',a:0xc83a2a,b:0x3a1a14,c:0xff7a20,ranged:1,info:'Feuerbälle'},
  {id:'magmahound',kind:'quad',head:'hound',lavaVents:1,n:'Magma Hound',en:'Inferno-Hund',affix:'blazing',H:.6,L:1.1,a:0x2a1a16,b:0x1a100c,s:0xf0e0c8,c:0xff6a1a,lava:1,surf:'rock',wf:1.4,info:'Rudeljäger'},
  {id:'obsidian',kind:'biped',n:'Obsidian Brute',en:'Obsidian-Koloss',affix:'overload',hip:.95,bulk:1.6,head:'rock',weap:'fists',two:1,a:0x1a1418,b:0x2a2028,c:0xff6a1a,surf:'rock',cc:1,info:'Panzerbrecher'},
  {id:'emberwisp',kind:'orb',orb:'wisp',n:'Ember Wisp',en:'Sonnen-Irrlicht',affix:'blazing',S:.35,a:0xff8a3a,c:0xff7a20,info:'Explodiert in Glut'},
  {id:'lavawurm',kind:'worm',lava:1,n:'Lava Wurm',en:'Magma-Leviathan',affix:'blazing',S:.32,a:0x2a1a16,b:0x3a2018,s:0xf0e0c8,c:0xff6a1a,d:0x2a0a04,surf:'rock',info:'Spuckt Lava'},
  {id:'salamander',kind:'quad',head:'lizard',n:'Ash Salamander',en:'Glutdrache',affix:'vampiric',H:.4,L:1.2,a:0x4a3a34,b:0xff6a1a,s:0xf0e0c8,c:0xff8a2a,surf:'scale',wf:1.6,info:'Schnell, brennt'}],
 'void':[
  {id:'reaver',kind:'biped',n:'Void Reaver',en:'Leeren-Henker',affix:'vampiric',hip:.85,head:'hoodvoid',weap:'blades',a:0x1a1424,b:0x2a1a40,c:0xb46aff,armor:1,m:0x2a1a3a,info:'Armklingen'},
  {id:'nullshade',kind:'ghost',n:'Null Shade',en:'Abgrundschatten',affix:'glacial',S:.55,a:0x2a1a44,c:0xb46aff,s:0xd8c8f0,spit:1,info:'Gleitet durch Wände'},
  {id:'eyestalker',kind:'orb',orb:'eye',n:'Eye Stalker',en:'Gazer-Primus',affix:'overload',S:.4,a:0xe8d8f0,b:0x2a1a3a,c:0xff4ad8,fy:1.5,info:'Blickstrahl'},
  {id:'bomber',kind:'orb',orb:'bomb',n:'Void Bomber',en:'Leerensprenger',affix:'blazing',S:.4,a:0x1a1424,c:0xb46aff,d:0x2a1a40,fy:1.1,info:'Explodiert bei Kontakt'},
  {id:'shadowskel',kind:'biped',bone:1,n:'Shadow Skeleton',en:'Schattenpaladin',affix:'vampiric',hip:.85,head:'skull',helm:1,weap:'sword',voidBlade:1,shield:1,a:0x2a2234,s:0x4a3a5a,m:0x2a1a3a,c:0xb46aff,info:'Leerenschwert'},
  {id:'riftcrawler',kind:'bug',rift:1,n:'Rift Crawler',en:'Riss-Matriarchin',affix:'overload',S:.5,a:0x1a1028,b:0x0e0818,c:0xc08aff,stars:1,info:'Teleportiert sich'}],
 throne:[
  {id:'seraph',kind:'biped',n:'Seraph Sentinel',en:'Archont',affix:'overload',hip:.95,head:'seraph',weap:'spear',armor:1,wings:1,a:0xece6da,b:0xd8b860,m:0xe0b450,s:0xf4f0ff,c:0xffe08a,cc:1,info:'Himmelslanze'},
  {id:'starwisp',kind:'orb',orb:'star',n:'Star Wisp',en:'Nova-Irrlicht',affix:'blazing',S:.35,a:0xfff2c0,c:0xffe08a,info:'Sternensplitter'},
  {id:'astrallion',kind:'quad',head:'lion',stars:1,n:'Astral Lion',en:'Sternbild-Löwe',affix:'glacial',H:.8,L:1.4,a:0x1a2048,b:0xffe08a,s:0xf4f0ff,c:0x8aa8ff,surf:'fur',bs:2,info:'Sprung-Prankenhieb'},
  {id:'halodrone',kind:'orb',orb:'drone',n:'Halo Drone',en:'Halo-Wächter',affix:'overload',S:.35,a:0xece6da,c:0xffe08a,info:'Kreisende Strahlen'},
  {id:'crystalgolem',sparkle:1,kind:'biped',n:'Crystal Golem',en:'Prisma-Koloss',affix:'glacial',hip:.95,bulk:1.5,head:'crystal',weap:'fists',two:1,a:0x9ab8ff,b:0x5a6aa8,c:0xd8e8ff,cc:1,ra:.15,surf:'rock',iceSp:1,spines:1,info:'Reflektiert Schüsse'},
  {id:'comet',kind:'worm',stars:1,n:'Comet Serpent',en:'Sternenfall-Wyrm',affix:'blazing',S:.3,a:0x141a40,b:0x2a2a5a,s:0xfff2c0,c:0xffe08a,d:0x0a0a1a,surf:'scale',info:'Bricht aus Sternenlicht'}]
};
function buildEnemy(stage,idx,R,o){var e0=ST[stage][idx],el=!!o.elite;var e=o.affix&&AFFIX[o.affix]?Object.assign({},e0,{affix:o.affix}):e0;var M=MS(e,el);var c=KIND[e.kind](R,e,el,M);var aff=AFFIX[e.affix];
 if(el){R.root.scale.setScalar(e.kind==='slime'||e.kind==='orb'?1.45:1.3);eliteRing(R,M,e,.65);}
 return {theme:stage,clips:c,disColor:el?aff.c:e.c,aura:el?{type:aff.aura,color:aff.c,n:50}:null,tick:function(R,t){if(R.j.eRing)R.j.eRing.rotation.y=t*.8;if(R.j.hl)R.j.hl.rotation.z=t;}};}
Object.keys(ST).forEach(function(st){ST[st].forEach(function(e,i){B['e_'+st+'_'+e.id]=function(R,o){return buildEnemy(st,i,R,o||{});};});});

/* ---------- OVERTIME · DEATHBRINGER ---------- */
B.deathbringer=function(R,o){var base=R.J(R.root,'base');var core=R.J(base,'core',0,3.0,0);
 var robe=mat(0x07090c,{r:.85,ds:1,b:'fur',bs:1.5,rep:[2,3],sheen:0x123a3a,e:0x2affe8,ei:.02}),bone=mat(0xd8e0dc,{r:.4,cc:.6,b:'skin',bs:.5}),eye=emat(0x2affe8,6),steel=mat(0x9aa8b0,{m:1,r:.18,e:0x2affe8,ei:.25}),chain=mat(0x4a5258,{m:.9,r:.35}),sand=emat(0x2affe8,3),glass=mat(0xd8fff8,{r:.05,op:.35,cc:1});
 R.add(core,blob(.85,1.25,.7,{n:.08}),robe,0,0,0);R.add(core,blob(1.1,.45,.85,{n:.2,f:3}),robe,0,.95,-.05);
 var hd=R.J(core,'head',0,1.45,.12);R.add(hd,blob(.7,.78,.72,{n:.05,ps:PI/2+.8,pl:TAU-1.6,tl:PI*.82}),robe,0,0,0,-.25,0,0);R.add(hd,tube([[0,.6,-.3],[0,.75,-.75],[0,.5,-1.2]],.18,.02),robe);
 R.add(hd,blob(.38,.44,.4,{n:.03}),bone,0,-.05,.12);LR.forEach(function(q){R.add(hd,new T.SphereGeometry(.1,16,12),mat(0,{r:1}),q[1]*.15,.0,.42);R.add(hd,new T.SphereGeometry(.045,12,8),eye,q[1]*.15,.0,.47);R.glow(hd,0x2affe8,.6,q[1]*.15,0,.5,.9);});for(var i=-3;i<=3;i++)R.add(hd,new T.BoxGeometry(.04,.08,.03),bone,i*.055,-.32,.43);
 var cr=R.J(hd,'crown',0,.6,-.1);for(i=0;i<7;i++){var a=(i/6-.5)*PI;R.add(cr,cone(.05,.35+.2*(i===3?1:0),6),bone,sin(a)*.45,0,cos(a)*.3-.1,-.3*cos(a),0,-sin(a)*.6);}
 var hg=R.J(core,'hg',0,.35,.75);R.add(hg,new T.CylinderGeometry(.22,.22,.05,24),steel,0,.33,0);R.add(hg,new T.CylinderGeometry(.22,.22,.05,24),steel,0,-.33,0);R.add(hg,lathe([[0,-.31],[.18,-.25],[.19,-.12],[.04,0],[.19,.12],[.18,.25],[0,.31]],32),glass);R.add(hg,cone(.14,.16,20),sand,0,-.3,0);R.add(hg,lathe([[0,.05],[.04,.05],[.12,.18],[0,.18]],20),sand,0,0,0);for(i=0;i<4;i++)R.add(hg,new T.CylinderGeometry(.02,.02,.62,8),steel,cos(i*PI/2)*.2,0,sin(i*PI/2)*.2);R.glow(hg,0x2affe8,1.4,0,0,0,.5);
 for(i=0;i<3;i++){var cg=R.J(core,'ch'+i,(i-1)*.5,-.2,.6);for(var k=0;k<10;k++)R.add(cg,new T.TorusGeometry(.07,.022,6,12),chain,0,-k*.12,0,k%2?PI/2:0,k%2?0:PI/2,0);}
 for(i=0;i<12;i++){var a2=i/12*TAU,g=R.J(core,'rb'+i,sin(a2)*.55,-1.0,cos(a2)*.45);g.rotation.y=a2;var st=skinTube(2.0+h3(i,1,1)*.9,6,function(t){return .3*(1-t*.8);},robe,{rs:10,flat:.3,n:.25});g.add(st.mesh);st.bones.forEach(function(b,kk){R.reg('r'+i+'_'+kk,b);});}
 LR.forEach(function(q){var n=q[0],s=q[1];var sh=R.J(core,'sh'+n,s*.85,.85,0);var ua=R.J(sh,'ua'+n);ua.rotation.z=s*.35;var fa=R.J(ua,'fa'+n,0,-1.2,0);fa.rotation.x=-.8;var hdd=R.J(fa,'hd'+n,0,-1.1,0);R.add(sh,blob(.38,.3,.38,{n:.2}),robe);R.add(ua,limb(.22,.18,1.2),robe);R.add(fa,limb(.15,.12,1.1),bone);R.add(fa,lathe([[.18,0],[.32,-.5],[.36,-.75],[0,-.75]].reverse(),24,{n:.1}),robe,0,-.05,0);for(var c=-1;c<=1;c++)R.add(hdd,tube([[c*.06,0,0],[c*.08,-.18,.06],[c*.06,-.32,.15]],.035,.006),bone);});
 var sc=R.J('hdR','scythe',0,-.1,.05);sc.rotation.set(-1.2,0,0);R.add(sc,limb(.06,.06,5.2,{n:.06}),mat(0x1a1612,{r:.6,b:'bark',bs:1.5,rep:[1,6]}),0,2.6,0);R.add(sc,new T.TorusGeometry(.1,.03,8,20),steel,0,-2.45,0,PI/2);
 var bl=new T.Shape();bl.moveTo(0,0);bl.quadraticCurveTo(1.4,.55,2.8,-.6);bl.quadraticCurveTo(1.6,.05,0,-.35);var bg=new T.ExtrudeGeometry(bl,{depth:.04,bevelEnabled:true,bevelThickness:.02,bevelSize:.03,bevelSegments:3,curveSegments:24});bg.translate(0,0,-.02);var blade=R.add(sc,bg,steel,0,-2.5,0,0,PI/2,PI/2);blade.rotation.set(0,-PI/2,-PI/2+.1);
 R.add(sc,new T.TorusGeometry(.18,.03,8,24),eye,0,-2.55,0,PI/2);R.reg('stip',R.J(sc,null,0,-2.6,2.6));R.glow(sc,0x2affe8,1.4,0,-2.6,1.2,.35);
 var ring=R.J(base,'ring',0,.05,0);for(i=0;i<3;i++)R.add(ring,new T.TorusGeometry(2.0+i*.4,.025,8,128),sand,0,0,0,PI/2);for(i=0;i<12;i++){var a3=i/12*TAU;R.add(ring,new T.BoxGeometry(.06,.01,.35),sand,cos(a3)*2.2,0,sin(a3)*2.2,0,-a3,0);}
 function rb(p,t,a){for(var i=0;i<12;i++)for(var k=1;k<=6;k++)A(p,'r'+i+'_'+k,a*.15*sin(t*2.2-k*.8+i),0,a*.08*cos(t*1.5-k*.6+i*2));}
 function chn(p,t,a){for(var i=0;i<3;i++)A(p,'ch'+i,.15*a*sin(t*2+i),0,.1*a*cos(t*1.7+i));}
 var c={
  idle:{d:5,loop:1,f:function(p,t){A(p,'core',0,0,0,0,.18*sin(t*1.1));rb(p,t,1);chn(p,t,1);A(p,'head',.05*sin(t*.6),.15*sin(t*.4));A(p,'uaL',.08*sin(t*1.2));A(p,'$g',.3*sin(t*2));}},
  walk:{d:2.6,loop:1,f:function(p,t){A(p,'core',.2,0,.05*sin(t*2.4),0,.15*sin(t*4.8));rb(p,t*1.6,1.6);chn(p,t*2,1.6);for(var i=0;i<12;i++)A(p,'r'+i+'_1',.3*cos(i/12*TAU));}},
  attack:{d:1.9,f:function(p,t,u){var wd=sm(0,.38,u)*(1-sm(.42,.5,u)),sw=sm(.42,.55,u)*(1-sm(.78,1,u));rb(p,t,1.3);A(p,'core',.1*sw,.9*wd-1.3*sw,0,0,0,.6*sw);A(p,'uaR',-1.4*wd-1.0*sw,0,-.6*wd+1.0*sw);A(p,'scythe',.3*wd,0,.6*wd-.8*sw);A(p,'uaL',-.6*wd,0,.5*wd);A(p,'$g',.5*wd+1.8*sw);},ev:[[.46,'slash',{at:'core',r:.75,rot:2.6,flat:1,color:0x2affe8}],[.5,'shock',{at:'stip',r:1.6,color:0x2affe8}],[.5,'burst',{at:'stip',n:90,color:0x2affe8,spd:6}],[.5,'shake',{a:.35}]]},
  special:{d:3.4,f:function(p,t,u){var r=sm(.05,.3,u)*(1-sm(.85,1,u)),fl=sm(.25,.45,u);rb(p,t,1+2*r);chn(p,t*3,2);LR.forEach(function(q){A(p,'ua'+q[0],-.8*r,0,q[1]*1.0*r);});A(p,'core',0,0,0,0,.6*r);A(p,'head',-.3*r);A(p,'hg',0,0,PI*fl);A(p,'ring',0,t*1.5*r,0,0,.3*r,0,.2*r);A(p,'$g',2.2*r);},ev:[[.45,'flash',{color:0x2affe8,a:3.5}],[.45,'shock',{at:'base',r:3.2,color:0x2affe8}],[.55,'shock',{at:'base',r:2.4,color:0xffffff}],[.45,'radial',{at:'hg',n:18,color:0x2affe8,spd:9,size:.12}],[.6,'radial',{at:'hg',n:18,color:0x9afff4,spd:9,size:.1}],[.45,'shake',{a:.4,d:1.6}]]},
  death:{d:3.6,f:function(p,t,u){var f=sm(.05,.8,u);rb(p,t*(1-f),1-f);A(p,'core',.2*f,t*1.5*f,0,0,-2.2*f,0,-.8*sm(.4,1,u));A(p,'ring',0,0,0,0,0,0,-.95*f);A(p,'$g',-f);},ev:[[.3,'burst',{at:'core',n:180,color:0x2affe8,spd:4,up:5,grav:-.5,life:2}],[.3,'shock',{at:'base',r:2.4,color:0x2affe8}]]}};
 return {theme:'void',clips:c,aura:{type:'smoke',color:0x0a2a2a,n:60,size:.1},tick:function(R,t){R.j.ring.rotation.y+=.004;R.j.crown.rotation.y=.1*sin(t);}};};
K.THEMES.overtime={top:0x020608,bot:0x0a2a2e,gr:0x081418,fog:0x061418,key:0xb8fff4,ki:1.4,rim:0x2affe8,ri:3.6,ht:0x1a4a4a,hb:0x020606,hi:.5,part:'motes',pc:0x2affe8,acc:0x2affe8,exp:1.2};
var db=B.deathbringer;B.deathbringer=function(R,o){var r=db(R,o);r.theme='overtime';return r;};
BossKit.stages=ST;BossKit.AFFIX=AFFIX;
})();


export const KIT_IDS = Object.keys(BossKit._.B);
export const KIT = BossKit;
export const buildKitModel = (...a) => KitAPI.buildKitModel(...a);
export const prewarmKit = (...a) => KitAPI.prewarmKit(...a);
export const makeKitModel = (...a) => KitAPI.makeKitModel(...a);
