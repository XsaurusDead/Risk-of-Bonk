import sys, numpy as np, numba as nb
from PIL import Image
sys.path[:0] = ['/home/user/Risk-of-Bonk/stages/werkstatt', '/home/user/Risk-of-Bonk/stages/3-erzherz/Quelle']
import m_angriffe as A
@nb.njit(cache=False)
def ras(U,Z,F,V,n,tid,B,T,vorn):
    for t in range(len(F)):
        if (V[t]>0)!=vorn: continue
        a,b,c=F[t]; x0,y0,x1,y1,x2,y2=U[a,0]*n-.5,U[a,1]*n-.5,U[b,0]*n-.5,U[b,1]*n-.5,U[c,0]*n-.5,U[c,1]*n-.5; A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(A)<1e-9: continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(n-1,int(np.floor(max(y0,y1,y2))))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(n-1,int(np.floor(max(x0,x1,x2))))+1):
                u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/A; v=((x2-x)*(y0-y)-(x0-x)*(y2-y))/A; w=1-u-v
                if u<-1e-9 or v<-1e-9 or w<-1e-9: continue
                z=u*Z[a]+v*Z[b]+w*Z[c]
                if z>T[y,x]: T[y,x]=z; tid[y,x]=t; B[y,x,0]=u; B[y,x,1]=v; B[y,x,2]=w

def bild(m, n=230, d=(.4, .45, .8)):
    d = np.array(d, float); d /= np.linalg.norm(d); x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x); V = m.V; G = np.stack([V @ x, V @ y, V @ d], 1); lo, hi = G.min(0), G.max(0); s = .92 / max((hi - lo)[:2]); uv = np.c_[(G[:, 0] - (lo[0] + hi[0]) / 2) * s + .5, .5 - (G[:, 1] - (lo[1] + hi[1]) / 2) * s]; T = np.full((n, n), -1e9); tid = np.full((n, n), -1); BB = np.zeros((n, n, 3), np.float32); F = np.asarray(m.F).astype(np.int64); ras(uv, G[:, 2], F, np.ones(len(F)), n, tid, BB, T, True); im = np.zeros((n, n, 3)) + .04; a, b = np.where(tid >= 0); q = tid[a, b]; C = np.broadcast_to(m.C, (len(V), 3)); im[a, b] = (C[F[q]] * BB[a, b][..., None]).sum(1); print(len(F), end=' '); return (np.clip(im, 0, 1) * 255).astype(np.uint8)
Z = []
for q in ('pc', 'quest'):
    A.Q[0] = q; Z.append(np.concatenate([bild(m) for m in (A.zacke(.34, .06, 61), A.zacke(.24, .06, 63), A.scholle(.20, .10, 4, A.FELS, 7, A.ERZ), A.scholle(.095, .07, 131, A.FELS, 6), A.stein(.5, 4, 77, A.FELS, A.ERZ, .55, (1, .92, 1.08)), A.stein(.17, 3, 402, A.FELS), A.stein(.05, 2, 9, A.KOHLE))] + [bild(A.schaedelkopf(.25, A.ROT), d=(.3, .1, -1)), bild(A.schaedelkopf(.25), d=(.8, .2, -.6))], 1))
Image.fromarray(np.concatenate(Z)).save('/tmp/claude-0/s/770833075347/scratchpad/outh/x4.png')
