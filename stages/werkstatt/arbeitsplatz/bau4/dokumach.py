import json
W=[.9,.3,.8]; F={"dir":[.4,.9,1]}; H={"floor":False}
D=dict(datei='Duenenglanz', fuer='Runenwächter 2, Ebene 4 (Die versunkene Wüste)', zaehlung='$S/bau4/zaehl.json', altvorsatz=['SG','SZ'],
 weglassen=['Trank_Korken','Trank'],
 kreaturen=['ScarabKing','TombGuardian','SandGolem','TombWraith','MummyGuard','SandCobra','SandScorpion','DesertJackal','SwarmScarab','Fennec'],
 texte=dict(ScarabKing='Kheret, Endgegner der Ebene: Skarabäuskönig mit Lapispanzer, Goldkrone und Sonnenscheibe; Scherenhieb, Eingraben, Giftsalve, Sandwirbel, Käferschwarm und Brüllen',
  TombGuardian='Grabwächter mit Schakalmaske und Chepesch: Hieb, Rundschlag und Schildblock', SandGolem='Mini-Boss aus Sandsteinblöcken, Zeichen und rieselndem Sand: Faust, Stampfen, Brüllen; bewacht das dritte Relikt',
  TombWraith='Schwebender Grabgeist in zerrissenen Binden mit Goldmaske, schleudert einen Fluch', MummyGuard='Mumie, jede Binde einzeln gewickelt, steigt aus dem Sarg', SandCobra='Kobra mit gespreizter Haube, spuckt Gift im Bogen und beißt',
  SandScorpion='Skorpion mit Panzerplatten, sticht, kneift und bricht aus dem Sand', DesertJackal='Schakal, jagt im Rudel, heult und galoppiert', SwarmScarab='Kleiner Skarabäus aus dem Schwarm des Königs', Fennec='Wüstenfuchs mit großen Ohren, streift um die Oase'),
 ansicht={'Hoellenportal':F,'Sonnenkreis':F,'Einsturzboden':F,'Treibsand':F,'Teppich':F,'Druckplatte':F,'Warnkreis':F,'Oasenufer':F,'Lotus':F,'Oase':{"dir":[.5,.6,1]},'Pyramide':{"zoom":2.2,"dir":[.35,.35,1]},'Wurzelhang':H,'Sonnenkristall':H,'Deckenzapfen':H,'Sternenhimmel':F,'Glutader':F,'Wandfackel':H,'Schluessel':H,'Sonnenzeichen':H,'Muenze':H,'Schriftrolle':H,'Pfeil':{"floor":False,"dir":W},'Speerfalle':{"dir":[.5,.7,1]}},
 kachelfarbe=0xe9d3a2, kachelboden=0xc99b5c, kachelfarbe_css='#e9d3a2',
 farben=dict(bg='#2a2350',tief='#181330',feld='#3b3270',line='#6a5aa8',ink='#fff6e0',mute='#d8cbe8',kristall='#f5c542',samt='#16707a',licht='#e8b765',dunkel='#2a1d05'),
 raeume=dict(start='Ankunft',pyramide='Große Pyramide',oase='Oase',halle='Thronhalle',gruft='Gruft'),
 sicht=[], start='ScarabKing', boden='#c99b5c',
 clips={"Move":"Laufen","Attack":"Angriff","Hit":"Treffer","Death":"Tod","Rise":"Auferstehen","Pinch":"Kneifen","Emerge":"Hervorbrechen","Bite":"Biss","Walk":"Gehen","Gallop":"Galopp","Howl":"Heulen","Eating":"Fressen","Claw":"Krallenhieb","Sweep":"Rundschlag","Block":"Block","Stomp":"Stampfen","Roar":"Brüllen","Burrow":"Eingraben","Volley":"Giftsalve","Whirl":"Sandwirbel","Swarm":"Schwarmruf","Open":"Öffnen","Oeffnen":"Öffnen","Jump":"Springen"},
 gruppenlos={"Gegner":"im Kampf","Magie und Mechanik":"im Spiel","Beute":"als Beute","Endgegner":"Endgegner der Ebene","Tiere":"läuft durch die Ebene","Mini-Boss":"bewacht das dritte Relikt"},
 suche='Interaktive 3D-Galerie und Liste eines High-Poly-Pakets für eine versunkene Wüstenebene in einem Fantasy-VR-Spiel: Pyramiden mit Thronhalle, Sphinx, Kolosse, Obelisken, Sarkophage, Goldschätze, Palmen, Mumien, Skorpione und der Skarabäuskönig. Man wählt ein Modell aus der bebilderten Liste, dreht es und spielt seine Bewegungen ab. Darunter ein Schieberegler mit Vorher-Nachher-Bildern der Ebene. Nachtviolett mit Gold und Türkis.',
 unter='Alle Bausteine, Schätze, Tiere und Gegner der vierten Ebene in High Poly. Tippe auf ein Modell, dann kannst du es drehen und seine Bewegungen sehen.', suchbeispiel='Suchen, z. B. Sphinx, Mumie, Palme',
 text='<h2>Drei Detailstufen</h2><p>Die Modelle in dieser Galerie sind die volle Fassung. Im Spiel lädt der PC eine mittlere Fassung, die Quest eine leichte. Bauten, Palmen und Felsen wechseln mit der Entfernung auf schlankere Stufen.</p><p>Auf einer echten Brille ist das noch nicht getestet.</p>')
json.dump(D,open('/home/user/Risk-of-Bonk/stages/4-duenenglanz/Quelle/doku.json','w'),ensure_ascii=False,indent=1)
