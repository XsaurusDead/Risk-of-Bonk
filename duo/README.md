# Reel of Us

An online co-op story game for two, in the spirit of co-op adventure games: asymmetric abilities,
banter, cutscenes, quick-time events. Made for Nico & Eileen. Plays in the browser on PC (keyboard &
mouse or controller) and on phones (touch), mixed is fine. Lives in `/duo/` of the Risk of Bonk site.

## Playing

- **Create a room** → share the 4-letter code or the *invite link* (`…/duo/?room=K7QF`).
- **Join a room** → type the code (or just open the invite link).
- Each picks Nico or Eileen, the host presses *Start*.
- **Practice alone**: play both yourself, `Tab` (or the ⇄ button) switches characters.

Controls — PC: WASD, mouse, Space jump (double jump), Shift dash, E use, Q / right mouse ability, Esc menu.
Controller: sticks, A jump, B dash, X use, Y / triggers ability. Phone: left thumb moves, right thumb
looks, buttons on the right.

Run locally: `python3 -m http.server 8000` in the repo root, open <http://localhost:8000/duo/>.

## Story concept (agreed so far)

- **Frame**: old, happy Nico & Eileen in their future home want to watch the "film of their life", a
  magical reel. **Klopsi** (talking hamster, their real pet) thought it was a snack and ate it; the
  memories scatter, the two are pulled into the film as their young selves. Chapter by chapter they
  stitch the reel back together — real memories and imagined future ones (building the future together).
- **Guides**: Klopsi (gluttonous, dramatic, talks too much, causes the chaos) with **Nanami** (leopard
  gecko, their real pet) always sitting on his head (almost silent, dry, always right).
- **Tone**: funny & chaotic, and romantic between the two.
- **Nico**: ~1.70 m, clumsy, punk-goth, dark hair, blue eyes. Core ability **Bonk** (breaks things).
- **Eileen**: ~1.55 m, attentive, goth, very black hair, brown eyes. Core ability **Notice** (hold:
  reveals hidden things around her).
- The height difference is gameplay: only Eileen fits through low gaps (roof at 1.62 m), she gets a
  big boost jumping off Nico's head. Every chapter adds its own new abilities on top.
- **Planned places** (more to come from Nico): Subway, Kölner Zoo, Phantasialand; future chapters
  (moving in, building the house, …). Ending: still open.
- **Length**: ~10 h with everything: chapters ~45–60 min + hidden mini-games (duels) + photo collectibles.
- Action-heavy with puzzles, quick-time events, cutscenes with dialogue, ambient banter.
- Models (Nico, Eileen, Klopsi, Nanami) and animations come from Blender later (made from photos /
  360° videos); until then placeholders at the right heights.
- Game text in English.

## How it works

| File | What |
|---|---|
| `js/main.js` | menus, lobby, room create/join, starting a chapter |
| `js/net.js` | Supabase Realtime broadcast channel per room; shared clock; partner presence |
| `js/game.js` | renderer, loop, camera, online sync, story glue (cutscenes/QTEs/banter), HUD |
| `js/player.js` | movement (run, jump, double jump, dash), Bonk / Notice, head-standing + boost, remote interpolation |
| `js/physics.js` | box colliders, character controller, camera ray |
| `js/level.js` | level toolkit: blocks, moving platforms, breakables, hidden (Notice) things, plates, doors, levers, triggers, checkpoints, collectibles, hazards, **flags** |
| `js/models.js` | placeholder characters + procedural animation (to be replaced by the Blender models) |
| `js/banter.js` | ambient lines (placeholders until the real inside jokes) |
| `js/story/*` | dialogue (subtitles, barks, voices), cutscenes, quick-time events, Klopsi & Nanami |
| `js/chapters/*.js` | one file per chapter: `chapter` (title, sky) + `build(L, G)` |
| `story-test.html` | standalone test page for the story systems |

**Sync model:** each player simulates their own character and sends its state 12×/s; the partner is
drawn ~0.13 s in the past, interpolated. Shared puzzle state is a set of *flags* (`door:gate1`,
`brk:wall1`, `cut:intro`, …) that only ever get set — either player can set one, so both screens always
agree. Moving platforms and hazards run on the host's clock. Cutscenes and QTEs play on both screens;
a QTE counts only when both succeed.

**Writing a chapter:** see `js/chapters/test.js`. `L` is the Level toolkit, `G` the game API:
`G.onStart(fn)`, `G.onUpdate((dt, t) => …)`, `G.cutscene(flag, steps)`, `G.bark(speaker, text)`,
`G.hint(text)`, `G.startQTE(flag, opts, onSuccess)`, `G.chapterComplete()`.
