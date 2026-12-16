# Building a chapter — design & tech guide

*Reel of Us* is an online co-op story game for Nico (1.70 m, clumsy, punk-goth) and Eileen (1.55 m,
attentive, goth). Klopsi (talking hamster, gluttonous, dramatic, caused the whole mess by eating the
magic film reel of their life) and Nanami (leopard gecko, sits on Klopsi's head, almost silent, dry,
always right) guide them. Each chapter is one memory (real places they went) or one dream/future, and
ends with recovering a piece of the reel. Tone: funny and chaotic, and romantic between the two.
All in-game text is English.

## What a chapter must be

**Polished.** No naked cubes or plain spheres anywhere a player can see. Every object is built from
several shaped parts: rounded/bevelled edges, trims, handles, rims, labels, screws, seams, clutter,
textures (wood, tiles, metal, fabric …), believable colours. Use `lathe` for anything round (bottles,
cups, columns, lamps), `extrude` for outlines (signs, shaped counters, slices), `tube` for cables,
rails, pipes, `text` for signage. Set dressing everywhere: small props, crumbs, posters, stains,
light fixtures, plants. Lighting and fog per chapter (`chapter.env`). Look at your renders critically
and fix what looks cheap. Enemies too: characterful little models (eyes, mouths, limbs), never balls.

**Miniature (where it fits).** Everyday places (shop, zoo, apartment, PC, beach …): the players are
their real size and the world is built at roughly **×8–×12 scale** (a 0.9 m counter becomes 9–11 m
tall, a soda cup is a tower). Fantasy places (castle, graveyard) can be real scale but grand.

**Long and varied: 20–30 minutes for two players**, in **5–7 areas ("rooms")**, each a different idea:
- at least **two escape-room puzzles**: e.g. a combination lock whose code is assembled from clues
  (some only visible with Eileen's *Notice*, some in the environment: clocks, prices, labels, counts of
  things), item chains (find the fuse → carry it → socket → power the lift), order puzzles (levers in
  the sequence shown somewhere), plates that need both players or a pushed crate;
- **one Sokoban-style crate puzzle** (Nico's Bonk pushes crates one step; crates fall off ledges and
  can hold plates down / become steps);
- **one action/parkour sequence** (moving platforms, pendulums, rolling hazards, conveyors, bounce
  pads, updrafts, ziplines) and **enemies** (patrolling; Nico bonks them or anyone stomps them);
- **one timed sequence** (timed buttons that hold a door/bridge for N seconds while the other runs);
- a **climax** with a quick-time event (both must succeed) and the reel piece;
- **3 photo collectibles**, hidden off the main path (behind breakables, on hidden platforms, high up);
- a **checkpoint** at the start of every area; kill zones below pits; invisible walls at the map's edge.

Every puzzle should need **both** players and use their differences:
- **Nico — Bonk** (Q / right mouse): breaks `breakable`s, pushes `crate`s one step, defeats enemies.
- **Eileen — Notice** (hold): `hidden` things within ~12 m appear (bridges, platforms, clue numbers, arrows).
- **Size**: only Eileen fits under a roof at 1.62 m (tunnels, vents, mouse holes). Nico is the ladder.
- **Boost**: Eileen jumping off Nico's head reaches ~4.9 m above Nico's feet (+1 m with double jump).
- `item`s can be limited to one player (`who: 'nico'` for heavy things), as can plates and levers.

## Movement numbers (design your gaps with these)

| | |
|---|---|
| run | 5.4 m/s (Eileen ×0.55 while noticing) |
| jump / double jump | 1.34 m / ~2.2 m high |
| boost off Nico's head | ~3.2 m above his head (~4.9 m above the floor), ~5.9 m with double jump |
| dash | 13 m/s for 0.17 s, no fall during it: gaps up to ~5 m with jump + dash, ~4 m comfortable |
| step-up | ledges ≤ 0.36 m are walked up; anything higher needs a jump |
| tunnel | roof at 1.62 m: Eileen yes, Nico no |

## Tech

