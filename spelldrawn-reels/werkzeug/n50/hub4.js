// Die Schlosskatze: Platz, Bewegung und Blick fest einstellen (Tiere laufen sonst frei herum)
F.kz=(x,z,tun,zu,yaw)=>()=>{const s=g.hub.katze.s;Object.assign(s,{x,z,tx:x,tz:z,wait:99,tun,rennt:0,schreck:0,folgt:0});if(zu)s.yaw=Math.atan2(zu[0]-x,zu[1]-z);else if(yaw!=null)s.yaw=yaw};
{const k=(name,n,geh,a,b,la,lb,fov,setz)=>{F.HN(name,n,geh,a,b,la,lb,fov);const S=F.SZ[name],bau=S.bau;S.vor=setz;S.bau=async()=>{setz();const r=await bau();for(let i=0;i<14;i++){setz();F.takt(4)}return r}};
k('h_katze',75,['halle',0,5],[-.55,.36,6.55],[-.75,.34,6.2],[-1.5,.2,5.6],[-1.5,.2,5.6],[44,38],F.kz(-1.5,5.6,'Putzen',[-.4,7]));
k('h_katze2',60,['halle',0,5],[-2.1,.28,6.5],[-1.9,.26,6.3],[-1.5,.2,5.6],[-1.5,.22,5.6],[42,36],F.kz(-1.5,5.6,'Idle',[-2.0,6.5]));
k('h_katze3',66,['halle',0,5],[-.5,.5,6.4],[-.8,.4,6.3],[-1.5,.2,5.6],[-1.5,.2,5.6],[46,40],F.kz(-1.5,5.6,'Strecken',null,1.9));
const p=[-2.3,3.0];k('h_such',90,['halle',0,7.5],[1.9,1.7,8.6],[1.7,1.7,8.5],[-1.0,1.1,3.2],[-1.05,1.05,3.2],[84,82],F.kz(...p,'Idle',[1.8,8.5]));
k('h_such2',40,['halle',0,7.5],[1.7,1.7,8.5],[-1.6,.4,4.1],[-1.05,1.05,3.2],[p[0],.2,p[1]],[82,40],F.kz(...p,'Idle',[1.8,8.5]))}
for(const i of [1,3])F.H('h_zimmer'+i,40,['zimmer'+i,0,-1],[['zimmer'+i,-2.1,1.45,-.8],['zimmer'+i,-1.2,1.3,-1.5]],[['zimmer'+i,1.6,1.0,-5],['zimmer'+i,1.6,1.0,-5]],[80,74],{r:['zimmer'+i]});
// alte Figuren samt Flammen, Münzen usw. vor jeder Raumaufnahme wegräumen
for(const [n,S] of Object.entries(F.SZ))if(n.startsWith('h_')&&!S.rein){const b=S.bau;S.rein=1;S.bau=async()=>{for(const f of F.figs||[])f.fig.dispose();F.figs=[];F.m=null;F.takt(20);return b()}}
return Object.keys(F.SZ).length
