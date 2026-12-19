# Risk of Bonk

A 360° third-person roguelike for the browser, in the spirit of *Risk of Rain 2* crossed with *Megabonk*.
Pure JavaScript + Three.js (vendored, no build step, no install).

Play with **mouse & keyboard**, a **controller** (any standard gamepad) or **touch** (virtual joystick) on phones.

> **Also in this repo:** [*Rauswurf!*](rauswurf/README.md) — a 3D online board game for 2–4 players (the classic
> cross-shaped "roll a 6 to come out, knock the others home" race game) with live lobbies, bots and hot-seat play,
> served at `/rauswurf/`.
>
> **And:** [*Quizmos*](quizmos/README.md) – a space party board game where quizzes replace the mini-games, in the
> browser at `/quizmos/` (online lobbies, bots, German). An earlier Unreal Engine 5 (C++) version is in
> [`quizmos-unreal/`](quizmos-unreal/README.md).

## Running it

Browsers block ES modules from `file://`, so serve the folder with any static server:

```bash
# from the repo root, pick one:
python3 -m http.server 8000
npx serve .
```

Then open <http://localhost:8000>.

**On your phone:** either open `http://<your-PC-LAN-IP>:8000` on the same Wi-Fi, or host it on
GitHub Pages: the included workflow (`.github/workflows/pages.yml`) deploys automatically once you set
**Settings → Pages → Source: GitHub Actions**. Add it to your home screen for fullscreen play.

## Online co-op (2–4 players)

*Online Co-op* on the title screen: **Create a room** with a name and (optionally) a password. Everyone on the co-op
screen sees the open rooms live (🔒 = password, host, players, in progress) and joins from the list or by typing the
room's name + password. Everyone picks a survivor (*Change survivor*) and the host starts the run. Rooms are announced
on a shared Supabase Realtime channel; the password never goes over the wire (the host checks a salted SHA-256 hash)
and only players the host let in take part.

**Co-op leaderboard:** the host puts the team's finished run on an online co-op board (team = the same players; best
run per team, ranked by team kills, filterable by 2 / 3 / 4 players) — *Leaderboard → 👥 Co-op*; the game-over screen
shows the team's rank. **One-time server setup:** run `supabase/coop.sql` in Supabase → SQL Editor (after
`supabase/leaderboard.sql`); until then the tab says it isn't switched on.

- **Harder, but fair:** enemy HP ×(1 + 0.6 per extra player) (×1.6 with 2 players, ×2.2 with 3, ×2.8 with 4), bosses
  and champions another ×n^0.2, +15% enemy damage and +50% bigger hordes per extra player, slightly more elites, a
  higher enemy cap. The adaptive enemy toughness follows the host's own build, as in solo (it used to follow the whole
  team's damage on top of the co-op multiplier, which made 2-player runs far too tanky).
- **The host runs the world** (director, enemies, bosses, portal, stages); enemies go for the nearest living player.
  Everyone else plays their own survivor — weapons, items, procs all work — against the host's enemies.
