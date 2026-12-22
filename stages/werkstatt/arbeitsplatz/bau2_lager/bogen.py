import json,sys
I=[]; P=lambda n,s='': f'/b/stufen/RK_{n}_{s}.glb' if s else f'/m/Modelle/RK_{n}.glb'
def z(n,s='',**k): I.append(dict(url=P(n,s),name=(n+(':'+s if s else ''))+(f" {k['clip']} {k['t']}" if 'clip' in k else ''),**k))
for t in (.05,.15,.3,.45,.6,.8,1.1,1.49): z('Minentor','pc',clip='Break',t=t)
for t in (.05,.4,.7,1.0,1.3,1.6,1.9,2.19): z('Eissperre','pc',clip='Open',t=t)
for t in (.05,.25,.6,.8,1.0,1.49): z('Truhe','pc',clip='Oeffnen',t=t)
z('Truhe'); z('Truhe','q')
F=dict(floor=False)
for t in (.1,1,2,3,5): z('Grubenlampe','pc',clip='Idle',t=t,**F)
z('Grubenlampe',**F); z('Grubenlampe','q',**F); z('Minentor')
frei={'Laterne':{},'Frostfackel':F,'Kette':F,'Trank':F,'Beutetrank':F,'Zauberrolle':F,'KeyGold':F,'Muenze':F}
for n in 'Zelt Lagerfeuer Schlitten Kiste Fass Laterne Wegweiser Holzstapel Kochtopf Schlafplatz Eisangel Waffenstaender Zaun Glocke Frostfackel Kerzen Zauberbuch Kette Frostrad Eisspiegel Trank Beutetrank Schatzhaufen Zauberrolle KeyGold Muenze Gleis Lore'.split():
    for t in (.4,1.6,3.1,4.7): z(n,'pc',clip='Idle',t=t,**frei.get(n,{}))
for n in 'Zauberrolle KeyGold Muenze Beutetrank Beutetrank_Korken'.split():
    for s in ('','pc','q'): z(n,s,**F)
for n in 'Holzstapel Eisangel Eissperre Kiste Fass Zaun Gleis Glocke Schatzhaufen Schlitten Lagerfeuer'.split():
    for s in ('','pc','q'): z(n,s)
json.dump(I,open(sys.argv[1],'w')); print(len(I))
