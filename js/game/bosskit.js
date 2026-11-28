// BossKit: the stage bosses, the Apex Sovereign and the six champion mini-bosses, built procedurally
// in three.js (rigged groups, canvas textures, pose-function animation clips with timed effect events).
// Ported from the "Roguelike Boss Assets" design canvas (BossKit 1.0) into an ES module; the viewer was
// replaced by `buildKitModel`, which returns an enemy model compatible with js/game/enemymodels.js.
/* eslint-disable */
import * as THREE from 'three';
import { ring, particles, shake as camShake } from './fx.js';

const T = THREE;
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
var TEXT={};/* one texture per pattern + repeat (shared by every boss instance: uploaded once) */
function tex(kind,rep){var k=kind+'|'+(rep?rep[0]+'x'+rep[1]:'');if(TEXT[k])return TEXT[k];var t=new T.CanvasTexture(texBase(kind));t.wrapS=t.wrapT=T.RepeatWrapping;if(rep)t.repeat.set(rep[0],rep[1]);t.anisotropy=4;return TEXT[k]=t;}
var GLOWT=null;function glowTex(){if(GLOWT)return GLOWT;var cv=document.createElement('canvas');cv.width=cv.height=128;var g=cv.getContext('2d');var gr=g.createRadialGradient(64,64,0,64,64,64);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.18,'rgba(255,255,255,.75)');gr.addColorStop(.45,'rgba(255,255,255,.22)');gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(0,0,128,128);GLOWT=new T.CanvasTexture(cv);GLOWT.colorSpace=T.SRGBColorSpace;return GLOWT;}

/* ---------------- materials ---------------- */
var CUR=null;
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
 return m;}
function emat(c,ei){return mat(0x050505,{r:.4,e:c,ei:ei||3});}

/* ---------------- geometry ---------------- */
var SEED=1;
function seams(g){var p=g.attributes.position,n=g.attributes.normal,map=new Map();
 for(var i=0;i<p.count;i++){var k=Math.round(p.getX(i)*2e3)+','+Math.round(p.getY(i)*2e3)+','+Math.round(p.getZ(i)*2e3);var a=map.get(k);if(!a){a=[];map.set(k,a);}a.push(i);}
 map.forEach(function(a){if(a.length<2)return;var x=0,y=0,z=0;for(var j=0;j<a.length;j++){x+=n.getX(a[j]);y+=n.getY(a[j]);z+=n.getZ(a[j]);}var l=Math.hypot(x,y,z)||1;for(j=0;j<a.length;j++)n.setXYZ(a[j],x/l,y/l,z/l);});
 n.needsUpdate=true;return g;}
function blob(rx,ry,rz,o){o=o||{};var g=new T.SphereGeometry(1,o.ws||44,o.hs||30,o.ps||0,o.pl||TAU,o.ts||0,o.tl||PI);var p=g.attributes.position;var amp=o.n!==undefined?o.n:.05,f=o.f||2.2,s=o.seed!==undefined?o.seed:(SEED+=7.31);
 for(var i=0;i<p.count;i++){var x=p.getX(i),y=p.getY(i),z=p.getZ(i);var d=1+amp*(fbm(x*f+s,y*f+s*.7,z*f,4)-.5)*2;if(o.fn)d*=o.fn(x,y,z);p.setXYZ(i,x*d*rx,y*d*ry,z*d*rz);}
 g.computeVertexNormals();return seams(g);}
function limb(r0,r1,len,o){o=o||{};var pts=[],K=8,M=o.m||14,i,a;
 for(i=0;i<=K;i++){a=PI/2*(1-i/K);pts.push(new T.Vector2(cos(a)*r0+1e-4,sin(a)*r0));}
 for(i=1;i<M;i++){var t=i/M;var r=lerp(r0,r1,t)*(1+(o.bulge||0)*sin(t*PI));pts.push(new T.Vector2(r,-len*t));}
 for(i=0;i<=K;i++){a=-PI/2*(i/K);pts.push(new T.Vector2(cos(a)*r1+1e-4,-len+sin(a)*r1));}
 pts.reverse();var g=new T.LatheGeometry(pts,o.rs||28);
 if(o.n){var p=g.attributes.position,s=(SEED+=3.7);for(i=0;i<p.count;i++){var x=p.getX(i),y=p.getY(i),z=p.getZ(i);var d=1+o.n*(fbm(x*3+s,y*3,z*3,3)-.5)*2;p.setXYZ(i,x*d,y,z*d);}}
 if(o.flat){g.scale(1,1,o.flat);}
 g.computeVertexNormals();return seams(g);}
