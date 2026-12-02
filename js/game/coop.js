// Online co-op (2-4 players) on top of js/core/net.js.
//
// The host runs the world exactly like a solo run (director, enemies, bosses, portal, stages) and
//   - aims every enemy at the nearest living player (remote players are stand-ins with the same
//     fields the enemy AI reads: pos, vel, dead, stealthT, knockback(), takeDamage()),
//   - forwards the damage enemies deal to a remote player to that player ('hurt'),
//   - sends a snapshot of every enemy ~8x a second ('snap': position, facing, HP, state, plus who
//     is new, who died and by whom, enemy shots to draw, and the portal),
//   - applies the damage the other players report ('st' → hits), and moves on to the next stage
//     for everyone ('stage').
// Every client plays its own survivor (weapons, items, procs all run locally) against stand-in
// enemies built from the snapshots, reports the damage it deals, and gets XP / gold / loot from
// every kill. Menus (level-ups, chests, pause) don't stop the shared world. If you die you watch a
// teammate until the next stage — or until someone revives you (hold E at your body); the run ends
// when everyone is down. After the run the room stays open: the host's "New run" takes everyone
// along into a fresh co-op run.
//
// VERSUS (ranked 1v1, js/game/ranked.js) runs on the same engine: one shared world, but every player keeps
// their own gold, XP and kills (only the killer gets the drops — steal kills!), a chest / shrine / pillar
// one player uses is gone for the other (loot them first!), nobody can revive anybody, a dead player
// respawns after a few seconds, and the host counts everyone's kills for the live score.
//
// Co-op is much harder: enemy HP x n^1.35 * 1.15, bosses another x n^0.3, +30% damage and +75%
// spawns per extra player, more elites and a higher enemy cap.
import * as THREE from 'three';
import { G } from '../core/state.js';
import { Net, MAX_PLAYERS, Rooms, roomPassHash } from '../core/net.js';
import { Input } from '../core/input.js';
import { buildCharacter, loadCharModel } from './charmodels.js';
import { spawnEnemy, killEnemy, hitReact } from './enemies.js';
import { spawnProjectile, addTeamDamage } from './combat.js';
import { particles, floatText } from './fx.js';
import { CHARACTERS } from '../data/characters.js';
import { selectedCostume, track } from '../core/save.js';
import { Music } from '../core/music.js';
import { submitCoopRun } from '../core/online.js';
import { runScore } from '../core/leaderboard.js';

const SNAP_DT = 0.125, STATE_DT = 0.1, KEY_DT = 2;
/** Reviving a teammate: stand at their body and hold interact this long. */
export const REVIVE_TIME = 1.5;
const REVIVE_RANGE = 3.2;
/** Co-op: seconds of invulnerability after closing a menu (the world kept running meanwhile). */
const MENU_IFRAMES = 1.5;
const _v = new THREE.Vector3();
const r1 = (v) => Math.round(v * 10) / 10;
const r2 = (v) => Math.round(v * 100) / 100;
const PORTAL_STATES = ['idle', 'charging', 'ready', 'none'];
const PILLAR_STATES = ['idle', 'charging', 'done'];
/** World objects whose use is shared by the team (Moai stay per player: everyone picks their own). */
const SHARED_KINDS = new Set(['chest', 'heal', 'magnet', 'combat', 'boss']);
/** Versus: pillars are first come, first served too. */
const VERSUS_KINDS = new Set(['chest', 'heal', 'magnet', 'combat', 'boss', 'pillar']);
/** Versus: seconds until a dead player is back in the fight. */
export const VERSUS_RESPAWN = 6;

/** Only plain numbers / flags of an enemy's on-hit status survive the trip (no object references). */
function plainStatus(s) {
  if (!s) return null;
  const o = {};
  for (const k in s) if (typeof s[k] === 'number' || typeof s[k] === 'boolean') o[k] = s[k];
  return Object.keys(o).length ? o : null;
}

// ------------------------------------------------------------------ remote players
class RemotePlayer {
  constructor(info) {
    this.id = info.id;
    this.name = info.name || 'Player';
    this.char = CHARACTERS[info.char] ? info.char : 'vanguard';
    this.costume = info.costume | 0;
    this.isRemote = true;
    this.pos = new THREE.Vector3(0, -999, 0);
    this.tgt = new THREE.Vector3();
    this.vel = new THREE.Vector3();
    this.dead = false;
    this.hp = 100;
    this.maxHp = 100;
    this.stealthT = 0;
    this.ry = 0;
    this.st = 'idle';
    this.lastA = 0;
    this.lastU = 0;
    this.seen = false;
    this.lv = 1;
    this.dps = 0;
    this.hurt = 0;
    this.hurtSt = null;
    this.model = null;
    this.tag = null;
  }
  get stats() {
    return G.player?.stats; // some enemy code reads stats.damage of its target
  }
  knockback() {}
  /** Host: damage from an enemy aimed at this player goes to its owner (sent in batches). */
  takeDamage(amount, attacker, o = {}) {
    if (this.dead || !(amount > 0)) return;
    this.hurt += amount;
    const s = plainStatus(o.status);
    if (s) this.hurtSt = Object.assign(this.hurtSt || {}, s);
  }
  apply(d) {
    if (!this.seen) this.pos.set(d.x, d.y, d.z);
    this.tgt.set(d.x, d.y, d.z);
    this.ry = d.ry;
    this.st = d.st || 'idle';
    this.hp = d.hp;
    this.maxHp = d.mh || 1;
    this.dead = !!d.dd;
    this.lv = d.lv || 1;
    this.dps = d.dps || 0;
    if (this.seen && d.a > this.lastA) this.attackT = 0.01;
    if (this.seen && d.u > this.lastU) this.ultT = 0.01;
    this.lastA = d.a | 0;
    this.lastU = d.u | 0;
    this.seen = true;
    this.lastMsg = performance.now();
  }
  update(dt) {
    if (!this.seen) return;
    const k = 1 - Math.exp(-dt * 14);
    const px = this.pos.x, pz = this.pos.z;
    this.pos.lerp(this.tgt, k);
    if (this.pos.distanceToSquared(this.tgt) > 400) this.pos.copy(this.tgt); // teleports (new stage, revive)
    this.vel.set((this.pos.x - px) / Math.max(dt, 1e-3), 0, (this.pos.z - pz) / Math.max(dt, 1e-3));
    if (!this.model && G.scene) {
      try {
        this.model = buildCharacter(this.char, this.costume);
        G.scene.add(this.model.root);
      } catch (err) {
        console.warn('[coop] model', err);
        this.model = { root: new THREE.Group(), rig: {} };
      }
    }
    const m = this.model;
    if (!m) return;
    if (m.root.parent !== G.scene) G.scene.add(m.root);
    m.root.position.copy(this.pos);
    m.root.rotation.set(this.dead ? -Math.PI / 2 : 0, this.ry, 0);
    const a = m.rig.anim;
    if (a) {
      if (this.attackT) {
        a.once('attack', 1.5);
        this.attackT = 0;
      }
      if (this.ultT) {
        a.once('ult');
        this.ultT = 0;
      }
      a.update(dt, this.dead ? 'idle' : this.st, Math.max(0.7, Math.min(2.2, this.vel.length() / 7)));
    }
  }
  dispose() {
    if (this.model) G.scene?.remove(this.model.root);
    this.model = null;
    this.tag?.remove();
  }
}

