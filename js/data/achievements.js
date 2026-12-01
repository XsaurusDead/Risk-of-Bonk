// Achievements: 808 of them, in five difficulty sections (Easy → Extreme), each split into
// categories. They unlock survivors, skins, items, the Tome of Chaos and the Mythic items.
//
// cond.scope: 'life' = cumulative across all runs, 'run' = best value within one run.
// cond.char:  progress only counts while playing that survivor. A condition may only reference a
//             survivor unlocked EARLIER in the graph (validateUnlockGraph in save.js checks the whole
//             chain at boot), so the unlocks can never deadlock: survivors are only ever rewarded by
//             achievements any survivor can do.
// Unlocks are always DERIVED from completed achievements, and loadSave() re-checks every completed
// achievement against the saved counters: anything no longer met is locked again (and with it the
// survivor / skin / item it unlocks).
import { MYTHIC_UNLOCKS } from './mythics.js';

export const DEFAULT_CHARACTERS = ['vanguard', 'bonker'];
export const TOTAL_ACHIEVEMENTS = 808;

/** Difficulty sections (index = a.diff). */
export const ACH_TIERS = [
  { id: 'easy', name: 'Easy', color: '#7dde8a' },
  { id: 'normal', name: 'Normal', color: '#6cc4ff' },
  { id: 'hard', name: 'Hard', color: '#ffb347' },
  { id: 'brutal', name: 'Brutal', color: '#ff5f5f' },
  { id: 'extreme', name: 'Extreme', color: '#d46bff' },
];
/** Categories inside every section. */
export const ACH_CATS = {
  combat: 'Combat',
  bosses: 'Bosses & Elites',
  stages: 'Stages & Exploration',
  loot: 'Loot & Gold',
  power: 'Power & Build',
  survivors: 'Survivors',
  skins: 'Skins',
  weapons: 'Weapons & Tomes',
  coop: 'Co-op',
  ranked: 'Ranked',
  feats: 'Feats',
};

export const ACHIEVEMENTS = [];

const E = 0, N = 1, H = 2, B = 3, X = 4;
const fmtN = (v) => (v >= 1e9 ? `${+(v / 1e9).toFixed(2)} billion` : v >= 1e6 ? `${+(v / 1e6).toFixed(2)} million` : v.toLocaleString('en-US'));
const plural = (v, one, many = one + 's') => (v === 1 ? one : many);

