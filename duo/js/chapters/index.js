// All chapters in story order (`ready` = built and tested; the others show as "in the making"). `file` is the module in this folder (built against level.js / game.js).
// Each chapter's map lives in assets/maps/<id>.glb (built by tools/blender/<id>.py).
export const CHAPTERS = [
  { id: 'house', file: 'house.js', title: 'The House, Someday', subtitle: 'Prologue', kind: 'future', ready: true },
  { id: 'subway', file: 'subway.js', title: 'Footlong', subtitle: 'The sandwich shop', kind: 'memory', ready: true },
  { id: 'zoo', file: 'zoo.js', title: 'Wild at Heart', subtitle: 'Kölner Zoo', kind: 'memory', ready: true },
  { id: 'park', file: 'park.js', title: 'Thrill Seekers', subtitle: 'Phantasialand', kind: 'memory', ready: true },
  { id: 'academy', file: 'academy.js', title: 'The Enchanted Academy', subtitle: 'A castle of spells', kind: 'dream', ready: true },
  { id: 'apartment', file: 'apartment.js', title: 'Home Sweet Box', subtitle: 'Moving in together', kind: 'future', ready: true },
  { id: 'pc', file: 'pc.js', title: 'Player Two', subtitle: 'Gaming night', kind: 'memory', ready: true },
  { id: 'concert', file: 'concert.js', title: 'Mosh Pit', subtitle: 'The concert', kind: 'memory', ready: true },
  { id: 'graveyard', file: 'graveyard.js', title: 'Grave Matters', subtitle: 'A very goth Halloween', kind: 'dream', ready: true },
  { id: 'snowglobe', file: 'snowglobe.js', title: 'Snow Globe', subtitle: 'Christmas market', kind: 'memory', ready: true },
  { id: 'beach', file: 'beach.js', title: 'Salt & Sand', subtitle: 'Holiday by the sea', kind: 'future', ready: true },
  { id: 'blueprint', file: 'blueprint.js', title: 'Blueprint', subtitle: 'Building the house — finale', kind: 'future', ready: true },
];
export const EXTRA = [{ id: 'test', file: 'test.js', title: 'Practice Reel', subtitle: 'Klopsi’s test course', kind: 'extra', ready: true }];
// development only: reachable with ?dev=<id>
export const DEV = [];

/** Load a chapter module by id. */
export async function loadChapter(id) {
  const c = [...CHAPTERS, ...EXTRA, ...DEV].find((x) => x.id === id);
  if (!c) throw new Error('Unknown chapter ' + id);
  const mod = await import('./' + c.file);
  return { ...mod, chapter: { ...c, ...mod.chapter } };
}