function tube(pts,r0,r1,o){o=o||{};var c=new T.CatmullRomCurve3(pts.map(function(a){return new T.Vector3(a[0],a[1],a[2]);}));var ts=o.ts||36,rs=o.rs||14;var g=new T.TubeGeometry(c,ts,1,rs,false);var p=g.attributes.position;
 for(var i=0;i<=ts;i++){var t=i/ts,C=c.getPointAt(t);var r=o.prof?o.prof(t):lerp(r0,r1,pow(t,o.pw||1));for(var j=0;j<=rs;j++){var k=i*(rs+1)+j;var dx=p.getX(k)-C.x,dy=p.getY(k)-C.y,dz=p.getZ(k)-C.z;if(o.flat){/* flatten along tube binormal approx: world-y squash */dy*=o.flat;}p.setXYZ(k,C.x+dx*r,C.y+dy*r,C.z+dz*r);}}
 g.computeVertexNormals();return seams(g);}
function cone(r,h,seg,o){o=o||{};var g=new T.ConeGeometry(r,h,seg||20,1,false);g.translate(0,h/2,0);if(o.n){var p=g.attributes.position;for(var i=0;i<p.count;i++){p.setX(i,p.getX(i)*(1+o.n*(h3(i,3,1)-.5)));}}g.computeVertexNormals();return g;}
function crystal(r,h){var g=new T.CylinderGeometry(r*.75,r,h*.72,6,1);g.translate(0,h*.36,0);var t=new T.ConeGeometry(r*.75,h*.28,6);t.translate(0,h*.72+h*.14,0);var m=mergeG([g,t]);m.computeVertexNormals();return m;}
function mergeG(gs){var pos=[],nor=[],uv=[];gs.forEach(function(g){g=g.index?g.toNonIndexed():g;var p=g.attributes.position.array,n=g.attributes.normal.array,u=g.attributes.uv?g.attributes.uv.array:null;for(var i=0;i<p.length;i++){pos.push(p[i]);nor.push(n[i]);}if(u)for(i=0;i<u.length;i++)uv.push(u[i]);else for(i=0;i<p.length/3*2;i++)uv.push(0);});var o=new T.BufferGeometry();o.setAttribute('position',new T.Float32BufferAttribute(pos,3));o.setAttribute('normal',new T.Float32BufferAttribute(nor,3));o.setAttribute('uv',new T.Float32BufferAttribute(uv,2));return o;}
function lathe(profile,seg,o){o=o||{};var pts=profile.map(function(a){return new T.Vector2(a[0],a[1]);});var g=new T.LatheGeometry(pts,seg||64);if(o.n){var p=g.attributes.position,s=(SEED+=2.1);for(var i=0;i<p.count;i++){var x=p.getX(i),y=p.getY(i),z=p.getZ(i);var d=1+o.n*(fbm(x*o.f+s,y*o.f,z*o.f,3)-.5)*2;p.setXYZ(i,x*d,y*(o.ny?d:1),z*d);}}g.computeVertexNormals();return seams(g);}
/* skinned tube along -Y. returns {mesh,bones} */
function skinTube(len,n,prof,m,o){o=o||{};var hs=o.hs||n*6,rs=o.rs||20;var g=new T.CylinderGeometry(1,1,len,rs,hs,true);g.translate(0,-len/2,0);var p=g.attributes.position,si=[],sw=[];var s=(SEED+=5.3);
 for(var i=0;i<p.count;i++){var y=p.getY(i),t=-y/len,r=prof(t);var x=p.getX(i)*r,z=p.getZ(i)*r;if(o.flat)z*=o.flat;if(o.n){var dd=1+o.n*(fbm(x*3+s,y*2,z*3,3)-.5)*2;x*=dd;z*=dd;}p.setXYZ(i,x,y,z);
  t=clamp(t,0,1);var f=t*n,a=clamp(floor(f),0,n-1),fr=f-a,wb=.5*sm(.5,1,fr),wa=.5*(1-sm(0,.5,fr));
  if(fr>=.5){si.push(a,min(a+1,n),0,0);sw.push(1-wb,wb,0,0);}else{si.push(a,max(a-1,0),0,0);sw.push(1-wa,wa,0,0);}}
 g.setAttribute('skinIndex',new T.Uint16BufferAttribute(si,4));g.setAttribute('skinWeight',new T.Float32BufferAttribute(sw,4));g.computeVertexNormals();seams(g);
 var bones=[];for(var k=0;k<=n;k++){var b=new T.Bone();b.position.y=k===0?0:-len/n;if(k)bones[k-1].add(b);bones.push(b);}
 var mesh=new T.SkinnedMesh(g,m);mesh.add(bones[0]);mesh.updateMatrixWorld(true);mesh.bind(new T.Skeleton(bones));mesh.frustumCulled=false;mesh.castShadow=true;mesh.receiveShadow=true;return {mesh:mesh,bones:bones};}

