# Rauswurf! – 3D-Brettspiel online (2–4 Spieler)

Das klassische Kreuz-und-Kreis-Brettspiel (Familie Ludo/Pachisi): vier Figuren pro Farbe, mit der 6 raus, einmal rundherum,
gegnerische Figuren rauswerfen und als Erster alle vier ins Ziel bringen. In 3D im Browser, online über Lobbys,
gegen Bots oder zu mehreren an einem Gerät. Läuft auf PC und Handy, ohne Installation.

Pures JavaScript + Three.js (aus `../vendor`), kein Build-Schritt.

## Starten

```bash
# im Repo-Hauptordner (nicht in rauswurf/, weil ../vendor und ../assets gebraucht werden)
python3 -m http.server 8000
```

Dann <http://localhost:8000/rauswurf/> öffnen. Auf GitHub Pages liegt es nach dem Deploy unter `…/rauswurf/`.

## Online spielen (Lobbys)

- **Online spielen → Tisch eröffnen:** Name, optional Passwort, Schlagzwang an/aus, Zug-Timer (aus / 30 / 45 / 90 s).
- Alle Spieler auf dem Online-Bildschirm sehen die offenen Tische **live** (🔒 = Passwort, Host, Spielerzahl,
  „läuft“). Beitreten per Klick auf den Tisch, per **Raum-Code** oder per **Einladungslink** (`?room=CODE`,
  Knopf „Link kopieren“ in der Lobby).
- In der Lobby wählt jeder seinen Platz (Farbe) durch Antippen eines freien Platzes. Der Host kann freie Plätze
  mit **Bots** besetzen oder schließen und startet das Spiel (ab 2 Teilnehmern, Bots zählen mit).
- Im Spiel: Chat 💬 und Emotes (👍 😂 😡 🎉) – die Figur am Tisch reagiert darauf.
- **Ausfälle:** Wer die Verbindung verliert oder geht, wird durch einen Bot ersetzt und bekommt seinen Platz zurück,
  wenn er wieder beitritt. **Geht der Host, übernimmt automatisch der nächste Spieler** mit dem aktuellen Spielstand.
- Läuft der Zug-Timer ab, wird für den Spieler automatisch gewürfelt bzw. ein sinnvoller Zug gemacht.

**Technik:** Supabase Realtime-Broadcast-Kanäle (dasselbe öffentliche Supabase-Projekt wie die anderen Spiele
im Repo, `js/config.js`). Es gibt keinen Spielserver und keine Datenbank-Tabellen: Der Host berechnet die Regeln
und würfelt (mit `crypto.getRandomValues`), die anderen schicken nur Wünsche („würfeln“, „Figur 2 ziehen“) und
bekommen nach jedem Ereignis den kompletten Spielstand zurück. So kann niemand mogeln, und ein neuer Host hat
sofort alles. Das Raum-Passwort geht nie im Klartext übers Netz (gesalzener SHA-256-Hash). Keine Einrichtung nötig.

## Regeln (wie im Original)

- Mit einer **6** kommt eine Figur aus dem Haus auf das Startfeld; nach jeder 6 wird **nochmal gewürfelt**.
- Ohne Figur auf der Bahn gibt es **3 Versuche** für eine 6.
- Mit einer 6 und Figuren im Haus **muss** man rauskommen; das **Startfeld muss geräumt** werden, solange noch Figuren
  im Haus warten.
- Wer genau auf einer gegnerischen Figur landet, **wirft sie raus**. Auf eigene Figuren darf man nicht ziehen.
- Ins Ziel nur mit passender Augenzahl, im Ziel wird **nicht übersprungen**.
- Optional: **Schlagzwang**.
- Wer zuerst alle vier im Ziel hat, gewinnt; die anderen spielen um die Plätze weiter.

Die Regeln stecken in `js/rules.js` (reine Funktionen). `node rauswurf/tools/test-rules.mjs` prüft Sonderfälle und
spielt 3000 Bot-Partien durch (läuft auch beim Deploy).

## Lokal spielen

Gegen Bots oder **Hot-Seat** („Mitspieler“ = mehrere Personen an einem Gerät, die Kamera dreht sich zum, der dran ist).

## Steuerung

- Würfeln: auf den leuchtenden Würfel tippen, Knopf „Würfeln“ oder Leertaste.
- Ziehen: leuchtende Figur oder ihr markiertes Zielfeld antippen (oder Tasten 1–4). Gibt es nur einen möglichen Zug,
  wird er automatisch gemacht (abschaltbar in den Einstellungen).
- Kamera: ziehen = drehen, Mausrad / zwei Finger = zoomen, 🎥 = zurücksetzen.

## Grafik & Assets

| Was | Woher | Lizenz |
|---|---|---|
| Brett, Spielfiguren, Würfel, Tisch, Stühle, Holz-/Brett-Texturen | prozedural in `js/scene.js` (Geometrie + Canvas) | – |
| Möbel (Sofa, Regale, Lampen, TV, Pflanzen, Teppich, Bank) | Kenney *Furniture Kit* – `assets/kenney/furniture` | CC0 |
| Snacks auf dem Tisch (Pizza, Donut, Kekse, Chips, Getränke) | Kenney *Food Kit* – `assets/kenney/food` | CC0 |
| Spieler-Figuren am Tisch (12 Stück, animiert: sitzen, jubeln, ärgern) | Kenney *Mini Characters* – `assets/kenney/characters` | CC0 |
| Bäume, Büsche, Blumen, Steine (Garten) | Quaternius *Stylized Nature MegaKit* – `../assets/packs/stylized-nature` | CC0 |
| Sounds | per WebAudio synthetisiert (`js/audio.js`) | – |

Kenney-Lizenz: `assets/kenney/LICENSE-Kenney.txt` (www.kenney.nl). Zwei Umgebungen: **Wohnzimmer** und **Garten**
(Einstellungen oder im Spielmenü umschalten).

## Code

| Datei | Inhalt |
|---|---|
| `js/rules.js` | Spielregeln (rein, testbar) |
| `js/bot.js` | Computergegner (bewertet jeden Zug: schlagen, rauskommen, ins Ziel, Gefahr meiden) |
| `js/layout.js` | Brett-Geometrie (40 Felder, Häuser, Ziele) |
| `js/net.js` | Realtime-Kanäle, Raumverzeichnis, Passwort-Hash |
| `js/session.js` | Lobby, Host-Autorität, Bots, Zug-Timer, Host-Wechsel, Wiederverbinden |
| `js/scene.js` | 3D-Szene (Three.js) |
| `js/main.js` | Bildschirme, HUD, Ereignis-Warteschlange (Animationen nacheinander) |
| `js/audio.js` | Sounds |

Testhilfe: `?speed=8` in der URL lässt alle Animationen schneller laufen.
