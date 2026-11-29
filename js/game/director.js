// Megabonk-style spawn director.
//
// Every stage has a 10 minute clock:
//   * a steady trickle of enemies whose population grows each minute,
//   * HUGE waves at 3:00 and 6:00: for one minute enemies pour in, in big groups, much faster,
//   * a Champion mini-boss at 5:00 and 8:00,
//   * after 10:00 OVERTIME: relentless waves (incl. Overtime Reapers) that get
//     stronger every 30 seconds you stay. Leave through the portal to escape.
// Enemy strength still follows the run's exponential difficulty curve.
import * as THREE from 'three';
import { G } from '../core/state.js';
import { ENEMIES, ELITES } from '../data/enemies.js';
import { spawnEnemy, aliveCount, killEnemy } from './enemies.js';
import { weightedPick, rand, pick } from '../core/util.js';
import { sfx } from '../core/audio.js';
import { shake, particles, ring } from './fx.js';
import { track } from '../core/save.js';

/** Enemies farther than this from the player (for 5 s) are brought back near the player. */
const LEASH_DIST = 85;
/** Living enemies near the player: what the spawn targets compare against. */
function activeCount() {
  const p = G.player?.pos;
  if (!p) return aliveCount();
  let n = 0;
  for (const e of G.enemies) if (!e.dead && playerDist(e.pos, p) < 90) n++;
  return n;
}

export const STAGE_TIME = 600;
/** Distance to the nearest player (co-op: any living player; solo: you). */
const playerDist = (pos, p) => (G.coop?.active ? G.coop.nearestDist(pos) : Math.hypot(pos.x - p.x, pos.z - p.z));
const _v = new THREE.Vector3();

export class Director {
  constructor(stage) {
    this.stage = stage;
    this.t = 0;
    this.trickleT = 2;
    this.events = new Set();
    this.otWaveT = 0;
    this.final = !!stage.final;
    this.surgeUntil = 0;
    this.target = 4;
    this.surgeT = 0;
    this.surgeMult = 1;
  }

  /** Hard limit on living enemies (performance safety net; the spawn targets are far below it). */
  get cap() {
    const base = (G.quality === 'low' ? 320 : 650) + (G.coop?.capBonus || 0);
    return this.t > STAGE_TIME ? base + (G.quality === 'low' ? 120 : 250) : base;
  }

  /** Spawn multiplier from difficulty: x(1 + bonus) and a little from the time-based difficulty. */
  get spawnMult() {
    const run = G.run;
    return Math.pow(1 + (run.diffBonus || 0), 0.8) * Math.pow(Math.max(1, run.diff / (1 + (run.diffBonus || 0))), 0.2) * (G.coop?.spawnMult || 1);
  }

  /** Seconds spent in overtime (past 10:00). */
  get otT() {
    return Math.max(0, this.t - STAGE_TIME);
  }

  /**
   * Overtime strength multiplier for new spawns (HP and damage), growing exponentially:
   *   0:00-1:00  doubles every 30 s   (x4 at 1:00)
   *   1:00-3:00  doubles every 12 s   (x4096 at 3:00)
   *   3:00+      doubles every 4 s    -- only a ridiculously strong build survives
   */
  get otMult() {
    const o = this.otT;
    if (o <= 0) return 1;
    if (o < 60) return Math.pow(2, o / 30);
    if (o < 180) return 4 * Math.pow(2, (o - 60) / 12);
    return 4096 * Math.pow(2, Math.min(o - 180, 240) / 4);
  }

  /** Overtime ghosts fly faster and faster. */
  get otSpeed() {
    const o = this.otT;
    if (o < 60) return 1 + o / 120;
    if (o < 180) return 1.5 + (o - 60) / 120;
    return Math.min(4, 2.5 + (o - 180) / 60);
  }