/* ---------------- rig & pose ---------------- */
function Rig(){this.root=new T.Group();this.j={};this.emis=[];this.glows=[];this.rest=null;}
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
  A(p,'hips',0,.09*sin(w),.035*sin(w),0,-H*.045*abs(sin(w)),0);A(p,'chest',.06,-.12*sin(w),-.03*sin(w));A(p,'head',-.04+.03*sin(2*w),.08*sin(w));A(p,'$g',.1*sin(2*w));if(d.walkX)d.walkX(p,t,w);}},
 attack:{d:d.atkD||1.8,f:function(p,t,u){var wd=sm(0,.36,u)*(1-sm(.4,.5,u)),hit=sm(.4,.5,u)*(1-sm(.72,1,u));
  A(p,'uaR',-2.75*wd-.55*hit,0,-.15*wd);A(p,'faR',-.5*wd-.15*hit);
  if(two){A(p,'uaL',-2.75*wd-.55*hit,0,.15*wd);A(p,'faL',-.5*wd-.15*hit);}else{A(p,'uaL',.5*wd-.3*hit,0,.35*wd);A(p,'faL',-.6*wd);}
  A(p,'chest',-.3*wd+.48*hit,.28*wd*(two?0:1)-.12*hit*(two?0:1));A(p,'spine',-.1*wd+.22*hit);A(p,'head',.18*wd-.2*hit);A(p,'jaw',.4*hit);
  A(p,'hips',0,0,0,0,-.13*H*hit+.02*H*wd);if(!d.noLegs)LR.forEach(function(e){var n=e[0];A(p,'th'+n,-.4*hit);A(p,'sn'+n,.8*hit);A(p,'ft'+n,-.4*hit);});
  A(p,'$g',.35*wd+1.1*hit);if(d.atkX)d.atkX(p,t,u,wd,hit);},
  ev:[[.48,'shock',{at:d.hitAt||'hdR',r:1}],[.48,'shake',{a:.3}],[.48,'burst',{at:d.hitAt||'hdR',n:70}]]},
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
  A(p,'body',.02*sin(2*w),.03*sin(w),.03*sin(w),0,-.035*H*abs(cos(w)),0);A(p,'neck',-.06*sin(2*w+.5));A(p,'head',.05*sin(2*w+1));A(p,'jaw',.06);tailWave(p,t,.5,3.5);if(d.walkX)d.walkX(p,t,w);}},
 attack:{d:d.atkD||1.7,f:function(p,t,u){var wd=sm(0,.34,u)*(1-sm(.38,.48,u)),l=sm(.38,.5,u)*(1-sm(.7,1,u)),up=env(u,.48,.56,.62,.86);
  A(p,'base',0,0,0,0,0,-.15*L*wd+.38*L*l);A(p,'body',.1*wd+.1*l,0,0,0,-.07*H*wd);A(p,'neck',.42*wd+.3*l-.55*up);A(p,'head',.25*wd+.2*l-.45*up);A(p,'jaw',.15+.45*l*(d.bite?1:.4));
  legs.forEach(function(e){var n=e[0],fr=e[3];if(fr>0){A(p,'u'+n,.25*wd-.55*l);A(p,'l'+n,.4*wd+.2*l);}else{A(p,'u'+n,-.3*wd+.55*l);A(p,'l'+n,-.4*wd);}});
  A(p,'$g',.3*wd+1.1*l);tailWave(p,t,.3+.5*l,7);if(d.atkX)d.atkX(p,t,u,wd,l);},
  ev:[[.5,'shock',{at:d.hitAt||'head',r:.9}],[.5,'shake',{a:.22}],[.5,'burst',{at:d.hitAt||'head',n:60}]]},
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
  eye=emat(0x3affe0,4),sunM=mat(0xfff0b0,{e:0xffc040,ei:4}),wing=mat(0xa8d8ff,{r:.2,op:.38,ds:1,irid:1,e:0x3a7aff,ei:.2});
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
  tent=mat(0xc9a2e6,{r:.35,cc:.6,e:0x4affc8,ei:.22,b:'skin',bs:1}),heart=emat(0x7aff9a,4),eyeM=emat(0x5affd8,4);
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
 var lava=mat(0x200804,{r:.5,e:0xff5a10,em:'crack',ei:2.6,rep:[2,2]}),pool=mat(0x401004,{r:.35,e:0xff7a20,ei:1.6,b:'skin',bs:1}),rock=mat(0x2a2220,{r:.75,b:'rock',bs:3,rep:[3,6],e:0xff4a0a,em:'crack',ei:2.4,erep:[3,6]}),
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
 var rock=mat(0x3a302a,{r:.85,b:'rock',bs:3,rep:[2,2],e:0xff4a0a,em:'crack',ei:1.8,erep:[2,2]}),rockD=mat(0x24201e,{r:.8,b:'rock',bs:3,rep:[2,2]}),core=emat(0xffa040,5),eye=emat(0xffd060,6),fist=mat(0x3a2a22,{r:.7,b:'rock',bs:3,e:0xff6a1a,em:'crack',ei:3,rep:[2,2]});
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


