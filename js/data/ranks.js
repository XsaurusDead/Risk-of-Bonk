// Ranked tiers: every rank is 1000 points wide; a win is +100, a loss -100 (never below 0).
// Everyone starts at 0 (Bronze). Ultimate Bonker (6000+) is the top and has no ceiling.
//
// Each rank has its own animated emblem (from the artist's rank designs): assets/ranks/<id>.svg — replace a file with
// new art under the same name, or change `img` below to point at a PNG.
export const RANK_STEP = 1000;
export const RANK_TIERS = [
  { id: 'bronze', name: 'Bronze', min: 0, color: '#d08a52', glow: '#ffb27a' },
  { id: 'silver', name: 'Silber', min: 1000, color: '#c3ccd8', glow: '#eef4fb' },
  { id: 'gold', name: 'Gold', min: 2000, color: '#ffc93c', glow: '#ffe590' },
  { id: 'platinum', name: 'Platin', min: 3000, color: '#4fe0c8', glow: '#a8fff0' },
  { id: 'diamond', name: 'Diamant', min: 4000, color: '#6cb2ff', glow: '#bfe0ff' },
  { id: 'champion', name: 'Champion', min: 5000, color: '#c46bff', glow: '#e6b9ff' },
  { id: 'ultimate', name: 'Ultimate Bonker', min: 6000, color: '#ff4f6d', glow: '#ffb0bf' },
];
for (const t of RANK_TIERS) t.img = `assets/ranks/${t.id}.svg`;

/** The rank of a rating: { tier, label, into (points into the rank), progress 0..1, next (points of the next rank) }. */
export function rankOf(elo) {
  const e = Math.max(0, elo | 0);
  let i = RANK_TIERS.length - 1;
  while (i > 0 && e < RANK_TIERS[i].min) i--;
  const tier = RANK_TIERS[i];
  const next = RANK_TIERS[i + 1];
  const into = e - tier.min;
  return { tier, label: tier.name, into, progress: next ? Math.min(1, into / RANK_STEP) : 1, next: next ? next.min : null };
}

/** The rank emblem as an <img> (falls back to a coloured badge if the file is missing). */
export function rankEmblem(elo, size = 34) {
  const r = rankOf(elo);
  return `<img class="rk-emblem" src="${r.tier.img}" alt="${r.label}" title="${r.label}" style="width:${size}px;height:${size}px;--rc:${r.tier.color};--rg:${r.tier.glow}" onerror="this.replaceWith(Object.assign(document.createElement('span'),{className:'rk-emblem-fb',textContent:'${r.label[0]}',style:'width:${size}px;height:${size}px;background:${r.tier.color}'}))">`;
}