// what each counter means (life = all runs; run = in a single run)
const LABEL = {
  kills: (v) => `Defeat ${fmtN(v)} enemies`, eliteKills: (v) => `Defeat ${fmtN(v)} elite enemies`, bossKills: (v) => `Defeat ${fmtN(v)} stage ${plural(v, 'boss', 'bosses')}`,
  championKills: (v) => `Defeat ${fmtN(v)} ${plural(v, 'Champion')}`, finalBossKills: (v) => (v > 1 ? `Defeat the Apex Sovereign ${v} times` : 'Defeat the Apex Sovereign'),
  crits: (v) => `Land ${fmtN(v)} critical hits`, maxHit: (v) => `Deal ${fmtN(v)} damage with a single hit`, damageDealt: (v) => `Deal ${fmtN(v)} total damage`,
  burnKills: (v) => `Defeat ${fmtN(v)} burning enemies`, poisonKills: (v) => `Defeat ${fmtN(v)} poisoned enemies`, freezes: (v) => `Freeze ${fmtN(v)} enemies`,
  executes: (v) => `Execute ${fmtN(v)} enemies`, abilityKills: (v) => `Defeat ${fmtN(v)} enemies with your abilities`, ultKills: (v) => `Defeat ${fmtN(v)} enemies with your Ultimate`,
  itemKills: (v) => `Let your items defeat ${fmtN(v)} enemies`, ultsUsed: (v) => `Use your Ultimate ${fmtN(v)} ${plural(v, 'time')}`, abilitiesUsed: (v) => `Use abilities ${fmtN(v)} times`,
  dps: (v) => `Reach ${fmtN(v)} damage per second`, hugeWaves: (v) => `Survive ${fmtN(v)} huge ${plural(v, 'wave')}`,
  stagesCleared: (v) => `Clear ${fmtN(v)} ${plural(v, 'stage')}`, stageReached: (v) => `Reach stage ${v}`, runTime: (v) => `Survive ${Math.round(v / 60)} minutes`,
  loopsCompleted: (v) => (v > 1 ? `Continue past the final boss ${v} times` : 'Continue a run past the final boss'), runsWon: (v) => (v > 1 ? `Win ${v} runs` : 'Win a run'),
  jumps: (v) => `Jump ${fmtN(v)} times`, bhops: (v) => `Chain ${fmtN(v)} perfect bunny hops`, bhopMax: (v) => `Bunny-hop up to ${v}% speed`, jumpPads: (v) => `Launch off ${fmtN(v)} jump ${plural(v, 'pad')}`,
  overtimes: (v) => (v > 1 ? `Survive into Overtime ${v} times` : 'Survive into Overtime'), overtimeTime: (v) => `Survive ${v >= 60 ? Math.round(v / 6) / 10 + ' minutes' : v + ' seconds'} of Overtime on one stage`,
  flawlessStages: (v) => `Clear ${fmtN(v)} ${plural(v, 'stage')} without taking damage`, speedClears: (v) => `Clear ${fmtN(v)} ${plural(v, 'stage')} in under 5 minutes`,
  runs: (v) => `Start ${fmtN(v)} ${plural(v, 'run')}`, deaths: (v) => `Die ${fmtN(v)} ${plural(v, 'time')}`, redPortals: (v) => `Take ${fmtN(v)} red ${plural(v, 'portal')}`,
  chests: (v) => `Open ${fmtN(v)} ${plural(v, 'chest')}`, largeChests: (v) => `Open ${fmtN(v)} large ${plural(v, 'chest')}`, specialChests: (v) => `Open ${fmtN(v)} Epic or Legendary ${plural(v, 'chest')}`,
  coinsSpent: (v) => `Spend ${fmtN(v)} coins on chests`, coinsRun: (v) => `Collect ${fmtN(v)} coins`, items_common: (v) => `Find ${fmtN(v)} Common items`, items_rare: (v) => `Find ${fmtN(v)} Rare items`,
  items_epic: (v) => `Find ${fmtN(v)} Epic items`, items_legendary: (v) => `Find ${fmtN(v)} Legendary ${plural(v, 'item')}`, itemsHeld: (v) => `Hold ${v} items`,
  legendaryHeld: (v) => `Hold ${v} Legendary items`, shopVisits: (v) => (v > 1 ? `Visit the Red Market ${v} times` : 'Visit the Red Market'), shopBuys: (v) => `Buy ${fmtN(v)} items in the Red Market`,
  mythicsBought: (v) => `Buy ${fmtN(v)} Mythic ${plural(v, 'item')}`, devilMarks: (v) => `Take ${fmtN(v)} Devil's ${plural(v, 'Trademark')}`, itemMagnets: (v) => (v > 1 ? `Pick up ${v} Item Magnets` : 'Pick up an Item Magnet'),
  powerups: (v) => `Pick up ${fmtN(v)} power-ups`, discovered: (v) => `Discover ${v} different items`, level: (v) => `Reach level ${v}`, levelUps: (v) => `Level up ${fmtN(v)} times`,
  weaponLevel: (v) => `Raise a weapon to level ${v}`, tomeLevel: (v) => `Raise a tome to level ${v}`, tome_chaos: (v) => `Raise the Tome of Chaos to level ${v}`, weapons: () => 'Carry 4 weapons at once',
  shrinesUsed: (v) => `Use ${fmtN(v)} shrines or Moai`, pillarsCharged: (v) => `Charge ${fmtN(v)} pillars`, goldenPillars: (v) => `Charge ${fmtN(v)} golden ${plural(v, 'pillar')}`,
  phoenixRevives: (v) => `Rise from the ashes ${fmtN(v)} ${plural(v, 'time')}`, charactersUnlocked: (v) => `Unlock ${v} survivors`,
  coopRuns: (v) => `Play ${fmtN(v)} co-op ${plural(v, 'run')}`, coopStages: (v) => `Clear ${fmtN(v)} ${plural(v, 'stage')} in co-op`, coopBossKills: (v) => `Defeat ${fmtN(v)} stage ${plural(v, 'boss', 'bosses')} in co-op`,
  coopWins: (v) => (v > 1 ? `Win ${v} co-op runs` : 'Win a co-op run'), revives: (v) => `Revive teammates ${fmtN(v)} ${plural(v, 'time')}`, revived: (v) => `Get revived by a teammate ${fmtN(v)} ${plural(v, 'time')}`,
  coop4Runs: (v) => (v > 1 ? `Play ${v} co-op runs with a full team of 4` : 'Play a co-op run with a full team of 4'), coopStage: (v) => `Reach stage ${v} in co-op`,
  quickBosses: (v) => `Defeat ${fmtN(v)} stage ${plural(v, 'boss', 'bosses')} within 30 seconds of the summon`, flawlessBosses: (v) => `Defeat ${fmtN(v)} stage ${plural(v, 'boss', 'bosses')} without being hit during the fight`,
  flawlessStreak: (v) => `Clear ${v} stages in a row without taking damage`, fastWin50: () => 'Win a run in under 50 minutes', fastWin40: () => 'Win a run in under 40 minutes',
  stackMax: (v) => `Hold ${v} copies of the same item`, uniqueItems: (v) => `Hold ${v} different items`, mythicHeld: (v) => `Hold ${v} Mythic ${plural(v, 'item')}`,
  glassWin: () => 'Win a run with less than 200 max HP', noChestStage: (v) => `Reach stage ${v} without opening a single chest`, minimalistStage: (v) => `Reach stage ${v} holding 10 items or fewer`,
  deployKills: (v) => `Let your deployables defeat ${fmtN(v)} enemies`,
  rankedMatches: (v) => (v > 1 ? `Play ${fmtN(v)} ranked matches` : 'Play a ranked match'), rankedWins: (v) => (v > 1 ? `Win ${fmtN(v)} ranked matches` : 'Win a ranked match'), raised: (v) => `Raise ${fmtN(v)} undead`,
};
/** Counters that are a best-of-one-run (shown "in a single run" when used with scope 'run'). */
const RUNLIKE = new Set(['stageReached', 'runTime', 'level', 'itemsHeld', 'legendaryHeld', 'coinsRun', 'dps', 'bhopMax', 'overtimeTime', 'weaponLevel', 'tomeLevel', 'tome_chaos', 'weapons',
  'flawlessStreak', 'stackMax', 'uniqueItems', 'mythicHeld', 'noChestStage', 'minimalistStage', 'coopStage']);
const ONESHOT = new Set(['fastWin50', 'fastWin40', 'glassWin', 'weapons']);

let gen = null;
function add(id, name, cond, diff, cat, o = {}) {
  let d = o.desc || (LABEL[cond.stat] ? LABEL[cond.stat](cond.value) : `${cond.stat} ${cond.value}`);
  if (!o.desc) {
    if (cond.scope === 'run' && !ONESHOT.has(cond.stat)) d += ' in a single run';
    else if (cond.scope === 'life' && cond.value > 1 && !RUNLIKE.has(cond.stat) && !['charactersUnlocked', 'discovered', 'maxHit'].includes(cond.stat)) d += ' (all runs)';
    if (cond.char) d = `As ${gen.charNames[cond.char]}: ${d.charAt(0).toLowerCase()}${d.slice(1)}`;
  }
  const a = { id, name, desc: d + (/[.!?]$/.test(d) ? '' : '.'), cond, reward: o.reward || {}, diff, tier: diff, cat };
  ACHIEVEMENTS.push(a);
  return a;
}
/** A family: one counter, several thresholds, each with its own name and difficulty. */
function fam(stat, scope, cat, rows, extra = {}) {
  for (const [value, diff, name, reward] of rows) add(`${stat}_${scope}_${value}`, name, { scope, stat, value, ...extra }, diff, cat, reward ? { reward } : {});
}

