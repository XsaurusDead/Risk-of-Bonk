"""fernwahl.py <PFX> <q|p> <D1> <D2> <Lambda> [schreib] – je Baustein und Stufe die beste Einstellung aus fernvar.sh.
Fehler: sichtbare Abweichung in Bildpunkten der Brille auf die Entfernung D, gegen Dreiecke abgewogen (Lambda Bildfehler je Dreieck)."""
import sys,json,os,pickle,numpy as np; from PIL import Image,ImageFilter
X,t,D1,D2,LA=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]); T='/tmp/claude-0/s/770833075347/scratchpad/treu/'; G=300; PX=1260
def teile(v):
    im=Image.open(T+v+'.png').convert('RGB'); return {a:(n,[im.crop(((2*j+q)%10*G,(2*j+q)//10*G,(2*j+q)%10*G+G,(2*j+q)//10*G+G)) for q in (0,1)]) for j,(a,n,b) in enumerate(json.load(open(T+v+'.json')))}
K=json.load(open(T+X+'_kisten.json')); B=teile(('qn_' if t=='q' else 'pn_')+X); V='ABCDEF'; P=f'{T}fv_{t}{X}.pkl'
if os.path.exists(P) and os.path.getmtime(P)>os.path.getmtime(f'{T}fv_{t}{X}F1.png'): E=pickle.load(open(P,'rb'))
else:
    E={}
    for s,D in ((0,D1),(1,D2)):
        for v in V:
            I=teile(f'fv_{t}{X}{v}{s}')
            for a,(n,im) in I.items():
                b=K.get(a); r=np.linalg.norm(np.subtract(b[3:],b[:3]))/2 if b else 1; sg=float(min(6,max(.8,.11*D/r))); ab=(2.17*r/15*PX/D)**2; f=lambda q: np.asarray(q.filter(ImageFilter.GaussianBlur(sg)),float)
                d=max((np.maximum(0,np.abs(f(im[q])-f(B[a][1][q])).mean(2).reshape(15,20,15,20).mean((1,3))-5)**2/40).sum()*ab for q in (0,1)); w=max(np.abs(f(im[q])-f(B[a][1][q])).mean(2).reshape(15,20,15,20).mean((1,3)).max() for q in (0,1)); E[a,s,v]=(d,n,w,ab)
    pickle.dump(E,open(P,'wb'))
LA0=LA; import re; W={}; su=[[0,0,0,0],[0,0,0,0]]; L=[]
for a in B:
    LA=LA0*(.08 if re.search('Key|Schluessel|Trank|[rR]olle$|Korken|Bottle|Muenze|Herz$|Ei$',a) else 1)   # Beute: wenige Stücke, schwebt und zieht den Blick an
    for s in (0,1):
        c={v:E[a,s,v][0]+LA*E[a,s,v][1] for v in V if (a,s,v) in E}; c['G']=LA*B[a][0]
        if s: c={v:x for v,x in c.items() if (B[a][0] if v=='G' else E[a,1,v][1])<=n0*1.02} or {W[a][0]:0}
        v=min(c,key=lambda q:(c[q],q)); W.setdefault(a,[]).append(v); n0=B[a][0] if v=='G' else E[a,s,v][1]
        A=E[a,s,'A']; e=0 if v=='G' else E[a,s,v][0]; su[s][0]+=A[1]; su[s][1]+=n0; su[s][2]+=A[0]; su[s][3]+=e; L.append((A[0]-e,a,s,v,A[1],n0,round(A[2])))
print(X,t,*('Stufe %d: %dk → %dk, Fehler %d → %d'%(s+1,*(round(x/1000) for x in su[s])) for s in (0,1)),{v:sum(w.count(v) for w in W.values()) for v in 'ABCDEFG'})
if len(sys.argv)>6:
    json.dump(W,open(f'{T}{X}.{t}fern','w'))
    for q in sorted(L,reverse=True)[:14]: print('  %-22s Stufe %d %s %d → %d Fleck %d'%(q[1],q[2]+1,q[3],q[4],q[5],q[6]))
