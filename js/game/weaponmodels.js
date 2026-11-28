// 3D models for projectiles and weapon effects, built in Blender (tools/blender/weapons.py)
// into one library: assets/models/game/weapons.glb. Each top-level node is one model,
// pointing forward along +Z, about one unit long. They're loaded once at boot; until then
// (or if the file fails) the game falls back to its simple glowing shapes.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const lib = {};
const libLod = {}; // low-detail copies for far-away projectiles (weapons_lod.glb)

/** World size per unit of a projectile's `size` (so existing size values keep working). */
export const MODEL_SCALE = {
  bolt: 6, bullet: 4, fireball: 3.2, ice_shard: 4.2, arrow: 6.5, crossbow_bolt: 6, grenade: 2.4, wind: 5, skull: 3.4, knife: 6,
  hammer: 1, flask: 2.8, gear: 3.2, spear: 6, coin: 3.2, club: 3.2, orbit_blade: 1, axe: 4, earth_spike: 1, void_orb: 1,
};

export function preloadWeaponModels() {
  new GLTFLoader().loadAsync('assets/models/game/weapons_lod.glb').then((g) => {
    for (const o of g.scene.children.slice()) {
      o.position.set(0, 0, 0);
      libLod[o.name] = o;
    }
  }).catch(() => {}); // optional: without it every distance uses the full model
  return new GLTFLoader().loadAsync('assets/models/game/weapons.glb').then((g) => {
    for (const o of g.scene.children.slice()) {
      o.position.set(0, 0, 0);
      o.traverse((m) => {
        if (m.isMesh) {
          m.castShadow = false;
          m.frustumCulled = true;
        }
      });
      lib[o.name] = o;
    }
  }).catch((e) => console.warn('[weaponmodels] could not load weapons.glb', e?.message));
}

export const hasWeaponModel = (name) => !!lib[name];
/** The shared template (for instanced drawing: js/game/instbatch.js). */
export const weaponTemplate = (name, lod = false) => (lod && libLod[name]) || lib[name] || null;
export const hasWeaponLod = (name) => !!libLod[name];
export const weaponNames = () => Object.keys(lib);

/** A new instance of a model (shares geometry and materials), or null if it isn't loaded. */
export function weaponModel(name) {
  const t = lib[name];
  return t ? t.clone() : null;
}
