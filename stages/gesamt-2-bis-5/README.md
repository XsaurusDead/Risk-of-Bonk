# Gesamtpaket: Stages 2 bis 5 und Zauberbilder im Hub

Alles in einem Schritt für das Spiel `runenwaechter`, Stand 22.12., 17:50 Uhr. **Basis: `d9acb80`** (`origin/main`).

## Einbauen

1. `git apply stages/gesamt-2-bis-5/Einbau/einbau.diff` (nur Skripte, passt ohne Konflikt auf `d9acb80`)
2. Den Inhalt von `v2/assets/` über den gleichnamigen Ordner im Spiel kopieren.
3. `node tools/fassung.mjs`, dann einchecken.

Wer den Patch nicht anwenden will: In `v2/js/` liegen dieselben Skripte fertig zusammengeführt.

## Inhalt

| Teil | Kit | Kreaturen | Skripte |
| --- | --- | --- | --- |
| Hub: verzauberte Bilder | `zauberbilder(_mobil).glb` | – | `zauberbilder.js`, `hub.js`, `main.js` |
| Stage 2 „Reifkrone“ | `reifkrone(_mobil).glb`, `…_fern.bin` | `reifkrone/` | `reifkrone.js`, `level2.js`, `world2.js`, `ice2.js`, `mood2.js`, `raureif.js` |
| Stage 3 „Erzherz“ | `erzherz(_mobil).glb`, `…_fern.bin` | `erzherz/` | `erzherz.js`, `erzkampf.js`, `level3.js`, `world3.js`, `rfmove.js` |
| Stage 4 „Dünenglanz“ | `duenenglanz(_mobil).glb`, `…_fern.bin` | `duenenglanz/` | `duenenglanz.js`, `level4.js`, `world4.js` |
| Stage 5 „Glutthron“ | `glutthron(_mobil).glb`, `…_fern.bin` | `glutthron/` | `glutthron.js`, `glutgegner.js`, `level5.js`, `rune-bridge.js`, `rune-player.js` |

Gemeinsam geändert: `view.js` (`liegen`/`tod` = Beginn des Auflösens, `rise`, `tarn`, `walkSpeed`), `fauna.js` (Tiere aus `erzherz/` und `glutthron/`), `assets.js` (`RK_` wie `RF_`). Angriffseffekte: `v2/assets/spells/`.

## Beim Zusammenführen entschieden

- Wasser, Pfützen und Eislöcher aus dem Spielstand bleiben überall erhalten.
- Ausschwingen nach dem Hieb (`look.ausklang`) und die weiche Trefferfarbe kommen aus dem Spielstand, nicht aus den Stage-Kopien.
- Die neue „Weitstufe“ (`weitstufe.mjs`) haben die Kits der Stages 2 bis 5 noch nicht, `gangart()` für ihre Gegner fehlt ebenfalls.