### Map: `duo/tools/blender/<id>.py` → `duo/assets/maps/<id>.glb`
Run with the Blender Python module:
```
/tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/<id>.py
```
Start the script with
```python
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
```
Read `duo/tools/blender/kit.py` (all in GAME coordinates: x right, y up, z towards the start camera).
Key calls: `K.reset()`, `K.mat(name, color, tex=…, tile=…, rough, metal, emit, alpha, clearcoat)`,
`K.box / slab / cyl / sphere / torus / lathe / extrude / tube / text / plane / poly_mesh / stairs`,
`K.copy` (cheap repeats), `K.join`, `K.origin_to / origin_bottom`, `K.col_box / col_ramp / col_cyl`,
`K.marker(name, pos, yaw)`, `dyn='NAME'` on any piece for things the chapter moves or uses,
`K.finish('<id>')` (merges, bakes AO into vertex colours, exports), `K.render('<id>', shots)`.
Textures (tinted by the material colour) are listed in `textures.py`: wood_planks, wood_grain, tiles,
tiles_large, checker, brick, stone, cobble, plaster, concrete, metal, diamond_plate, fabric, carpet,
grass, sand, dirt, snow, bread_crust, bread_crumb, lettuce, cheese, paper, cardboard, marble,
leather, bark, leaves, roof, damask, rust, water, noise, plastic, meat, seeds, stars, circuit, ice.
You may add new texture functions to the END of `textures.py` (name them `t_<chapter>_<thing>`).

Colliders are axis-aligned: boxes, ramps (slope along x or z) and vertical cylinders (may `spin`).
Every solid `box/cyl/slab/extrude` gets one automatically (its bounding box) — pass `col=None` for
decoration and add simple `col_box`es under complicated or rotated shapes. Walkable tops must be flat
(or ramps). Collider extras: `oneWay=1`, `conv=[vx, vz]` (conveyor), `bounce=14` (jump pad, m/s),
`kill=1` (lava/water/blades), `spin=0.8` (rad/s, cylinders), `cam=0` (camera ignores it: thin poles,
invisible walls).

Budget for phones: **≤ 400k triangles** per map, ≤ ~40 materials, keep `seg` modest (16–32), reuse
meshes with `K.copy`. Enemy/prop templates: build once as `dyn='EN_<name>'` (place it out of sight,
e.g. y = -200); in JS clone it via `L.enemy(id, { mesh: L.dyn('EN_…') })` and hide the original.

After every export, shrink the map for the web (meshopt + WebP; keeps markers/colliders):
```
GLTF_TRANSFORM_MODULES=/tmp/claude-0/s/311929795216/scratchpad/gt/node_modules node duo/tools/optimize.mjs duo/assets/maps/<id>.glb
```

Render previews (`K.render`) at ≤ 960×540, ≤ 32 samples into `duo/assets/previews/<id>_*.png`, and
**look at them** (Read tool). Iterate until it really looks good. 4 CPU cores are shared by several
agents: run one Blender job at a time.

