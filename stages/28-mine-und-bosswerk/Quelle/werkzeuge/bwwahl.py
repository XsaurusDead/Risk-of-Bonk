"""bwwahl.py <q|p> <Deckel gesamt je Modell> <Einzeldeckel> – Bosswerk: je Modell die treueste Fassung, deren Dreiecke × übliche Anzahl unter dem Deckel bleiben (bei fast gleicher Treue die leichtere)"""
import json,sys; a,G,E=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); T='/tmp/claude-0/s/770833075347/scratchpad/treu/'; t=json.load(open(T+'BW_tab.json')); z={}
for k,l in {14:'N_Wurzel1 N_Wurzel2 N_Ranke N_Dornpfeil E_Stachel1 E_Stachel2 E_Kralle Z_Stachel1 Z_Stachel2 Z_Splitter S_Stachel1 S_Stachel2 G_Stachel1 G_Stachel2 G_Kugel G_Platte1',12:'Z_Hand',8:'G_Platte2',6:'G_Speer G_Sichel Z_Hacke Z_Fass',5:'N_Eichel E_Zapfen Z_Fels S_Block G_Meteor S_Obelisk Z_Netz Z_Ei N_Brocken E_Brocken Z_Brocken S_Brocken G_Brocken',4:'N_Pilz N_Furche N_Stumpf Z_Kokon Z_Eckennetz G_Schwert G_Stele',3:'Z_Lore Z_Netzball S_Faust G_Geist G_GeistL G_GeistR',1:'G_Sonne N_Suhle S_Sonne'}.items():
    for n in l.split(): z['BW_'+n]=k
assert set(z)==set(t),set(t)^set(z)
NEU='Z_Netz Z_Eckennetz Z_Ei Z_Kokon E_Brocken Z_Brocken S_Brocken S_Block N_Brocken G_Brocken G_Kugel'.split(); EIN=dict(q1e=(.06,.1,.4),q1f=(.06,.05,.3),q4e=(.06,.1,.4),q4f=(.02,.05,.3),q2e=(.03,.1,.4),q2f=(.01,.05,.3),q6f=(.008,.05,.3),q7f=(.006,.05,.3),p1e=(.03,.1,.4),p1f=(.03,.05,.3),p3e=(.02,.1,.4),p3f=(.008,.05,.3),p5f=(.005,.05,.3),p9f=(.004,.05,.3)); FAK={'1':1,'4':1.4,'2':2,'3':1.3,'5':1.6,'9':2.6,'6':4,'7':6}
J='qneu' if a=='q' else 'pcneu'; auf=[]; s0=s1=0
for n,v in t.items():
    k=n[3:]; s0+=v[J][0]
    if k in NEU: print(f"{k}:{v[a+'g'][0]}neu",end=' '); s1+=v[a+'g'][0]; continue
    cap=min(E,G/z[n]); C=[(v[m][1]+.004*(1 if a=='q' else .25)*v[m][0]*(z[n]/14)**.5,m) for m in EIN if v[m][0]<=cap and (a=='q' or m[0]=='p' or m in('q2f','q6f','q7f'))] ; C.append((v[J][1]+.004*(1 if a=='q' else .25)*v[J][0]*(z[n]/14)**.5,J)); c,m=min(C); s1+=v[m][0]; print(f'{k}:{v[J][0]}>{v[m][0]}{m}({v[J][1]:.0f}>{v[m][1]:.0f})',end=' '); m!=J and auf.append(f"{k}:{int(v['qneu' if m[0]=='q' else 'pcneu'][0]*FAK[m[1]])}:"+':'.join(map(str,EIN[m])))
print('\n',a,s0,'→',s1); open(T+f'BW.{a}auf','w').write(' '.join(auf))
