"""Filmstreifen der Effekte ohne Browser (kleiner Rasterer in C, rechnet Deckung, Leuchten und die Filmkurve wie das Spiel):
python3 fx_film.py ziel.jpg breite n id[:phase] …      Kamera je Effekt in KAM. Für die Endprüfung trotzdem die GLB im Browser ansehen."""
import sys, os, ctypes, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw
from fx_kern import *
import fx_gegner, fx_kheret, fx_welt
C_ = r'''
#include <math.h>
static float tm(float*c,int k){return c[k];}
static void aces(float*c){float e=1.05f/0.6f,a=c[0]*e,b=c[1]*e,d=c[2]*e;float v[3]={.59719f*a+.35458f*b+.04823f*d,.076f*a+.90834f*b+.01566f*d,.0284f*a+.13383f*b+.83777f*d};for(int i=0;i<3;i++){float x=v[i];v[i]=(x*(x+.0245786f)-.000090537f)/(x*(.983729f*x+.432951f)+.238081f);}
 float o[3]={1.60475f*v[0]-.53108f*v[1]-.07367f*v[2],-.10208f*v[0]+1.10813f*v[1]-.00605f*v[2],-.00327f*v[0]-.07276f*v[1]+1.07602f*v[2]};for(int i=0;i<3;i++){float x=o[i]<0?0:o[i]>1?1:o[i];c[i]=x<=.0031308f?12.92f*x:1.055f*powf(x,.41666f)-.055f;}}
void tris(float*P,float*C,int*F,int nf,int art,int cull,int W,int H,float*buf,float*zb){ /* P: x,y (Pixel), z (Tiefe) ; C rgba linear; art 0 deckend 1 deckkraft 2 addiert */
 for(int f=0;f<nf;f++){int a=F[3*f],b=F[3*f+1],c=F[3*f+2];float*A=P+3*a,*B=P+3*b,*D=P+3*c;if(A[2]<=.02f||B[2]<=.02f||D[2]<=.02f)continue;float ar=(B[0]-A[0])*(D[1]-A[1])-(D[0]-A[0])*(B[1]-A[1]);if(cull&&ar>=0)continue;if(fabsf(ar)<1e-6f)continue;
  float mnx=fminf(A[0],fminf(B[0],D[0])),mxx=fmaxf(A[0],fmaxf(B[0],D[0])),mny=fminf(A[1],fminf(B[1],D[1])),mxy=fmaxf(A[1],fmaxf(B[1],D[1]));int x0=mnx<0?0:(int)mnx,x1=mxx>W-1?W-1:(int)mxx,y0=mny<0?0:(int)mny,y1=mxy>H-1?H-1:(int)mxy;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f,w0=((B[0]-px)*(D[1]-py)-(D[0]-px)*(B[1]-py))/ar,w1=((D[0]-px)*(A[1]-py)-(A[0]-px)*(D[1]-py))/ar,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float iz=w0/A[2]+w1/B[2]+w2/D[2],z=1/iz;int i=y*W+x;if(z>=zb[i])continue;
   float g[4];for(int k=0;k<4;k++)g[k]=(w0*C[4*a+k]/A[2]+w1*C[4*b+k]/B[2]+w2*C[4*c+k]/D[2])*z;aces(g);float*q=buf+3*i;if(art==0){zb[i]=z;q[0]=g[0];q[1]=g[1];q[2]=g[2];}else if(art==1)for(int k=0;k<3;k++)q[k]=q[k]*(1-g[3])+g[k]*g[3];else for(int k=0;k<3;k++){q[k]+=g[k]*g[3];if(q[k]>1)q[k]=1;}}}}
'''
KAM = {'*': dict(d=3.4, ly=0.15), 'mumienhieb': dict(fy=-1.0, d=3.0, ly=0, dir=(.8, .4, -.7)), 'skorpionstich': dict(fy=-0.7, d=2.4, ly=.1), 'schakalbiss': dict(fy=-0.7, d=2.0, ly=0, dir=(.8, .35, -.8)), 'kaeferbiss': dict(fy=-0.3, d=1.2, ly=0, dir=(.5, .8, -.8)), 'kobragift/cast': dict(fy=-1.5, d=1.7, ly=0, dir=(.8, .3, -.7)), 'kobragift/flight': dict(fy=-1.2, d=2.2, ly=0, lz=.2, dir=(1, .35, -.4)), 'grabfluch/cast': dict(fy=-1.5, d=2.0, ly=0, dir=(.6, .3, -.9), dunkel=1), 'grabfluch/flight': dict(fy=-1.2, d=1.9, ly=0, lz=.25, dir=(.9, .25, -.8), dunkel=1), 'grabfluch/impact': dict(fy=-1.2, dunkel=1, ly=0),
       'chepesch/cast': dict(fy=-1.3, d=4.6, ly=0, dir=(1, .3, .1)), 'chepesch/area': dict(fy=-1.05, d=3.8, ly=-.1, dir=(.5, .7, .8)), 'chepesch/impact': dict(fy=-.9, ly=0, d=3), 'golemfaust': dict(fy=-.42, d=4.6, ly=0), 'giftsalve/cast': dict(fy=-2.4, ly=0, d=3.6, dir=(.7, .3, -.8)), 'giftsalve/flight': dict(fy=-1.2, d=2.8, ly=0, lz=.3, dir=(1, .35, -.4)), 'scherenhieb/area': dict(dir=(.5, .8, 1.)), 'scherenhieb/impact': dict(fy=-1., ly=0), 'eingraben/impact': dict(d=5.6, ly=.7), 'sandwirbel': dict(d=6.2, ly=1.0), 'kaeferschwarm/flight': dict(fy=-1.2, ly=0, dir=(.9, .4, -.7), d=3.0), 'kaeferschwarm/area': dict(d=2.8, ly=.2), 'sandregen/flight': dict(fy=-1.5, ly=0, lz=.5, d=4.6, dir=(1, .3, -.3)), 'totenruf': dict(d=5, ly=.6, dunkel=1),
       'pfeilfalle/flight': dict(fy=-1., ly=0, d=1.6, dir=(1, .4, -.4), dunkel=1), 'pfeilfalle/impact': dict(fy=-1., ly=0, d=1.7, dunkel=1, dir=(.6, .4, .9)), 'reliktstrahl/area': dict(d=4.0, ly=.4), 'reliktstrahl/beam': dict(d=2.4, ly=.5, dunkel=1), 'einsturz': dict(d=4.4, ly=.1, dunkel=1, fy=-3)}


