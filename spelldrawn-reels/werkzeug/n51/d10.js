// Kheret neu: weiter weg, Licht von vorn, Kampf mit versetzter Kamera
const Lx=F.SZ;const L=()=>{F.richt(0xffe2b8,3.6,[2.5,2.2,9]);F.richt(0xbfd4ff,2.0,[-6,1.5,6]);F.richt(0xffb060,1.6,[0,6,-6])},A=F.SZ.w4_auge,B=F.SZ.w4_boss,C=F.SZ.w4_kampf;
F.SZ.w4_auge={...A,n:60,a:[1.1,1.0,5.6],b:[.35,1.1,4.6],la:[0,1.55,1.4],lb:[0,1.6,1.4],f:[54,46],hell:1.12,da:async()=>{F.d=F.pp('skarabaeus',0,0,0,1,'Idle');L()}};
F.SZ.w4_boss={...B,a:[1.9,.75,6.6],b:[-1.7,.85,6.9],la:[0,1.7,0],lb:[0,2.3,0],f:[70,74],hell:1.12,da:async()=>{F.d=F.pp('skarabaeus',0,0,0,1,'Idle');L()}};
const da=C.da;F.SZ.w4_kampf={...C,hell:1.05,da:async()=>{await da();L()},kam:(u,e)=>{const [x,z]=F.hs,dx=F.bs[0]-x,dz=F.bs[1]-z,l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l,s=1.75-.45*e,y=F.boden(x,z);return{pos:[x-ux*3.4-uz*s,y+1.35,z-uz*3.4+ux*s],blick:[x+ux*l*.8-uz*.35,y+1.7,z+uz*l*.8+ux*.35],fov:70}}};
return 'neu'
