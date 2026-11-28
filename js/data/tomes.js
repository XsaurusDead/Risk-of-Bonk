// Megabonk-style tomes and weapon levels.
//
// Level-ups offer tomes, weapons, or a mix of both (random each time).
// - Tomes: up to 4 different tomes per run, each up to level 99. Every pick is
//   +1 tome level; the roll's rarity decides how much of the effect you get.
// - Weapons: your survivor's Primary, Ability 1, Ability 2 and Ultimate, each up
//   to level 50. Every pick improves one stat of that weapon (rarity scales it),
//   and every 10th level adds a flat +10% damage bonus.

export const TOME_SLOTS = 4;
export const TOME_MAX = 99;
export const WEAPON_MAX = 50;

/** Same rarity table as items: luck shifts the odds towards the rarer rolls. */
export const ROLL_RARITY = {
  common: { weight: 62, mult: 1 },
  rare: { weight: 26, mult: 1.6 },
  epic: { weight: 9, mult: 2.4 },
  legendary: { weight: 3, mult: 4 },
};

const pct = (v) => `${Math.round(v * 1000) / 10}%`;
/** Tome of Evasion: rating -> evasion chance (diminishing returns, max 97%). */
const evade = (v) => Math.min(0.97, 1 - 1 / (1 + Math.max(0, v)));
/**
 * Tome of Chaos (and other `difficulty` sources): the raw bonus turns into a difficulty
 * multiplier with diminishing returns, so stacking it is clearly harder but never hopeless:
 * +7% -> x1.05, +70% (about 5 picks) -> x1.40, +150% -> x1.69, +300% -> x2.04.
 */
export const chaosMult = (v) => 1 + 0.75 * Math.log(1 + Math.max(0, v));

// base = value of a common roll. `total` formats the summed value for the HUD/inventory.
export const TOMES = [
  { id: 'power', name: 'Tome of Power', icon: 1098, base: 0.08, stat: 'damage', fmt: (v) => `+${pct(v)} damage` },
  { id: 'precision', name: 'Tome of Precision', icon: 1173, base: 0.035, stat: 'crit', fmt: (v) => `+${pct(v)} crit chance`, note: 'Crit chance above 100% turns into extra crit damage.' },
  // evasion: diminishing returns (1 - 1/(1 + v)), capped at 97% evasion (v = 97/3)
  { id: 'evasion', name: 'Tome of Evasion', icon: 1078, base: 0.05, stat: 'dodge', cap: 0.97 / 0.03, fmt: (v) => `${pct(evade(v))} evasion`, pick: (v, cur) => `evasion ${pct(evade(cur))} → ${pct(evade(cur + v))}`, note: 'Diminishing returns, maxes out at 97% evasion.' },
  { id: 'bulwark', name: 'Tome of Defense', icon: 1099, base: 5, stat: 'armor', fmt: (v) => `+${Math.round(v * 10) / 10} armor` },
  { id: 'greed', name: 'Tome of Greed', icon: 160, base: 0.1, stat: 'gold', fmt: (v) => `+${pct(v)} gold` },
  { id: 'multishot', name: 'Tome of Multishot', icon: 1134, base: 0.15, stat: 'projectiles', fmt: (v) => `+${Math.round(v * 100) / 100} projectiles`, note: 'Fractions give a chance to fire one more.' },
  { id: 'fury', name: 'Tome of Fury', icon: 1100, base: 0.065, stat: 'attackSpeed', fmt: (v) => `+${pct(v)} attack speed` },
  { id: 'skies', name: 'Tome of the Skies', icon: 1144, base: 0.2, stat: 'jumps', fmt: (v) => `+${Math.round(v * 100) / 100} jumps`, note: 'Every full 1.0 is one more jump.' },
  { id: 'fortune', name: 'Tome of Fortune', icon: 114, base: 0.07, stat: 'luck', fmt: (v) => `+${Math.round(v * 100) / 100} luck`, note: 'Better chest, Moai, item and tome/weapon roll odds.' },
  { id: 'wisdom', name: 'Tome of Wisdom', icon: 101, base: 0.08, stat: 'xp', fmt: (v) => `+${pct(v)} experience` },
  { id: 'vampire', name: 'Tome of Blood', icon: 1064, base: 0.006, stat: 'lifesteal', cap: 0.3, fmt: (v) => `+${pct(Math.min(v, 0.3))} life steal`, pick: (v, cur) => `+${pct(Math.min(v, 0.3 - cur))} life steal (${pct(Math.min(0.3, cur + v))} of max 30%)`, note: 'Heals a share of the damage you deal. Maxes out at 30% life steal.' },
  { id: 'aegis', name: 'Tome of the Aegis', icon: 1043, base: 0.04, stat: 'shield', fmt: (v) => `+${pct(v)} max HP as shield` },
  { id: 'giant', name: 'Tome of the Giant', icon: 1047, base: 0.05, stat: 'area', fmt: (v) => `+${pct(v)} size` },
  { id: 'magnet', name: 'Tome of Attraction', icon: 117, base: 0.6, stat: 'pickup', fmt: (v) => `+${Math.round(v * 10) / 10}m pickup range` },
  { id: 'vitality', name: 'Tome of Vitality', icon: 1042, base: 0.08, stat: 'maxHp', fmt: (v) => `+${pct(v)} max HP` },
  // unlockable (achievement "Chaos Seeker"): turns the whole game up. Common 7%, rare 11.2%,
  // epic 16.8%, legendary 28% per pick; no cap.
  { id: 'chaos', name: 'Tome of Chaos', icon: 1049, base: 0.07, stat: 'difficulty', fmt: (v) => `+${pct(chaosMult(v) - 1)} difficulty`, pick: (v, cur) => `difficulty +${pct(chaosMult(cur) - 1)} → +${pct(chaosMult(cur + v) - 1)}`, note: 'Stronger AND more enemies — more kills, more XP, more gold. Each pick adds a bit less, so it gets clearly harder without becoming hopeless.', unlock: 'chaos_seeker' },
  { id: 'agility', name: 'Tome of Agility', icon: 1170, base: 0.04, stat: 'moveSpeed', fmt: (v) => `+${pct(v)} movement speed`, note: 'Counts half past +100%.' },
];
export const TOME_BY_ID = Object.fromEntries(TOMES.map((t) => [t.id, t]));