  update(dt) {
    const run = G.run;
    this.t += dt;
    run.stageTime = this.t;
    const min = this.t / 60;

    // --- scripted events (not on the final arena, which has its own boss)
    if (!this.final) {
      this.event(175, 'warn3', () => G.ui?.banner('HUGE WAVE INCOMING', 'Get ready…', true));
      this.event(180, 'wave3', () => this.startSurge(0.45)); // the first wave is a warning shot
      this.event(295, 'warn5', () => G.ui?.banner('A CHAMPION APPROACHES', 'A mini-boss is coming for you', true));
      this.event(300, 'mini5', () => this.champions());
      this.event(355, 'warn6', () => G.ui?.banner('HUGE WAVE INCOMING', 'Even bigger this time…', true));
      this.event(360, 'wave6', () => this.startSurge(1.2));
      this.event(475, 'warn8', () => G.ui?.banner('A CHAMPION APPROACHES', 'This one is angrier', true));
      this.event(480, 'mini8', () => this.champions(true));
      this.event(STAGE_TIME, 'ot', () => {
        G.ui?.banner('OVERTIME', 'The dead are coming for you — reach the portal!', true);
        sfx('roar');
        shake(0.6, 'boss');
        track('overtimes');
      });
      this.event(STAGE_TIME + 60, 'ot2', () => {
        G.ui?.banner('OVERTIME II', 'They double in strength every 12 seconds', true);
        sfx('roar');
        shake(0.8, 'boss');
      });
      this.event(STAGE_TIME + 180, 'ot3', () => {
        G.ui?.banner('OVERTIME III', 'RUN.', true);
        sfx('roar');
        shake(1.2, 'boss');
      });
    }

    // --- steady trickle: target population grows each minute
    // more enemies the harder it gets: time, stages, loops and the difficulty bonus all count
    const target = Math.min(this.cap, Math.round((4 + min * 9 + run.stagesCleared * 14 + run.loop * 12) * this.spawnMult));
    this.target = target;
    this.trickleT -= dt;
    if (this.trickleT <= 0) {
      this.trickleT = rand(0.6, 1.05) / (1 + run.stagesCleared * 0.08);
      // only enemies that are actually near you count, so a few stuck somewhere far away
      // can never stop the spawns
      const alive = activeCount();
      if (alive < target) this.spawnGroup(Math.min(target - alive, Math.round((2 + Math.floor(min / 2.5) + Math.floor(run.stagesCleared * 0.7) + Math.floor(Math.random() * 3)) * Math.sqrt(this.spawnMult))));
    }

    // --- leash: enemies left far behind (stuck on terrain, lost in a cave...) come back to you
    this.leash(dt);

    // --- huge wave: one minute of big groups arriving fast from all sides
    if (this.t < this.surgeUntil) {
      this.surgeT -= dt;
      if (this.surgeT <= 0) {
        this.surgeT = rand(0.35, 0.6) / this.surgeMult;
        // a surge roughly doubles the normal crowd (it must not just fill the hard cap)
        const room = Math.min(this.cap, Math.round(this.target * 1.9 + 20)) - activeCount();
        const size = Math.round((5 + min * 0.7 + run.stagesCleared * 1.2) * this.surgeMult * Math.sqrt(this.spawnMult) + Math.random() * 3);
        if (room > 0) this.spawnGroup(Math.min(room, size), { far: true });
      }
      if (this.t + dt >= this.surgeUntil) G.ui?.banner('Wave survived', 'The swarm thins out… for now');
    }

    // --- overtime: waves of homing ghosts from every side, faster and bigger each phase
    if (this.t > STAGE_TIME && !this.final) {
      const o = this.otT;
      this.otWaveT -= dt;
      if (this.otWaveT <= 0) {
        this.otWaveT = o < 60 ? 2.5 : o < 180 ? 1.0 : 0.35;
        const want = o < 60 ? 3 + o / 15 : o < 180 ? 6 + (o - 60) / 10 : 14 + (o - 180) / 3;
        const n = Math.min(this.cap - aliveCount(), Math.floor(want));
        const p = G.player.pos;
        const opts = { otMult: this.otMult };
        for (let i = 0; i < n; i++) {
          const a = Math.random() * Math.PI * 2, d = rand(18, 28);
          const pos = new THREE.Vector3(p.x + Math.cos(a) * d, 0, p.z + Math.sin(a) * d);
          G.world.clampBounds(pos);
          const e = spawnEnemy('reaper', pos, opts);
          if (e) {
            e.pos.y = p.y + rand(2, 8); // they come in from the air
            e.otSpeed = this.otSpeed;
          }
        }
        const room = this.cap - aliveCount();
        if (room > 0 && Math.random() < (o < 60 ? 0.4 : 0.7)) this.spawnGroup(Math.min(room, o < 60 ? 4 : 7), { otMult: this.otMult, elite: true });
      }
    }
  }

