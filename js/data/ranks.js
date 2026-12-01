// Ranked tiers by Elo (everyone starts at 1000 = Silver II, the middle of the ladder).
// Each tier has three divisions (III → II → I); Grandmaster has none.
export const RANK_TIERS = [
  { id: 'bronze', name: 'Bronze', min: 0, color: '#c07a45', glow: '#ff9d5c', icon: '🥉' },
  { id: 'silver', name: 'Silver', min: 850, color: '#b9c4d0', glow: '#e4eef8', icon: '🥈' },
  { id: 'gold', name: 'Gold', min: 1100, color: '#ffc93c', glow: '#ffe28a', icon: '🥇' },
  { id: 'platinum', name: 'Platinum', min: 1300, color: '#4fe0c8', glow: '#9fffee', icon: '💠' },
  { id: 'diamond', name: 'Diamond', min: 1500, color: '#6cb2ff', glow: '#b8dcff', icon: '💎' },
  { id: 'master', name: 'Master', min: 1700, color: '#c46bff', glow: '#e3b5ff', icon: '👑' },
  { id: 'grandmaster', name: 'Grandmaster', min: 1900, color: '#ff4f6d', glow: '#ffa3b3', icon: '🔥' },
];
const ROMAN = ['III', 'II', 'I'];

/** The tier and division of an Elo rating: { tier, div ('III' | 'II' | 'I' | ''), label, progress 0..1 to the next step }. */
export function rankOf(elo) {
  let i = RANK_TIERS.length - 1;
  while (i > 0 && elo < RANK_TIERS[i].min) i--;
  const tier = RANK_TIERS[i];
  const next = RANK_TIERS[i + 1];
  if (!next) return { tier, div: '', label: tier.name, progress: 1, next: null };
  const span = next.min - tier.min;
  const step = span / 3;
  const d = Math.min(2, Math.floor((elo - tier.min) / step));
  const lo = tier.min + d * step;
  return { tier, div: ROMAN[d], label: `${tier.name} ${ROMAN[d]}`, progress: Math.max(0, Math.min(1, (elo - lo) / step)), next: lo + step };
}

/** A small emblem (shield + icon) as HTML. */
export function rankEmblem(elo, size = 34) {
  const r = rankOf(elo);
  return `<span class="rk-emblem" style="--rc:${r.tier.color};--rg:${r.tier.glow};--sz:${size}px" title="${r.label}"><i>${r.tier.icon}</i>${r.div ? `<b>${r.div}</b>` : ''}</span>`;
}