/** Apply summed tome values to the stat modifier object used by Player.recalcStats. */
export function applyTomes(m, tomes) {
  for (const id in tomes) {
    const t = TOME_BY_ID[id];
    if (!t) continue;
    const v = t.cap !== undefined ? Math.min(tomes[id].value, t.cap) : tomes[id].value;
    switch (t.stat) {
      case 'damage': m.damage += v; break;
      case 'crit': m.crit += v; break;
      case 'dodge': m.tomeDodge += v; break;
      case 'armor': m.armor += v; break;
      case 'gold': m.coins += v; break;
      case 'projectiles': m.projectiles += v; break;
      case 'attackSpeed': m.attackSpeed += v; break;
      case 'jumps': m.jumps += Math.floor(v + 1e-6); break;
      case 'luck': m.luck += v; break;
      case 'xp': m.xp += v; break;
      case 'lifesteal': m.lifesteal += v; break;
      case 'shield': m.shield += v; break;
      case 'area': m.area += v; break;
      case 'pickup': m.pickup += v; break;
      case 'maxHp': m.maxHpPct += v; break;
      case 'difficulty': m.difficulty += v; break;
      case 'moveSpeed': m.moveSpeed += v <= 1 ? v : 1 + (v - 1) * 0.5; break;
    }
  }
}

// ---------------------------------------------------------------- weapons
// Up to 4 weapons: 'primary' (your survivor's main attack) + 3 picked from js/data/weapons.js.
// Abilities (Ability 1/2, Ultimate) don't level.
export const WEAPON_SLOTS = 4;
export const PRIMARY_UPS = ['dmg', 'rate', 'area', 'proj', 'crit'];

/** Stats a weapon level-up can improve (each weapon lists which ones apply). */
export const WEAPON_STATS = [
  { id: 'dmg', name: 'Damage', base: 0.1, weight: 4, fmt: (v) => `+${pct(v)} damage` },
  { id: 'rate', name: 'Fire rate', base: 0.07, weight: 3, fmt: (v) => `+${pct(v)} fire rate` },
  { id: 'area', name: 'Size', base: 0.07, weight: 2, fmt: (v) => `+${pct(v)} size` },
  { id: 'proj', name: 'Projectiles', base: 0.25, weight: 1.3, fmt: (v) => `+${Math.round(v * 100) / 100} projectiles` },
  { id: 'crit', name: 'Crit chance', base: 0.03, weight: 1.5, fmt: (v) => `+${pct(v)} crit chance` },
];

export const newWeapon = () => ({ level: 1, dmg: 0, rate: 0, area: 0, proj: 0, crit: 0 });

/** Derived multipliers for one weapon. Every 10th level adds +10% damage. */
export function weaponMods(w, baseCrit = 0) {
  if (!w) return { dmg: 1, area: 1, rate: 1, proj: 0, crit: baseCrit };
  const milestone = Math.floor(w.level / 10) * 0.1;
  return { dmg: (1 + w.dmg) * (1 + milestone), area: 1 + w.area, rate: 1 + w.rate, proj: w.proj, crit: w.crit + baseCrit };
}
