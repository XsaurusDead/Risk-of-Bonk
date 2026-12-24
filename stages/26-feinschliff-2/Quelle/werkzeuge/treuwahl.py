"""treuwahl.py <PFX> <pc|q> <Lambda> [Deckel] – je Baustein die beste Fassung: treu/<PFX>.<art>auf (Aufträge Name:Zahl:Fehler:GN:GF) und .<art>alt (bleibt, wie sie ist)"""
import json,sys,math,re; X,art,lam=sys.argv[1:4]; lam=float(lam); deck=int(sys.argv[4]) if len(sys.argv)>4 else (5200 if art=='q' else 30000)
T='/tmp/claude-0/s/770833075347/scratchpad/treu/'; t=json.load(open(T+X+'_tab.json')); K=json.load(open(T+X+'_kisten.json')); S=set(open(f'{T}{X}.teile').read().split())
EIN=dict(q1e=(.06,.1,.4),q1f=(.06,.05,.3),q4e=(.06,.1,.4),q4f=(.02,.05,.3),q2e=(.03,.1,.4),q2f=(.01,.05,.3),q6f=(.008,.05,.3),q7f=(.006,.05,.3),p1e=(.03,.1,.4),p1f=(.03,.05,.3),p3e=(.02,.1,.4),p3f=(.008,.05,.3),p5f=(.005,.05,.3),p9f=(.004,.05,.3)); jetzt=dict(q='qneu',pc='pcneu')[art]
Z=json.load(open(T+X+'_zahl.json')); w=lambda n: min(12,max(.18 if art=="q" else .5,(Z[n]/8)**.85)) if Z.get(n) else .5; g0=g1=0
FAK={'1':1,'4':1.4,'2':2,'3':1.3,'5':1.6,'9':2.6,'6':4,'7':6}
import struct,os
KIT=dict(MH='morgenhain',RK='reifkrone',DG='duenenglanz',EH='erzherz',GT='glutthron',MO='mondschloss')[X]; f=S0=f'/tmp/claude-0/s/770833075347/scratchpad/plus/stand/{KIT}_plus.glb'; IMPLUS=set()
if os.path.exists(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); IMPLUS={j['nodes'][i]['name'] for i in j['scenes'][0]['nodes']}
MUSS={'DG_Truhe','DG_Horus','EH_Leuchtpilz','EH_Leuchtpilz_2'} if art=='q' else set(); PC=[]; GEN=[]; GMUSS={'MO_Workbench','MO_CandleStickStand','MO_ColumnRound','MO_Bookcase_2_hub','MO_Bookcase_2_hub_B','MO_Bookcase_2_hub_C','MO_Bookcase_2_hub_D'} if art=='q' else {'MO_ColumnRound'}; NIE=set(os.environ.get('NIE','').split())
neu,alt,s0,s1,d0,d1,lst=[],[],0,0,0,0,[]
for n,v in t.items():
    if n not in S or jetzt not in v: continue
    b=K[n]; di=math.dist(b[:3],b[3:]) if None not in b else 1; A=min(2.6,max(.7,di**.5)); C=[(v[jetzt][1]*A+lam*w(n)*v[jetzt][0],jetzt)]+[(v[m][1]*A+lam*w(n)*v[m][0],m) for m in ('qg','pg') if m[0]==art[0] and m in v and v[m][1]<=v[jetzt][1]+.5]+[(v[m][1]*A+lam*w(n)*v[m][0],m) for m in EIN if m[0]==art[0] and m in v and (v[m][0]<=deck*(1.7 if art=="q" and 0<Z.get(n,0)<3 else 1) or v[m][0]<=1.1*v[jetzt][0])]
    if art=='q' and Z.get(n,0)<=3 and v.get('pcneu',(9e9,))[0]<=7800 and n not in IMPLUS and n not in NIE: C.append((v['pcneu'][1]*A+lam*w(n)*v['pcneu'][0],'pcneu'))
    c,m=min(C)
    if n in MUSS: m='pcneu'
    if n in GMUSS: m=art[0]+'g'
    s0+=v[jetzt][0]; s1+=v[m][0]; d0+=v[jetzt][1]; d1+=v[m][1]; g0+=Z.get(n,0)*v[jetzt][0]; g1+=Z.get(n,0)*v[m][0]; k=n[3:]; lst.append(f'{k}:{v[jetzt][0]}>{v[m][0]}{m}({v[jetzt][1]:.0f}>{v[m][1]:.0f})')
    if m=='pcneu' and art=='q': PC.append(n)
    elif m in('qg','pg'): GEN.append(n)
    elif m==jetzt: alt.append(n)
    else: neu.append(f'{k}:{int(v[jetzt][0]*FAK[m[1]])}:'+':'.join(map(str,EIN[m])))
open(f'{T}{X}.{art}auf','w').write(' '.join(neu)); open(f'{T}{X}.{art}pc','w').write(' '.join(PC)); open(f'{T}{X}.{art}gen','w').write(' '.join(GEN)); open(f'{T}{X}.{art}alt','w').write(' '.join(alt)); N=len(neu)+len(alt)+len(PC)
print(X,art,'neu',len(neu),'Baukasten',len(GEN),'alt',len(alt),'vom PC',len(PC),f'Dreiecke {s0/1000:.0f}k → {s1/1000:.0f}k, im Spiel {g0/1000:.0f}k → {g1/1000:.0f}k, Abstand {d0/N:.1f} → {d1/N:.1f}'); 
if len(sys.argv)>5: print(' '.join(lst))
