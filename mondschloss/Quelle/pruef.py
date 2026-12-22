from bau import *
import bau
for q in (1.0, 0.3):
    S.q=q; print('Feinheit',q)
    for n,f in dict(quader=lambda: quader(.5,.05,.2), dreh=lambda: dreh(spline([(0,0),(.05,0),(.03,.1),(.05,.2),(0,.2)]),24), rohr=lambda: rohr(bogen([(0,0,0),(.1,.1,0),(.2,0,0)]),.01), eckig=lambda: rohr(bogen([(0,0,0),(.1,.1,0),(.2,0,0)]),1,quer=recht2d(.02,.01),runde=False), platte=lambda: platte(stern2d()), gewoelbt=lambda: platte(stern2d(),woelb=.1), mond=lambda: platte(mond2d()), kissen=lambda: kissen(.5,.4,.15), polster=lambda: polster(.6,.5,.08,[(0,0),(.1,.1)]), kristall=lambda: kristall(), kugel=lambda: kugel(), ringrohr=lambda: rohr([(np.cos(a),0,np.sin(a)) for a in np.linspace(0,TAU,33)],.05,geschlossen=True), flaeche=lambda: flaeche(lambda u,v: np.stack([u,v,u*v],-1),6,6,dick=.02)).items():
        m=f(); fn=np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]); s=(fn*m.N[m.F].sum(1)).sum(1); vol=np.einsum('ij,ij->i',m.P[m.F[:,0]],np.cross(m.P[m.F[:,1]],m.P[m.F[:,2]])).sum()/6
        print(n.ljust(9),m.tris, 'falsch herum', int((s<-1e-12).sum()), 'Volumen %.5f'%vol, m.box()[0].round(3), m.box()[1].round(3), 'uv', m.U.min(0).round(2), m.U.max(0).round(2))