let built = false;
export function buildAchievements({ characters, charNames, enemies, bosses, stages, weapons, tomes, elites }) {
  if (built) return ACHIEVEMENTS;
  built = true;
  gen = { charNames };

  // ================================================================== COMBAT
  fam('kills', 'life', 'combat', [
    [100, E, 'First Blood'], [1000, E, 'Pest Control', { character: 'pyra' }], [5000, N, 'Crowd Control', { character: 'morrow' }],
    [20000, H, 'Exterminator'], [60000, B, 'Walking Apocalypse'], [150000, X, 'Extinction Event'],
  ]);
  fam('kills', 'run', 'combat', [[500, E, 'Warm-Up Round'], [1500, N, 'Rampage'], [4000, H, 'Massacre Matinee'], [8000, B, 'Body Count'], [15000, X, 'One-Man Army']]);
  fam('crits', 'life', 'combat', [[500, E, 'Lucky Strike'], [5000, N, 'Critical Thinker', { character: 'grizzle' }], [30000, H, 'Weak Spot Expert'], [150000, B, 'Precision Engine'], [600000, X, 'Every Hit a Crit']]);
  fam('maxHit', 'life', 'combat', [[2000, E, 'Heavy Hitter'], [50000, N, 'Bone Breaker'], [1000000, H, 'Seven Digits'], [50000000, B, 'Planet Cracker'], [1000000000, X, 'One Billion Bonk']]);
  fam('damageDealt', 'life', 'combat', [[100000, E, 'Getting Started'], [10000000, N, 'Devastator'], [1000000000, H, 'Billionaire of Pain'], [10000000000, B, 'Damage Economy'], [100000000000, X, 'Heat Death']]);
  fam('burnKills', 'life', 'combat', [[100, E, 'Playing with Fire'], [1000, N, 'Arsonist'], [5000, H, 'Wildfire'], [20000, B, 'Scorched Earth']]);
  fam('poisonKills', 'life', 'combat', [[100, E, 'Bad Medicine'], [1000, N, 'Toxic', { character: 'vex' }], [5000, H, 'Plague Bearer'], [20000, B, 'Pandemic']]);
  fam('freezes', 'life', 'combat', [[100, E, 'Cold Shoulder'], [1000, N, 'Cold Snap'], [5000, H, 'Ice Age'], [20000, B, 'Absolute Zero']]);
  fam('executes', 'life', 'combat', [[50, E, 'Mercy Kill'], [500, N, 'Headsman'], [3000, H, 'Guillotine'], [15000, B, 'Grim Accountant']]);
  fam('abilityKills', 'life', 'combat', [[100, E, 'Hands-On'], [1000, N, 'Skill Issue? No.'], [8000, H, 'Ability Spammer'], [40000, B, 'Cooldown Connoisseur']]);
  fam('ultKills', 'life', 'combat', [[50, E, 'Ultimate Power'], [500, N, 'Big Red Button'], [4000, H, 'Screen Wiper'], [20000, B, 'Armageddon on Demand']]);
  fam('itemKills', 'life', 'combat', [[200, E, 'Let the Loot Work'], [2000, N, 'Proc Party'], [15000, H, 'Chain Reaction'], [80000, B, 'Hands-Free']]);
  fam('ultsUsed', 'life', 'combat', [[10, E, 'Signature Move'], [100, N, 'Showboat'], [500, H, 'Never Saving It'], [2000, B, 'Ultimate Addict']]);
  fam('abilitiesUsed', 'life', 'combat', [[200, E, 'Button Masher'], [2000, N, 'Spellslinger'], [15000, H, 'Rotation Expert'], [60000, B, 'APM Machine']]);
  fam('dps', 'run', 'combat', [[1000, E, 'Pew Pew'], [25000, N, 'Damage Meter'], [250000, H, 'DPS Check Passed'], [2500000, B, 'Melting Point'], [25000000, X, 'Numbers Go Brrr']]);
  fam('hugeWaves', 'life', 'combat', [[1, E, 'Here They Come'], [10, N, 'Wave Breaker'], [50, H, 'Tide Turner'], [200, B, 'Breakwater']]);
  for (const [id, el] of Object.entries(elites || {})) {
    fam(`elite_${id}`, 'life', 'bosses', [[25, E, `${el.name} Hunter`], [250, N, `${el.name} Bane`], [1000, H, `${el.name} Nemesis`]]);
    for (const a of ACHIEVEMENTS.slice(-3)) a.desc = `Defeat ${fmtN(a.cond.value)} ${el.name} elites (all runs).`;
  }
  // every enemy type: a common hunt and a long one (bosses have their own section)
  for (const [id, e] of Object.entries(enemies)) {
    if (e.noAchievement) continue;
    const nm = e.name, pl = nm.endsWith('s') ? nm : nm + 's';
    add(`kill_${id}_300`, `${nm} Hunter`, { scope: 'life', stat: 'kill_' + id, value: 300 }, E, 'combat', { desc: `Defeat 300 ${pl} (all runs)` });
    add(`kill_${id}_3000`, `${nm} Exterminator`, { scope: 'life', stat: 'kill_' + id, value: 3000 }, H, 'combat', { desc: `Defeat 3,000 ${pl} (all runs)` });
  }

  // ================================================================== BOSSES & ELITES
  fam('bossKills', 'life', 'bosses', [[1, E, 'Bigger They Are'], [5, N, 'Giant Slayer', { character: 'bulwark' }], [20, H, 'Boss Breaker'], [60, B, 'Boss Rush'], [150, X, 'Bosses Fear You']]);
  fam('bossKills', 'run', 'bosses', [[7, H, 'Full Circle'], [14, B, 'Double Crown'], [21, X, 'Triple Crown']]);
  fam('finalBossKills', 'life', 'bosses', [[1, H, 'Sovereign Slayer', { character: 'echo' }], [5, B, 'Regicide Routine'], [15, X, 'The Apex is Prey']]);
  fam('eliteKills', 'life', 'bosses', [[10, E, 'Elite Stalker'], [75, N, 'Elite Breaker', { character: 'sol' }], [250, H, 'Elite Collector'], [1000, B, 'Elite Purge'], [3000, X, 'No Such Thing as Elite']]);
  fam('eliteKills', 'run', 'bosses', [[100, N, 'Elite Night'], [500, H, 'Elite Massacre'], [2000, B, 'Crème de la Crème']]);
  fam('championKills', 'life', 'bosses', [[1, E, 'Champion Challenger'], [5, N, 'Champion Slayer', { tome: 'chaos' }], [40, H, 'Champion Breaker'], [120, B, 'Champion of Champions'], [300, X, 'Undisputed']]);
  fam('quickBosses', 'life', 'bosses', [[1, H, 'Speed Kill'], [10, B, 'Boss Blender'], [50, X, 'Thirty Seconds or Less']]);
  fam('flawlessBosses', 'life', 'bosses', [[1, H, 'Untouched'], [10, B, 'Dance Partner']]);
  for (const [id, b] of Object.entries(bosses)) {
    const fin = !!b.final;
    add(`boss_${id}_1`, `${b.name}: Felled`, { scope: 'life', stat: 'boss_' + id, value: 1 }, fin ? H : E, 'bosses', { desc: `Defeat ${b.name}` });
    add(`boss_${id}_10`, `${b.name}: Routine`, { scope: 'life', stat: 'boss_' + id, value: 10 }, fin ? B : N, 'bosses', { desc: `Defeat ${b.name} 10 times (all runs)` });
    add(`quick_${id}_1`, `${b.name}: Blitz`, { scope: 'life', stat: 'quick_' + id, value: 1 }, fin ? X : H, 'bosses', { desc: `Defeat ${b.name} within 30 seconds of its arrival` });
    add(`bossLoop_${id}_1`, `${b.name}: Encore`, { scope: 'life', stat: 'bossLoop_' + id, value: 1 }, fin ? X : B, 'bosses', { desc: `Defeat ${b.name} in Loop 2 or later` });
  }

  // ================================================================== STAGES & EXPLORATION
  fam('stagesCleared', 'life', 'stages', [[1, E, 'Pathfinder', { character: 'kestrel' }], [10, N, 'Wayfarer', { character: 'spark' }], [40, H, 'Seasoned Traveller'], [120, B, 'Map Maker'], [300, X, 'Seen It All']]);
  fam('stageReached', 'run', 'stages', [
    [2, E, 'Out of the Meadow'], [3, E, 'Cold Reception', { character: 'glacia' }], [4, N, 'Into the Hollow', { character: 'nyx' }], [6, N, 'Edge of the Void'], [7, N, 'Throne Room'], [8, H, 'Second Lap'],
    [10, H, 'Deep Diver'], [12, B, 'Into the Abyss'], [14, B, 'The Long Way Down'], [16, X, 'Beyond the Second Crown'], [21, X, 'Third Time’s the Charm'],
  ]);
  fam('runTime', 'run', 'stages', [[600, E, 'Ten Minutes of Fame'], [1200, N, 'Survivor', { character: 'kaze' }], [2700, H, 'Endurance'], [4500, B, 'Marathon'], [7200, X, 'Two-Hour Siege']]);
  fam('loopsCompleted', 'life', 'stages', [[1, H, 'Beyond the End'], [3, B, 'Loop de Loop'], [10, X, 'Eternal Recurrence']]);
  fam('runsWon', 'life', 'stages', [[1, H, 'Champion'], [10, B, 'Habitual Winner'], [30, X, 'Dynasty']]);
  fam('runs', 'life', 'stages', [[1, E, 'The Journey Begins'], [10, E, 'Frequent Visitor'], [50, N, 'Dedicated'], [150, H, 'Addicted'], [500, B, 'Lifer']]);
  fam('deaths', 'life', 'stages', [[1, E, 'Learning Experience'], [25, N, 'Try, Try Again'], [100, H, 'Death is a Teacher']]);
  fam('jumps', 'life', 'stages', [[500, E, 'Springy'], [5000, N, 'Kangaroo Court'], [30000, H, 'Gravity is Optional']]);
  fam('bhops', 'life', 'stages', [[50, E, 'Hop Along'], [500, N, 'Speedrunner'], [3000, H, 'Strafe Jumper'], [15000, B, 'Frictionless']]);
  fam('bhopMax', 'run', 'stages', [[150, E, 'Picking Up Speed'], [200, N, 'Double Time'], [300, H, 'Mach Bonk'], [400, B, 'Light Speed Rabbit']]);
  fam('jumpPads', 'life', 'stages', [[10, E, 'Boing'], [100, N, 'Frequent Flyer'], [500, H, 'Air Traffic']]);
  fam('overtimes', 'life', 'stages', [[1, E, 'Overtime'], [10, N, 'Living on Borrowed Time'], [50, H, 'Clock Watcher']]);
  fam('overtimeTime', 'run', 'stages', [[30, N, 'Borrowed Seconds'], [90, H, 'Reaper Dodger'], [150, B, 'Stubborn'], [240, X, 'Time is a Suggestion']]);
  fam('flawlessStages', 'life', 'stages', [[1, N, 'Not a Scratch'], [10, H, 'Ghost Run'], [50, B, 'Untouchable']]);
  fam('speedClears', 'life', 'stages', [[1, N, 'In and Out'], [10, H, 'Express Lane'], [50, B, 'Speed Demon']]);
  fam('redPortals', 'life', 'stages', [[1, E, 'Red Detour'], [10, N, 'Market Regular'], [40, H, 'Devil’s Commute']]);
  for (const [order, st] of stages.entries()) {
    const fin = !!st.final;
    add(`clear_${st.id}_1`, `${st.name}: Explorer`, { scope: 'life', stat: 'clear_' + st.id, value: 1 }, fin ? H : order >= 4 ? N : E, 'stages', { desc: `Clear ${st.name}` });
    add(`clear_${st.id}_15`, `${st.name}: Veteran`, { scope: 'life', stat: 'clear_' + st.id, value: 15 }, fin ? B : H, 'stages', { desc: `Clear ${st.name} 15 times (all runs)` });
    add(`fast_${st.id}_1`, `${st.name}: Sprint`, { scope: 'life', stat: 'fast_' + st.id, value: 1 }, fin ? X : order >= 4 ? B : H, 'stages', { desc: `Clear ${st.name} in under 5 minutes` });
    add(`flawless_${st.id}_1`, `${st.name}: Spotless`, { scope: 'life', stat: 'flawless_' + st.id, value: 1 }, fin ? X : order >= 4 ? B : H, 'stages', { desc: `Clear ${st.name} without taking any damage` });
    add(`clearLoop_${st.id}_1`, `${st.name}: Revisited`, { scope: 'life', stat: 'clearLoop_' + st.id, value: 1 }, fin ? X : B, 'stages', { desc: `Clear ${st.name} in Loop 2 or later` });
  }

  // ================================================================== LOOT & GOLD
  fam('chests', 'life', 'loot', [[10, E, 'Treasure Seeker'], [100, N, 'Lid Lifter', { character: 'mimic' }], [500, H, 'Chest Connoisseur'], [1500, B, 'Chest Hoarder'], [4000, X, 'Dragon’s Hoard']]);
  fam('chests', 'run', 'loot', [[30, N, 'Shopping Spree'], [80, H, 'Clearance Sale'], [200, B, 'Black Friday']]);
  fam('largeChests', 'life', 'loot', [[5, E, 'Big Box Energy'], [50, N, 'Upsized'], [250, H, 'Family Pack']]);
  fam('specialChests', 'life', 'loot', [[1, E, 'Ooh, Shiny'], [10, N, 'Rarity Hunter'], [50, H, 'Golden Touch'], [200, B, 'Jackpot Junkie']]);
  fam('coinsSpent', 'life', 'loot', [[1000, E, 'Pocket Change'], [25000, N, 'Big Spender'], [250000, H, 'High Roller'], [2500000, B, 'Whale'], [25000000, X, 'Economy Breaker']]);
  fam('coinsRun', 'run', 'loot', [[1000, E, 'Coin Purse'], [10000, N, 'Gold Rush'], [100000, H, 'Treasure Trove'], [1000000, B, 'Scrooge']]);
  fam('items_common', 'life', 'loot', [[50, E, 'Trinket Collector'], [500, N, 'Junk Drawer'], [2000, H, 'Garage Sale']]);
  fam('items_rare', 'life', 'loot', [[25, E, 'Rare Finds'], [250, N, 'Blue Period'], [1000, H, 'Rarely Rare']]);
  fam('items_epic', 'life', 'loot', [[10, N, 'Epic Hoard'], [100, H, 'Purple Rain'], [500, B, 'Epic Saga']]);
  fam('items_legendary', 'life', 'loot', [[1, N, 'Legend Seeker'], [25, H, 'Legendary Luck'], [150, B, 'Myth Maker']]);
  fam('itemsHeld', 'run', 'loot', [[20, E, 'Packrat', { character: 'tinker' }], [40, N, 'Pockets Full'], [80, H, 'Walking Inventory'], [150, B, 'Overencumbered'], [250, X, 'Bag of Holding']]);
  fam('legendaryHeld', 'run', 'loot', [[2, N, 'Living Legend'], [5, H, 'Legendary Lineup'], [10, B, 'Hall of Legends'], [20, X, 'Pantheon']]);
  fam('shopVisits', 'life', 'loot', [[10, N, 'Regular Customer'], [50, H, 'Loyalty Card']]);
  fam('shopBuys', 'life', 'loot', [[5, N, 'Paying Customer'], [50, H, 'Shopaholic'], [200, B, 'Market Mogul']]);
  fam('mythicsBought', 'life', 'loot', [[1, N, 'First Curse'], [20, H, 'Curse Collector'], [60, B, 'Cursed Wardrobe']]);
  fam('mythicHeld', 'run', 'loot', [[1, N, 'Touched by Myth'], [3, H, 'Triple Curse'], [6, B, 'Cursed Beyond Repair']]);
  fam('devilMarks', 'life', 'loot', [[10, N, 'Devil’s Bargain'], [50, H, 'Devil’s Accountant']]);
  fam('itemMagnets', 'life', 'loot', [[1, H, 'Over the Rainbow'], [5, B, 'Rainbow Chaser'], [20, X, 'Pot of Gold']]);
  fam('powerups', 'life', 'loot', [[5, E, 'Power Surge'], [50, N, 'Buff Stacker'], [250, H, 'Always Empowered']]);
  fam('discovered', 'life', 'loot', [[25, E, 'Curious'], [75, N, 'Cataloguer'], [150, H, 'Encyclopedist'], [220, B, 'Completionist']]);
  for (const [id, name, desc, cond, item] of MYTHIC_UNLOCKS) add(id, name, cond, cond.value >= 10 || cond.stat === 'finalBossKills' || cond.stat === 'stageReached' ? H : N, 'loot', { desc, reward: { item } });

  // ================================================================== POWER & BUILD
  fam('level', 'run', 'power', [[15, E, 'Power Spike'], [30, N, 'Scholar', { character: 'rook' }], [50, H, 'Ascendant'], [75, B, 'Demigod'], [100, X, 'Triple Digits']]);
  fam('levelUps', 'life', 'power', [[50, E, 'Growth Spurt'], [500, N, 'Ever Upward'], [2500, H, 'Level Grinder'], [10000, B, 'Experience Itself']]);
  fam('shrinesUsed', 'life', 'power', [[10, E, 'Pilgrim'], [100, N, 'Devout'], [500, H, 'High Priest']]);
  fam('pillarsCharged', 'life', 'power', [[100, H, 'Pillar of the Community'], [400, B, 'Pillar Man']]);
  fam('goldenPillars', 'life', 'power', [[5, N, 'Gilded'], [25, H, 'Golden Child'], [100, B, 'Golden Age']]);
  fam('phoenixRevives', 'life', 'power', [[1, N, 'Rise Again'], [10, H, 'Ashes to Ashes'], [50, B, 'Immortal Bird']]);
  fam('charactersUnlocked', 'life', 'power', [[5, E, 'Squad Up'], [10, N, 'Full House'], [17, H, 'Full Roster']]);
  fam('stackMax', 'run', 'power', [[5, E, 'Stack Overflow'], [10, N, 'Double Digits'], [25, H, 'One-Trick Pony'], [50, B, 'All In']]);
  fam('uniqueItems', 'run', 'power', [[25, N, 'Variety Pack'], [60, H, 'Eclectic'], [100, B, 'Museum Curator'], [150, X, 'A Bit of Everything']]);

  // ================================================================== WEAPONS & TOMES
  fam('weapons', 'run', 'weapons', [[4, E, 'Fully Armed']]);
  fam('weaponLevel', 'run', 'weapons', [[10, E, 'Weapon Training'], [25, N, 'Weapon Master'], [40, H, 'Armory Overload'], [50, B, 'Maxed Out']]);
  fam('tomeLevel', 'run', 'weapons', [[5, E, 'Bookworm'], [15, N, 'Studious'], [30, H, 'Librarian'], [50, B, 'Living Grimoire']]);
  fam('tome_chaos', 'run', 'weapons', [[1, N, 'Chaos Curious'], [10, H, 'Agent of Chaos'], [25, B, 'Chaos Incarnate'], [50, X, 'Embrace the Void']]);
  for (const [id, w] of Object.entries(weapons || {})) {
    add(`wk_${id}_500`, `${w.name}: Initiate`, { scope: 'life', stat: 'wk_' + id, value: 500 }, E, 'weapons', { desc: `Defeat 500 enemies with ${w.name} (all runs)` });
    add(`wk_${id}_5000`, `${w.name}: Veteran`, { scope: 'life', stat: 'wk_' + id, value: 5000 }, H, 'weapons', { desc: `Defeat 5,000 enemies with ${w.name} (all runs)` });
    add(`wlv_${id}_30`, `${w.name}: Perfected`, { scope: 'run', stat: 'wlv_' + id, value: 30 }, H, 'weapons', { desc: `Raise ${w.name} to level 30 in a single run` });
  }
  for (const t of tomes || []) {
    if (t.id === 'chaos') continue;
    add(`tome_${t.id}_10`, `${t.name}: Studied`, { scope: 'run', stat: 'tome_' + t.id, value: 10 }, N, 'weapons', { desc: `Raise the ${t.name} to level 10 in a single run` });
    add(`tome_${t.id}_30`, `${t.name}: Mastered`, { scope: 'run', stat: 'tome_' + t.id, value: 30 }, B, 'weapons', { desc: `Raise the ${t.name} to level 30 in a single run` });
  }

  // ================================================================== CO-OP
  fam('coopRuns', 'life', 'coop', [[1, E, 'Better Together'], [10, N, 'Squad Goals'], [50, H, 'Band of Bonkers'], [200, B, 'Inseparable']]);
  fam('coopStages', 'life', 'coop', [[1, E, 'Team Effort'], [10, N, 'Road Trip'], [50, H, 'Fellowship'], [200, B, 'Old Companions']]);
  fam('coopBossKills', 'life', 'coop', [[1, N, 'Gang Up'], [10, H, 'Boss Raid'], [50, B, 'Raid Leader']]);
  fam('coopWins', 'life', 'coop', [[1, H, 'Victory Shared'], [5, B, 'Dream Team'], [20, X, 'Legends Together']]);
  fam('revives', 'life', 'coop', [[1, E, 'Get Up!'], [10, N, 'Field Medic'], [50, H, 'Guardian Angel'], [200, B, 'No One Left Behind']]);
  fam('revived', 'life', 'coop', [[1, E, 'Thanks, Buddy'], [10, N, 'Frequent Patient'], [50, H, 'Professional Corpse']]);
  fam('coop4Runs', 'life', 'coop', [[1, N, 'Full Party'], [10, H, 'Four Horsemen']]);
  fam('coopStage', 'run', 'coop', [[3, N, 'Duo Diver'], [7, H, 'Throne Together'], [10, B, 'Second Lap Squad'], [14, X, 'Brothers in Bonk']]);

  // ================================================================== RANKED
  fam('rankedMatches', 'life', 'ranked', [[1, E, 'Into the Arena'], [25, N, 'Arena Regular'], [100, H, 'Gladiator']]);
  fam('rankedWins', 'life', 'ranked', [[1, N, 'First Victory'], [10, H, 'Contender'], [50, B, 'Champion of the Arena'], [150, X, 'Arena Legend']]);

  // ================================================================== FEATS
  fam('flawlessStreak', 'run', 'feats', [[2, B, 'Perfect Pair'], [5, X, 'Flawless Five']]);
  fam('fastWin50', 'life', 'feats', [[1, B, 'Speedrunner’s Crown']]);
  fam('fastWin40', 'life', 'feats', [[1, X, 'Any% World Record']]);
  fam('glassWin', 'life', 'feats', [[1, X, 'Glass Cannon']]);
  fam('noChestStage', 'run', 'feats', [[3, H, 'Ascetic'], [5, B, 'Vow of Poverty'], [7, X, 'Monk of the Empty Chest']]);
  fam('minimalistStage', 'run', 'feats', [[7, X, 'Minimalist']]);

  // ================================================================== SURVIVORS
  // the survivor's own item, for their first signature achievement
  const SIGNATURE_ITEM = {
    vanguard: 'hunters_scope', bonker: 'bonk_bat', pyra: 'magma_heart', glacia: 'frozen_tear', kestrel: 'wind_sigil', tinker: 'drone_swarm', kaze: 'monk_beads',
    morrow: 'soul_lantern', bulwark: 'titan_plating', nyx: 'reapers_edge', sol: 'sunfire_cape', rook: 'blood_quill', vex: 'plague_mask', echo: 'chrono_watch',
    grizzle: 'grave_tome', spark: 'storm_crown', mimic: 'golden_trophy',
  };
  // every survivor: eight mastery steps
  const MASTERY = [
    ['kills', 'life', 500, E, 'Recruit'], ['stagesCleared', 'life', 10, N, 'Wanderer'], ['level', 'run', 40, N, 'Prodigy'], ['bossKills', 'life', 15, H, 'Boss Hunter'],
    ['finalBossKills', 'life', 1, H, 'Crowned'], ['stageReached', 'run', 10, B, 'Deep Delver'], ['kills', 'life', 50000, B, 'Legend'], ['stageReached', 'run', 14, X, 'Myth'],
  ];
  // skins: five tailored feats per survivor, Easy → Extreme ([stat, scope, value])
  const SKIN_FEATS = {
    vanguard: [['crits', 'life', 1000], ['abilityKills', 'life', 1500], ['clear_peaks', 'life', 5], ['maxHit', 'life', 10000000], ['ultKills', 'life', 20000]],
    bonker: [['kills', 'life', 2000], ['burnKills', 'life', 300], ['clear_peaks', 'life', 5], ['clear_hollow', 'life', 15], ['championKills', 'life', 100]],
    pyra: [['burnKills', 'life', 500], ['freezes', 'life', 200], ['ultKills', 'life', 2000], ['phoenixRevives', 'life', 10], ['burnKills', 'life', 50000]],
    kestrel: [['crits', 'life', 1500], ['clear_peaks', 'life', 3], ['eliteKills', 'life', 500], ['clear_hollow', 'life', 15], ['maxHit', 'life', 1000000000]],
    tinker: [['chests', 'life', 50], ['deployKills', 'life', 1000], ['clear_caldera', 'life', 5], ['deployKills', 'life', 20000], ['coinsRun', 'run', 1000000]],
    glacia: [['burnKills', 'life', 200], ['freezes', 'life', 1000], ['clear_peaks', 'life', 10], ['freezes', 'life', 15000], ['stageReached', 'run', 16]],
    kaze: [['bhops', 'life', 200], ['jumps', 'life', 5000], ['abilityKills', 'life', 5000], ['bhopMax', 'run', 350], ['flawlessStages', 'life', 25]],
    morrow: [['raised', 'life', 100], ['clear_peaks', 'life', 5], ['clear_caldera', 'life', 10], ['raised', 'life', 5000], ['raised', 'life', 25000]],
    bulwark: [['kills', 'life', 3000], ['clear_peaks', 'life', 5], ['clear_caldera', 'life', 10], ['dps', 'run', 2500000], ['flawlessBosses', 'life', 10]],
    nyx: [['executes', 'life', 200], ['crits', 'life', 10000], ['executes', 'life', 3000], ['quickBosses', 'life', 10], ['executes', 'life', 30000]],
    sol: [['kills', 'life', 2000], ['clear_void', 'life', 3], ['clear_peaks', 'life', 15], ['burnKills', 'life', 10000], ['finalBossKills', 'life', 10]],
    rook: [['clear_dunes', 'life', 3], ['clear_peaks', 'life', 5], ['crits', 'life', 50000], ['maxHit', 'life', 100000000], ['maxHit', 'life', 10000000000]],
    vex: [['poisonKills', 'life', 300], ['freezes', 'life', 500], ['burnKills', 'life', 3000], ['poisonKills', 'life', 25000], ['poisonKills', 'life', 100000]],
    echo: [['abilitiesUsed', 'life', 500], ['clear_void', 'life', 5], ['runTime', 'run', 3600], ['speedClears', 'life', 20], ['runTime', 'run', 7200]],
    grizzle: [['kills', 'life', 2000], ['clear_peaks', 'life', 5], ['clear_hollow', 'life', 10], ['ultKills', 'life', 8000], ['championKills', 'life', 150]],
    spark: [['crits', 'life', 2000], ['abilityKills', 'life', 3000], ['hugeWaves', 'life', 30], ['clear_peaks', 'life', 25], ['dps', 'run', 25000000]],
    mimic: [['chests', 'life', 50], ['coinsSpent', 'life', 50000], ['devilMarks', 'life', 15], ['specialChests', 'life', 60], ['coinsRun', 'run', 2000000]],
  };
  const stageName = Object.fromEntries(stages.map((s) => [s.id, s.name]));
  const skinDesc = (stat, scope, v) => {
    if (stat.startsWith('clear_')) return `Clear ${stageName[stat.slice(6)]} ${v > 1 ? v + ' times' : ''}`.trim() + (v > 1 ? ' (all runs)' : '');
    return (LABEL[stat] ? LABEL[stat](v) : stat) + (scope === 'run' ? ' in a single run' : v > 1 && !RUNLIKE.has(stat) && stat !== 'maxHit' ? ' (all runs)' : '');
  };
  for (const c of characters) {
    const nm = charNames[c];
    MASTERY.forEach(([stat, scope, value, diff, title], i) =>
      add(`${c}_m${i + 1}`, `${nm}: ${title}`, { scope, stat, value, char: c }, diff, 'survivors', i === 0 && SIGNATURE_ITEM[c] ? { reward: { item: SIGNATURE_ITEM[c] } } : {}));
    (SKIN_FEATS[c] || []).forEach(([stat, scope, value], i) => {
      const a = add(`${c}_skin${i + 1}`, `${nm}: Skin ${i + 1}`, { scope, stat, value, char: c }, i, 'skins', { reward: { costume: `${c}:${i + 1}` } });
      a.desc = `As ${nm}: ${skinDesc(stat, scope, value).replace(/^./, (m) => m.toLowerCase())}.`;
    });
  }

  // ================================================================== exactly 808
  // spare feats fill up (or the tail is trimmed) so the total never drifts when content changes
  const SPARE = [
    ['kills', 'life', 300000, X, 'Grim Statistic', 'combat'], ['chests', 'life', 8000, X, 'Lid Legend', 'loot'], ['crits', 'life', 1500000, X, 'Crit Lord', 'combat'],
    ['jumps', 'life', 100000, B, 'Moon Shoes', 'stages'], ['bhops', 'life', 50000, X, 'Rabbit God', 'stages'], ['runs', 'life', 1000, X, 'Ten Thousand Hours', 'stages'],
    ['eliteKills', 'life', 8000, X, 'Elite Extinction', 'bosses'], ['shrinesUsed', 'life', 2000, B, 'Saint', 'power'], ['levelUps', 'life', 30000, X, 'Infinite Growth', 'power'],
    ['coopRuns', 'life', 500, X, 'Co-op Lifer', 'coop'], ['revives', 'life', 500, X, 'Lazarus Engine', 'coop'], ['abilitiesUsed', 'life', 200000, X, 'Thumbs of Steel', 'combat'],
    ['damageDealt', 'life', 1000000000000, X, 'Cosmic Damage', 'combat'], ['maxHit', 'life', 100000000000, X, 'Reality Splitter', 'combat'], ['coinsSpent', 'life', 100000000, X, 'Gold Standard', 'loot'],
    ['bossKills', 'life', 400, X, 'Boss Graveyard', 'bosses'], ['stagesCleared', 'life', 800, X, 'Cartographer of Worlds', 'stages'], ['flawlessStages', 'life', 200, X, 'Phantom Walker', 'stages'],
    ['speedClears', 'life', 200, X, 'Blur', 'stages'], ['executes', 'life', 60000, X, 'Death’s Bookkeeper', 'combat'], ['freezes', 'life', 80000, X, 'Eternal Winter', 'combat'],
    ['burnKills', 'life', 80000, X, 'Sun Eater', 'combat'], ['poisonKills', 'life', 80000, X, 'Blight', 'combat'], ['hugeWaves', 'life', 600, X, 'Tsunami Rider', 'combat'],
    ['itemKills', 'life', 300000, X, 'Autopilot', 'combat'], ['ultKills', 'life', 80000, X, 'Doomsday Clock', 'combat'],
  ];
  let k = 0;
  while (ACHIEVEMENTS.length < TOTAL_ACHIEVEMENTS && k < SPARE.length) {
    const [stat, scope, value, diff, name, cat] = SPARE[k++];
    add(`${stat}_${scope}_${value}`, name, { scope, stat, value }, diff, cat);
  }
  while (ACHIEVEMENTS.length > TOTAL_ACHIEVEMENTS) {
    // trim the plainest entries first (enemy hunts), never anything that unlocks something
    const i = ACHIEVEMENTS.findLastIndex((a) => a.cond.stat.startsWith('kill_') && a.cond.value === 3000 && !Object.keys(a.reward).length);
    ACHIEVEMENTS.splice(i < 0 ? ACHIEVEMENTS.length - 1 : i, 1);
  }
  return ACHIEVEMENTS;
}

