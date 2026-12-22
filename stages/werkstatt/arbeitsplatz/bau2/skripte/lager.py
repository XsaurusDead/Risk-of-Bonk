"""Zwischenlager für das Kit: baut einzelne Modelle und legt sie ab, setzt daraus die Kits zusammen (nutzt bauen.py der Werkstatt unverändert).
  python3 lager.py bau 'Name,Glob*' | alt (veraltete und fehlende) | kit | liste"""
import sys, os, json, pickle, hashlib, inspect, time
W='/home/user/Risk-of-Bonk/stages/werkstatt'; ST='/home/user/Risk-of-Bonk/stages/2-reifkrone'; S0='/tmp/claude-0/s/770833075347/scratchpad'; B=S0+'/bau2'; os.environ['BAU']=B; os.chdir(W); sys.dont_write_bytecode=True
was=sys.argv[1]; arg=sys.argv[2:]; sys.argv=['bauen.py',ST]; sys.path.insert(0,W)
import bauen, teile, stage, numpy as np, multiprocessing as mp
L=B+'/lager'; PFX=stage.PFX
def zeichen(n):   # Prüfsumme der Quelldatei des Modells
    return hashlib.md5(open(inspect.getsourcefile(teile.REG[n]['fn']) or 0,'rb').read()).hexdigest()[:12]
def info(n):
    p=f'{L}/{n}.json'; return json.load(open(p)) if os.path.exists(p) else None
def lege(job):
    n,s=job; z=zeichen(n); r=bauen.eins(job); a=r[2]
    if a is None: return n,s,None,r[3],z
    pv=f'{ST}/Modelle/{PFX}_{n}.glb' if teile.REG[n]['kit']!='kit' else f'{B}/stufen/{PFX}_{n}.glb'
    if s=='voll': a.einzeln(pv)
    else:
        a.einzeln(f'{B}/stufen/{PFX}_{n}_{s}.glb'); pickle.dump(a,open(f'{L}/{n}_{s}.pkl','wb'))
    d=dict(tri=int(a.tris()))
    if s=='voll': lo,hi=a.ganz().box(); d.update(min=[round(float(x),3) for x in lo],max=[round(float(x),3) for x in hi],arten=a.arten(),clips=['Idle']*a.bewegt+[c[0] for c in a.clips],kb=round(os.path.getsize(pv)/1024))
    return n,s,d,r[3],z
def baue(N):
    t0=time.time(); jobs=[(n,s) for n in N for s in bauen.stufen(n)]; tab={}
    for q in ('Farbe','Relief'):
        for z in (f'{ST}/Modelle',f'{B}/stufen'):
            os.makedirs(z,exist_ok=True); b=open(f'{ST}/Texturen/{PFX}_{q}.jpg','rb').read(); p=f'{z}/{PFX}_{q}.jpg'
            if not os.path.exists(p) or open(p,'rb').read()!=b: open(p,'wb').write(b)
    with mp.get_context('fork').Pool(int(os.environ.get('PROZ',2))) as p:
        for n,s,d,dt,z in p.imap_unordered(lege,jobs):
            if d is None: print('FEHLER',n,s,dt,flush=True); continue
            t=tab.setdefault(n,dict(tri={},zeichen=z)); t['tri'][s]=d.pop('tri'); t.update(d)
            if len(t['tri'])==len(bauen.stufen(n)): json.dump(t,open(f'{L}/{n}.json','w')); print(n.ljust(20),' '.join(f'{k}:{t["tri"][k]}' for k in bauen.stufen(n)),t['min'],t['max'],t['kb'],'KB',t['clips'],flush=True)
    print('fertig',round(time.time()-t0),'s',flush=True)
def treff(q): return [n for n in teile.REG if any(n==x or x.endswith('*') and n.startswith(x[:-1]) or x.startswith('@') and os.path.basename(inspect.getsourcefile(teile.REG[n]['fn'])).startswith(x[1:]) for x in q.split(',')) and not any(x=='-'+n for x in q.split(','))]
veraltet=lambda: [n for n in teile.REG if (info(n) or {}).get('zeichen')!=zeichen(n)]
if was=='bau': baue(treff(arg[0]))
elif was=='alt': baue([n for n in veraltet() if not arg or n in treff(arg[0])])
elif was=='liste':
    v=veraltet(); print(len(teile.REG),'Modelle, veraltet oder fehlend:',len(v)); print(' '.join(v))
elif was=='kit':
    A={}; fehlt=[]
    for n in teile.REG:
        for s in bauen.stufen(n):
            if s=='voll': continue
            p=f'{L}/{n}_{s}.pkl'
            if os.path.exists(p): A[(n,s)]=pickle.load(open(p,'rb'))
            else: fehlt.append(n+':'+s)
    print('fehlt im Kit:',fehlt or 'nichts'); os.makedirs(B+'/kit',exist_ok=True)
    for art,d,px,ql,rl in (('pc',f'{stage.NAME}.glb',2048,86,True),('q',f'{stage.NAME}_mobil.glb',1024,84,False)): print(d,*bauen.kit(A,art,f'{B}/kit/{d}',px,ql,rl),flush=True)
    json.dump({n:info(n) for n in teile.REG if info(n)},open(B+'/bau.json','w'))