// =====================================================================================
// Game adapter
// =====================================================================================
export const KIT_IDS = Object.keys(B);

/** Fraction (0..1) of a clip at which its first impact event (shock / roar / burst) fires. */
function impactU(c) {
  if (!c || !c.ev) return 0.5;
  const e = c.ev.find((x) => x[1] === 'shock' || x[1] === 'roar') || c.ev.find((x) => x[1] === 'burst');
  return e ? e[0] : 0.5;
}

/**
 * Game-side config for a kit boss: which clip plays for each state / boss attack pattern,
 * with the impact timing taken from the clip's own events.
 */
function kitCfg(boss) {
  const c = boss.clips;
  const atk = c.attack, sp = c.special || c.attack;
  return {
    kit: true,
    anims: Object.fromEntries(Object.keys(c).map((k) => [k, k])),
    runAbove: 6,
    patterns: {
      slam: { windup: 'idle', windupTs: 1, anim: c.special ? 'special' : 'attack', impact: impactU(sp) * sp.d },
      swipe: { anim: 'attack', impact: impactU(atk) * atk.d },
      charge: { windup: c.special ? 'special' : 'attack', windupTs: 1.6, windupUntil: 0.8, anim: 'walk', ts: 2, loop: true },
      spin: { anim: 'attack', ts: 1.2, loop: true },
      default: { anim: c.special ? 'special' : 'attack', ts: 1 },
    },
  };
}

const _p = new THREE.Vector3(), _s = new THREE.Vector3(), _q = new THREE.Quaternion(), _c = new THREE.Color();

/**
 * Build a fresh kit model { group, mat, anim } with its feet at the origin, `height` metres tall.
 * `anim` follows the GLB enemy interface (actions / mixer.update / cfg) plus `kit` for playAnim.
 */