/** Skin achievements are named after the skin they unlock (skins.js names them; called once by the UI). */
export function nameSkinAchievements(skinName) {
  for (const a of ACHIEVEMENTS) {
    if (!a.reward.costume) continue;
    const [c, i] = a.reward.costume.split(':');
    a.name = `${gen?.charNames?.[c] || c}: ${skinName(c, +i)}`;
  }
}

/**
 * Item locks: every item without a reward of its own (expansion items + the classic unlockables)
 * goes to an achievement, harder ones for better items. The very best legendaries sit on the
 * Extreme section. Skins, survivor unlocks and co-op achievements hand out no items (so nothing
 * strong is only reachable with friends).
 */
export const BASE_LOCKED = ['piggy_bank', 'golden_idol', 'phoenix_feather', 'chrono_crown', 'godslayer', 'celestial_wings', 'adrenal_gland',
  'hunters_scope', 'bonk_bat', 'magma_heart', 'frozen_tear', 'wind_sigil', 'drone_swarm', 'monk_beads', 'soul_lantern', 'titan_plating', 'reapers_edge'];
const TOP_LEGENDARIES = ['war_avatar', 'divine_wrath', 'godslayer', 'starfall', 'infinity_loop', 'world_eater', 'gods_eye', 'void_heart', 'eternal_flame',
  'thunder_anvil', 'necronomicon', 'fate_dice', 'hourglass_ages', 'time_crystal', 'ragnarok_horn', 'prism'];
const RARITY_RANK = { legendary: 3, epic: 2, rare: 1, common: 0 };
export function assignItemRewards(items) {
  const given = new Set(ACHIEVEMENTS.map((a) => a.reward.item).filter(Boolean));
  const pool = items.filter((it) => (it.ext || BASE_LOCKED.includes(it.id)) && it.rarity !== 'mythic' && !given.has(it.id));
  const top = (id) => (TOP_LEGENDARIES.includes(id) ? TOP_LEGENDARIES.length - TOP_LEGENDARIES.indexOf(id) : 0);
  pool.sort((a, b) => RARITY_RANK[b.rarity] - RARITY_RANK[a.rarity] || top(b.id) - top(a.id));
  const slots = ACHIEVEMENTS.filter((a) => !Object.keys(a.reward).length && a.cat !== 'coop' && a.cat !== 'ranked' && a.cat !== 'skins')
    .map((a, i) => ({ a, i })).sort((x, y) => y.a.diff - x.a.diff || x.i - y.i).map((x) => x.a);
  const step = slots.length / Math.max(1, pool.length);
  pool.forEach((it, i) => { slots[Math.min(slots.length - 1, Math.floor(i * step))].reward.item = it.id; });
}