  event(at, key, fn) {
    if (this.t >= at && !this.events.has(key)) {
      this.events.add(key);
      fn();
    }
  }

  spawnCenter(minD = 26, maxD = 50, flyer = false) {
    const p = G.player, w = G.world;
    for (let k = 0; k < 14; k++) {
      const a = Math.random() * Math.PI * 2;
      const d = rand(minD, maxD);
      const x = p.pos.x + Math.cos(a) * d, z = p.pos.z + Math.sin(a) * d;
      if (Math.abs(x) > w.half - 10 || Math.abs(z) > w.half - 10) continue;
      if (!flyer && w.heightAt(x, z) < w.liquidLevel + 0.3) continue;
      return _v.set(x, 0, z).clone();
    }
    return null;
  }
  /**
   * Enemies more than LEASH_DIST from the player for a few seconds are moved to a fresh
   * spawn point near the player (bosses and champions stay put); broken ones are removed.
   */
  leash(dt) {
    this.leashT = (this.leashT || 0) - dt;
    if (this.leashT > 0) return;
    this.leashT = 0.5;
    const p = G.player.pos;
    for (const e of G.enemies) {
      if (e.dead) continue;
      if (!Number.isFinite(e.pos.x) || !Number.isFinite(e.pos.y) || !Number.isFinite(e.pos.z)) {
        killEnemy(e, { noReward: true });
        continue;
      }
      if (e.isBoss || e.champion) {
        // bosses never get lost: past 55 m for 3 s they blink back next to you
        const farB = playerDist(e.pos, p) > 55 && e.spawnT <= 0 && e.state !== 'attack';
        e.farT = farB ? (e.farT || 0) + 0.5 : 0;
        if (e.farT >= 3) {
          const c = this.spawnCenter(16, 24, e.flying);
          if (c) {
            particles(e.pos, 0xff3355, 30, 8, 0.7, 0.6);
            e.farT = 0;
            e.pos.x = c.x;
            e.pos.z = c.z;
            e.pos.y = G.world.heightAt(c.x, c.z) + (e.flying ? e.hover || 0 : 0);
            e.vy = 0;
            e.lastX = e.pos.x;
            e.lastZ = e.pos.z;
            ring(e.pos, 6, 0xff3355, 0.5);
            particles(e.pos, 0xff3355, 40, 10, 0.8, 0.7);
            sfx('portal');
          }
        }
        continue;
      }
      const far = playerDist(e.pos, p) > LEASH_DIST;
      e.farT = far ? (e.farT || 0) + 0.5 : 0;
      if (e.farT < 5) continue;
      const flyer = e.flying || e.ai === 'flyer' || e.ai === 'swooper';
      const c = this.spawnCenter(22, 38, flyer);
      if (!c) continue;
      e.farT = 0;
      e.pos.x = c.x;
      e.pos.z = c.z;
      e.pos.y = G.world.heightAt(c.x, c.z) + (e.flying ? e.hover || 0 : 0);
      e.vy = 0;
      e.knock?.set(0, 0, 0);
      e.mv?.set(0, 0, 0);
      e.state = 'chase';
      e.lastX = e.pos.x;
      e.lastZ = e.pos.z;
      particles(e.pos, 0x9a5aff, 8, 4, 0.5, 0.35);
    }
  }

  jitter(c, r) {
    return c.clone().add(new THREE.Vector3(rand(-r, r), 0, rand(-r, r)));
  }

  spawnGroup(count, o = {}) {
    if (count <= 0) return;
    const run = G.run;
    const id = weightedPick(this.stage.enemies);
    const def = ENEMIES[id];
    if (!def) return;
    const flyer = def.ai === 'flyer' || def.ai === 'swooper';
    // close to the player so standing still gets you surrounded
    const center = o.far ? this.spawnCenter(16, 30, flyer) : this.spawnCenter(13, 24, flyer);
    if (!center) return;
    // elites are rare: ~2.5% of spawns at the start, slowly rising to 12% (+6% in overtime)
    const eliteChance = (G.coop?.eliteBonus || 0) + Math.min(0.12 + run.stagesCleared * 0.04, 0.025 + (run.diff - 1) * 0.02 + run.stagesCleared * 0.02) + (this.t > STAGE_TIME ? 0.06 : 0);
    for (let i = 0; i < count; i++) {
      const elite = Math.random() < (o.elite ? eliteChance * 2 : eliteChance) ? pick(Object.keys(ELITES)) : null;
      spawnEnemy(id, this.jitter(center, 4), { elite, otMult: o.otMult || this.otMult });
    }
  }

