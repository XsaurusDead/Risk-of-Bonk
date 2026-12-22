import json
I=[]; P=lambda n,s='': f'/b/stufen/RK_{n}_{s}.glb' if s else f'/m/Modelle/RK_{n}.glb'
def z(n,s='',**k): I.append(dict(url=P(n,s),name=n+(':'+s if s else ''),**k))
for s in ('','pc','q'): z('Zelt',s,dir=[.9,.35,.7],zoom=1.6)
for s in ('','pc','q'): z('Schatzhaufen',s,zoom=1.35)
for s in ('pc','q'): z('Fass',s,dir=[.35,.3,1])
for s in ('','pc'): z('KeyGold',s,floor=False,dir=[.1,1,.25])
for s in ('','pc','q'): z('Zauberrolle',s,floor=False)
for s in ('','pc','q'): z('Glocke',s)
for s in ('','pc','q'): z('Holzstapel',s,dir=[-.6,.3,-1])
for s in ('','pc','q'): z('Kochtopf',s,dir=[.3,.7,1])
for n in ('Beutetrank',): z(n,'pc',floor=False,dir=[.3,1,.8])
z('Waffenstaender','pc',dir=[1,.25,.6])
for n in 'Fass Holzstapel Schlafplatz Schlitten Lagerfeuer Kiste Kochtopf Schatzhaufen Zelt Lore Gleis Wegweiser'.split():
    for s in ('pcf','qf'): z(n,s,**(dict(dir=[-.6,.35,-1]) if n in ('Holzstapel','Gleis') else {}))
json.dump(I,open('/tmp/claude-0/s/770833075347/scratchpad/bau2_lager/bogen.json','w')); print(len(I))