// ------------------------------------------------------------------ co-op session
export const Coop = {
  active: false,
  isHost: false,
  n: 1,
  remotes: new Map(),
  byNid: new Map(),
  nid: 0,
  hitsOut: new Map(), // client: nid -> damage to report
  killsOut: [], // host: [nid, killer id]
  epOut: [], // host: enemy shots to draw on the clients
  snapT: 0,
  stateT: 0,
  keyT: 0,
  seed: null,
  players: [],
  lobbyOpen: false,

  init() {
    G.coop = this;
    // host: who may join (room password), and the lobby everyone sees
    Net.on('hello', (d, from) => {
      if (!Net.isHost) return;
      if (this.members.has(from)) {
        Net.send('room', { host: true, ...this.lobbyState() }, from);
        return;
      }
      if (this.active) return Net.send('room', { host: true, started: true }, from);
      if (this.members.size + 1 >= MAX_PLAYERS) return Net.send('room', { host: true, full: true }, from);
      if (this.pwHash && d.pwh !== this.pwHash) return Net.send('room', { host: true, denied: 'password' }, from);
      this.members.set(from, { id: from, name: d.name, char: d.char, costume: d.costume | 0 });
      Net.send('room', { host: true, ...this.lobbyState() }, from);
      this.lobbyChanged();
    });
    Net.on('info', (d, from) => {
      if (Net.isHost && this.members.has(from)) {
        Object.assign(this.members.get(from), { name: d.name, char: d.char, costume: d.costume | 0 });
        this.lobbyChanged();
      }
    });
    Net.on('lobby', (d, from) => {
      if (from !== Net.hostId) return;
      this.lobby = d;
      G.ui?.renderCoop?.();
    });
    Net.on('peerLeave', (p) => this.onPeerLeave(p));
    Net.on('disconnect', () => {
      if (this.versus) return; // ranked handles it
      if (this.active) this.endSession('Connection lost.');
      else if (this.lobbyOpen) {
        G.ui?.coopError?.('Connection lost.');
        this.leaveLobby();
      }
    });
    Net.on('start', (d, from) => {
      if (from !== Net.hostId || this.active) return;
      this.begin(d);
    });
    Net.on('st', (d, from) => {
      if (!this.active) return;
      let r = this.remotes.get(from);
      if (!r) {
        // a teammate we had lost track of (long load, network hiccup) is back
        const pl = this.players.find((p) => p.id === from);
        if (!pl) return;
        r = new RemotePlayer(pl);
        this.remotes.set(from, r);
      }
      r.apply(d);
      if (this.isHost && d.h) this.applyHits(d.h, from);
      if (this.isHost && typeof d.gt === 'number' && G.run) {
        // the team's gold lives with the host: add what they picked up, take what they spent
        const dg = d.gt - (r.gt || 0), ds = d.gs - (r.gs || 0);
        if (dg > 0 || ds > 0) {
          G.run.coins = Math.max(0, G.run.coins + Math.max(0, dg) - Math.max(0, ds));
          r.gt = Math.max(r.gt || 0, d.gt);
          r.gs = Math.max(r.gs || 0, d.gs);
        }
      }
    });
    Net.on('snap', (d, from) => {
      if (!this.active || this.isHost || from !== Net.hostId) return;
      this.applySnapshot(d);
    });
    Net.on('hurt', (d, from) => {
      if (!this.active || from !== Net.hostId || !G.player) return;
      const st = d.s || undefined;
      G.player.takeDamage(d.d, null, st ? { status: st } : {});
    });
    Net.on('stage', (d, from) => {
      if (!this.active || this.isHost || from !== Net.hostId) return;
      this.followStage(d);
    });
    Net.on('act', (d, from) => {
      if (this.active && this.isHost) this.hostAction(d, from);
    });
    Net.on('reward', (d, from) => {
      if (this.active && from === Net.hostId) G.coopReward?.(d);
    });
    // a teammate used a chest / shrine: it's used for everyone
    Net.on('use', (d) => {
      if (!this.active || !G.world || !G.run || d.s !== G.run.stageNum) return;
      const it = G.world.interactables[d.i];
      if (!it || it.kind !== d.k || it.used) return;
      it.used = true;
      if (it.kind === 'chest' && !it.free && !this.versus) G.run.chestsOpened = (G.run.chestsOpened || 0) + 1; // prices rise for the team
      if (this.versus && it.kind === 'pillar') {
        it.state = 'done';
        it.charge = 1;
      }
      if (it.group) particles(it.pos, 0xffe680, 10, 4, 0.5);
    });
    // a pillar was charged: everyone gets its level-up
    Net.on('pillar', (d, from) => {
      if (!this.active || this.versus || from !== Net.hostId || !G.player || !G.run || d.s !== G.run.stageNum) return;
      const o = G.world?.interactables[d.i];
      if (o) {
        o.used = true;
        o.state = 'done';
        o.charge = 1;
      }
      G.game.pillarReward(o, !!d.g);
    });
    Net.on('bn', (d, from) => {
      if (this.active && from === Net.hostId) G.ui?.banner(d.t, d.s, !!d.b);
    });
    Net.on('over', (d, from) => {
      if (this.active && from === Net.hostId) this.gameOver();
    });
    // a teammate held E at our body: back on our feet
    Net.on('revive', (d, from) => {
      if (!this.active) return;
      const r = this.remotes.get(from);
      this.revivedBy(r?.name || 'A teammate');
    });
  },

  // ---------------------------------------------------------------- lobby
  info() {
    const id = G.save.lastChar || 'vanguard';
    return { name: G.save.profile?.name || 'Player', char: id, costume: selectedCostume(id) };
  },
  members: new Map(), // host: players let into the lobby (id -> info)
  lobby: null, // client: the lobby as the host last described it
  /** Host a room called `name`, optionally with a password. Resolves with its code. */
  async createRoom(name, password = '') {
    this.lobbyOpen = true;
    this.members.clear();
    const code = await Net.create(this.info());
    this.roomName = (name || '').trim().slice(0, 24) || `${this.info().name}'s room`;
    this.pwHash = await roomPassHash(code, password);
    this.lobbyChanged();
    return code;
  },
  /** Join a room (by its code; the password if it has one). Resolves { ok, reason }. */
  async joinRoom(code, password = '') {
    this.lobbyOpen = true;
    this.lobby = null;
    const pwh = await roomPassHash(code, password);
    const d = await Net.join(code, this.info(), pwh ? { pwh } : {});
    if (!d || d.denied || d.full || d.started) {
      this.leaveLobby();
      return { ok: false, reason: !d ? 'gone' : d.denied ? 'password' : d.full ? 'full' : 'started' };
    }
    this.lobby = d;
    return { ok: true };
  },
  leaveLobby() {
    this.lobbyOpen = false;
    this.afterRun = false;
    this.members.clear();
    this.lobby = null;
    Rooms.stopAd();
    Net.leave();
  },
  /** Host: what the lobby looks like (sent to everyone in it). */
  lobbyState() {
    return { name: this.roomName, locked: !!this.pwHash, players: this.lobbyPlayers() };
  },
  /** Host: the lobby changed — tell the room and the room list. */
  lobbyChanged() {
    if (!Net.isHost || !Net.room) return;
    Net.send('lobby', this.lobbyState());
    Rooms.setAd({ code: Net.room, name: this.roomName, host: this.info().name, n: this.members.size + 1, max: MAX_PLAYERS, locked: !!this.pwHash, started: this.active });
    G.ui?.renderCoop?.();
  },
  /** Everyone in the room (host first), as the lobby shows them. */
  lobbyPlayers() {
    if (!Net.isHost) {
      const list = this.lobby?.players || [];
      return list.map((p) => (p.id === Net.id ? { ...p, ...Net.info } : p));
    }
    const me = { id: Net.id, ...Net.info, host: true };
    return [me, ...[...this.members.values()].map((p) => ({ ...p, host: false }))];
  },
  /** Host: start the run for everyone in the room. */
  hostStart() {
    if (!Net.isHost) return;
    const players = this.lobbyPlayers().filter((p) => CHARACTERS[p.char]).slice(0, MAX_PLAYERS);
    const cfg = { seed: (Math.random() * 1e9) | 0, players, room: this.roomName };
    Net.send('start', cfg);
    this.begin(cfg);
    this.lobbyChanged(); // listed as "in progress" now
  },

  begin(cfg) {
    if (cfg.room) this.roomName = cfg.room;
    // the host's director announcements are shown to everyone
    if (G.ui && !G.ui._coopBanner) {
      const orig = G.ui.banner.bind(G.ui);
      G.ui._coopBanner = true;
      G.ui.banner = (t, s, b) => {
        if (this.active && this.isHost && this.fwdBanner) Net.send('bn', { t, s, b: !!b });
        return orig(t, s, b);
      };
    }
    this.active = true;
    this.versus = !!cfg.versus;
    this.vKills = {};
    this.respawnT = 0;
    this.isHost = Net.isHost;
    this.n = Math.max(1, cfg.players.length);
    this.players = cfg.players;
    this.pendingSeed = cfg.seed;
    this.byNid.clear();
    this.nid = 0;
    this.hitsOut.clear();
    this.killsOut.length = 0;
    this.epOut.length = 0;
    for (const r of this.remotes.values()) r.dispose();
    this.remotes.clear();
    for (const pl of cfg.players) if (pl.id !== Net.id) this.remotes.set(pl.id, new RemotePlayer(pl));
    const me = cfg.players.find((p) => p.id === Net.id) || this.info();
    const charId = CHARACTERS[me.char] ? me.char : 'vanguard';
    this.afterRun = false;
    this.deathPos = null;
    this.revive = null;
    if (G.run) G.game.cleanupRun(); // the last run's game-over screen
    G.ui?.coopStarting?.();
    loadCharModel(charId).finally(() => {
      G.ui?.showScreen('none');
      document.getElementById('hud')?.classList.remove('hidden');
      G.game.startRun(charId, this.versus);
      if (this.versus) {
        G.run.ranked = { versus: true };
        cfg.onStart?.();
        return;
      }
      this.installWallet(G.run);
      track('coopRuns');
      if (this.n >= 4) track('coop4Runs');
      G.ui?.toastText(this.isHost ? `Co-op run started — ${this.n} players` : 'Co-op run started — the host leads the way');
    });
  },

  gold: { host: 0, gt: 0, gs: 0, ackGt: 0, ackGs: 0 },
  /** Each picked-up coin counts this much for the team's shared purse (everyone collects their own drops). */
  get goldShare() {
    return this.active && this.n > 1 && !this.versus ? 0.75 : 1;
  },
  /** Co-op: normal enemies drop gold a bit more often. */
  get coinDropMult() {
    return this.active && this.n > 1 && !this.versus ? 1.2 : 1;
  },
  /**
   * Client: run.coins becomes the team's purse — the host's balance plus our own gains / spending the
   * host hasn't confirmed yet (cumulative totals go out with every state message), so every player
   * sees the same gold and chests are paid from it. Any code that adds or spends coins just works.
   */
  installWallet(run) {
    if (this.isHost || !run || run._coopWallet) return;
    const g = (this.gold = { host: run.coins || 0, gt: 0, gs: 0, ackGt: 0, ackGs: 0 });
    run._coopWallet = true;
    Object.defineProperty(run, 'coins', {
      configurable: true,
      enumerable: true,
      get: () => Math.max(0, g.host + (g.gt - g.ackGt) - (g.gs - g.ackGs)),
      set: (v) => {
        const cur = Math.max(0, g.host + (g.gt - g.ackGt) - (g.gs - g.ackGs));
        if (v > cur) g.gt += v - cur;
        else if (v < cur) g.gs += cur - v;
      },
    });
  },
  /** A chest or shrine of the shared world was used here: it's used for everyone. */
  markUsed(it) {
    if (!this.active || !G.world || !it || !(this.versus ? VERSUS_KINDS : SHARED_KINDS).has(it.kind)) return;
    const i = G.world.interactables.indexOf(it);
    if (i < 0 || i >= (G.world.baseInteractables ?? Infinity)) return; // dropped chests are your own
    Net.send('use', { i, k: it.kind, s: G.run.stageNum });
  },
  /** Host: a pillar finished charging — everyone gets the level-up. */
  pillarDone(o, golden) {
    if (!this.active || !this.isHost || !G.world || this.versus) return;
    Net.send('pillar', { i: G.world.interactables.indexOf(o), g: golden ? 1 : 0, s: G.run.stageNum });
  },
  /** The living player nearest to a point (for spawns that belong to whoever is there). */
  nearestPlayer(pos) {
    let best = G.player, bd = Infinity;
    for (const pl of this.alivePlayers()) {
      const d = Math.hypot(pl.pos.x - pos.x, pl.pos.z - pos.z);
      if (d < bd) {
        bd = d;
        best = pl;
      }
    }
    return best;
  },

  /** The seed the next stage must use (both sides build the same map). */
  takeSeed() {
    const s = this.pendingSeed;
    this.pendingSeed = null;
    return s ?? null;
  },

  // ---------------------------------------------------------------- scaling
  /** HP multiplier enemies get with n players (lobby preview). */
  previewHp(n) {
    return n > 1 ? 1 + 0.6 * (n - 1) : 1;
  },
  // (tuned down after playtesting: 2 players couldn't clear groups or afford chests)
  get hpMult() {
    if (this.versus) return 1.2;
    return this.active && this.n > 1 ? 1 + 0.6 * (this.n - 1) : 1;
  },
  get bossHpMult() {
    if (this.versus) return 1;
    return this.active && this.n > 1 ? Math.pow(this.n, 0.2) : 1;
  },
  get dmgMult() {
    if (this.versus) return 1;
    return this.active ? 1 + 0.15 * (this.n - 1) : 1;
  },
  get spawnMult() {
    if (this.versus) return 1.7;
    return this.active ? 1 + 0.5 * (this.n - 1) : 1;
  },
  get eliteBonus() {
    return this.active ? 0.03 * (this.n - 1) : 0;
  },
  get capBonus() {
    return this.active ? 120 * (this.n - 1) : 0;
  },

  // ---------------------------------------------------------------- players
  /** Everyone in the run who's alive: the local player and the remote stand-ins. */
  alivePlayers() {
    const out = [];
    if (G.player && !G.player.dead) out.push(G.player);
    for (const r of this.remotes.values()) if (r.seen && !r.dead) out.push(r);
    return out;
  },
  /** Host: the player an enemy goes for (nearest living one, re-picked twice a second). */
  targetFor(e) {
    if ((e.netTgtT = (e.netTgtT || 0) - G.dt) > 0 && e.netTgt && !e.netTgt.dead) return e.netTgt;
    e.netTgtT = 0.5 + Math.random() * 0.2;
    let best = G.player, bd = Infinity;
    for (const pl of this.alivePlayers()) {
      const d = (pl.pos.x - e.pos.x) ** 2 + (pl.pos.z - e.pos.z) ** 2;
      if (d < bd) {
        bd = d;
        best = pl;
      }
    }
    e.netTgt = best;
    return best;
  },
  /** Distance from a point to the nearest living player. */
  nearestDist(pos) {
    let bd = Infinity;
    for (const pl of this.alivePlayers()) bd = Math.min(bd, Math.hypot(pl.pos.x - pos.x, pl.pos.z - pos.z));
    return bd === Infinity && G.player ? Math.hypot(G.player.pos.x - pos.x, G.player.pos.z - pos.z) : bd;
  },
  anyPlayerNear(pos, r) {
    return this.alivePlayers().some((pl) => Math.hypot(pl.pos.x - pos.x, pl.pos.z - pos.z) < r);
  },
  /** Host: the player the director spawns around this time (takes turns). */
  focusPlayer() {
    const list = this.alivePlayers();
    if (!list.length) return G.player;
    this.focusT = (this.focusT || 0) - G.dt;
    if (this.focusT <= 0 || !list.includes(this.focus)) {
      this.focusT = 1.5;
      this.focus = list[Math.floor(Math.random() * list.length)];
    }
    return this.focus;
  },

  // ---------------------------------------------------------------- per frame
  update(dt) {
    if (!this.active || !G.run) return;
    for (const r of this.remotes.values()) r.update(dt);
    if ((this.stateT -= dt) <= 0) {
      this.stateT = STATE_DT;
      this.sendState();
      if (this.isHost) this.flushHurts();
    }
    if (this.isHost) {
      if ((this.snapT -= dt) <= 0) {
        this.snapT = SNAP_DT;
        this.sendSnapshot();
      }
      this.checkAllDead(dt);
    } else this.dropStale();
    this.updateRevive(dt);
    // versus: a dead player comes back where they fell, with full HP and a moment of safety
    if (this.versus && G.player?.dead && this.respawnT > 0 && (this.respawnT -= dt) <= 0) this.revivedBy(null);
    // back from a menu (level-up, chest, Moai, pause): a moment of safety so the crowd that gathered
    // meanwhile can't land fifteen hits at once
    if (G.mode === 'playing' && this.inMenu && G.player && !G.player.dead) {
      this.inMenu = false;
      G.player.invulnT = Math.max(G.player.invulnT, MENU_IFRAMES);
    }
    this.spectate();
    G.ui?.updateParty?.(this);
  },

  /**
   * Run the shared world while a menu is open (level-up, chest, pause): no input reaches the player,
   * and the survivor is held exactly where they were — speed and bunny-hop momentum included — so
   * closing the menu carries on mid-hop. Their weapons keep firing.
   */
  menuUpdate(dt) {
    const saved = [Input.move, Input.look, Input.pressed, Input.held];
    Input.move = { x: 0, y: 0 };
    Input.look = { x: 0, y: 0 };
    Input.pressed = {};
    Input.held = {};
    const p = G.player;
    const hold = p && !p.dead ? { pos: p.pos.clone(), vel: p.vel.clone(), grounded: p.grounded, bhop: p.bhop, hops: p.hops, yaw: p.camYaw } : null;
    this.inMenu = true;
    try {
      G.game.update(dt);
    } finally {
      [Input.move, Input.look, Input.pressed, Input.held] = saved;
      if (hold && !p.dead) {
        p.pos.copy(hold.pos);
        p.vel.copy(hold.vel);
        p.grounded = hold.grounded;
        p.bhop = hold.bhop;
        p.hops = hold.hops;
        p.camYaw = hold.yaw;
      }
    }
  },

  sendState() {
    const p = G.player;
    if (!p) return;
    const bp = p.dead && this.deathPos ? this.deathPos : p.pos;
    const d = {
      x: r1(bp.x), y: r1(bp.y), z: r1(bp.z), ry: r2(p.model.rotation.y), st: p.netSt || 'idle',
      a: p.netAtk | 0, u: p.netUlt | 0, hp: Math.round(p.hp), mh: Math.round(p.stats.maxHp), dd: p.dead ? 1 : 0,
      lv: p.level, dps: Math.round(G.run.dps || 0),
    };
    if (!this.isHost && !this.versus) {
      d.gt = r2(this.gold.gt);
      d.gs = r2(this.gold.gs);
    }
    if (!this.isHost && this.hitsOut.size) {
      const h = {};
      for (const [nid, v] of this.hitsOut) h[nid] = Math.round(v * 10) / 10;
      d.h = h;
      this.hitsOut.clear();
    }
    Net.send('st', d);
  },

  flushHurts() {
    for (const r of this.remotes.values()) {
      if (r.hurt <= 0) continue;
      Net.send('hurt', { d: Math.round(r.hurt * 10) / 10, s: r.hurtSt }, r.id);
      r.hurt = 0;
      r.hurtSt = null;
    }
  },

  // ---------------------------------------------------------------- host: enemies
  /** Host: every new enemy gets a network id (spawnEnemy). */
  register(e, opts) {
    if (!this.active || !this.isHost) return;
    e.nid = ++this.nid;
    e.netNew = true;
    e.netModel = opts.model || 0;
    e.netModelH = opts.modelHeight || 0;
    this.byNid.set(e.nid, e);
  },
  /** Host: an enemy died (killEnemy); tell the clients who got it. */
  onKill(e, o) {
    if (!this.active || !this.isHost || !e.nid) return;
    this.byNid.delete(e.nid);
    if (o.noReward) this.killsOut.push([e.nid, 0]);
    else {
      const by = o.by || Net.id;
      this.killsOut.push([e.nid, by]);
      if (this.versus) this.vKills[by] = (this.vKills[by] || 0) + 1;
    }
  },
  /** Host: an enemy shot (drawn on the clients; the host decides who it hits). */
  onEnemyShot(pr) {
    if (!this.active || !this.isHost || this.epOut.length > 120) return;
    this.epOut.push(r1(pr.pos.x), r1(pr.pos.y), r1(pr.pos.z), r1(pr.vel.x), r1(pr.vel.y), r1(pr.vel.z), r2(pr.size), pr.color, r1(pr.life), r1(pr.gravity || 0));
  },
  /** Host: damage reported by a client. */
  applyHits(h, from) {
    for (const k in h) {
      const e = this.byNid.get(+k);
      const dmg = +h[k];
      if (!e || e.dead || !(dmg > 0)) continue;
      let left = dmg;
      if (e.shieldHp > 0) {
        const a = Math.min(e.shieldHp, left);
        e.shieldHp -= a;
        left -= a;
      }
      e.hp -= left;
      e.flash = Math.max(e.flash || 0, 0.06);
      hitReact(e, dmg / e.maxHp, false);
      addTeamDamage(dmg);
      if (e.hp <= 0) killEnemy(e, { net: true, by: from });
    }
  },

  sendSnapshot() {
    const run = G.run;
    if (!run || G.mode === 'transition') return;
    const key = (this.keyT -= SNAP_DT) <= 0;
    if (key) this.keyT = KEY_DT;
    const e = [], n = [];
    let count = 0;
    for (const en of G.enemies) {
      if (en.dead || !en.nid) continue;
      if (++count > 360) break;
      const st = (en.state === 'windup' || en.state === 'attack' || en.state === 'dive' || en.state === 'fuse' ? 1 : 0) | (en.spawnT > 0 ? 2 : 0) | (en.status?.freeze > 0 ? 4 : 0);
      e.push(en.nid, Math.round(en.pos.x * 10), Math.round(en.pos.y * 10), Math.round(en.pos.z * 10), Math.round(en.yaw * 100), Math.round(255 * Math.max(0, en.hp) / en.maxHp), st);
      if (en.netNew || key) {
        en.netNew = false;
        n.push([en.nid, en.id, (en.isBoss ? 1 : 0) | (en.champion ? 2 : 0) | (en.overtime ? 4 : 0), en.eliteId || 0, en.netModel || 0, en.netModelH || 0, en.displayName || 0]);
      }
    }
    const P = G.world?.portal;
    const acks = {};
    for (const r of this.remotes.values()) acks[r.id] = [r2(r.gt || 0), r2(r.gs || 0)];
    const pil = [];
    G.world?.interactables.forEach((o, i) => {
      if (o.kind === 'pillar' && (o.state !== 'idle' || o.used || o.charge > 0)) pil.push(i, Math.round((o.charge || 0) * 100), PILLAR_STATES.indexOf(o.used ? 'done' : o.state || 'idle'), o.woke ? 1 : 0);
    });
    const d = this.versus ? { e, vk: this.vKills, sn: run.stageNum, t: r1(run.time), s: r1(run.stageTime || 0), P: null } : { e, w: [r2(run.coins), acks], pl: pil, sn: run.stageNum, t: r1(run.time), s: r1(run.stageTime || 0), P: P ? [PORTAL_STATES.indexOf(P.state), Math.round((P.charge || 0) * 100)] : null };
    if (n.length) d.n = n;
    if (this.killsOut.length) d.k = this.killsOut.splice(0);
    if (this.epOut.length) d.p = this.epOut.splice(0);
    Net.send('snap', d);
  },

  checkAllDead(dt) {
    if (this.versus || !G.player?.dead) return;
    if (this.alivePlayers().length) return;
    this.deadT = (this.deadT || 0) + dt;
    if (this.deadT < 1.5) return;
    this.deadT = 0;
    Net.send('over', {});
    this.gameOver();
  },

  // ---------------------------------------------------------------- client: enemies
  /** Client: damage dealt to a stand-in enemy (combat.js dealDamage). */
  reportHit(e, dmg) {
    if (!e.nid || !(dmg > 0)) return;
    this.hitsOut.set(e.nid, (this.hitsOut.get(e.nid) || 0) + dmg);
    e.netHitT = performance.now();
  },

  applySnapshot(d) {
    const run = G.run;
    if (!run || !G.world || G.mode === 'transition' || this.loadingStage) return;
    const now = performance.now();
    const info = new Map();
    for (const it of d.n || []) info.set(it[0], it);
    const e = d.e || [];
    for (let i = 0; i + 6 < e.length; i += 7) {
      const nid = e[i];
      let en = this.byNid.get(nid);
      if (!en) {
        const it = info.get(nid);
        if (!it) continue; // details come with the next keyframe
        en = this.spawnStandIn(it, e[i + 1] / 10, e[i + 2] / 10, e[i + 3] / 10);
        if (!en) continue;
      }
      en.netX = e[i + 1] / 10;
      en.netY = e[i + 2] / 10;
      en.netZ = e[i + 3] / 10;
      en.netYaw = e[i + 4] / 100;
      const frac = e[i + 5] / 255;
      const hp = Math.max(1, frac * en.maxHp);
      en.hp = now - (en.netHitT || 0) < 450 ? Math.min(en.hp, hp) : hp;
      en.netFlags = e[i + 6];
      en.netSeen = now;
    }
    for (const [nid, by] of d.k || []) {
      const en = this.byNid.get(nid);
      this.byNid.delete(nid);
      if (!en || en.dead) continue;
      if (!by) killEnemy(en, { noReward: true });
      else killEnemy(en, { net: true, byMe: by === Net.id });
    }
    const p = d.p || [];
    for (let i = 0; i + 9 < p.length; i += 10) {
      spawnProjectile({
        pos: _v.set(p[i], p[i + 1], p[i + 2]).clone(), vel: new THREE.Vector3(p[i + 3], p[i + 4], p[i + 5]), size: p[i + 6], color: p[i + 7],
        life: p[i + 8], gravity: p[i + 9], owner: 'enemy', damage: 0, visual: true,
      });
    }
    if (d.P && G.world.portal && G.world.portal.state !== 'none') {
      const P = G.world.portal, st = PORTAL_STATES[d.P[0]];
      if (st && P.state !== st) {
        P.state = st;
        if (st === 'ready') G.ui?.banner('Portal Charged', 'The host can take everyone onward');
      }
      P.charge = d.P[1] / 100;
    }
    if (typeof d.t === 'number' && Math.abs(run.time - d.t) > 1.5) run.time = d.t;
    if (typeof d.s === 'number') run.stageTime = d.s; // the stage clock is the host's (its director)
    if (d.vk) this.vKills = d.vk; // versus: the live kill score
    // the team's gold: the host's balance plus what we gained / spent that it hasn't seen yet
    if (d.w) {
      this.gold.host = d.w[0];
      const ack = d.w[1]?.[Net.id];
      if (ack) {
        this.gold.ackGt = ack[0];
        this.gold.ackGs = ack[1];
      }
    }
    // pillars charge in the host's world (anyone standing in the ring)
    if (d.pl && d.sn === run.stageNum) {
      for (let i = 0; i + 3 < d.pl.length; i += 4) {
        const o = G.world.interactables[d.pl[i]];
        if (!o || o.kind !== 'pillar') continue;
        o.charge = d.pl[i + 1] / 100;
        o.state = PILLAR_STATES[d.pl[i + 2]] || 'idle';
        o.woke = !!d.pl[i + 3];
        if (o.state === 'done') o.used = true;
      }
    }
  },

  spawnStandIn(it, x, y, z) {
    const [nid, id, flags, elite, model, modelH, name] = it;
    const boss = !!(flags & 1), champion = !!(flags & 2);
    const e = spawnEnemy(id, { x, z }, { instant: true, boss, champion, elite: elite || null, model: model || undefined, modelHeight: modelH || undefined, otMult: flags & 4 ? 2 : 1 });
    if (!e) return null;
    e.remote = true;
    e.nid = nid;
    e.pos.y = y;
    e.netX = x;
    e.netY = y;
    e.netZ = z;
    if (name) e.displayName = name;
    this.byNid.set(nid, e);
    const run = G.run;
    if (boss) {
      run.bossesAlive = (run.bossesAlive || 0) + 1;
      if (!run.boss || run.boss.dead) {
        run.boss = e;
        G.ui?.banner(e.def.name, e.def.title || '', true);
        G.ui?.setBoss(e);
        Music.playBoss();
      }
    } else if (champion) G.ui?.setBoss(e, `Champion ${name || e.def.name}`);
    return e;
  },

  /** Client: enemies the host hasn't mentioned for a while are gone (despawned / lost packets). */
  dropStale() {
    const now = performance.now();
    if ((this.staleT = (this.staleT || 0) - G.dt) > 0) return;
    this.staleT = 0.5;
    for (const [nid, e] of this.byNid) {
      if (e.dead) {
        this.byNid.delete(nid);
        continue;
      }
      if (now - (e.netSeen || now) > 2500) {
        this.byNid.delete(nid);
        killEnemy(e, { noReward: true });
      }
    }
  },

  // ---------------------------------------------------------------- stages & actions
  /** Host: a stage was built — everyone follows with the same seed. */
  onStageLoaded() {
    if (!this.active) return;
    this.byNid.clear();
    this.loadingStage = false;
    if (!this.isHost) return;
    const run = G.run;
    this.nid = this.nid || 0;
    Net.send('stage', { n: run.stageNum, seed: run.stageSeed, sc: run.stagesCleared, t: r1(run.time) });
  },
  followStage(d) {
    const run = G.run;
    if (!run) return;
    run.stageNum = d.n;
    run.stagesCleared = d.sc;
    run.time = d.t;
    this.pendingSeed = d.seed;
    this.loadingStage = true;
    G.mode = 'transition';
    const go = () => G.game.loadStage();
    if (G.ui) G.ui.fade(go);
    else go();
  },
  /** Host: a teammate's combat shrine was cleared — the reward drops at their shrine, in their world. */
  sendReward(o) {
    if (o.owner) Net.send('reward', { x: r1(o.pos.x), z: r1(o.pos.z) }, o.owner);
  },
  /** Client: ask the host to do something only the host can (portal, boss / combat shrine, a pillar's pack). */
  request(kind, extra = {}) {
    Net.send('act', { k: kind, ...extra }, Net.hostId);
  },
  hostAction(d, from) {
    const game = G.game, run = G.run, w = G.world;
    if (!run || !w) return;
    const P = w.portal;
    if (d.k === 'portal' && P.state === 'idle') game.activatePortal();
    else if (d.k === 'leave' && P.state === 'ready') game.leaveStage();
    else if (d.k === 'boss' && P.state === 'idle') {
      run.bossCount = Math.min(8, (run.bossCount || 1) * 2);
      G.ui?.banner(`Boss x${run.bossCount}`, `A teammate used a Shrine of the Boss`, true);
    } else if (d.k === 'combat') game.startCombatShrine({ pos: new THREE.Vector3(d.x, 0, d.z), owner: from, coopWave: true });
    else if (d.k === 'pack') {
      const r = this.remotes.get(from);
      if (!r) return;
      const saved = G.player;
      G.player = r;
      try {
        game.director?.spawnGroup(d.n || 4, { far: true });
      } finally {
        G.player = saved;
      }
    }
  },

  // ---------------------------------------------------------------- death
  /** Local death: watch a teammate while anyone is alive (true) — the run only ends when all are down. */
  onLocalDeath() {
    if (!this.active) return false;
    this.deathPos = G.player.pos.clone();
    if (this.versus) {
      this.respawnT = VERSUS_RESPAWN;
      G.ui?.banner('You died', `Back in ${VERSUS_RESPAWN} seconds — every second costs you kills`, true);
      return true;
    }
    if (!this.alivePlayers().length) {
      if (this.isHost) {
        Net.send('over', {});
        return false;
      }
      return true; // the host announces the end
    }
    G.ui?.banner('You are down', 'A teammate can revive you (hold E at your body) — or you come back next stage', true);
    return true;
  },

  /** The dead teammate we could revive right now (alive, standing at their body), or null. */
  reviveTarget() {
    const p = G.player;
    if (!this.active || this.versus || !p || p.dead || G.mode !== 'playing') return null;
    let best = null, bd = REVIVE_RANGE;
    for (const r of this.remotes.values()) {
      if (!r.seen || !r.dead) continue;
      const d = Math.hypot(r.tgt.x - p.pos.x, r.tgt.z - p.pos.z);
      if (d < bd && Math.abs(r.tgt.y - p.pos.y) < 4) {
        bd = d;
        best = r;
      }
    }
    return best;
  },
  /** Hold interact at a teammate's body to revive them (the progress shows in the prompt). */
  updateRevive(dt) {
    const r = this.reviveTarget();
    if (!r) {
      this.revive = null;
      return;
    }
    // progress in real seconds (the game clock can be slowed: low frame rates, time warp)
    const now = performance.now();
    if (!this.revive || this.revive.r !== r) this.revive = { r, t: 0, last: now };
    const rdt = Math.min(0.25, (now - this.revive.last) / 1000);
    this.revive.last = now;
    if (!Input.held.interact) {
      this.revive.t = Math.max(0, this.revive.t - rdt * 2);
      return;
    }
    this.revive.t += rdt;
    if (this.revive.t < REVIVE_TIME) return;
    Net.send('revive', {}, r.id);
    track('revives');
    r.dead = false; // until their next state message says so
    r.hp = r.maxHp * 0.5;
    particles(r.pos.clone().setY(r.pos.y + 1), 0x7dffb0, 30, 6, 0.8, 0.5);
    floatText(r.pos.clone().setY(r.pos.y + 2.6), 'REVIVED!', '#7dffb0', true);
    G.ui?.toastText(`You revived ${r.name}`);
    this.revive = null;
  },
  /** We were revived: up again at our body with half HP and a moment of safety. */
  revivedBy(name) {
    const p = G.player;
    if (!p?.dead || !G.run || G.run.ended) return;
    p.dead = false;
    if (this.deathPos) p.pos.copy(this.deathPos);
    p.pos.y += 0.5;
    p.vel.set(0, 0, 0);
    p.recalcStats();
    p.hp = p.stats.maxHp * 0.5;
    p.invulnT = 3;
    p.model.rotation.x = 0;
    p.model.visible = true;
    this.spectating = false;
    this.deathPos = null;
    particles(p.pos.clone().setY(p.pos.y + 1), 0x7dffb0, 40, 7, 1, 0.6);
    floatText(p.pos.clone().setY(p.pos.y + 2.6), name ? 'REVIVED!' : 'BACK IN!', '#7dffb0', true);
    if (!name) {
      p.hp = p.stats.maxHp;
      return;
    }
    G.ui?.banner('Revived', `${name} got you back on your feet`, false);
    track('revived');
  },
  spectate() {
    const p = G.player;
    if (!p?.dead) {
      if (p?.model && this.spectating) {
        this.spectating = false;
        p.model.visible = true;
      }
      return;
    }
    const alive = [...this.remotes.values()].filter((r) => r.seen && !r.dead);
    if (!alive.length) return;
    const r = alive[0];
    this.spectating = true;
    p.model.visible = false;
    p.pos.lerp(r.pos, 0.2);
  },
  gameOver() {
    if (!G.run || G.run.ended) return;
    this.overSent = true;
    G.game.onPlayerDeath(true);
  },

  onPeerLeave(peer) {
    if (this.versus) return; // ranked handles a leaving opponent
    if (Net.isHost && this.members.delete(peer.id)) this.lobbyChanged();
    G.ui?.renderCoop?.();
    if (!this.active) {
      if (this.lobbyOpen && peer.id === Net.hostId) {
        G.ui?.coopError?.('The host closed the room.');
        const after = this.afterRun;
        this.leaveLobby();
        if (after) G.ui?.updateRetry?.(); // still on the game-over screen
        else G.ui?.showScreen('coop');
      }
      return;
    }
    if (peer.id === Net.hostId) {
      this.endSession('The host left the game.');
      return;
    }
    const r = this.remotes.get(peer.id);
    if (r) {
      r.dispose();
      this.remotes.delete(peer.id);
      G.ui?.toastText(`${r.name} left the game`);
    }
  },
  endSession(msg) {
    const was = this.active;
    this.stop();
    if (was && G.run && !G.run.ended) {
      G.ui?.toastText(msg);
      G.game.quitToMenu(false);
    }
  },
  /** Host: the team's run is over — put it on the online co-op board (solo boards are not touched). */
  submitResult(s, victory = false) {
    if (!this.active || !this.isHost || this.n < 2) return null;
    if ((s.time || 0) < 20 && !s.stagesCleared) return null;
    const players = this.players.map((pl) => {
      const r = this.remotes.get(pl.id);
      return { name: pl.name || 'Player', char: pl.char, costume: pl.costume | 0, level: pl.id === Net.id ? G.player?.level || 1 : r?.lv || 1 };
    });
    return submitCoopRun({
      players, room: this.roomName || '', kills: s.kills | 0, score: runScore({ ...s, victory }), stage: s.stage,
      stagesCleared: s.stagesCleared | 0, time: Math.round(s.time || 0), victory,
    });
  },
  /**
   * The team's run is over (everyone down, or the final boss beaten): the run ends for everyone but
   * the room stays open, so the host's "New run" on the game-over screen starts the next co-op run
   * with the same team. Leaving to the menu closes it (quitToMenu → leaveLobby).
   */
  runEnded() {
    if (!this.active) return;
    if (!Net.active) return this.stop();
    this.active = false;
    for (const r of this.remotes.values()) r.dispose();
    this.remotes.clear();
    this.byNid.clear();
    this.hitsOut.clear();
    this.killsOut.length = 0;
    this.epOut.length = 0;
    this.revive = null;
    this.deathPos = null;
    G.ui?.updateParty?.(this);
    this.lobbyOpen = true;
    this.afterRun = true;
    if (Net.isHost) this.lobbyChanged(); // listed as open again
  },
  /** Versus: the round is over — the shared world stops, the room (and ranked) carry on. */
  endVersus() {
    if (!this.versus) return;
    this.active = false;
    this.versus = false;
    for (const r of this.remotes.values()) r.dispose();
    this.remotes.clear();
    this.byNid.clear();
    this.hitsOut.clear();
    this.killsOut.length = 0;
    this.epOut.length = 0;
    this.revive = null;
    this.deathPos = null;
    this.respawnT = 0;
    G.ui?.updateParty?.(this);
  },
  /** Host, on the game-over screen: a new run for the whole room. */
  restartTeam() {
    if (!this.afterRun || !Net.isHost || !Net.active) return false;
    this.hostStart();
    return true;
  },
  /** Leave co-op (back to the menu, run over, or quitting). */
  stop() {
    this.afterRun = false;
    this.versus = false;
    this.active = false;
    this.lobbyOpen = false;
    for (const r of this.remotes.values()) r.dispose();
    this.remotes.clear();
    this.byNid.clear();
    this.hitsOut.clear();
    this.killsOut.length = 0;
    this.epOut.length = 0;
    G.ui?.updateParty?.(this);
    this.members.clear();
    this.lobby = null;
    Rooms.stopAd();
    Net.leave();
  },
};

/** Client: rewards the host hands out (e.g. a combat shrine you started). */
export function coopParticles(pos, color) {
  particles(pos, color, 30, 7, 0.9, 0.4);
  floatText(pos.clone().setY(pos.y + 2.5), 'REWARD', '#ffd27a', true);
}
