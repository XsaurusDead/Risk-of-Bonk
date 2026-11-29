// Survivor skins: 5 unlockable skins per survivor (each one a survivor achievement, Easy → Extreme), each with
// its own name and style (surface, attachments, aura and emote) from the BossKit survivor models
// (js/game/bosskit.js, `KIT.chars[id].skins`: [style, name]).
import { KIT } from '../game/bosskit.js';
import { COSTUMES } from '../game/models.js';

export const STYLE_INFO = {
  classic: { swatch: null, desc: 'The base design. Emote: a friendly wave.' },
  rival: { swatch: '#ff3a5a', desc: 'Swapped colours, a red outline and red speed streaks around the body. Emote: turns side-on, beckons and puffs up with a shockwave.' },
  frost: { swatch: '#bfe8ff', desc: 'A frost-glazed surface with glittering ice, an ice crown and drifting snow. Emote: shivers, throws the arms open and breathes out a frost cloud.' },
  inferno: { swatch: '#ff5a10', desc: 'Charred, with flowing lava cracks, three circling flames and rising embers. Emote: crouches, then erupts upward in a burst of fire.' },
  void: { swatch: '#8a4aff', desc: 'Skin of starry sky, a violet outline, three shadow orbs and a veil of smoke. Emote: a cape swing and a spin, sinks into the ground and rises again.' },
  gold: { swatch: '#ffd23c', desc: 'Polished gold, a jewelled crown with a turning halo, and sparkles. Emote: a hop and a victory fist, the other hand on the hip.' },
  neon: { swatch: '#2affe8', desc: 'Glowing circuit lines, holo rings around the hips, a visor band and a pink outline. Emote: a choppy glitch dance with neon rings.' },
  bloom: { swatch: '#ffb0d0', desc: 'Pastel colours, a flower wreath and falling petals. Emote: a pirouette in a rain of petals.' },
  spectral: { swatch: '#9affe8', desc: 'A translucent ghost body with three circling will-o\'-wisps. Emote: floats up and sends out a ghostly wave.' },
};
const FALLBACK = ['rival', 'frost', 'inferno', 'void', 'gold'];

/** Style key of skin `i` (0 = Classic) of survivor `cid`. */
export function skinStyle(cid, i) {
  if (!i) return 'classic';
  return KIT.chars?.[cid]?.skins?.[i - 1]?.[0] || FALLBACK[i - 1] || 'classic';
}
/** Display name ("Crimson Protocol", "Neon Vanguard", …; skin 0 is "Classic"). */
export function skinName(cid, i) {
  if (!i) return 'Classic';
  return KIT.chars?.[cid]?.skins?.[i - 1]?.[1] || COSTUMES[i]?.name || 'Skin ' + i;
}
export const skinSwatch = (cid, i, fallback) => STYLE_INFO[skinStyle(cid, i)]?.swatch || fallback;
export const skinDesc = (cid, i) => STYLE_INFO[skinStyle(cid, i)]?.desc || '';
/** "Classic Vanguard" / "Crimson Protocol". */
export const skinTitle = (cid, i, charName) => (i ? skinName(cid, i) : 'Classic ' + charName);