const prebuilt = {}; // id -> [ready instances built ahead of time]
/** Build one instance of `id` in the background (bosses take 30-260 ms to build). */
export function prewarmKit(id) {
  if (!B[id] || prebuilt[id]?.length) return;
  (prebuilt[id] ||= []).push(null); // reserve: one build at a time
  const go = () => {
    const m = makeKitModel(id);
    prebuilt[id] = prebuilt[id].filter(Boolean);
    prebuilt[id].push(m);
    warmUp(m.group);
  };
  if (window.requestIdleCallback) requestIdleCallback(go, { timeout: 1500 });
  else setTimeout(go, 50);
}

/** Upload the model's textures and compile its shaders now (idle time), not when it first appears. */
function warmUp(obj) {
  const r = globalThis.__G?.renderer, scene = globalThis.__G?.scene, cam = globalThis.__G?.camera;
  if (!r) return;
  try {
    const seen = new Set();
    obj.traverse((o) => {
      for (const m of o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []) {
        for (const k of ['map', 'bumpMap', 'roughnessMap', 'emissiveMap', 'alphaMap']) {
          const t = m[k];
          if (t && !seen.has(t)) { seen.add(t); r.initTexture(t); }
        }
      }
    });
    if (scene && cam) r.compile(obj, cam, scene);
  } catch (_) {}
}

export function buildKitModel(id, height) {
  if (!B[id]) return null;
  const ready = prebuilt[id]?.length && prebuilt[id][prebuilt[id].length - 1];
  const m = ready ? prebuilt[id].pop() : makeKitModel(id);
  if (ready) prewarmKit(id); // keep one spare (champions come twice, the mountain shrine doubles bosses)
  m.inner.scale.setScalar((height || m.h0) / m.h0);
  m.anim.kit.play('idle', { fade: 0, restart: true });
  return m;
}

