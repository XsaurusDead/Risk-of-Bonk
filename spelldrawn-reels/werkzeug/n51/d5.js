const CREW=[{ch:'kael',nr:4,skin:0},{ch:'niva',nr:5,skin:2,seit:2.6,vor:-1.6,hoch:.4},{ch:'naia',nr:3,skin:9,seit:-2.5,vor:-1.2,hoch:-.3},{ch:'tiko',nr:5,skin:6,seit:.6,vor:-3.4,hoch:1.3}];
F.FL('d_crew',{n:110,weg:[[-10,16,92],[-14,14,50],[-2,15,5],[14,17,-35],[9,20,-66]],r:CREW,ab:u=>8-1.6*u,kh:1.6,ks:u=>2.6-5*u,fov:76,bh:.6});
F.FL('d_vorn',{n:80,weg:[[8,14,-66],[2,12,-30],[-6,11,0],[-10,11,30]],r:[{ch:'kael',nr:4,skin:0}],kam:'vorn',ab:u=>6.4-1.9*u,kh:u=>-.5+.3*u,ks:u=>2.2-2.6*u,fov:58,bh:-.1});
F.FL('d_drei',{n:80,weg:[[-40,18,60],[-20,15,40],[8,13,18],[30,16,-10]],r:[CREW[0],{ch:'niva',nr:5,skin:2,seit:2.8,vor:.8},{ch:'orin',nr:5,skin:3,seit:-2.6,vor:.5,hoch:.5}],kam:'vorn',ab:u=>5.4+1.2*u,kh:-.2,ks:u=>-2.6+5*u,fov:66,bh:0});
F.FL('d_steil',{n:80,weg:[[8,30,-60],[7,22,-46],[4,8,-34],[0,4,-20],[-4,9,0]],r:[{ch:'naia',nr:5,skin:6}],ab:4.2,kh:1.2,ks:.8,fov:86,e:u=>u});
F.FL('d_seite',{n:80,weg:[[60,13,-20],[30,12,-25],[0,12,-30],[-30,13,-28]],r:[{ch:'niva',nr:5,skin:2}],kam:(u,{p,d,s})=>({pos:[p[0]+s.x*(3.6)+d.x*(1.6-3*u),p[1]+.3,p[2]+s.z*3.6+d.z*(1.6-3*u)],blick:[p[0]-d.x*.2,p[1]-.1,p[2]-d.z*.2],fov:60})});
F.FL('d_loop',{n:100,weg:[[-10,20,70],[-12,20,40],[-6,22,10],[10,26,-20],[9,24,-60]],r:[CREW[1],{ch:'kael',nr:4,skin:0,seit:-2.4,vor:-.6}],ab:4.6,kh:.9,ks:u=>2-4*u,fov:84});
return 1
