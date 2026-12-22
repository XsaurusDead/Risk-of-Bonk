import sys,os
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile,m_lager3; import numpy as np; from bau import S
def R(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
S.art='pc'; S.q=.62; S.spar=False; S.rng=np.random.default_rng(1); e=teile.REG['Minentor']; a=ding.Ding('Minentor','','',None,''); e['fn'](a)
for i,p in enumerate(a.teile): p['_k']=i
K=a.clips[0][1](a); D={}
for k,w,t,v in K: D.setdefault(k,{})[w]=(t,v)
B=[]
for i,p in enumerate(a.teile):
    P=p['m'].P-p['pivot']; t,T=D[i]['translation']; _,Q=D[i]['rotation']; tief=min((P@R(Q[k]).T+T[k])[:,1].min() for k in range(len(t))); E_=P@R(Q[-1]).T+T[-1]; B.append((p['name'],E_.min(0),E_.max(0))); print(p['name'],'Ende x %.2f…%.2f y %.2f…%.2f z %.2f…%.2f'%(E_[:,0].min(),E_[:,0].max(),E_[:,1].min(),E_[:,1].max(),E_[:,2].min(),E_[:,2].max()),'tiefster',round(tief,2))
print('kleinstes |x| am Ende',round(min(min(abs(b[1][0]),abs(b[2][0])) for b in B),2))
