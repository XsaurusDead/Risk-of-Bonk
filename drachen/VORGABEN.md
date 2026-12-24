# Vorgaben vom Spiel-Agenten (24.12., 23:00 UTC)
- Dateien/Schlüssel bleiben: Azgoroth(.glb/Quest), AzgorothPhoenix(.glb/Quest). Knochen im Code: Throat, Head, Spine, Chest, Plume*.
- Kopfhöhe etwa wie bisher (Balken bei 6,4 bzw. 8,6 m), Standfläche etwa Radius 3,5 m, Spannweite im Flug 16–18 m.
- Alle bisherigen Clipnamen bleiben, Trefferzeiten aus AZGOR_ZEITEN (v2/js/azgoroth.js, Sekunden bei Rate 1,2).
- Flug: schwerer Schlag mit Welle durch Armglieder und Häute (Abschlag schnell, Aufschlag gefaltet), Brust hebt sich gegen den Schlag, Hals gleicht aus,
  Schwanz mit 2–3 Knochen Verzug, Hinterbeine angelegt; Glide mit gestreckten, leicht zitternden Spitzen.
- Extra: FlyTurnL, FlyTurnR (je 1,2 s, Schleife), Hover (1,6 s, Schleife, aufgerichtet auf der Stelle).
- Neu Azgoroth (Dauer / Treffer bei Rate 1,0): TailSpear 2,2/1,1 · LavaVomit 2,6/1,0–2,2 · Inhale 3,2/0,8–2,6 Sog, 2,8 Biss ·
  RingBreath 3,6/0,9–3,3 (Hinterbeine, Drehung macht der Code) · DiveLava 1,5 · EmergeLava 1,8/0,7 · Cataclysm 5,0/1,8 2,8 3,8.
- Neu Phönix: TalonRake 2,4/0,9–2,0 · HelixDive 2,8/2,2 · SunEgg 1,2, SunEggLoop 2,0 S, SunEggBurst 1,4/0,3 · MirrorFlight 2,0/1,2 ·
  RimStorm 1,6 S (schräger Kreisflug) · Supernova 6,0/5,0 (Flügel zur Kugel, laden, schlagartig auf).
- Quest höchstens ca. 45 Tsd. Dreiecke, 2 Materialien, Glut-Material heißt `Glow`.
- Ebenen-Bauten: eine Ebene nach der anderen, Grundfläche/Kollision bleiben, neue Teile unter neuen Namen, je Neubau drei Fernstufen.
- Zauber: Animationen baut der CEO selbst; ich nur Teile ZW_* für zauberwerk.glb (100–900 Dreiecke, Ursprung unten Mitte, +Z vorn, Höhe 1 m), Liste kommt.
- NZ_Minenwand: Rahmen 9 m breit, 7 m hoch, 2,5 m tief, Durchgang 4,2 × 3,4 m, vereister Fels mit Grubenholz. NZ_Minentor bleibt der bewegliche Teil.
- Pakete 42–44 vorher auf main abgleichen (Übungssaal ue, schlossleute.js, halle.py KRANZ/Sternscheibe, schlossplan.js).