### Gameplay: `duo/js/chapters/<id>.js`
```js
export const chapter = {
  sky: { top, bottom, fog, sun },                           // colours
  env: { fogNear, fogFar, sunDir: [x,y,z], sun, hemi, ground, exposure, reflections, shadow },
  camScale: 1,                                              // camera distance multiplier
};
export async function build(L, G) {
  await L.loadMap(new URL('../../assets/maps/<id>.glb', import.meta.url).href, G.progress);
  L.spawns.nico.copy(L.marker('spawn_nico').pos); L.spawns.eileen.copy(L.marker('spawn_eileen').pos);
  L.spawnYaw = L.marker('spawn_nico').yaw;  L.killY = -30;
  …
}
```
Read `duo/js/level.js` for the full API (all positions in game coordinates, arrays or Vector3):
`L.marker/markers/dyn/dyns/boxOf`, `block`, `moving(min,max,path,period,{mesh, loop, phase, active})`,
`breakable(id,min,max,{mesh})`, `hidden(id,min,max,{mesh, solid, range})`, `plate(id,pos,{who,mesh})`,
`door(id,min,max,when,{mesh, slide:[dx,dy,dz]})`, `trigger(min,max,who,fn,{once})`, `zone(pos,r,h,who,fn)`,
`checkpoint(id,pos)`, `collectible(id,pos,title,{requires})`, `lever(id,pos,{who,label,mesh,handle})`,
`item(id,pos,{mesh,kind,who,label})`, `socket(id,pos,accepts,{label,snap,onFill})`, `crate(id,min,max,{mesh,step})`,
`button(id,pos,secs,{who,mesh})` + `L.active(id)`, `fan(min,max,strength,{mesh})`, `pendulum(pivot,len,amp,period,{mesh,axis,radius})`,
`enemy(id,{mesh,path,period,loop,radius,height,hop,stomp,bonk})`, `rail(id,points,{speed})`,
`codeLock(id,pos,code,{symbols,title,hint,label})`, `killZone(min,max)`, `hazard(mesh,getBox)`,
`animate(obj,'spin'|'bob'|'sway'|'pulse',{axis,speed,amp})`, `onFlag(flag,fn)`, `setFlag`, `has`.
Flags set by pieces: `door:<id>`, `brk:<id>`, `lever:<id>`, `sock:<id>`, `code:<id>`, `en:<id>`, `col:<id>`, `cp:<id>`.
A `dyn` mesh passed as `mesh` keeps its place; `min/max` may be `null` to use its bounds.

`G`: `G.onStart(fn)`, `G.onUpdate((dt, t) => …)` (t = shared clock), `G.bark('line_id')`,
`G.hint(text)`, `G.toast(text)`, `G.cutscene(flag, steps, extraActors)`, `G.startQTE(flag, opts, onSuccess)`,
`G.chapterComplete()`, `G.players`. Cutscene steps: see `duo/js/story/cutscene.js` header + `{ line: 'id' }`
(a line from the lines file). Look at `duo/js/chapters/test.js` for a complete small example.

Remember both screens run the chapter code: anything random must be seeded or decided by flags;
use the shared clock `t` for motion.

### Dialogue: `duo/js/story/lines/<id>.js`
`export const LINES = { <id>_k_01: { s: 'klopsi', t: 'English line', d: 'German direction for the voice actor' }, … }`
Speakers: nico (n), eileen (e), klopsi (k), nanami (na), both, narrator. Ids: `<id>_<speaker>_<nn>`.
Every chapter: an intro cutscene (a camera sweep over the giant room + 6–12 lines), barks at each
puzzle (hints in character: Klopsi helps, Nanami gives the decisive dry hint), a romantic or funny
moment between Nico and Eileen, an outro cutscene with the reel piece (4–8 lines). Also `G.hint`
texts for mechanics. Real memories: keep details plausible and light (Nico will add the true details
later); don't invent big facts about their relationship.

### Test
Serve the repo (`python3 -m http.server 8200` in the repo root, if nothing listens there yet) and:
- `node duo/tools/test/shot.mjs <id> /tmp/claude-0/s/311929795216/scratchpad/<id> "x,y,z,yaw,pitch" …` for in-game screenshots (look at them!);
- open `http://localhost:8200/duo/?dev=<id>` (solo; `&as=eileen`). In Playwright you can drive `window.game`
  (see the scripted tests in the guide's appendix) to check every puzzle is solvable: teleport with
  `game.local.spawn(new game.local.pos.constructor(x,y,z))`, swap with `game.swap()`, step with
  `game.running=false; game.step(1/120, true, input)` where input = `{ move:{x,y}, look:{x:0,y:0}, down:a=>…, pressed:a=>… }`.
**Prove the chapter can be finished** start to end (all flags reachable, gaps jumpable, nothing stuck).

## Ownership
Only create/edit your own chapter's files: `tools/blender/<id>.py`, `js/chapters/<id>.js`,
`js/story/lines/<id>.js`, `assets/maps/<id>.glb`, `assets/previews/<id>_*.png`, and new texture
functions appended to `textures.py`. Do not edit the engine (level.js, game.js, physics.js, player.js …);
if you need an engine feature, build it inside your chapter (G.onUpdate + L pieces) or describe the
request in your final report. Do not commit or push.