  /** Huge wave: an opening burst, then one minute of fast group spawns. */
  startSurge(mult = 1) {
    this.hugeWave(0.6 * mult);
    this.surgeUntil = this.t + 60;
    this.surgeT = 1;
    this.surgeMult = mult;
    G.ui?.banner('HUGE WAVE', 'Survive the next 60 seconds!', true);
  }

  /** Massive swarm from several directions around the player. */
  hugeWave(mult = 1) {
    const run = G.run;
    const total = Math.round((G.quality === 'low' ? 26 : 42) * mult + run.stagesCleared * 4);
    const room = Math.max(0, Math.min(this.cap, Math.round(this.target * 2.3 + 40)) - activeCount());
    const n = Math.min(total, room);
    const ids = Object.keys(this.stage.enemies);
    const dirs = 4;
    for (let d = 0; d < dirs; d++) {
      const a = (d / dirs) * Math.PI * 2 + Math.random();
      const p = G.player.pos;
      const c = new THREE.Vector3(p.x + Math.cos(a) * 19, 0, p.z + Math.sin(a) * 19);
      G.world.clampBounds(c);
      const id = ids[d % ids.length];
      for (let i = 0; i < Math.ceil(n / dirs); i++) spawnEnemy(id, this.jitter(c, 6), { elite: Math.random() < 0.03 ? pick(Object.keys(ELITES)) : null });
    }
    sfx('roar');
    track('hugeWaves');
  }

  /** A huge, tanky version of the stage's toughest regular enemy. */
  /** Mini-boss event: one champion per boss (the Shrine of the Mountain doubles both). */
  champions(angry = false) {
    const n = Math.max(1, G.run.bossCount || 1);
    for (let i = 0; i < n; i++) this.champion(angry, i > 0);
    if (n > 1) G.ui?.banner(`${n} CHAMPIONS`, 'The Shrine of the Mountain called more of them', true);
  }

  champion(angry = false, extra = false) {
    const ids = Object.keys(this.stage.enemies).sort((a, b) => ENEMIES[b].hp - ENEMIES[a].hp);
    const id = ids[0];
    const c = this.spawnCenter(15, 26);
    if (!c) return;
    // the stage's own mini-boss model and name (js/data/stages.js `champion`), with the stats of
    // the stage's toughest regular enemy (scaled up as a champion)
    const mini = this.stage.champion;
    const e = spawnEnemy(id, c, { champion: true, elite: angry ? pick(Object.keys(ELITES)) : null, model: mini ? 'kit:' + mini.kit : null, modelHeight: mini?.height });
    if (e && mini) e.displayName = mini.name;
    if (e && !extra) {
      G.ui?.setBoss(e, mini ? `Champion ${mini.name}` : `Champion ${ENEMIES[id].name}`);
      shake(0.5, 'boss');
      sfx('roar');
    }
  }
}

// Difficulty labels shown in the HUD (RoR2-style escalating names).
export const DIFF_LABELS = [
  { at: 1, name: 'Easy', color: '#5fd46a' },
  { at: 1.35, name: 'Medium', color: '#c8e04a' },
  { at: 1.9, name: 'Hard', color: '#ffd23c' },
  { at: 2.7, name: 'Very Hard', color: '#ff9a3c' },
  { at: 3.8, name: 'Insane', color: '#ff5a3a' },
  { at: 5.5, name: 'Impossible', color: '#ff2a55' },
  { at: 8, name: 'I SEE YOU', color: '#d0308a' },
  { at: 12, name: "I'M COMING FOR YOU", color: '#a020c0' },
  { at: 18, name: 'HAHAHAHAHA', color: '#6a10ff' },
];
export function diffLabel(d) {
  let cur = DIFF_LABELS[0];
  for (const l of DIFF_LABELS) if (d >= l.at) cur = l;
  return cur;
}