function makeKitModel(id, { fx = true } = {}) {
  const build = B[id];
  const R = new Rig();
  CUR = R;
  SEED = 1;
  const boss = build(R);
  CUR = null;
  R.snap();
  R.apply({});
  R.root.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(R.root);
  const h0 = isFinite(bb.max.y) && bb.max.y > 0 ? bb.max.y : boss.h;
  const inner = new THREE.Group();
  inner.add(R.root);
  const group = new THREE.Group();
  group.add(inner);

  // all materials of the model: hit flashes / tints are copied onto them from one carrier material
  const mats = new Set();
  R.root.traverse((o) => {
    if (o.isMesh) {
      o.frustumCulled = false;
      for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m.emissive) mats.add(m);
    }
  });
  const baseEm = new Map([...mats].map((m) => [m, m.emissive.clone()]));
  const carrier = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0x000000 });
  carrier.userData.kit = true;
  const emisBase = new Map(R.emis.map(([m, ei]) => [m, ei]));

  // ---- effect events in world space (scaled with the model)
  const S = boss.h;
  const scaleW = () => inner.getWorldScale(_s).x;
  const at = (o) => {
    if (o && Array.isArray(o.at)) return inner.localToWorld(_p.set(o.at[0], o.at[1], o.at[2]));
    const j = o && o.at ? R.j[o.at] : null;
    if (!j) return inner.localToWorld(_p.set(0, S * 0.4, 0));
    return j.getWorldPosition(_p);
  };
  const theme = THEMES[boss.theme] || THEMES.meadows;
  const api = {
    shock(pos, o = {}) {
      const r = (o.r || 1) * S * 0.55 * scaleW();
      ring(_p.copy(pos).setY(pos.y + 0.1), Math.max(1.5, r), o.dust ? 0xd8c8b0 : o.color || theme.acc, 0.6);
    },
    burst(pos, o = {}) {
      const sw = scaleW();
      particles(pos, o.color || theme.acc, Math.min(40, Math.round((o.n || 60) / 3)), (o.spd || 5) * S * sw / 6, o.life || 0.9, 0.25 * Math.max(1, S * sw / 8), (o.grav ?? 6) * 2);
    },
    stream(pos, dir, a, color) {
      if (Math.random() < a * 0.8) particles(_p.copy(pos).addScaledVector(dir, Math.random() * S * scaleW() * 0.6), color, 2, S * scaleW() * 0.6, 0.6, 0.35, -2);
    },
  };
  const fire = (type, o = {}) => {
    if (!fx) return;
    const p = at(o).clone();
    if (type === 'shock') api.shock(p, o);
    else if (type === 'burst') api.burst(p, o);
    else if (type === 'shake') camShake(Math.min(0.5, (o.a || 0.2) * 1.2));
    else if (type === 'roar') {
      const c = o.color || theme.acc;
      [0, 0.18, 0.36].forEach((dl, i) => setTimeout(() => api.shock(p, { color: c, r: 1.4 + i * 0.5 }), dl * 1000));
      api.burst(p, { n: 90, color: c, spd: 6, grav: 0, life: 1 });
    }
  };

  // ---- clip player (pose functions, cross-fade blending, events)
  const st = { cur: 'idle', ct: 0, from: {}, bw: 1, last: {}, fired: {}, cyc: 0, ts: 1, once: false, time: 0, fade: 0.3 };
  const play = (name, { timeScale = 1, once = false, restart = false, fade = 0.25 } = {}) => {
    if (!boss.clips[name]) name = 'idle';
    st.ts = timeScale;
    if (st.cur === name && !restart) return;
    st.from = st.last;
    st.bw = fade > 0 ? 0 : 1;
    st.fade = Math.max(0.05, fade);
    st.cur = name;
    st.ct = 0;
    st.fired = {};
    st.cyc = 0;
    st.once = once;
  };
  const update = (dt) => {
    st.time += dt;
    const c = boss.clips[st.cur];
    st.ct += dt * st.ts;
    let u;
    if (c.loop && !st.once) {
      const cc = Math.floor(st.ct / c.d);
      if (cc !== st.cyc) { st.cyc = cc; st.fired = {}; }
      u = (st.ct / c.d) % 1;
    } else u = Math.min(1, st.ct / c.d);
    if (c.ev) for (let i = 0; i < c.ev.length; i++) {
      if (!st.fired[i] && u >= c.ev[i][0]) {
        st.fired[i] = 1;
        if (dt > 0) { R.apply(st.last); R.root.updateMatrixWorld(true); fire(c.ev[i][1], c.ev[i][2]); }
      }
    }
    let p = {};
    c.f(p, c.loop && !st.once ? st.ct : Math.min(st.ct, c.d), u);
    if (st.bw < 1) {
      st.bw = Math.min(1, st.bw + dt / st.fade);
      const e = st.bw * st.bw * (3 - 2 * st.bw);
      p = blend(st.from, p, e);
    }
    st.last = p;
    R.apply(p);
    const g = V(p, '$g');
    for (const [m, ei] of emisBase) m.emissiveIntensity = Math.max(0, ei * (1 + g * 0.75));
    for (const gl of R.glows) {
      gl[0].scale.setScalar(gl[1] * Math.max(0.05, 1 + g * 0.35));
      gl[0].material.opacity = clamp(gl[2] * (1 + g * 0.4), 0, 1);
    }
    if (boss.tick) boss.tick(R, st.time, p, dt, api);
    // hit flash / elite tint from the carrier material
    const ce = carrier.emissive;
    if (ce.r + ce.g + ce.b > 0.001 || st.tinted) {
      st.tinted = ce.r + ce.g + ce.b > 0.001;
      for (const m of mats) {
        const b = baseEm.get(m);
        const ei = m.emissiveIntensity || 1;
        m.emissive.copy(b).add(_c.copy(ce).multiplyScalar(1 / ei));
      }
    }
  };

  // durations for the game (death length, once-clips)
  const actions = {};
  for (const [name, c] of Object.entries(boss.clips)) actions[name] = { getClip: () => ({ duration: c.d }) };
  const cfg = kitCfg(boss);
  const anim = { kit: { play, update, state: st }, mixer: { update }, actions, cur: null, speed: {}, cfg };
  play('idle', { fade: 0 });
  update(0);
  return { group, mat: carrier, anim, boss, rig: R, inner, h0 };
}