def lib():
    d = os.path.join(os.environ.get('BAU', tempfile.gettempdir()), 'fx_film.so'); q = d[:-3] + '.c'
    if not os.path.exists(d) or open(q).read() != C_: open(q, 'w').write(C_); subprocess.run(['gcc', '-O3', '-ffast-math', '-shared', '-fPIC', '-o', d, q, '-lm'], check=True)
    return ctypes.CDLL(d)


def _mat(s):
    x, y, z, w = np.asarray(s['q'] if 'q' in s else quat_euler(*s.get('r', (0, 0, 0))), float); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); return R * np.maximum(np.broadcast_to(np.asarray(s.get('s', 1.0), float), 3), 1e-4), np.asarray(s.get('t', (0, 0, 0)), float)


def bild(L, p, u, W, k):
    n = 2 * W; d = np.array(k.get('dir', (.7, .5, .75)), float); d /= np.linalg.norm(d); ziel = np.array([0, k.get('ly', 0), k.get('lz', 0)]); auge = ziel + d * k['d']; r = np.cross([0, 1, 0], d); r /= np.linalg.norm(r); o = np.cross(d, r); f = n / 2 / np.tan(np.radians(17.5))
    def proj(V): q = V - auge; z = -(q @ d); zz = np.maximum(z, 1e-3); return np.stack([n / 2 + (q @ r) * f / zz, n / 2 - (q @ o) * f / zz, z], 1)
    dk = k.get('dunkel'); buf = np.ones((n, n, 3), np.float32) * hexc('#1c1815' if dk else '#8fa3b5'); buf = np.ascontiguousarray(buf, np.float32); zb = np.full((n, n), 1e9, np.float32)
    def mal(V, C, F, art, cull): P = np.ascontiguousarray(proj(V), np.float32); C = np.ascontiguousarray(C, np.float32); F = np.ascontiguousarray(F, np.int32); pt = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t)); L.tris(pt(P, ctypes.c_float), pt(C, ctypes.c_float), pt(F, ctypes.c_int), len(F), art, cull, n, n, pt(buf, ctypes.c_float), pt(zb, ctypes.c_float))
    b = scheibe(4.5, [(0, '#4a3c2c' if dk else '#b0905f'), (1, '#4a3c2c' if dk else '#b0905f')], 40, 12, 1, noise=0).r(-90, 0, 0).t(0, k.get('fy', -0.004), 0); mal(b.V, np.c_[spielfarbe(b.C), b.A * 0 + 1], b.F, 0, 0)
    for ebene in (('core',), ('staub', 'dunst'), ('glow',)):
        for m, st, fns, Wt in p.L:
            if st not in ebene: continue
            if not fns: V = m.V
            else:
                Ms = [_mat(fn(u)) for fn in fns]; V = m.V @ Ms[0][0].T + Ms[0][1] if Wt is None else sum(Wt[:, i:i + 1] * (m.V @ R.T + t) for i, (R, t) in enumerate(Ms))
            mal(V, np.c_[spielfarbe(m.C), np.clip(m.A, 0, 1)], m.F, {'core': 0, 'staub': 1, 'dunst': 1, 'glow': 2}[st], int(st == 'dunst'))
    return Image.fromarray((np.clip(buf, 0, 1) * 255).astype(np.uint8)).resize((W, W), Image.BOX)


if __name__ == '__main__':
    ziel, W, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = lib(); Z = []
    for a in sys.argv[4:]:
        i, _, q = a.partition(':'); f = FX.ALLE[i]()
        for p in f.ph:
            if q and p.name != q: continue
            k = {**KAM['*'], **KAM.get(i, {}), **KAM.get(f'{i}/{p.name}', {})}; Z.append((f'{i} {p.name}', p, k))
    B = Image.new('RGB', (W * n, W * len(Z)))
    for y, (nam, p, k) in enumerate(Z):
        for x in range(n): u = (x + 0.5) / n if not p.loop else x / n + 1e-6; B.paste(bild(L, p, u, W, k), (x * W, y * W)); ImageDraw.Draw(B).text((x * W + 4, y * W + 3), f'{nam} {u * p.dur:.2f} s', fill='white', stroke_width=1, stroke_fill='black')
    B.save(ziel, quality=90); print(ziel, B.size)