- **Shared:** every kill gives every player XP and gold (and the kill's on-kill items fire for whoever got it); boss and
  champion loot drops for everyone; the stage clock, waves, champion / overtime announcements and the portal are the
  host's. Anyone can start the portal or charge it by standing in it; the host takes everyone to the next stage.
- **Team gold:** one shared purse — every player sees the same gold, and chests are paid from it. Everyone collects
  their own coin drops; each coin counts 75% for the team and normal enemies drop gold 20% more often (with 2 players
  the purse fills ~1.8× as fast per kill as solo, plus the bigger hordes).
  The purse lives with the host; clients send their running totals of gold gained / spent, so nothing is counted twice.
- **Shared world objects:** a chest one player opens is opened for everyone (prices rise for the team), and healing,
  magnet, combat and boss shrines are used up for everyone. **Pillars** charge in the host's world while *any* player
  stands in the ring — everyone sees the same charge — and when one is full **every player gets the level-up** (the
  golden pillar's legendary choice too). **Moai stay per player:** everyone picks their own.
- A Shrine of Combat spawns its challengers in the shared world and rewards whoever used it; a Shrine of the Boss
  doubles the host's portal bosses.
- **No pauses:** level-ups, chests and the pause menu don't stop the shared world (you can't be hurt while a menu is
  open). If you go down you watch a teammate and come back on the next stage — or a teammate **revives** you: stand at
  your body and **hold E** for 1.5 s (you get up with half HP and 3 s of safety). The run ends when everyone is down.
- **Teammates on the minimap** (and the big map): a dot in their survivor's colour with their initial, a grey ✖ when
  they're down; off-map teammates stick to the edge.
- **Play again together:** after a co-op run the room stays open — the host's **New co-op run** on the game-over
  screen pulls every teammate straight into a fresh run (teammates see "Waiting for the host…"; Main Menu leaves).
  Everyone can **Change survivor** there first (it opens the room's lobby; the host can start from either screen).
- **Menus in co-op:** while a level-up / chest / Moai / pause menu is open your survivor is held exactly where they
  were — speed and bunny-hop momentum included — so you carry on mid-hop, and closing it gives **1.5 s of
  invulnerability** so the crowd that gathered can't land a dozen hits at once.
- The Red Market is closed in co-op; co-op runs can't be resumed and go on the co-op board, not the solo one.
- Networking: Supabase Realtime broadcast channels (`js/core/net.js`, same project as the online leaderboard, no game
  server); the game side is `js/game/coop.js` (host snapshots of all enemies ~8×/s, player states 10×/s, damage
  reports, kills, enemy shots, stage changes).

## Ranked 1v1

**Ranked 1v1** (title screen) puts you against another player online, matched by rating.

- **Matchmaking:** everyone searching announces their rating on one channel; the search window starts at ±300 points
  and widens by 100 every 5 s. The pairing is proposed → accepted → confirmed, so nobody ends up in two matches.
- **Ready check:** once both players are in the match, a card shows both of you — the match only begins when **both
  clicked Ready** (60 s, otherwise it's called off and nothing counts; leaving here costs nothing).
- **Survivor draft:** both get the **same 5 random survivors** and each picks one (20 s, otherwise a random one of the
  five); your picks don't have to match.
- **One shared world:** both players are ported into **the same map (same seed) and play in it together, against each
  other** (the co-op engine in versus mode — the host runs the world). Every player keeps their own gold, XP and items.
  - **Only the killer gets the kill** — and its gold, XP and loot. Steal kills!
  - A **chest, shrine or pillar** one player uses is **gone for the other** — loot them first.
  - Nobody can revive anybody; a dead player **respawns after 6 seconds** where they fell (with full HP).
  - Every item and tome is unlocked for both players in ranked, whatever their save has unlocked. The portal can be
    charged (its boss counts) but not taken — the round always ends at 10:00. More enemies than solo (×1.7).
- **Rounds of 10 minutes, best of 3:** when the shared clock hits 10:00 the player with **more kills wins the point**
  (an exact tie is a coin flip). The point is awarded with an animation — both kill counters roll up, the winner's
  number grows and glows, "+1 POINT" slams in and the point pip pops onto the board. The next round starts in a fresh
  world; the first to 2 points wins the match.
- **Live score tracker** at the top: round, series score (pips), both kill counts with a tug-of-war bar, who leads by
  how much, and the time left (turns red in the last 30 s).
- **Points and ranks:** a win is **+100 points**, a loss **−100** (never below 0). Everyone starts at 0. Every rank is
  **1000 points**: Bronze (0), Silber (1000), Gold (2000), Platin (3000), Diamant (4000), Champion (5000) and the top,
  **Ultimate Bonker** (6000+). Each rank has its own animated emblem from the artist's rank designs (shield, club,
  wings, crown, gems, glints and a light sweep; the name on a curved banner) in `assets/ranks/<rank>.svg`
  (`bronze`, `silver`, `gold`, `platinum`, `diamond`, `champion`, `ultimate`) — standalone SVGs with the banner font
  (a Cinzel subset, SIL OFL) embedded. Replace a file with new art under the same name to change it.
- **Trophies** are the extra reward and never go down: a win gives 25 (+10 for a 2-0, +2 per win in a row up to +10); a
  loss that took a round gives 5.
- **Leaving forfeits** (once the draft has started). If the opponent leaves you win.
- **Server-side results:** both players report the result to Supabase (`supabase/ranked.sql`); points and trophies are
  computed there from the stored ratings once both reports agree (a lone report — the other player left — counts after
  4 minutes; contradicting reports void the match). The **Ranked** tab of the leaderboard shows the ladder.
- Setup: run `supabase/ranked.sql` in Supabase → SQL Editor (after `leaderboard.sql`; re-run it after updates — it
  migrates the old version). Until then ranked matches still play, they just don't count.
- Ranked has its own achievements (matches played, matches won).

## Controls

| Action | Mouse & Keyboard | Controller | Touch |
|---|---|---|---|
| Move / Look | WASD / Mouse (click to lock) | Left / Right stick | Left joystick / drag right side |
| Primary attack | **automatic** (auto-aims at the nearest enemy; hold Left Click to fire at the crosshair) | automatic | automatic |
| Ability 1 | Right click / Q | LT | ⚡ button |
| Ability 2 | Shift | RB | button |
| Ultimate | R | Y / LB | gold button |
| Jump (multi-jump) | Space or mouse wheel up | A | ⤒ |
| Interact | E / F | X | ✋ (appears when near) |
| Items & stats (quick look) | Hold Tab | View/Back | 🎒 |
| Items & Effects screen (pauses) | I, or *Items & Effects* in the pause menu | pause menu | pause menu |
| Your survivor's passive & abilities (keys, cooldowns now) | *Survivor & Abilities* in the pause menu (or the *Survivor* tab) | pause menu | pause menu |
| Pause | Esc / P | Start | ⏸ |
| Full map | M or click the minimap; Esc or M closes it (the run keeps going, no pause menu) | – | tap the minimap |
| Pick level-up | 1 / 2 / 3 or click | D-pad + A | tap |

## How a run works

- **Difficulty:** grows ×1.055 per minute and ×1.3 per cleared stage. On top of that, enemies scale with **you**:
  their health follows your damage per second (your build's expected DPS and what you actually dealt recently),
  their damage follows how much you can take (max HP, armor, shield). More enemies spawn, faster and in bigger groups.
- **Collision:** rocks, pillars, ruin walls, arches and caves have real heights — you can jump over low things and stand on
  rocks, pillars and wall tops; gaps in broken walls are open and nothing blocks you high up in the air.
- **Elites:** rare, bigger (1.5×) and much tougher versions of normal enemies with an affix (Blazing, Glacial, Overloading,
  Vampiric) and a rune floating above their head. About 2.5% of spawns at the start, slowly rising to 12% (more in overtime).
  They give 4× coins/XP, have a **5% chance to drop a random item** (rarity rolled like a small chest, legendary rarest,
  luck helps) and a **1% chance to drop a free chest** of a random tier (doesn't raise chest prices).
- **Stage clock (10 minutes):** a steady stream of enemies that grows every minute, **HUGE waves at 3:00 and 6:00** (for one full minute big groups pour in from all sides, much faster than normal), a **Champion mini-boss at 5:00 and 8:00** (giant, tanky version of the stage's toughest enemy; drops an item). After **10:00 comes OVERTIME**: Overtime Wraiths — spectral cyan voxel ghosts (the Cursed Spirit recoloured), Megabonk-style, that spawn all around you and fly straight at you (through terrain and walls) — plus elite groups. Their strength grows exponentially in three phases: doubling every 30 s for the first minute (×4), then every 12 s until 3:00 (×4096), then every 4 s; waves come every 2.5 s → 1 s → 0.35 s and the ghosts get faster each phase. Only an absurdly strong build survives long — find the portal and leave.
- **Maps:** 520 × 520 m (4× the old area) with terraced plateaus and cliffs (you can't walk up cliffs, so use ramps or jump), caves you walk through (a craggy, mossy rock roof that fades while you're inside, big textured rocks at both mouths; a cave disappears from the map once its chest is looted) and can also climb: hop from the low step rocks outside onto the wall rocks (7 m) and the roof (up to 9.4 m) with double jumps, and ruins in six layouts (arch gate, column circle, broken hall, collapsed tower, stepped altar, statue court) with random broken heights — every ruin is different, and you can climb walls and steps. The Scorched Dunes stay mostly flat.
- **Chests (15-20 per stage):** normal, large (better odds, ~13%), epic (only epic items, ~4%) and legendary (only legendary items, ~1%, with a light beacon). The price starts at 10 coins, rises with every chest you open in the run (10 · (1 + 0.25n + 0.035n²): 10, 13, 16 … 31 after 5, 70 after 10, 200 after 20) and also with the difficulty (× difficulty^0.45, like gold drops), so late-game gold can't buy hundreds of chests. Large/epic/legendary cost 2×/4×/8×. Chests are wooden treasure chests with a rounded lid, pixel-art planks, riveted metal bands and a lock (iron on normal, gold on large, silver + a floating gem on epic, gold + gem on legendary) and glow softly on the ground in their rarity colour like dropped items (the GodotLootVFX ring and flare; epic/legendary add a pillar, sparkles and a sky beam). The glow fades when a chest is opened.
- **Shrines:** Healing (1-2, heals 50% HP), Combat (1-3, summons challengers and pays out an item), Mountain/Boss (1-3, doubles → quadruples → octuples the portal boss, each boss drops loot — and the 5:00 / 8:00 Champion events bring one champion per boss too).
- **Charge pillars (11-15, replace the old Wisdom shrines):** no button needed: step into its ring and it starts charging by itself (waking it draws a pack of enemies). It fills in 5 s while you stand in it (the glowing disc grows from the middle), but **leaving the ring resets it to 0** — you have to charge it the whole way again. The pillar sits cleanly on the terrain and its ring follows the ground. Fully charged it grants a free **level-up choice** (tome or weapon). Each pillar has a **2% chance to be golden** (gold stone, gold crystal and a tall gold beam): its level-up choice offers **only Legendary** upgrades.
- **Moai statues (3-7):** pick 1 of 3 random items; only about **1 in 4** Moai also offers the red **Devil's Trademark** (a special currency, shown next to your coins).
- **Red portal & the Red Market:** while you hold a Devil's Trademark, a **red portal rises out of the ground** next to the stage portal as soon as the stage portal is charged (boss dead). Stepping through it **spends one Trademark** (−1, shown above you) and takes you to **the Red Market** instead of straight to the next stage. There **time stands still and nothing spawns**. The wares float above their pedestals as icons in their rarity colour: walk up to one and its card shows name, rarity, price and description (Mythics: upside and downside) — press **E** to buy it on the spot. **10 items** (buy up to **5**) and **5 Mythic items** (buy up to **2**), priced like chests at your current stage (common 1.5×, rare 2.6×, epic 4.5×, legendary 8×, mythic 6× a normal chest); the merchant's window shows the same offer as a list. Walk through the market's portal to continue to the actual next stage.
- **Bunny hopping (Source-style):** jump with **Space or mouse wheel up**. Jump again right as you land (within ~0.12 s, or press up to 0.16 s before touching down — spamming the wheel works) and you skip ground friction: you keep all your speed and each perfect hop adds +8% of your run speed. In the air, **strafe** (hold A or D and turn the mouse the same way) to accelerate further, like in Counter-Strike; holding W still steers gently. Up to 3× your run speed (shown bottom right). Land and stay on the ground and you drop back to normal speed. Wheel presses never use up your double jumps.
- **Magnet statues (0-3):** activate one and every coin and XP orb on the whole map flies to you (all of it arrives within ~1.5 s), and new drops keep coming for 20 seconds.
- **Power-ups (very rare enemy drops: 0.08% Magnet / 0.05% Time Warp per kill, elites ×3, mini-bosses 30%, bosses always):** **Magnet** — 15 s of pulling all gold and XP from the entire map (everything on the map starts flying at you the moment you pick it up and arrives within ~1.5 s);
  **Time Warp** — 15 s of slow motion for enemies, their shots and their attacks (35% speed). The stage clock, spawns, you and your
  burns/poisons keep running at full speed. Active power-ups show as chips with a countdown under the objective.
  **Item Magnet** (extremely rare: 0.01% per kill, elites ×3, bosses 2%) — lies on the ground in a cycling rainbow
  (halo, two rings, a light beam, sparkles) and for 20 s pulls **every item lying on the map** to you (solo and co-op).
- **Minimap loot:** items lying on the ground show on the minimap and the big map as diamonds in their rarity colour,
  power-ups as dots (the Item Magnet in rainbow).
- **Level up:** a full-screen card pick: rotating light rays and animated golden rune pillars around a LEVEL UP! title with your level medallion (plus how many level-ups are still waiting, and a GOLDEN PILLAR note for legendary-only picks). Three tall cards fly in one after another: type ribbon (Tome / Weapon / New Weapon), rarity, the icon in a glowing medallion (spinning rays from Epic up), name, a level badge (Lv 3 → 4, or the free slot a new one takes) and the effect; Legendary cards get a shimmering animated border and drifting sparks. Below, YOUR BUILD shows every weapon and tome with its level — hovering a card lights up the slot it would upgrade. Keys 1-3, click or tap.
- **Minimap:** top right, square (220 px, ~240 m across), rotates with your camera and shows the portal (and the red portal), all chests by tier, shrines, pillars, Moai, jump pads and caves (no enemies). Click it or press **M** for the full map. Under it, the **last 8 items you picked up** (newest first, stack counts, the newest pops in); every item is listed in the pause menu.

- **Stages:** Verdant Meadows → Scorched Dunes → Frostfang Peaks → Fungal Hollow → Molten Caldera → Void Sanctum → **Celestial Throne** (final). Each stage has its own terrain, palette, hazards (water / toxic sludge / lava / void / starlight) and enemy roster.
- **Final boss:** on the Celestial Throne the *Apex Sovereign* descends after a few seconds. Its health and damage are re-scaled to your current power (DPS estimate × ~110 s, heavy hits ≈ 12% of your effective HP), it enrages at 50% and enters a *Final Form* at 25%. Beat it and you can **end the run** (victory) or **continue the run** into a harder loop for as long as you survive.
- **Leaderboard** (main menu): a **🌍 Global** tab with every player's best run (see *Online leaderboard* below) and a **This device** tab with the 25 best runs on this device, both filterable by survivor. A run is recorded when it ends
  (death, victory, or abandoning it after at least 20 s). **Runs are ranked by kills** — the more enemies you kill, the
  higher you place. Ties are broken by a score (1000 per stage cleared + 5000 for beating the final boss + kills + 20 per
  level + 15 per minute). A kill counter sits under your coins during a run, and the game-over screen tells you when you made the board.
- **Saving runs:** your run is checkpointed at every stage start, every 3 s, on *Save & Quit* (pause menu) and when you hide, reload or close the tab (so even a browser crash loses at most a few seconds). *Continue Run* on the title screen puts you back exactly where you stopped: the **same map** (rebuilt from its saved seed), the **stage clock and wave schedule** (quitting at 9:50 resumes at 9:50 — no resetting the timer), the portal / boss state (a boss fight in progress restarts with the bosses at full HP), every opened chest and used shrine / pillar / Moai, pillar charge, dropped chests, your HP and position — plus character, level, items, tomes, weapon levels, coins and run time. Quitting inside the Red Market brings you back to it with the same offer. Dying, abandoning or ending the run clears the save.
- **Resuming with Escape** needs no extra click: browsers don't let Escape re-capture the mouse, so the camera follows
  the mouse anyway (cursor hidden) and the first key you press (moving, jumping, …) captures it again.
- **Pause menu:** a live 3D portrait of your survivor in its current skin (drag to turn), the run at a glance (stage, run
  time, difficulty, kills, DPS), a **Top impact** tracker with the 4 items that dealt the most damage this run (share
  of all your damage, total, DPS over the last ~10 s, kills; items without damage fill up the rest as *utility*), your
  **4 weapon slots** with the same numbers plus their upgrades (damage, fire rate, size, projectiles, crit), and all
  stats. Damage is credited to whatever started it — a weapon, an item proc, an ability or the passive — including
  delayed hits, projectiles, ground zones and burn / poison (`curSrc` / `withSrc` in `js/game/combat.js`); the numbers
  are saved with the run.
- **Give Up:** the pause menu's *☠ Give Up* button (click twice) ends the run with your death — game-over screen, the
  run goes on the leaderboard like any other death. *Abandon Run* just quits without recording it.
- **Enemy limit:** up to 650 living enemies (320 on Low quality, +250/+120 in overtime); huge waves roughly double the normal crowd instead of filling the limit. Bosses and champions that end up more than 55 m away blink back next to you after 3 s. Only enemies within 90 m count
  towards the spawn targets, and enemies stuck more than 85 m away for 5 s are pulled back to a spawn point near you
  (bosses and mini-bosses stay put), so enemies stuck somewhere on the map can never stop the spawns.
- **Coins & chests:** enemies always drop XP, but **coins only about 30% of the time** (co-op: 36%; elites, mini-bosses and bosses always drop them). Elites rarely drop more: an item 1.5% of the time and a free chest only 0.4%. Healing hearts drop from 0.8% of kills (elites 8%). A good stage 1 earns roughly enough for 12-15 chests, so you can't open everything without the Tome of Greed or gold items. Opening a chest freezes the game and spins a CS:GO-style item roulette that lands on your prize (skip with E / Space / A / tap).
  - Small chest: Common 70% · Rare 23% · Epic 6% · Legendary 1%
  - Large chest: Common 15% · Rare 55% · Epic 24% · Legendary 6%
  - Boss drop: Rare 55% · Epic 33% · Legendary 12%
  - *Luck* shifts the odds toward higher rarities.
- **Level-ups:** Megabonk-style. Pick 1 of 3 cards. Each level-up randomly offers **only tomes**, **only weapons**, or **a mix of both**.
  Every card is rolled at a rarity (Common ×1, Rare ×1.6, Epic ×2.4, Legendary ×4) that scales how much it gives; luck improves the odds.
  - **Tomes** — pick up to **4 different tomes** per run; each levels up to **Lv 99** (every pick is +1 level). The 17 tomes:
    Power (damage), Precision (crit chance; above 100% turns into crit damage), Evasion (dodge, diminishing returns — maxes out at **97%**), Defense (armor),
    Greed (gold), Multishot (extra primary projectiles; fractions are a chance for one more), Fury (attack speed), the Skies (jumps),
    Fortune (luck: chests, Moai, items and tome/weapon roll rarity), Wisdom (XP), Blood (life steal, max **30%** from the tome; items add on top), the Aegis (shield),
    the Giant (size), Attraction (pickup range), Vitality (max HP), Agility (move speed; counts half past +100%) and — unlocked by the achievement *Champion Slayer* (defeat 5 Champions) — the **Tome of Chaos**: +7% / 11.2% / 16.8% / 28% chaos per pick (common → legendary), no cap, with diminishing returns (each pick adds a bit less: ~5 picks ≈ +40% difficulty, ~10 picks ≈ +60%), so it gets clearly harder without becoming hopeless. Difficulty makes enemies stronger **and** more numerous (more kills, XP and gold, but much more danger); the HUD stats show your total.
    **No stat has a hard cap:** crit above 100% becomes crit damage (also per weapon), multishot past 16 shots and
    Orbiting Blades / Frost Shards past their visual limit turn the extra count into damage, and life steal, jumps,
    size, luck and projectiles grow without limit. Common roll per pick: +8% damage, +3.5% crit, +5% evasion, +5 armor,
    +10% gold, +0.15 projectiles, +6.5% attack speed, +0.2 jumps, +0.07 luck, +8% XP, +0.6% life steal, +4% shield,
    +5% size, +0.6 m pickup range, +8% max HP, +4% move speed (rare ×1.6, epic ×2.4, legendary ×4).
  - **Weapons** — you carry up to **4 weapons**. Slot 1 is always your survivor's **main weapon** (their primary attack,
    e.g. Kestrel's bow); the other **3 slots** are filled by picking new weapons from level-ups. Every weapon fires on its own
    and levels up to **Lv 50** (a pick improves one stat: damage, fire rate, size, crit chance or projectiles; every 10th
    level adds +10% damage). Abilities (Ability 1 / 2 / Ultimate) don't level. The 12 pick-up weapons:
    Orbiting Blades, Burning Aura, Thunder Staff, Fire Staff, Frost Shards, Throwing Axe, Earth Spikes, Poison Flask,
    Prism Laser, Dragon Breath, Starfall Rod and Revolver (`js/data/weapons.js`).
  - The weapon bar (gold) and tome bar (blue) sit above the ability buttons; *Tab* (or the bag button) lists everything.
  - Tome data and weapon level stats live in `js/data/tomes.js`, the weapons themselves in `js/data/weapons.js`.
- **Portal & boss:** find the portal (marker on screen), interact to summon the stage boss. Stand in the ring to charge the portal, kill the boss, then enter the portal. The portal is a stone arch of cut, rock-textured blocks with a keystone on a stepped dais; its core is an animated swirling vortex (shader) that glows pink while idle, gold while charging and cyan when ready, and lights up its surroundings in the same colour.
- **Scaling:** difficulty = `1.06^minutes × 1.5^stagesCleared × chaos` where chaos = `1 + 0.75·ln(1 + Tome of Chaos %)` (diminishing: ~5 picks ≈ ×1.4, never hopeless) — **every stage is much harder than the last**, even for a great item / weapon combo. Enemy HP, damage, spawn rate, coin/XP drops and chest prices all scale off it; more difficulty also means **more enemies** (the spawn targets and wave sizes grow with it). Your build nudges enemies (HP × `(DPS/150)^k` with k = 0.45 on stage 1, **+0.06 per cleared stage** up to 0.75; damage × `(effective HP/250)^j` with j = 0.4, **+0.04 per stage** up to 0.6) — so later stages follow a snowballing build closely. Each cleared stage also brings **+14 enemies to the spawn target**, **+2% elite chance** (higher elite cap) and **+6% enemy speed** (up to +30%). With the same strong build, a basic enemy on stage 5 takes ~2× as long to kill and hits ~2× as hard as before this change; stage 1 is unchanged. The first 6 minutes of a run hit softer (45% → 100% enemy damage) and the first huge wave is a lighter warning shot. **Overtime keeps the old brutal curve** on top of its exponential phases. Elites (Blazing, Glacial, Overloading, Vampiric) show up as it rises.
- **Balance testing:** the numbers were tuned with a bot that plays full runs (kites, opens chests, uses Moai and pillars, picks upgrades, fights the boss and takes the portal) — about 190 simulated runs across 6 rounds (final round: ~25% of runs reach stage 2+, deep runs to stage 3-4, and the occasional full win with a strong build). Goal: dying in the first stages is normal, a good build clears several stages, and only strong combos go all the way.

## Online leaderboard

On the first start the game asks for a **username** (3–16 characters, unique, case-insensitive); you can change it any
time from the title screen ("Playing as …") or the leaderboard. Every finished run is sent to the global board, which
shows **each player's best run, ranked by kills**. Runs finished offline are queued in the save and uploaded on the
next start; the game-over screen shows your global rank.

GitHub Pages can't store data, so the board lives in a free **Supabase** project (PostgreSQL). One-time setup (~5 min):

1. Create a free account and a new project at <https://supabase.com> (any name/region; note the database password somewhere).
2. In the project open **SQL Editor → New query**, paste the whole of [`supabase/leaderboard.sql`](supabase/leaderboard.sql) and press **Run**.
3. Open **Project Settings → Data API** and copy the **Project URL**, then **Project Settings → API Keys** and copy the
   **public** key (`anon` / `publishable` — *never* the `service_role` / secret key).
4. Put both into [`js/config/online.js`](js/config/online.js) (`url` and `key`), commit and push. Done.

Without that config the game works as before (local board only; the Global tab says it isn't set up).

**Security:** the public key can't read or change the tables directly (row level security, no policies). It can only
call four database functions: register a name, rename yourself, submit a run, read the board. Each player gets a
secret token (stored in their browser) so nobody can post under someone else's name. There is no limit on kills
or kills per second; the database only rejects broken values (negative numbers etc.) and throttles spam (one run per 15 s per player,
30 new names per minute). Like any browser game without a server-side simulation, a determined cheater could still
fake a *plausible* run; you can delete runs or players any time in Supabase → **Table Editor** (`runs`, `players`).
Free Supabase projects pause after a week without any traffic — resume it in the dashboard if that happens.

## Look & feel

- **Graphics:** procedurally generated textures (unique skins for every enemy and boss, detail textures for every stage's ground), PBR materials, ACES tone mapping, gradient sky with a sun, smooth terrain with colour variation, wind-swaying grass and trees, animated water and glowing lava, bloom on glowing parts, soft contact shadows. *Graphics quality* in Settings switches phones to a lighter renderer (no bloom, Lambert shading).
- **Physics & juice:** enemies and bosses have rigged limbs with walk cycles, arm swings, wing flaps, tail sways and attack poses; slimes squash on landing and wobble like jelly, enemies flinch and squish when hit, waddle while walking, and flyers bank into turns. Dead enemies get flung, tumble and bounce. Debris, coins and items bounce on the terrain. The player squashes and stretches, leans into movement and gets a FOV kick on dashes. Chest lids spring open, big hits briefly freeze the game (hit-stop), and the camera pulls in when trees block the view.

## Music

Tracks live in `assets/music/` and are streamed (they start instantly, even large files). All lists are in `js/core/music.js`:

| When | Folder | List |
|---|---|---|
| Title & character select | `assets/music/main-menu/` | `MENU_TRACKS` |
| Stages 1–6 (random, never the same twice in a row) | `assets/music/` | `STAGE_TRACKS` |
| A portal boss is summoned (random, never the same twice in a row) | `assets/music/bosses/` | `BOSS_TRACKS` |
| Final stage / Apex Sovereign | `assets/music/final/` | `FINAL_TRACKS` |

When every portal boss is dead, the stage song fades back in where it left off. Browsers only allow sound after the first click/tap/key,
so the menu song starts on your first input. Music volume has its own slider in Settings and is quieter while paused.

To add a track: upload it to the right folder and add its path to the matching list in `js/core/music.js`.

## Character models (BossKit 2.0)

In the game all 17 survivors now use the **BossKit 2.0** models (`js/game/bosskit.js`, `B['c_'+id]`), built in code — nothing
to download: every survivor holds their own weapon, has idle / run / attack / ultimate / emote clips and **5 skins** each
(see *Skins* below). Attacks and the ultimate play on the upper body, so the legs keep running; the emote is full body.
The survivor's own clip effects only fire for the ultimate and the emote (not on every shot). The Blender survivors below
stay in the repo as the fallback.

### Blender survivors (fallback)

All 17 survivors were also **modelled for this game in Blender, in one consistent style** —
`tools/blender/survivors.py` builds every one of them from scratch with `bpy`
(`blender --background --python tools/blender/survivors.py -- assets/models/game/chars [id …]`):

- **Same rig and proportions for everyone** (18 bones; builds: normal, slim, heavy and small), low-poly faceted parts in each
  survivor's colours, rigidly skinned to their bones.
- **Each survivor holds the weapon they fight with**, modelled in their hands:

| Survivor | Look | Weapon in hand | Attack animation |
|---|---|---|---|
| Vanguard | blue armour, visor helmet | twin blaster pistols | pistols (left / right recoil) |
| Bonker | brute, open vest, bandana | spiked club | overhead swing |
| Pyra | red robe, witch hat, cape | fire staff (claw + flame orb) | cast |
| Glacia | ice hood + crystal tiara, ice shoulders | crystal ice staff | cast |
| Kestrel | ranger hood, cape, quiver | longbow with a nocked arrow | draw & release |
| Tinker | goblin, goggles cap, overalls, tank pack | grenade launcher | shot recoil |
| Kaze | gi, headband, topknot | steel knuckle gauntlets | palm strike |
| Morrow | skull face in a dark hood, cape | skull staff | cast |
| Bulwark | heavy armour, helmet, ammo pack | six-barrel minigun | rapid rattle |
| Nyx | hood, face mask, glowing eyes | twin daggers | overhand throw |
| Sol | gold plate, winged helm, tabard, cape | war hammer + round shield | overhead swing |
| Rook | boonie hat, goggles, tactical vest, backpack | suppressed scoped rifle | rifle recoil |
| Vex | plague-doctor beak mask, long coat | toxic flask | throw |
| Echo | hood, halo of glowing beads | hourglass staff | cast |
| Grizzle | bear hood, fur cape | hunting spear | thrust |
| Spark | spiky storm hair, headphones, coil pack | lightning rod | cast |
| Mimic | top hat, monocle, suit | gold coin | flick / throw |

- **Six clips each**: idle (breathing, looking around), run, jump, fall, land and the weapon's attack (above).
- **"Muzzle" points** on every weapon tip: shots, arrows, fireballs and knives now leave the actual 3D weapon.
- Skins (costumes) are far more than a recolour: see *Skins* below. Each skin also has its own emote clip in the GLB (`emote_wave`, `emote_taunt`, `emote_frost`, `emote_power`, `emote_vanish`, `emote_victory`).
- Models are downloaded when you pick that survivor (`assets/models/game/chars/<id>.glb`, ~350-450 KB each).
- To change a survivor's look, edit their entry in `SPECS` at the top of `tools/blender/survivors.py` and rebuild.

### Weapons and projectiles (made in Blender)

`tools/blender/weapons.py` builds one library, `assets/models/game/weapons.glb`, with every projectile and weapon effect as a 3D
model: blaster bolt, tracer round, fireball (flames streaming back), ice shard cluster, arrow, crossbow bolt, grenade,
wind crescent, soul skull, throwing knife, judgment hammer, toxic flask, clock gear, spear, gold coin, spiked club,
orbiting curved blade, throwing axe and earth spike.

- Projectiles fly as these models, pointing along their flight path; knives, axes, coins, flasks, grenades and gears tumble or spin.
- Gun shots (Vanguard, Bulwark, Rook, the Repeater Crossbow, Tinker's turrets) fire a visible 3D round — blaster bolt, tracer
  round or crossbow bolt — with a muzzle flash, instead of only a thin laser line; Spark's lightning and the Prism Laser stay beams.
- Melee swings (Bonker, Kaze, Sol) draw a glowing, slightly tilted crescent across the area they hit.
- Orbiting Blades are curved swords circling you; Earth Spikes burst out of the ground; the Starfall Rod drops glowing falling stars onto crowds.

### Stage enemies (BossKit 2.0)

Every stage has **6 enemies, each with its own elite form** (`B['e_'+stage+'_'+id]` with `elite` and the elite's affix:
gear, crown, affix ring and aura), plus **The Deathbringer** as the overtime enemy. Enemy ids from older saves were kept
(achievements and unlocks stay the same); the 9 new enemies have no kill achievements.

| Stage | Enemies (elite form) |
|---|---|
| 1 Meadows | Goblin Scrapper (Goblin-Kriegsboss), Thornling (Dornenältester), Bouncy Slime (Gelee-Monarch), Meadow Wasp (Wespenkönigin), Pollen Wisp (Blüten-Irrlicht), Mossback (Moospanzer-Ältester) |
| 2 Dunes | Bone Warrior (Grabchampion), Scarab (Goldskarabäus), Dune Ram (Sturmwidder), Sand Wurm (Dünen-Leviathan), Cactus Spitter (Saguaro-Koloss), Mummy Archer (Auge des Pharao) |
| 3 Peaks | Frost Imp (Raureif-Teufel), Yeti (Yeti-Häuptling), Ice Lurker (Gletscherhai), Snowball Slime (Lawinenschleim), Frost Skeleton (Frostritter), Frost Wisp (Blizzard-Auge) |
| 4 Hollow | Sporeling (Sporen-Schamane), Glow Beetle (Laternenkäfer), Cave Bat (Vampirfürst), Shroom Shaman (Myzel-Prophet), Cave Spider (Brutmutter), Toxic Slime (Schlamm-Koloss) |
| 5 Caldera | Fire Imp (Höllenfeuer-Imp), Magma Hound (Inferno-Hund), Obsidian Brute (Obsidian-Koloss), Ember Wisp (Sonnen-Irrlicht), Lava Wurm (Magma-Leviathan), Ash Salamander (Glutdrache) |
| 6 Void | Void Reaver (Leeren-Henker), Null Shade (Abgrundschatten), Eye Stalker (Gazer-Primus), Void Bomber (Leerensprenger), Shadow Skeleton (Schattenpaladin), Rift Crawler (Riss-Matriarchin) |
| 7 Throne | Seraph Sentinel (Archont), Star Wisp (Nova-Irrlicht), Astral Lion (Sternbild-Löwe), Halo Drone (Halo-Wächter), Crystal Golem (Prisma-Koloss), Comet Serpent (Sternenfall-Wyrm) |

- Cheap to draw: each enemy type (and each elite / affix variant) is baked once into a single skinned mesh with vertex
  colours (≤ 3 materials, ~3.4k triangles on average); every enemy on the map is a clone of it. Templates are built while
  the stage loads and in idle time. Far-away enemies animate every 2nd / 4th frame.
- The Deathbringer keeps its full detail (it's alone and should look menacing).

### Enemies and bosses (made in Blender, fallback)

`tools/blender/enemies.py` builds **every enemy, the Overtime Wraith, all stage bosses and the Apex Sovereign** in one style
(`assets/models/game/enemies/<id>.glb`), from nine body plans with their own rigs and animations:

| Body plan | Enemies |
|---|---|
| Biped | Goblin Archer (bow), Ice / Fire Imp, Shroom Shaman (staff), Sporeling, Bone / Frost / Shadow Skeleton (sword + shield), Void Reaver (arm blades), Yeti, Stone Golem, Obsidian Brute, Cactus Spitter, Pumpkin Creeper |
| Quadruped | Dune Ram, Magma Hound |
| Insect | Scarab, Glow Beetle |
| Slime | Bouncy Slime, Snowball Slime |
| Floating orb | Lesser / Frost / Ember Wisp, Eye Stalker, Void Bomber, Storm Cloud |
| Bat / fish / worm | Cave Bat; Reef, Cave and Ice Lurker; Sand Wurm |
| Ghost | Cursed Spirit, Null Shade, Overtime Wraith (scythe) |
| Bosses | (models kept in the files; in the game the bosses now use the BossKit models below) Blackhorn (minotaur with a great axe), Cragmaw (giant rock scorpion), Ravenhide (werewolf), King Slime (crowned), Gorehorn (winged demon), Void Herald, Apex Sovereign (winged king) |

- Clips: idle, walk, run, attack and death for everyone; bosses also roar, crouch, leap (slam) and spin. The game picks
  the clip from what the enemy is doing (wind-up → attack, boss patterns → leap / attack / run / spin / roar).
- Cheap to draw: a vertex-coloured body plus one shared glowing material (≤ 2 draw calls per enemy), off-screen
  enemies are culled, only bosses cast shadows. 300 animated enemies run at ~3.6 ms per game update in the test.

### Animated world props (made in Blender)

`tools/blender/props.py` builds the stage portal, charge pillars, the healing / combat / mountain shrines, the Moai, the magnet
statue and jump pads (`assets/models/game/props/*.glb`), each with a looping animation played in the game:

- **Portal:** stepped octagonal dais, an arch of cut stone blocks with glowing rune grooves and a pulsing keystone gem;
  six rune stones float around it on a slowly turning ring (faster while charging) and light up one by one as it charges.
  The swirling vortex core, glowing trim and light sit in its centre (pink idle, gold charging, cyan ready; blood red for the red portal).
- **Charge pillar:** obelisk with glowing carved runes; the crystal on top spins and bobs inside two orbiting light rings
  (spins faster while charging; gold on a golden pillar).
- **Shrines:** a fountain with glowing water and a floating heart (healing), two floating crossed swords over a pedestal
  (combat), a horned skull over a dark altar with orbiting stones (mountain). **Moai** with glowing eyes and its floating gift,
  **magnet statue** with a spinning horseshoe magnet and circling sparks, **jump pads** with rising rings.
- The stone parts get the stage's rock texture in the game.

The character select screen never shows a placeholder block figure: while a survivor's model is still downloading a small
spinning ring in their colour stands in, and every survivor model is fetched in the background right after start-up.

All Blender models (survivors, weapons, enemies, props) are smooth shaded: rounder cylinders and spheres, softly bevelled
blocks and welded rings, with only edges sharper than ~40–50° kept crisp (cut stone, crystal facets, armour plates).

### Environment, sky and item beams (made in Blender)

`tools/blender/env.py` builds the world dressing (`assets/models/game/env/`):

- **Rocks and stone** (`env.glb`): boulders, mossy rocks, snow-capped rocks, rock clusters, half-buried stone slabs,
  pebbles, stacked cliff rocks, banded sandstone hoodoos, basalt columns, magma rocks with glowing cracks, obsidian
  shards, light / void / ice crystal clusters and floating islands with grassy tops and dangling roots. Rocks are chopped
  noise spheres (flat cut faces, smooth elsewhere) and get the stage's rock texture as a detail layer in the game.
- **Plants and ground cover** (`env.glb`): grass tufts, flower patches in three colour sets, ferns, bushes (one in bloom),
  reeds with cattails (they only grow along the water's edge), toadstools, giant glowing mushrooms, glow-cap clusters,
  saguaro / barrel / prickly-pear cacti, dead shrubs, a half-buried ribcage with a horned skull, void tendrils, star lilies
  and moss patches. Leaves and grass sway in the wind.
- **Sky** (`sky.glb`): a sun with a soft halo and slowly turning rays, a cratered moon with its glow, a twinkling star
  field, puffy clouds drifting around the horizon and a ringed planet. Each stage picks what hangs in its sky
  (`skyfx` in `js/data/stages.js`): sunny meadows and dunes with clouds, the peaks under a pale sun and lots of clouds,
  the hollow under a violet moon and stars, a red ember sun behind smoke over the caldera, the void with its moon,
  stars and planet, the throne under a small sun, stars and the planet, and a red moon over the Red Market.
- **Item beams** (`lootbeam.glb`): every dropped item stands in a column of light in its rarity colour that flows upward;
  the rarer the item, the taller the beam (common ~3.5 m up to legendary 18 m), from rare up with a rotating rune circle
  on the ground and from epic up with two spiral ribbons winding up the beam.

Everything is vertex coloured, mostly neutral so each stage tints it, and drawn with GPU instancing in map sections like
the nature pack (`js/game/envmodels.js`, `buildModelDecor` in `js/game/world.js`). Which models a stage uses is in its
`decor` list (`models: ['B_…']`); without the files the stage falls back to its procedural decoration.

## Sound effects

35 sound effects picked from the uploaded **400 Sounds Pack** and **96 Extra SFX** (raw packs in `assets/music/Sound effects/`)
were trimmed, levelled and converted to small MP3s in `assets/sfx/` (~400 KB in total). Shots, sword swings, hits, crits,
explosions, coins, XP pops, item pickups, weapon upgrades, legendary fanfare, level-up, chest, hurt, dash, jump, freeze,
boss sting, portal, roulette ticks, UI clicks, achievement chime and the death jingle all use them; a few sounds without a
fitting sample (laser, zap) keep the built-in synth. Several hits/swings have variants and a slight random pitch so they
don't repeat. Which file plays for which sound is the `SAMPLES` table in `js/core/audio.js`.

## Weapon sprites, spell runes and loot glow

- **Weapon sprites** (`fantasy_weapons_pack1_noglow.png` / `fantasy_epicweapons_pack1_nobg.png`, cut into
  `assets/textures/weapons/`): the 12 pick-up weapons (glowing "epic" versions), several survivors' main weapons
  (Bonker's club, Kestrel's bow, Kaze's gauntlet, Nyx's dagger, Sol's hammer & shield, Grizzle's spear, Rook's crossbow)
  and 20 weapon-type items (Godslayer Blade, Reaper's Edge, Aegis, …). The Revolver is now a *Repeater Crossbow*.
- **Spell runes** (*Spells effect of separation and decoration 4*, 54 animations copied to `assets/textures/glyphs/`):
  animated rune pillars rise around you on level-up (gold) and when you use your Ultimate (your survivor's colour),
  a red ring marks every boss spawn, each shrine has a floating rune in its colour (hidden once used), and four runes
  stand around the portal: pink while idle, gold while charging, green when ready. (`js/game/glyphs.js`)
- **Loot glow** (*GodotLootVFX* by BinbunVFX): its Godot shaders (glow tube, ground flare, glow core, star particles)
  are ported to three.js in `js/game/lootfx.js`. Every item lying on the ground shows its pixel icon floating in a
  rarity-coloured glow: common = 1 ring/pillar, rare = 2 rings + 2 pillars, epic = + floating sparkles,
  legendary = gold with twice the sparkles. Non-common items also keep a tall beam so you can spot them from afar.

## Icons

All item, ability, upgrade, achievement, minimap and menu icons are 16×16 pixel art from the **Raven Fantasy icon pack**
(`assets/textures/raven-fantasy/faN.png`), scaled up crisply. Every one of the 209 items has its own icon; achievements get an
icon from what they track (kills, bosses, chests, stages…). The mapping lives in `js/data/icons.js` — change a number there to
swap an icon (the numbers are the file names).

## 3D models (asset packs)

Trees (broadleaf, pines, dead and twisted trees), the cave rocks and the giant shelf mushrooms come from the
**Stylized Nature MegaKit by Quaternius** (CC0, `assets/packs/stylized-nature/`); everything else on the ground is the
Blender environment set above.
The game loads optimised copies from `assets/packs/stylized-nature/web/` (textures downscaled to 512px)
while the loading screen is shown; the original upload stays untouched next to it.

- Every stage maps its own trees: Meadows gets broadleaf trees, Dunes bleached dead trees, Peaks pines, Hollow giant shelf mushrooms and twisted trees, Caldera charred dead trees, Void and the Throne tinted twisted trees.
- Models are drawn with GPU instancing and bucketed into map sections: trees and rocks in sections beyond the fog, and small ground cover more than ~55 m away, aren't drawn at all. Phones use fewer variants and about half as many models.
- If a model fails to load, the stage falls back to the built-in procedural decoration.
- Which models a stage uses lives in the `decor` lists in `js/data/stages.js` (`models: [...]`); the loading and material set-up is in `js/game/assets.js`.

### Boss models (BossKit)

The stage bosses, the Apex Sovereign and the champion mini-bosses are built procedurally in three.js by
`js/game/bosskit.js` (ported from the "Roguelike Boss Assets" design canvas): rigged models with canvas-generated
bark / scale / rock / fur / crack textures, glowing parts and pose-function animation clips (idle, walk, attack,
special, death; the Apex Sovereign also has its "final form" clip). Each clip fires its own effects at the right moment
(shockwaves, bursts, roars, camera shake), drawn with the game's effects.

| Stage | Boss (id kept for saves) | Look | Champion mini-boss (5:00 / 8:00) |
|---|---|---|---|
| 1 Meadows | **Bramblehorn**, the Ancient Grove Stag (`stone_colossus`) | mossy stag with a blossoming antler crown | **Briar Tusk**, a thorn boar |
| 2 Dunes | **Sahrak**, the Sun Scarab (`scorpion_king`) | gold-plated scarab with a floating sun disc | **Dune Reaper**, a sand mantis |
| 3 Peaks | **Hrimgar**, the Frost Giant (`frost_titan`) | frost giant with an ice-crystal club | **Rimefang**, a frost wolf |
| 4 Hollow | **Mycelia**, Bloom of the Hollow (`spore_mother`) | floating mushroom jellyfish with twelve tentacles | **Glowcap Brute**, a mushroom brute |
| 5 Caldera | **Ignivar**, the Magma Wyrm (`inferno_drake`) | magma worm rising from a lava pool | **Cinder Golem**, a slag golem |
| 6 Void | **The Hollow Choir**, Voices of Nothing (`void_herald`) | four-armed void being with circling porcelain masks | **Null Warden**, a floating armour with an eye |
| 7 Throne | **Apex Sovereign**, The Last Risk | four-winged celestial king with a star cloak, crown, halo and star blade | — |

- Boss attacks pick the clip: slams and roars play the special attack, swipes and spins the attack clip, charges the
  walk at double speed; the hit lands on the clip's own impact moment. The Apex Sovereign plays its final-form clip
  when it becomes enraged.
- Champions keep the stats of the stage's toughest enemy (scaled up as a champion) but use their stage's mini-boss
  model and name (`champion` in `js/data/stages.js`).
- A boss takes 30–260 ms to build, so the stage's boss and champion are built in idle time when the stage loads
  (and a spare is kept ready): spawning them never stutters.

Animated models load in the background when a stage starts; if one isn't ready when the enemy spawns, it shows the
old procedural model for a moment and swaps in the real one as soon as it has loaded.

**Endgame performance:** late runs fire thousands of projectiles at once, so everything that can exist in large numbers
is drawn instanced (one draw call per kind instead of one per object):

- Projectiles, shot tracers and weapon props (`js/game/instbatch.js`, `drawBatched` in `js/game/combat.js`): one
  instanced mesh per model part, rebuilt each frame from only the copies the camera can see. Past ~16 m (closer when
  the screen is crowded) they use low-detail models (`assets/models/game/weapons_lod.glb`, `weapons.py --lod`, about a
  fifth of the triangles).
- Shockwave rings, ground telegraphs, beams and every zone (poison pools, burning ground, storms, orbital strikes) are instanced
  layers with a colour and an opacity per instance (`fxLayer` in `js/game/fx.js`), each with a cap.
- **Damage numbers stack:** hits on the same enemy within half a second add up in one number that grows, pops and
  follows the enemy (red once a crit is in it), instead of a new number per hit.
- **Ground zones** you create have their area bonus capped at ×2 and big ones are drawn fainter. The Tempest Core
  keeps at most 3 small, faint storms (a proc near a running storm extends it) — it used to stack dozens of huge dark
  blue discs under you late in a run.
- Projectile trails thin out the more projectiles there are; damage numbers (DOM) are limited per frame; particles
  reuse slots and colours instead of shifting arrays and allocating.
- **Projectile bundles:** past 700 player projectiles in the air, shots of the same kind are bundled: several shots
  become one bigger shot that carries their summed damage (up to 8 per bundle, more the fuller the air is; procs and
  explosion radius grow a little with it). No damage is lost — it lands instead of burning out.
- Budget: past 3,000 player projectiles, old misses burn out faster; 7,000 is a hard cap.
- **XP and gold bundles:** with more than ~100 orbs / coins on the map, new drops join one lying nearby and those lying
  close together merge a few times a second. A bundle holds the summed value and grows with it (8× the value = 2× the size).
- Enemy queries use a finer spatial grid (4 m) and a small search radius; the few big enemies (bosses, champions) are
  checked from their own list. Homing shots look for a new target at most ~6× a second, and extra multishot shots pick
  their targets from the grid instead of sorting the whole map.
- Big crowds (220+ enemies): enemies more than 45 m away think and move every second frame, and BossKit animation
  LOD distances shrink with the crowd (enemies behind the camera animate every 4th frame).
- Water waves are computed in the vertex shader (were 20 CPU rebuilds of the water mesh per second).
- **Falling meteors / stars** (Meteor Shard, Horn of Ragnarok, Starfall, Starfall Rod): smaller blasts (the area bonus is
  capped at ×1.6 — the Starfall Rod also applied it twice), no ground circle and no blast ring any more, and the Starfall
  Rod's burning ground is only a faint glow. At most ~10 meteors per second: extra ones add their damage to the next
  one (no damage lost). Ground zones get fainter the more of them lie on the map, so dozens of them can no longer turn
  the whole screen yellow. Meteor Shower and Jackpot keep their warning circles but with the area bonus capped too.
- **Screen shake only for big moments** (`shake(amount, kind)` in `js/game/fx.js`): boss / champion spawns, final
  form, boss kills and the overtime stages always shake; a really heavy hit (huge ultimates, a hit taking 30%+ of your
  HP, a boss slam near you, Phoenix rebirth) shakes softly at most once every 5 s; everything else (abilities, normal
  enemy attacks and their animations, wave spawns) no longer shakes. Big explosions no longer freeze the game for a
  moment (hit-stop) — that only happens on boss kills and heavy hits on you. Settings › Screen shake still turns it off.
- Shaders for every projectile / effect / zone are compiled while the stage loads, and BossKit bosses upload their
  (now shared) textures while they are prebuilt, so nothing hitches the first time it appears.
- Adaptive resolution: if the frame rate stays under ~40 FPS, the game renders at a lower resolution (in steps, down
  to 50 %) and goes back up once there's headroom.

In an endgame test (stage 6 loop 2, ~200 items, three max-level weapons, 30× Multishot / Fury / Power tomes) this cut
the draw calls from ~2,500–2,900 to ~500 per frame and the game logic from ~20 ms to ~9 ms per frame. In a stage 8
test (second loop, ~120 items, ~700 enemies) the bundles cut the projectiles in the air from ~5,000 to ~1,400 and the
game logic per enemy roughly in half (~17 ms for ~690 enemies, was ~32 ms for ~900).

**No black squares:** every shader is NaN-safe (no `pow` of negative numbers, no `atan(0, 0)`), and a sanitize pass
before the bloom replaces any invalid (NaN / infinite) pixel and caps extreme brightness: otherwise the bloom blur
would spread a single bad pixel into a black square (that happened on the epic+ item beams on some GPUs).

**Boss health bar:** the *Pixel Health Bar* art (`assets/textures/ui/bossbar_*.png`), drawn at exactly 3× so the pixels
stay crisp; the red fill is clipped to the remaining health, a pale trail shows recent damage, plus the percentage.

### Sprite enemies (2D → 3D voxels)

`js/game/voxelsprites.js` turns pixel-art sprites into real 3D models at load time: every opaque pixel becomes a voxel
column whose thickness grows towards the middle of the shape (so they come out rounded, not flat), equal neighbours are
merged into larger faces, and every animation frame becomes its own small mesh that the game flips through like a
flipbook (on top of the usual squash, lean and bob). Sprite models turn mostly towards the camera, keep a bit of their
real heading so their depth shows, and mirror when they walk the other way. Only the used files are shipped
(`assets/sprites/`); the original uploads stay in `assets/models/Enemies` and `assets/models/Normal enemies`.

New normal enemies:

| Enemy | Art | Type | Stages |
|---|---|---|---|
| Pumpkin Creeper | Free Fantasy Enemy Pack 1 – Pumpkin (idle/walk/vine attack/death) | melee | Meadows, Hollow |
| Storm Cloud | Free Fantasy Enemy Pack 1 – CloudMonster (lightning attack, death) | flying ranged | Meadows, Peaks |
| Cursed Spirit | Free Fantasy Enemy Pack 1 – CursedSpirit (fireball attack, death; burns) | ranged | Caldera, Void, Throne |
| Bone Warrior / Frost Skeleton / Shadow Skeleton | Monsters Pack – Skeleton (3 colours) | melee (frost slows) | Dunes / Peaks / Void + Throne |
| Reef / Cave / Ice Lurker | Monsters Pack – Fish (3 colours) | swooping flyer (ice slows) | Meadows / Hollow / Peaks |

Credits: *King Slime* by Camacebra Games (CC BY 3.0, itch.io/camacebra); *Rock Boss* by EBros Assets; *Demon Slime* boss
(FREE v1.0); *Free Fantasy Enemy Pack 1*; *Monsters Pack [FREE]*; *RAVENHIDE – Retro PSX Werewolf*; *Pixel Health Bar* —
see each pack's original page for its licence.

## Survivors (17)

The survivor select screen shows one survivor at a time: an animated 3D preview (it shows off its attack every few seconds, drag to rotate), base stats, the passive, auto-attack and all three abilities with cooldowns and keys, its character level and its costumes. Switch with the ‹ › arrows, A/D or the arrow keys, the D-pad, a swipe, or the portrait strip at the top. Q/E or D-pad up/down cycles costumes.

**Character levels & skins:** every survivor levels up on its own from the XP you collect while playing them (purely cosmetic). Each survivor's **five skins (85 in total)** are unlocked by five achievements tailored to that survivor, one per difficulty from Easy to Extreme — e.g. Pyra's skins want burning kills, Ultimate kills and Phoenix revives, Kaze's want bunny hops, top bunny-hop speed and flawless stages, Mimic's want chests, Devil's Trademarks and a 2-million-coin run. The survivor select screen shows each locked skin's requirement and progress. See *Skins* below for what each one does.

### Skins

Every survivor has **five own skins** from BossKit 2.0 (85 in total), unlocked at character level 3 / 6 / 10 / 15 / 20.
Each skin is built on one of eight styles — Rival, Frost, Inferno, Void, Gold, Neon, Bloom, Spectral — with its own
palette, surface (frost, lava cracks, starfield, gold, neon lines, soft petals, ghostly glow), attachment (ice crown, flames,
orbiting orbs, crown, hologram rings, flowers, wisps), aura particles, outline and its own emote animation.

| Survivor | Skins (level 3 / 6 / 10 / 15 / 20) |
|---|---|
| Vanguard | Crimson Protocol, Neon Vanguard, Polar Unit, Leerenläufer, Goldkommandant |
| Bonker | Blauer Bonker, Lavafaust, Yeti-Bonker, Blumenkind, Champion des Rings |
| Pyra | Azurflamme, Eisfeuer, Sternenbrand, Phönixblüte, Sonnenkönigin |
| Kestrel | Rotfeder, Schneefalke, Geisterjägerin, Hainhüterin, Sonnenpfeil |
| Tinker | Schrottkönig, Cyber-Tüftler, Dampfkessel, Kühlaggregat, Patent in Gold |
| Glacia | Glutglacia, Polarnacht, Nordlicht, Kirschfrost, Diamantkrone |
| Kaze | Schwarzer Gürtel, Windgeist, Drachenfaust, Neon-Dojo, Großmeister |
| Morrow | Blutmesser, Lich des Nordens, Höllenfürst, Seelenwanderer, Pharaonenfluch |
| Bulwark | Roter Sturm, Arktis-Panzer, Höllenschmiede, Mech-Protokoll, Goldene Festung |
| Nyx | Scharlachklinge, Nachtschwinge, Glitch, Phantom, Goldene Viper |
| Sol | Mondpaladin, Sonnenfinsternis, Wintersonnenwende, Sonnenbrand, Heiliger Geist |
| Rook | Wüstenfuchs, Schneegeist, Ghost-Ops, Nachtsicht, Goldenes Visier |
| Vex | Rote Pest, Kältekur, Seuchenfeuer, Totenvogel, Alchemistengold |
| Echo | Rostzeit, Ereignishorizont, Zeitgeist, Chrono-Glitch, Goldene Stunde |
| Grizzle | Schwarzbär, Eisbär-Schamane, Waldläufer, Ahnengeist, Goldmähne |
| Spark | Rote Spannung, Synthwave, Gewitternacht, Polarlicht, Goldener Blitz |
| Mimic | Pik-Ass, Casino Nights, Falsches Spiel, Gespensterbluff, Jackpot |

The skin names, swatches and descriptions in the menus come from `js/data/skins.js`.

**Animated skin surfaces** come from the BossKit itself (the artist's update): its materials carry shader effects —
flowing lava in cracks and molten cores, glitter on gold, diamond and crystal, twinkling starry skin, scan pulses in
neon circuits and a glowing ghost rim — driven by one shared clock the game advances every frame. Bosses and survivors
also dissolve on death (with a flash and a rising soul) and flash white when hit, as in the viewer; swings draw a slash
arc. On the hundreds of normal enemies (baked into one mesh each) these extras are left out for speed, as are their
footstep dust clouds.

Survivors are also lit like in the BossKit viewer: an environment map (sky gradient + two light panels in the skin
theme's colours) on their materials makes gold, diamond, ice, clearcoat and metal reflect and glint as they move.

The older skin system (`js/game/skinfx.js`, used only with the Blender fallback models) had these five:

| Skin (level) | Surface | Aura, steps and attacks | Attachment | Emote |
|---|---|---|---|---|
| Classic | original colours | – | – | a big wave |
| Rival (3) | opposite colours, glowing crimson outline | speed streaks when sprinting / bunny hopping | – | turns side-on and beckons "come at me", puffs the chest (shockwave ring) |
| Arctic (6) | frosted white, glinting ice crystals, icy rim | drifting snow, frosty breath, frost footsteps, ice sparkles on attacks | ice crown | hugs itself and shivers, then throws the arms wide and breathes out a frost cloud |
| Inferno (10) | charred, split by flowing lava cracks | rising embers, burning footprints, fire bursts on attacks | flickering flame wisps | crouches gathering power, then erupts upward in flames |
| Shadow (15) | starry void with nebula bands and a violet outline | trailing smoke, shadow footsteps, void sparks on attacks | ring of three orbiting shadow orbs | cloak sweep, spin, sinks into the shadows and rises again |
| Golden (20) | polished gold with a sweeping shine | glittering sparkles, golden footsteps and attacks | crown with gems and a turning halo | hops and thrusts a fist to the sky, pumps it, the other hand on the hip |

- The surface effects are animated shader layers on the survivor's own materials (fresnel rim, procedural sparkles,
  noise-driven lava, starfield), so they follow every animation.
- Emotes are real Blender animations for all 17 survivors (`tools/blender/survivors.py`). The select screen plays the
  skin's emote when you pick it and alternates it with the attack showcase; in a run your survivor performs it after
  standing still for a few seconds without fighting. Effects fire in sync with the animation (flame eruption, frost cloud,
  smoke burst, golden shower).
- The select screen describes the worn skin (and what a locked one will do).


| | Passive | Ability 1 | Ability 2 | Ultimate | Unlock |
|---|---|---|---|---|---|
| **Vanguard** (gunner) | Crits cut cooldowns | Piercing Rail 4s | Tactical Roll 5s | Bullet Storm 40s | Starter |
| **Bonker** (brute) | Rage stacks when hit | Ground Pound 6s | War Cry 12s | MEGA BONK 45s | Starter |
| **Pyra** (fire mage) | Everything ignites | Flame Wave 5s | Blink 6s | Meteor Shower 50s | Defeat 150 enemies |
| **Kestrel** (ranger) | Bonus damage at range, triple jump | Arrow Fan 4s | Disengage 6s | Arrow Rain 40s | Clear a stage |
| **Tinker** (engineer) | Deployables inherit items | Deploy Turret 10s ×2 | Shock Mine 8s | Orbital Strike 60s | Hold 12 items in a run |
| **Glacia** (frost) | Chill → Freeze, frozen take +40% | Frost Nova 7s | Glacial Armor 12s | Blizzard 45s | Reach stage 3 |
| **Kaze** (monk) | Every 3rd hit empowered | Rising Dragon 4s | Gale Dash 5s | Hundred Fists 40s | Survive 15 min |
| **Morrow** (necromancer) | Kills raise skeletons | Bone Spikes 6s | Life Drain 8s | Army of the Dead 60s | Defeat 1500 enemies |
| **Bulwark** (heavy) | Minigun spin-up, knockback immune | Rocket Barrage 7s | Fortify 12s | Tactical Nuke 70s | Defeat 4 bosses |
| **Nyx** (assassin) | +20% crit, executes low-HP enemies | Shadow Strike 5s | Smoke Bomb 9s | Death Lotus 45s | Reach stage 6 |
| **Sol** (sun paladin) | Burning holy aura, kills inside heal | Shield Bash 5s | Consecrate 10s | Solar Flare 50s | Defeat 3,000 enemies |
| **Rook** (marksman) | Standing still: +40% dmg, +20% crit | Concussion Grenade 6s | Grapple Hook 7s | Execution Round 45s | Reach level 25 in a run |
| **Vex** (plague doctor) | Hits apply stacking poison | Miasma 7s | Purge 9s | Pandemic 50s | Defeat 250 poisoned enemies |
| **Echo** (chronomancer) | 20% chance abilities are free | Stasis Field 8s | Rewind 10s | Time Stop 60s | Defeat the Apex Sovereign |
| **Grizzle** (beast tamer) | Permanent wolf companion | Sic 'Em 5s | Feral Roar 10s | Stampede 50s | Defeat 50 elites |
| **Spark** (storm caller) | Every 5th hit chains lightning | Ball Lightning 6s | Static Dash 6s | Thunderstorm 45s | Clear 20 stages |
| **Mimic** (gambler) | Luck, coins and cheaper chests | Double or Nothing 6s | Lucky Dodge 8s | Jackpot 60s | Open 60 chests |

## Items

**229 stacking items: 67 Common, 67 Rare, 45 Epic, 30 Legendary and 20 Mythic.** Power matches rarity: Commons are small stat bumps or tiny procs, Rares add procs/conditional bonuses, Epics add periodic effects and allies, Legendaries change how you play (revives, smites, meteors, permanent skeleton armies, extra ability charges…). Item effects include on-hit procs, on-kill effects, periodic pulses, conditional stats ("while standing still", "below 35% HP"…), damage modifiers, on-ability-use triggers, landing shockwaves, blocks and death saves. **Phoenix Feather** (legendary): every death uses up one feather — you rise from the ashes in a short animation (lifted in a pillar of flames inside a golden rune circle, health refilling), burst back with a fiery shockwave at full HP, shed burning / slows and are **immortal for 3 seconds**. Several feathers = several revives. **178 of the 209 normal items start locked** and are unlocked through achievements. Browse them in the **Logbook**.

**Mythic items (red, 20):** sold **only in the Red Market**, never in chests or Moai. Each has a strong upside and a real downside, e.g. *Blood Pact* (+60% damage, +15% life steal, −40% max HP), *Glass Crown* (+25% crit, +100% crit damage, take 40% more damage), *Chaos Engine* (+2 projectiles, +25% difficulty), *Leaden Heart* (+250 HP, +40 armor, −25% speed, −1 jump), *Hourglass of Haste* (+60% attack speed, −30% cooldowns, no regeneration), *Abyssal Core* (+100% damage, −50% max HP, no regeneration). All 20 start locked and are unlocked by their own achievements (take Devil's Trademarks, visit and shop in the Red Market, charge pillars, charge a golden pillar, defeat champions/bosses/the Apex Sovereign…).

## Achievements & the "can't brick your save" guarantee

**808 achievements in five difficulty sections — Easy (158), Normal (160), Hard (238), Brutal (156), Extreme (96)** —
each split into categories: Combat, Bosses & Elites, Stages & Exploration, Loot & Gold, Power & Build, Survivors, Skins,
Weapons & Tomes, Co-op and Feats. The Logbook shows one section at a time (tabs with progress bars, search across all of
them, filters). 299 unlock something: 15 survivors, 85 skins, 198 items (20 Mythic) and the Tome of Chaos. Items follow the
difficulty — commons on easy achievements, the best legendaries (Avatar of War, Divine Wrath, Godslayer Blade, Starfall,
Infinity Loop, World Eater, God's Eye…) only on Extreme ones. Co-op achievements and skins never hand out items.
- **No copy-paste ladders:** every threshold has its own name, and no two achievements share the same requirement.
- **New feats tracked for them:** kills by abilities / your Ultimate / items / each weapon, top damage per second, top
  bunny-hop speed, time survived in Overtime, flawless stages (no damage) and flawless streaks, stages cleared in under
  5 minutes (per stage too), bosses killed within 30 s of the summon or without being hit, bosses and stages in Loop 2+,
  weapon and tome levels (per weapon / tome), elite kills per elite type, power-ups and Item Magnets, items discovered,
  stacks of one item, different items held, Mythics held, wins under 50 / 40 minutes, a win with under 200 max HP,
  reaching stages without opening a chest or with ≤ 10 items, and co-op runs, stages, bosses, wins, revives and full teams.
- **Re-locking:** on every load each completed achievement is checked against the saved counters; anything that isn't
  actually met is locked again — and with it the survivor, skin or item it unlocks (a locked worn skin falls back to
  Classic, a locked last survivor to Vanguard). Single-run records are committed whenever the run is checkpointed, so an
  unfinished run never loses what it earned.
- Unlocks are never stored directly. The save only records **completed achievements** and **lifetime counters**, and the unlocked characters/items are derived from those every time. A save can't end up in a state that disagrees with itself.
- Every character unlock is achievable with the two starters. Character-mastery achievements only need that character, which is always unlocked earlier in the chain.
- On every boot, `validateUnlockGraph()` (in `js/core/save.js`) simulates progression from a blank save. Any achievement it finds unreachable is auto-granted, so a future data edit can't lock content forever either.
- Every rarity always has default (non-locked) items, and rolls fall back to a lower rarity if a pool is ever empty.
- Progress is cumulative across runs, so dying never loses achievement progress.

## Code layout

```
index.html          UI shell, HUD, touch controls
css/style.css       all styling (desktop + phone layouts)
vendor/             three.js r170 (MIT)
js/main.js          boot + main loop
js/core/            input (kb/mouse/gamepad/touch), audio (procedural SFX), save/achievements, utils
js/data/            characters, items, enemies & bosses, stages, achievements, tomes & weapon levels
js/game/            world gen, player, enemies & AI, combat, director, pickups, minions, fx, models
js/ui/ui.js         menus, character select, logbook, settings, HUD
```

Tip: `__G` and `__Game` are exposed on `window` for poking at the game from the dev console.
