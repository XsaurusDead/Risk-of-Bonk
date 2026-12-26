const CREW=[{ch:'kael',nr:4,skin:0},{ch:'niva',nr:5,skin:2,seit:2.6,vor:-1.6,hoch:.4},{ch:'naia',nr:3,seit:-2.5,vor:-1.2,hoch:-.3},{ch:'orin',nr:5,skin:3,seit:.6,vor:-3.4,hoch:1.3}];
F.FL('d_crew',{n:120,weg:[[-10,16,92],[-14,14,50],[-2,15,5],[14,17,-35],[9,20,-66]],r:CREW,ab:u=>8-1.6*u,kh:1.6,ks:u=>2.6-5*u,fov:76,bh:.6});
F.FL('d_solo',{n:110,weg:[[60,5,60],[30,4,30],[5,9,5],[2,13,-30],[8,18,-62]],r:[{ch:'niva',nr:5,skin:2}],ab:3.4,kh:.9,ks:u=>1.4-2.6*u,fov:80});
F.FL('d_vorn',{n:80,weg:[[8,10,-60],[2,9,-30],[-6,8,0],[-10,9,30]],r:[{ch:'kael',nr:4,skin:0}],kam:'vorn',ab:u=>4.6-1.6*u,kh:.35,ks:u=>1.6-2.4*u,fov:62,bh:.1});
F.FL('d_tief',{n:90,weg:[[-60,2.6,110],[-75,2.4,90],[-70,3,60],[-60,6,30],[-65,10,0]],r:[{ch:'naia',nr:3,skin:4},{ch:'orin',nr:5,skin:0,seit:-2.6,vor:1.2}],ab:4.2,kh:.7,ks:u=>-1.5+3*u,fov:82});
return Object.keys(F.SZ).filter(k=>k.startsWith('d_'))
