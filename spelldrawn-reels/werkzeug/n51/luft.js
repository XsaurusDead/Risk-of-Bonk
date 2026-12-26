// Flug über die Welt (l<n>) und Spaziergang (g<n>); Punkte je Ebene als F.LU=[[x,z],r0,r1,h0,h1,w0,w1,blickhöhe], F.GP=[[von],[bis]]
F.luft=(name,[c,r0,r1,h0,h1,w0,w1,bh=4],n=60,o={})=>{F.SZ[name]={c,n,spieler:[0,0],hp:false,warm:20,a:[0,0,0],la:[0,0,0],kam:u=>{const e=u*u*(3-2*u),w=w0+(w1-w0)*e,r=r0+(r1-r0)*e,h=h0+(h1-h0)*e,y=F.y(c[0],c[1]);return{pos:[c[0]+Math.sin(w)*r,y+h,c[1]+Math.cos(w)*r],blick:[c[0],y+bh,c[1]],fov:o.fov||64}},...o}};
return 1
