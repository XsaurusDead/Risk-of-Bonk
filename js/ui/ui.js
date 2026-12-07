// All DOM UI: menus, character select, logbook, settings, HUD, level-up,
// game over, toasts and controller menu navigation.
import { G } from '../core/state.js';
import { skinName, skinSwatch, skinDesc, skinTitle } from '../data/skins.js';
import { Input } from '../core/input.js';
import { sfx, unlockAudio } from '../core/audio.js';
import { CHARACTERS, CHARACTER_ORDER } from '../data/characters.js';
import { ITEMS, ITEM_LIST } from '../data/items.js';
import { ACHIEVEMENTS, ACH_TIERS, ACH_CATS, nameSkinAchievements } from '../data/achievements.js';
import {
  isCharacterUnlocked, isItemUnlocked, isCostumeUnlocked, selectedCostume, unlockSourceFor, achievementProgress, persist, resetSave, setAchievementHandler, DEFAULT_SETTINGS,
} from '../core/save.js';
import { Game } from '../game/game.js';
import { loadRunData } from '../core/runsave.js';
import { diffLabel, DIFF_LABELS, STAGE_TIME } from '../game/director.js';
import { Minimap } from './minimap.js';
import { Music } from '../core/music.js';
import { COSTUMES } from '../game/models.js';
import { charLevelInfo } from '../core/charlevel.js';
import { formatTime, formatNum, RARITY, RARITY_ORDER } from '../core/util.js';
import * as THREE from 'three';
import { icon, achievementIcon, characterIcon, UI_ICONS } from '../data/icons.js';
import { TOME_BY_ID, TOME_SLOTS, TOME_MAX, WEAPON_MAX, WEAPON_SLOTS, chaosMult } from '../data/tomes.js';
import { WEAPONS } from '../data/weapons.js';
import { pausePortrait } from './portrait.js';
import { Coop, REVIVE_TIME } from '../game/coop.js';
import { Ranked, GAME_TIME, WINS_NEEDED, READY_TIME } from '../game/ranked.js';
import { VERSUS_RESPAWN } from '../game/coop.js';
import { rankOf, rankEmblem, RANK_TIERS, RANK_STEP } from '../data/ranks.js';
const _tagV = new THREE.Vector3();
import { Net, Rooms } from '../core/net.js';
import { recentDps } from '../game/combat.js';
import { loadCharModel } from '../game/charmodels.js';
import { POWERUPS } from '../game/pickups.js';
import { leaderboard } from '../core/leaderboard.js';
import { onlineEnabled, profile, playerName, needsName, nameError, setName, fetchGlobal, flushRuns, NAME_MAX, fetchCoop, CoopNotSetUp, fetchRanked, rankedProfile, onlineId, RankedNotSetUp } from '../core/online.js';

const $ = (s) => document.querySelector(s);
const $$ = (s) => Array.from(document.querySelectorAll(s));
export const CHAR_EMOJI = { vanguard: '🔫', bonker: '🏏', pyra: '🔥', glacia: '❄️', kestrel: '🏹', tinker: '🔧', kaze: '👊', morrow: '💀', bulwark: '🛡️', nyx: '🗡️', sol: '☀️', rook: '🎯', vex: '☣️', echo: '⏳', grizzle: '🐺', spark: '⚡', mimic: '🎰' };
const KEYS = {
  kbm: ['LMB', 'RMB', 'SHIFT', 'R'],
  pad: ['RT', 'LT', 'RB', 'Y'],
  touch: ['', '', '', ''],
};
const SLOT_NAMES = ['Primary', 'Ability 1', 'Ability 2', 'Ultimate'];
const SLOTS = ['primary', 'ability1', 'ability2', 'ultimate'];
const _v = new THREE.Vector3();

/** 1059 -> "1 059" (thin-space groups: unambiguous in every locale). */
function num(n) {
  return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f');
}
function esc(s) {
  return String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}
function rewardText(a) {
  if (a.reward.costume) {
    const [cid, i] = a.reward.costume.split(':');
    return `Unlocks skin <b style="color:${skinSwatch(cid, +i, CHARACTERS[cid].color)}">${esc(skinTitle(cid, +i, CHARACTERS[cid].name))}</b> (${esc(CHARACTERS[cid].name)})`;
  }
  if (a.reward.character) return `Unlocks <b style="color:${CHARACTERS[a.reward.character].color}">${CHARACTERS[a.reward.character].name}</b>`;
  if (a.reward.tome) {
    const t = TOME_BY_ID[a.reward.tome];
    return `Unlocks ${icon(t.icon)} <b style="color:#c070ff">${t.name}</b>`;
  }
  if (a.reward.item) {
    const it = ITEMS[a.reward.item];
    return `Unlocks ${it.icon} <b class="r-${it.rarity}">${it.name}</b>`;
  }
  return '';
}

export const UI = {
  screen: 'title',
  prevScreen: 'title',
  selChar: null,
  focusEl: null,
  invToggle: false,
  fpsAcc: 0,
  fpsN: 0,
  lastItemCount: -1,

  init() {
    G.ui = this;
    nameSkinAchievements(skinName); // skin achievements carry the skin's name
    this.initFullscreen();
    setAchievementHandler((a) => this.toastAchievement(a));

    document.addEventListener('click', (e) => {
      unlockAudio();
      const go = e.target.closest('[data-go]');
      const back = e.target.closest('[data-back]');
      if (go) {
        sfx('ui');
        this.showScreen(go.dataset.go);
      } else if (back) {
        sfx('ui');
        this.goBack(back.dataset.back);
      }
    });
    document.addEventListener('pointerdown', () => unlockAudio(), { once: false, passive: true });

    $('#btn-start').addEventListener('click', () => this.startRun());
    // online co-op lobby
    $('#coop-body').addEventListener('click', (e) => {
      const b = e.target.closest('[data-act]');
      if (b && !b.disabled) this.coopAction(b.dataset.act, b);
    });
    Net.on('peerJoin', () => this.screen === 'coop' && this.renderCoop());
    $('#btn-resume').addEventListener('click', () => Game.resume());
    $('#btn-items-resume').addEventListener('click', () => Game.resume());
    $('#btn-shop-close').addEventListener('click', () => Game.closeShop());
    $('#btn-abilities').addEventListener('click', () => {
      sfx('ui');
      this.itemsTab = 'survivor';
      this.showScreen('items');
    });
    $$('[data-itab]').forEach((t) => t.addEventListener('click', () => {
      sfx('ui');
      this.renderItems(t.dataset.itab);
    }));
    $('#btn-quit').addEventListener('click', () => {
      sfx('ui');
      Game.quitToMenu(false);
    });
    // Give Up: ends the run with your death (counts like dying: game-over screen, run on the leaderboard).
    // Needs a second click so it can't happen by accident.
    $('#btn-giveup').addEventListener('click', (ev) => {
      sfx('ui');
      const b = ev.currentTarget;
      if (!b.classList.contains('confirm')) {
        b.classList.add('confirm');
        b.textContent = '☠ Sure? Click again';
        clearTimeout(this.giveUpT);
        this.giveUpT = setTimeout(() => { b.classList.remove('confirm'); b.textContent = '☠ Give Up'; }, 3500);
        return;
      }
      clearTimeout(this.giveUpT);
      b.classList.remove('confirm');
      b.textContent = '☠ Give Up';
      Game.giveUp();
    });
    $('#btn-savequit').addEventListener('click', () => {
      sfx('ui');
      Game.quitToMenu(true);
    });
    $('#btn-continue').addEventListener('click', () => {
      unlockAudio();
      sfx('portal');
      const d = loadRunData();
      loadCharModel(d?.charId).finally(() => {
        this.showScreen('none');
        $('#hud').classList.remove('hidden');
        if (!Game.resumeRun()) this.showScreen('title');
      });
    });
    $('#btn-vic-continue').addEventListener('click', () => {
      sfx('portal');
      Game.continueAfterVictory();
    });
    $('#btn-vic-end').addEventListener('click', () => {
      sfx('ui');
      Game.endRunVictory();
    });
    $('#btn-retry').addEventListener('click', () => {
      // co-op: the host starts a new run for the whole room; teammates wait for it
      if (Coop.afterRun) {
        if (Net.isHost) {
          sfx('portal');
          Coop.restartTeam();
        }
        return;
      }
      const id = G.run?.charId || G.save.lastChar;
      Game.cleanupRun();
      this.showScreen('none');
      Game.startRun(id);
    });
    $('#btn-menu').addEventListener('click', () => Game.quitToMenu());
    // co-op, after the run: pick another survivor (the room's lobby shows it; the host starts from there or here)
    $('#btn-coop-char').addEventListener('click', () => {
      if (!Coop.afterRun) return;
      sfx('ui');
      this.coopPick = true;
      this.showScreen('select');
    });
    $$('.tab').forEach((t) =>
      t.addEventListener('click', () => {
        $$('.tab').forEach((x) => x.classList.toggle('active', x === t));
        this.renderLogbook(t.dataset.tab);
      })
    );
    $('#hud-stats').addEventListener('click', () => (this.invToggle = false));

    Minimap.bind();
    this.bindSelect();
    Input.onDeviceChange = (d) => this.onDevice(d);
    Input.overlayOpen = () => Minimap.bigOpen;
    Input.onPointerLockLost = () => {
      if (G.mode === 'playing') Game.pause();
    };
    Input.initTouch($('#touch-controls'));
    this.onDevice(Input.device);
    this.buildCharGrid();
    this.selectChar(G.save.lastChar);
    $('#title-foot').textContent = `${Object.keys(CHARACTERS).filter(isCharacterUnlocked).length}/${CHARACTER_ORDER.length} survivors · ${Object.keys(G.save.achievements).length}/${ACHIEVEMENTS.length} achievements`;
    this.bindName();
    this.showScreen('title');
    flushRuns(); // runs finished while offline
  },

  // ------------------------------------------------------------ username
  bindName() {
    const form = $('#name-form'), input = $('#name-input'), err = $('#name-err');
    input.addEventListener('input', () => {
      const e = input.value.trim() ? nameError(input.value) : '';
      err.textContent = e;
      err.classList.remove('bad');
    });
    form.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      const ok = $('#name-ok');
      if (ok.disabled) return;
      ok.disabled = true;
      err.textContent = onlineEnabled() ? 'Checking name…' : '';
      const r = await setName(input.value);
      ok.disabled = false;
      if (!r.ok) {
        err.textContent = r.error;
        err.classList.add('bad');
        sfx('deny', 0.3);
        input.focus();
        return;
      }
      sfx('upgrade');
      this.closeName();
      this.updateNameUi();
      if (this.screen === 'leaderboard') this.renderLeaderboard();
    });
    $('#name-cancel').addEventListener('click', () => {
      sfx('ui');
      this.closeName();
    });
    const change = () => {
      sfx('ui');
      this.askName(true);
    };
    $('#title-name').addEventListener('click', change);
    $('#lb-me').addEventListener('click', change);
    $$('[data-lbmode]').forEach((b) => b.addEventListener('click', () => {
      sfx('ui');
      this.lbMode = b.dataset.lbmode;
      this.renderLeaderboard();
    }));
    this.updateNameUi();
  },

  /** Show the name dialog. Mandatory (no Cancel) until the player has a valid, free name. */
  askName(change = false) {
    const p = profile();
    const must = needsName();
    $('#name-title').textContent = must ? (p.nameTaken ? 'Name already taken' : 'Choose your name') : 'Change your name';
    $('#name-desc').textContent = p.nameTaken
      ? `Someone else registered "${p.name}" first. Pick a different name for the global leaderboard.`
      : 'This is how other players see you on the global leaderboard.';
    $('#name-cancel').classList.toggle('hidden', must);
    const input = $('#name-input');
    input.maxLength = NAME_MAX;
    input.value = change || p.nameTaken ? p.name || '' : '';
    $('#name-err').textContent = '';
    $('#name-modal').classList.remove('hidden');
    this.nameOpen = true;
    setTimeout(() => { input.focus(); input.select(); }, 30);
  },
  closeName() {
    if (needsName()) return;
    $('#name-modal').classList.add('hidden');
    this.nameOpen = false;
  },
  updateNameUi() {
    const n = playerName();
    const t = $('#title-name');
    t.classList.toggle('hidden', !n);
    t.innerHTML = `Playing as <b>${esc(n)}</b> <span>✎</span>`;
    $('#lb-me').innerHTML = n ? `You: <b>${esc(n)}</b> ✎` : 'Set your name';
  },

  onDevice(d) {
    document.body.dataset.device = d;
    if (d === 'touch') document.body.classList.add('touch');
    this.buildAbilityBar();
    this.updateTouchVisibility();
  },

  // ------------------------------------------------------------ fullscreen (phones / tablets)
  /** A ⛶ button on touch devices: real fullscreen (+ landscape lock) where the browser allows it. */
  initFullscreen() {
    const el = document.documentElement;
    this.fsSupported = !!(el.requestFullscreen || el.webkitRequestFullscreen);
    const toggle = (e) => {
      e?.preventDefault();
      e?.stopPropagation();
      sfx('ui');
      this.toggleFullscreen();
    };
    $('#fs-btn').addEventListener('click', toggle);
    $('#tb-fs').addEventListener('pointerdown', (e) => e.stopPropagation()); // not a look / move touch
    $('#tb-fs').addEventListener('click', toggle);
    const sync = () => this.updateFullscreenUi();
    document.addEventListener('fullscreenchange', sync);
    document.addEventListener('webkitfullscreenchange', sync);
    window.addEventListener('resize', sync);
    this.updateFullscreenUi();
  },
  isFullscreen() {
    return !!(document.fullscreenElement || document.webkitFullscreenElement) || window.matchMedia?.('(display-mode: fullscreen), (display-mode: standalone)').matches || navigator.standalone === true;
  },
  toggleFullscreen() {
    const el = document.documentElement;
    if (document.fullscreenElement || document.webkitFullscreenElement) {
      (document.exitFullscreen || document.webkitExitFullscreen)?.call(document);
      return;
    }
    if (!this.fsSupported) {
      // iPhone Safari has no fullscreen for web pages: installing the page to the home screen does it
      this.toastText('iPhone: tap Share → “Add to Home Screen”, then start Risk of Bonk from there — it runs in fullscreen.');
      return;
    }
    const req = el.requestFullscreen ? el.requestFullscreen({ navigationUI: 'hide' }) : el.webkitRequestFullscreen();
    Promise.resolve(req)
      .then(() => screen.orientation?.lock?.('landscape').catch(() => {}))
      .catch(() => this.toastText('Fullscreen was blocked by the browser.'));
  },
  updateFullscreenUi() {
    const touch = G.isTouch || Input.device === 'touch' || document.body.classList.contains('touch');
    const fs = this.isFullscreen();
    $('#fs-btn')?.classList.toggle('hidden', !touch || fs || G.mode === 'playing' || this.screen === 'none');
    const tb = $('#tb-fs');
    if (tb) tb.classList.toggle('hidden', fs);
  },

  updateTouchVisibility() {
    this.updateFullscreenUi();
    const show = G.isTouch && (G.mode === 'playing' || G.mode === 'transition');
    if (G.mode === 'chest') return;
    $('#touch-controls').classList.toggle('hidden', !show);
  },

  // ------------------------------------------------------------ screens
  showScreen(name) {
    if (name !== this.screen && this.screen !== 'settings') this.prevScreen = this.screen;
    this.screen = name;
    $$('.screen').forEach((s) => s.classList.add('hidden'));
    const el = $('#screen-' + name);
    if (el) el.classList.remove('hidden');
    this.focusEl = null;
    $$('.focus').forEach((f) => f.classList.remove('focus'));
    if (name !== 'pause') pausePortrait($('#pause-portrait')).stop(); // the portrait only draws while visible
    if (name === 'coop') {
      if (!(Coop.lobbyOpen && Net.room)) $('#coop-body').innerHTML = ''; // fresh room list
      this.renderCoop();
    } else if (!Coop.lobbyOpen && !Coop.active) Rooms.close(); // only listen while browsing rooms
    if (name === 'select') {
      this.buildCharGrid();
      this.selectChar(this.selChar || G.save.lastChar);
    }
    if (name === 'logbook') {
      $$('.tab').forEach((x, i) => x.classList.toggle('active', i === 0));
      this.renderLogbook('ach');
    }
    if (name === 'settings') this.renderSettings();
    if (name === 'items') this.renderItems(this.itemsTab || 'items');
    if (name === 'leaderboard') this.renderLeaderboard();
    if (name === 'ranked') {
      this.renderRanked();
      this.loadRankedProfile();
    }
    if (name === 'title') {
      this.updateNameUi();
      if (needsName() && !this.nameOpen) this.askName();
      const d = loadRunData();
      $('#btn-continue').classList.toggle('hidden', !d);
      if (d) $('#continue-info').textContent = `${CHARACTERS[d.charId].name} · Stage ${d.stageNum + 1} · ${formatTime(d.time)} · Lv ${d.level}`;
      $('#title-foot').textContent = `${Object.keys(CHARACTERS).filter(isCharacterUnlocked).length}/${CHARACTER_ORDER.length} survivors · ${Object.keys(G.save.achievements).length}/${ACHIEVEMENTS.length} achievements`;
      this.renderTitleSide();
    }
    const inMenu = G.mode === 'menu';
    $('#hud').classList.toggle('hidden', inMenu || name === 'gameover');
    this.updateTouchVisibility();
  },

  /** Title screen, right side: your survivor (skin, character level), your records. */
  renderTitleSide() {
    const id = CHARACTERS[G.save.lastChar] ? G.save.lastChar : 'vanguard';
    const c = CHARACTERS[id], cos = selectedCostume(id), lv = charLevelInfo(id);
    const frac = lv.max ? 1 : Math.max(0, Math.min(1, lv.into / Math.max(1, lv.need)));
    $('#tm-hero').innerHTML = `<div class="tm-hero-top" style="--c:${c.color}">${characterIcon(id)}<div><div class="tm-hn">${esc(c.name)}</div>
        <div class="tm-hs">${esc(skinTitle(id, cos, c.name))}</div></div><button class="btn small" data-go="select">Change</button></div>
      <div class="tm-lv"><span>Level <b>${lv.level}</b></span><div class="tm-bar"><i style="width:${(frac * 100).toFixed(0)}%"></i></div><span>${lv.max ? 'MAX' : `${formatNum(lv.into)} / ${formatNum(lv.need)} XP`}</span></div>`;
    const best = leaderboard()[0];
    const done = Object.keys(G.save.achievements).length;
    const unlocked = Object.keys(CHARACTERS).filter(isCharacterUnlocked).length;
    const stat = (v, l) => `<div class="tm-stat"><b>${v}</b><span>${l}</span></div>`;
    $('#tm-stats').innerHTML = stat(best ? formatNum(best.kills) : '—', 'best run kills') + stat(best ? 'Stage ' + best.stage : '—', 'furthest') +
      stat(`${done}/${ACHIEVEMENTS.length}`, 'achievements') + stat(`${unlocked}/${CHARACTER_ORDER.length}`, 'survivors');
  },

  goBack(target) {
    if (this.rankedPick && this.screen === 'select') {
      this.rankedPick = false;
      return this.showScreen('ranked');
    }
    if (this.screen === 'ranked') Ranked.cancelSearch(); // leaving the ranked screen stops searching
    // the survivor picker opened from the co-op lobby goes back there
    if (this.coopPick && this.screen === 'select') {
      this.coopPick = false;
      return this.showScreen('coop');
    }
    // leaving the lobby screen leaves the room (after a co-op run: back to the menu, the old run is cleaned up)
    if (this.screen === 'coop' && Coop.afterRun) return Game.quitToMenu();
    if (this.screen === 'coop' && Coop.lobbyOpen && !Coop.active) Coop.leaveLobby();
    if (target === '__prev') {
      if (G.mode === 'paused') return this.showScreen('pause');
      return this.showScreen(this.prevScreen === 'settings' ? 'title' : this.prevScreen || 'title');
    }
    this.showScreen(target);
  },

  // ------------------------------------------------------------ character select
  buildCharGrid() {
    const strip = $('#cs-strip');
    strip.innerHTML = '';
    for (const id of CHARACTER_ORDER) {
      const c = CHARACTERS[id];
      const b = document.createElement('button');
      b.className = 'cs-mini' + (isCharacterUnlocked(id) ? '' : ' locked');
      b.dataset.char = id;
      b.title = c.name;
      b.style.background = c.color;
      b.style.setProperty('--c', c.color);
      b.innerHTML = characterIcon(id);
      b.addEventListener('click', () => {
        sfx('ui');
        const dir = CHARACTER_ORDER.indexOf(id) >= CHARACTER_ORDER.indexOf(this.selChar) ? 1 : -1;
        this.selectChar(id, dir);
      });
      strip.appendChild(b);
    }
  },

  cycleChar(step) {
    const i = CHARACTER_ORDER.indexOf(this.selChar);
    const n = CHARACTER_ORDER.length;
    this.selectChar(CHARACTER_ORDER[(i + step + n) % n], step);
    sfx('ui');
  },

  selectChar(id, dir = 0) {
    if (!CHARACTERS[id]) id = 'vanguard';
    this.selChar = id;
    const c = CHARACTERS[id];
    const unlocked = isCharacterUnlocked(id);
    const idx = CHARACTER_ORDER.indexOf(id);
    $$('.cs-mini').forEach((m) => m.classList.toggle('sel', m.dataset.char === id));
    const sel = $(`.cs-mini[data-char="${id}"]`);
    sel?.scrollIntoView?.({ inline: 'center', block: 'nearest' });
    $('#cs-count').textContent = `${idx + 1} / ${CHARACTER_ORDER.length}`;

    // ---- hero block (name, title, character level)
    const lv = charLevelInfo(id);
    const src = unlockSourceFor('character', id);
    let hero = `<div class="nm" style="color:${c.color}">${esc(c.name)}</div><div class="tt">${esc(c.title)}</div>`;
    if (unlocked) {
      const pct = lv.max ? 100 : Math.min(100, (lv.into / lv.need) * 100);
      const skins = [1, 2, 3, 4, 5].filter((i) => isCostumeUnlocked(id, i)).length;
      hero += `<div class="cs-lvl" style="--c:${c.color}"><span class="badge">Lv ${lv.level}</span><div class="bar"><i style="width:${pct}%"></i></div>
        <small>${lv.max ? 'Max level' : `${formatNum(lv.into)} / ${formatNum(lv.need)} XP`} · skins ${skins}/5</small></div>`;
    } else if (src) {
      const prog = achievementProgress(src);
      hero += `<div class="cs-lock">🔒 <b>${esc(src.name)}</b> — ${esc(src.desc)}<div class="bar"><i style="width:${Math.min(100, (prog / src.cond.value) * 100)}%"></i></div><small>${formatNum(prog)} / ${formatNum(src.cond.value)}</small></div>`;
    }
    const heroEl = $('#cs-hero');
    heroEl.innerHTML = hero;
    heroEl.style.animation = 'none';
    void heroEl.offsetWidth;
    heroEl.style.animation = '';

    // ---- info panel
    const b = c.base;
    const keys = { kbm: ['AUTO', 'RMB / Q', 'SHIFT', 'R'], pad: ['AUTO', 'LT', 'RB', 'Y'], touch: ['AUTO', '⚡', '2nd', 'ULT'] }[Input.device] || ['AUTO', 'RMB', 'SHIFT', 'R'];
    const stat = (label, val, frac, txt) => `<span>${label}</span><div class="sb"><i style="width:${Math.round(Math.min(1, frac) * 100)}%"></i></div><b>${txt ?? val}</b>`;
    const stars = (n) => '★'.repeat(n) + '☆'.repeat(5 - n);
    let panel = `<div class="cs-sec"><h4>Playstyle</h4><p class="cs-lore">${esc(c.lore)}</p></div>
      <div class="cs-sec" style="--c:${c.color}"><h4>Base stats</h4><div class="cs-stats">
        ${stat('Health', b.hp, b.hp / 190)}${stat('Damage', b.damage, b.damage / 15)}${stat('Move speed', b.speed, b.speed / 10.5)}
        ${stat('Armor', b.armor, b.armor / 25)}${stat('Regen', b.regen, b.regen / 2, b.regen + '/s')}${stat('Jumps', b.jumps, b.jumps / 3)}
        ${stat('Range', c.ratings.range, c.ratings.range / 5, stars(c.ratings.range))}${stat('Complexity', c.difficulty, c.difficulty / 3, stars(c.difficulty))}
      </div></div>
      <div class="cs-sec"><h4>Passive</h4>
        <div class="cs-card" style="--c:${c.color}"><div class="ico">${c.passive.icon}</div><div><div class="hd">${esc(c.passive.name)}<span class="tag">PASSIVE</span></div><div class="ds">${esc(c.passive.desc)}</div></div></div></div>
      <div class="cs-sec"><h4>Abilities</h4>`;
    const skills = [c.primary, ...c.abilities];
    skills.forEach((sk, i) => {
      const cd = i === 0 ? `${sk.rate}/s` : `${sk.cd}s${sk.charges ? ` · ${sk.charges} charges` : ''}`;
      const tag = i === 0 ? '<span class="tag auto">AUTO-ATTACK</span>' : `<span class="tag key">${keys[i]}</span>`;
      const slot = ['Primary', 'Ability 1', 'Ability 2', 'Ultimate'][i];
      const extra = i === 0 ? ' Fires automatically at the nearest enemy.' : '';
      panel += `<div class="cs-card ${i === 3 ? 'ult' : ''}" style="--c:${i === 3 ? '#ffb22e' : c.color}"><div class="ico">${sk.icon}</div><div>
        <div class="hd">${esc(sk.name)}<span class="tag">${slot.toUpperCase()}</span>${tag}<span class="cdv">⏱ ${cd}</span></div><div class="ds">${esc(sk.desc)}${extra}</div></div></div>`;
    });
    panel += '</div>';
    const pEl = $('#cs-panel');
    pEl.innerHTML = panel;
    pEl.scrollTop = 0;
    pEl.style.animation = 'none';
    void pEl.offsetWidth;
    pEl.style.animation = '';

    this.renderCostumes();
    $('#btn-start').disabled = !unlocked;
    $('#btn-start').textContent = unlocked ? 'Start Run ▶' : '🔒 Locked';
    if (G.mode === 'menu') Game.setMenuCharacter(id, selectedCostume(id), !unlocked, dir);
  },

  renderCostumes(hoverIdx = null) {
    const id = this.selChar;
    const c = CHARACTERS[id];
    const cur = selectedCostume(id);
    const wrap = $('#cs-costumes');
    wrap.innerHTML = COSTUMES.map((co, i) => {
      const un = isCharacterUnlocked(id) && isCostumeUnlocked(id, i);
      const bg = skinSwatch(id, i, c.color);
      return `<button class="cs-swatch ${i === cur ? 'sel' : ''} ${un ? '' : 'locked'}" data-i="${i}" title="${esc(skinTitle(id, i, c.name))}" style="background:${bg}">${i === 0 ? characterIcon(id) : ''}</button>`;
    }).join('');
    wrap.querySelectorAll('.cs-swatch').forEach((b) => {
      b.addEventListener('click', () => this.setCostume(+b.dataset.i));
      b.addEventListener('mouseenter', () => this.costumeLabel(+b.dataset.i));
      b.addEventListener('mouseleave', () => this.costumeLabel(null));
    });
    $('#cs-cos-name').textContent = skinTitle(id, cur, c.name);
    this.costumeLabel(hoverIdx);
  },

  costumeLabel(i) {
    const el = $('#cs-cos-label');
    const id = this.selChar;
    if (i === null || i === undefined) i = selectedCostume(id); // not hovering: describe the worn skin
    const name = skinTitle(id, i, CHARACTERS[id].name);
    const desc = skinDesc(id, i);
    if (isCostumeUnlocked(id, i)) el.textContent = `${name}: ${desc}`;
    else {
      // skins are survivor achievements (Easy → Extreme): show the requirement and the progress
      const src = unlockSourceFor('costume', `${id}:${i}`);
      const prog = src ? achievementProgress(src) : 0;
      el.textContent = src ? `🔒 ${name} — ${ACH_TIERS[src.diff].name}: ${src.desc} (${formatNum(prog)} / ${formatNum(src.cond.value)}) ${desc}` : `🔒 ${name}. ${desc}`;
    }
  },

  setCostume(i) {
    const id = this.selChar;
    if (!isCharacterUnlocked(id) || !isCostumeUnlocked(id, i)) {
      sfx('deny');
      this.costumeLabel(i);
      return;
    }
    G.save.costumes[id] = i;
    persist();
    sfx('item');
    this.renderCostumes(i);
    if (G.mode === 'menu') Game.setMenuCharacter(id, i, false, 0);
  },

  cycleCostume(step) {
    const n = COSTUMES.length;
    let i = selectedCostume(this.selChar);
    for (let k = 0; k < n; k++) {
      i = (i + step + n) % n;
      if (isCostumeUnlocked(this.selChar, i)) break;
    }
    this.setCostume(i);
  },

  /** Arrows, swipes, drag-to-rotate and keyboard/gamepad for the select screen. */
  bindSelect() {
    $('#cs-prev').addEventListener('click', () => this.cycleChar(-1));
    $('#cs-next').addEventListener('click', () => this.cycleChar(1));
    const drag = $('#cs-drag');
    let sx = 0, lx = 0, t0 = 0, pid = null;
    drag.addEventListener('pointerdown', (e) => {
      pid = e.pointerId;
      sx = lx = e.clientX;
      t0 = performance.now();
      drag.setPointerCapture?.(e.pointerId);
    });
    drag.addEventListener('pointermove', (e) => {
      if (e.pointerId !== pid) return;
      Game.menuSpin += (e.clientX - lx) * 0.012;
      lx = e.clientX;
    });
    const up = (e) => {
      if (e.pointerId !== pid) return;
      pid = null;
      const dx = e.clientX - sx;
      if (Math.abs(dx) > 70 && performance.now() - t0 < 450) this.cycleChar(dx < 0 ? 1 : -1);
    };
    drag.addEventListener('pointerup', up);
    drag.addEventListener('pointercancel', up);
    window.addEventListener('keydown', (e) => {
      if (this.screen !== 'select' || e.target?.tagName === 'INPUT') return;
      if (e.code === 'KeyA') this.cycleChar(-1);
      else if (e.code === 'KeyD') this.cycleChar(1);
      else if (e.code === 'KeyQ') this.cycleCostume(-1);
      else if (e.code === 'KeyE') this.cycleCostume(1);
    });
  },

  charLevelUp(id, lvl) {
    const c = CHARACTERS[id];
    this.toastText(`⭐ ${c.name} reached character level ${lvl}!`);
  },

  startRun() {
    if (!isCharacterUnlocked(this.selChar)) {
      sfx('deny');
      return;
    }
    if (this.rankedPick) {
      // picked a survivor for ranked
      this.rankedPick = false;
      G.save.lastChar = this.selChar;
      persist();
      sfx('ui');
      this.showScreen('ranked');
      return;
    }
    if (this.coopPick) {
      // picked a survivor for the co-op lobby
      this.coopPick = false;
      G.save.lastChar = this.selChar;
      persist();
      if (Net.room) Net.setInfo(Coop.info());
      sfx('ui');
      this.showScreen('coop');
      return;
    }
    unlockAudio();
    sfx('portal');
    const id = this.selChar;
    // make sure the survivor's 3D model is loaded before the run starts
    loadCharModel(id).finally(() => {
      this.showScreen('none');
      $('#hud').classList.remove('hidden');
      Game.startRun(id);
    });
  },

  // ------------------------------------------------------------ leaderboard
  renderLeaderboard() {
    const mode = this.lbMode || (onlineEnabled() ? 'global' : 'local');
    $$('[data-lbmode]').forEach((b) => b.classList.toggle('on', b.dataset.lbmode === mode));
    this.updateNameUi();
    if (mode === 'global') return this.renderGlobal();
    if (mode === 'coop') return this.renderCoopBoard();
    if (mode === 'ranked') return this.renderRankedBoard();
    $('#lb-sub').textContent = 'Best runs on this device — ranked by kills';
    const all = leaderboard();
    const sel = $('#lb-filter');
    const chars = [...new Set(all.map((e) => e.charId))].filter((id) => CHARACTERS[id]);
    const cur = this.lbFilter && (this.lbFilter === 'all' || chars.includes(this.lbFilter)) ? this.lbFilter : 'all';
    sel.innerHTML = `<option value="all">All survivors</option>` + chars.map((id) => `<option value="${id}" ${id === cur ? 'selected' : ''}>${esc(CHARACTERS[id].name)}</option>`).join('');
    sel.onchange = () => { this.lbFilter = sel.value; this.renderLeaderboard(); };
    const rows = all.filter((e) => cur === 'all' || e.charId === cur);
    const medal = (i) => (i < 3 ? `<span class="lb-medal m${i}">${i + 1}</span>` : `<span class="lb-rank">${i + 1}</span>`);
    const date = (t) => new Date(t).toLocaleDateString(undefined, { day: '2-digit', month: '2-digit', year: '2-digit' });
    $('#lb-body').innerHTML = rows.length ? `<div class="lb-row lb-hd"><span>#</span><span>Survivor</span><span>Kills</span><span>Stage</span><span>Time</span><span>Lv</span><span>Score</span><span>Items</span><span>Date</span></div>` + rows.map((e, i) => {
      const c = CHARACTERS[e.charId] || { name: e.charId, color: '#ccc' };
      const coName = e.costume ? skinName(e.charId, e.costume) : '';
      const outcome = e.victory ? `<span class="lb-won" title="Beat the final boss">${icon(UI_ICONS.crown)}</span>` : e.reason === 'quit' ? '<span class="lb-quit" title="Abandoned">⏏</span>' : '';
      return `<div class="lb-row ${e.victory ? 'won' : ''}">${medal(i)}
        <span class="lb-char">${characterIcon(e.charId)}<b style="color:${c.color}">${esc(c.name)}</b>${e.costume ? `<small>${esc(coName)}</small>` : ''}</span>
        <span class="lb-score">${icon(1165)} ${num(e.kills)}</span>
        <span>${e.stage}${outcome}</span><span>${formatTime(e.time)}</span><span>${e.level}</span><span class="lb-sub">${num(e.score)}</span><span>${e.items}</span><span class="lb-date">${date(e.date)}</span></div>`;
    }).join('') : `<p class="lb-empty">No runs yet — finish a run (win, die or abandon it) to get on the board.</p>`;
  },

  /** Co-op board: each team's best run (a team = the same players), ranked by team kills. */
  async renderCoopBoard() {
    const body = $('#lb-body'), sel = $('#lb-filter');
    $('#lb-sub').textContent = "Every team's best co-op run — ranked by team kills";
    const cur = ['2', '3', '4'].includes(this.lbCoopSize) ? this.lbCoopSize : 'all';
    sel.innerHTML = [['all', 'All team sizes'], ['2', '2 players'], ['3', '3 players'], ['4', '4 players']].map(([v, t]) => `<option value="${v}" ${v === cur ? 'selected' : ''}>${t}</option>`).join('');
    sel.onchange = () => { this.lbCoopSize = sel.value; this.renderLeaderboard(); };
    if (!onlineEnabled()) {
      body.innerHTML = `<p class="lb-empty">The online leaderboard isn't set up for this copy of the game.</p>`;
      return;
    }
    const token = (this.lbToken = (this.lbToken || 0) + 1);
    body.innerHTML = `<p class="lb-empty lb-loading">Loading the co-op leaderboard…</p>`;
    let rows;
    try {
      rows = await fetchCoop(cur === 'all' ? null : +cur);
    } catch (e) {
      if (token !== this.lbToken) return;
      body.innerHTML = e instanceof CoopNotSetUp
        ? `<p class="lb-empty">The co-op leaderboard isn't switched on on the server yet. (Server owner: run <b>supabase/coop.sql</b> once in Supabase → SQL Editor.)</p>`
        : `<p class="lb-empty">${esc(e.message)}</p><div class="lb-retry"><button class="btn" id="lb-retry">Try again</button></div>`;
      $('#lb-retry')?.addEventListener('click', () => this.renderLeaderboard());
      return;
    }
    if (token !== this.lbToken || this.screen !== 'leaderboard') return;
    const myName = (playerName() || '').toLowerCase();
    const medal = (i) => (i < 3 ? `<span class="lb-medal m${i}">${i + 1}</span>` : `<span class="lb-rank">${i + 1}</span>`);
    const date = (t) => new Date(t).toLocaleDateString(undefined, { day: '2-digit', month: '2-digit', year: '2-digit' });
    body.innerHTML = rows.length ? `<div class="lb-row lb-hd coop"><span>#</span><span>Team</span><span>Kills</span><span>Stage</span><span>Time</span><span>Score</span><span>Date</span></div>` + rows.map((e, i) => {
      const pls = (e.players || []).map((pl) => {
        const c = CHARACTERS[pl.char] || { name: pl.char, color: '#ccc' };
        const me = (pl.name || '').toLowerCase() === myName;
        return `<span class="lb-mate${me ? ' me' : ''}" title="${esc(c.name)} · Lv ${pl.level}">${characterIcon(pl.char)}<b style="color:${c.color}">${esc(pl.name)}</b></span>`;
      }).join('');
      const mine = (e.players || []).some((pl) => (pl.name || '').toLowerCase() === myName);
      const outcome = e.victory ? `<span class="lb-won" title="Beat the final boss">${icon(UI_ICONS.crown)}</span>` : '';
      return `<div class="lb-row coop ${e.victory ? 'won' : ''} ${mine ? 'me' : ''}">${medal(i)}
        <span class="lb-team"><small>${e.team_size}P${e.room_name ? ' · ' + esc(e.room_name) : ''}</small>${pls}</span>
        <span class="lb-score">${icon(1165)} ${num(e.kills)}</span>
        <span>${e.stage}${outcome}</span><span>${formatTime(e.time_s)}</span><span class="lb-sub">${num(e.score)}</span><span class="lb-date">${date(e.created_at)}</span></div>`;
    }).join('') : `<p class="lb-empty">No co-op runs yet — play online with friends and be the first team on the board!</p>`;
  },

  /** Global board: each player's best run, ranked by kills. */
  async renderGlobal() {
    const body = $('#lb-body'), sel = $('#lb-filter');
    $('#lb-sub').textContent = "Every player's best run — ranked by kills";
    const cur = this.lbFilter && CHARACTERS[this.lbFilter] ? this.lbFilter : 'all';
    sel.innerHTML = `<option value="all">All survivors</option>` + CHARACTER_ORDER.map((id) => `<option value="${id}" ${id === cur ? 'selected' : ''}>${esc(CHARACTERS[id].name)}</option>`).join('');
    sel.onchange = () => { this.lbFilter = sel.value; this.renderLeaderboard(); };
    if (!onlineEnabled()) {
      body.innerHTML = `<p class="lb-empty">The online leaderboard isn't set up for this copy of the game yet — your runs are still saved under <b>This device</b>.</p>`;
      return;
    }
    const token = (this.lbToken = (this.lbToken || 0) + 1);
    body.innerHTML = `<p class="lb-empty lb-loading">Loading the global leaderboard…</p>`;
    let rows;
    try {
      rows = await fetchGlobal(cur === 'all' ? null : cur);
    } catch (e) {
      if (token !== this.lbToken) return;
      body.innerHTML = `<p class="lb-empty">${esc(e.message)}</p><div class="lb-retry"><button class="btn" id="lb-retry">Try again</button></div>`;
      $('#lb-retry').onclick = () => this.renderLeaderboard();
      return;
    }
    if (token !== this.lbToken || this.screen !== 'leaderboard') return;
    const me = profile().id;
    const medal = (i) => (i < 3 ? `<span class="lb-medal m${i}">${i + 1}</span>` : `<span class="lb-rank">${i + 1}</span>`);
    const date = (t) => new Date(t).toLocaleDateString(undefined, { day: '2-digit', month: '2-digit', year: '2-digit' });
    const pending = (G.save.onlineQueue || []).length;
    body.innerHTML = (pending ? `<p class="lb-pending">${pending} run${pending > 1 ? 's' : ''} waiting to be uploaded…</p>` : '') + (rows.length ? `<div class="lb-row lb-hd global"><span>#</span><span>Player</span><span>Survivor</span><span>Kills</span><span>Stage</span><span>Time</span><span>Lv</span><span>Score</span><span>Date</span></div>` + rows.map((e, i) => {
      const c = CHARACTERS[e.char_id] || { name: e.char_id, color: '#ccc' };
      const outcome = e.victory ? `<span class="lb-won" title="Beat the final boss">${icon(UI_ICONS.crown)}</span>` : e.reason === 'quit' ? '<span class="lb-quit" title="Abandoned">⏏</span>' : '';
      return `<div class="lb-row global ${e.victory ? 'won' : ''} ${e.player_id === me ? 'me' : ''}">${medal(i)}
        <span class="lb-player">${esc(e.name)}${e.player_id === me ? ' <small>(you)</small>' : ''}</span>
        <span class="lb-char">${characterIcon(e.char_id)}<b style="color:${c.color}">${esc(c.name)}</b></span>
        <span class="lb-score">${icon(1165)} ${num(e.kills)}</span>
        <span>${e.stage}${outcome}</span><span>${formatTime(e.time_s)}</span><span>${e.level}</span><span class="lb-sub">${num(e.score)}</span><span class="lb-date">${date(e.created_at)}</span></div>`;
    }).join('') : `<p class="lb-empty">Nobody is on the global board yet — finish a run and be the first!</p>`);
  },

  // ------------------------------------------------------------ ranked 1v1
  /** Ranked screen (profile, survivor, find match) and the match overlay — redrawn on every state change. */
  renderRanked() {
    this.renderRankedOverlay();
    if (this.screen !== 'ranked') return;
    const body = $('#ranked-body');
    if (!body) return;
    $('#ranked-err').textContent = Ranked.error || '';
    const pr = this.rkProfile;
    const elo = Ranked.me?.elo ?? pr?.elo ?? 0;
    const r = rankOf(elo);
    const c = CHARACTERS[G.save.lastChar] || CHARACTERS.vanguard;
    const games = (pr?.wins || 0) + (pr?.losses || 0);
    const searching = Ranked.state === 'searching';
    const since = searching ? Date.now() - Ranked.searchT0 : 0;
    const others = searching ? Ranked.seen?.size || 0 : 0;
    body.innerHTML = `
      <div class="rk-card" style="--rc:${r.tier.color};--rg:${r.tier.glow}">
        ${rankEmblem(elo, 104)}
        <div class="rk-main"><b class="rk-tier">${r.label}</b>
          <div class="rk-elo">${elo} points${r.next ? ` · ${r.into} / ${RANK_STEP} to ${RANK_TIERS.find((t) => t.min === r.next)?.name}` : ' · the top rank'}${pr?.peak_elo > elo ? ` · peak ${pr.peak_elo}` : ''}</div>
          <div class="rk-prog"><i style="width:${(r.progress * 100).toFixed(0)}%"></i></div>
          <div class="rk-rec">${games ? `${pr.wins} W · ${pr.losses} L · ${Math.round((pr.wins / games) * 100)}% wins${pr.place ? ` · #${pr.place} on the ladder` : ''}${pr.streak > 1 ? ` · ${pr.streak} win streak 🔥` : ''}` : 'No ranked matches yet — every win is +100 points, every loss −100.'}</div></div>
        <div class="rk-tro" title="Trophies: won in ranked, never lost">🏆<b>${num(pr?.trophies || 0)}</b><small>trophies</small></div>
      </div>
      ${this.rkSetup ? '<p class="rk-note">⚠ Ranked isn’t switched on on the server yet — matches play, but points and trophies only count once the server owner runs <b>supabase/ranked.sql</b> in Supabase.</p>' : ''}
      <div class="rk-surv"><div class="coop-ic">${characterIcon(c.id || G.save.lastChar)}</div><div><small>Your survivor</small><b style="color:${c.color}">${esc(c.name)}</b></div>
        <button class="btn small" id="rk-pick" ${searching ? 'disabled' : ''}>Change survivor</button></div>
      ${searching
        ? `<div class="rk-search"><div class="rk-spin"></div><div><b>Searching for an opponent… ${formatTime(since / 1000)}</b><small>range ±${Ranked.window(since)} points · ${others} other player${others === 1 ? '' : 's'} searching</small></div><button class="btn danger" id="rk-cancel">Cancel</button></div>`
        : `<button class="btn primary rk-find" id="rk-find" ${Ranked.active ? 'disabled' : ''}>⚔ Find match</button>`}
      <div class="rk-rules"><b>How ranked works</b>
        <span>✔ Both click Ready, then both pick from the same 5 random survivors.</span>
        <span>🗺 You both play in <b>one world</b> — same map, same enemies, ${GAME_TIME / 60}-minute rounds.</span>
        <span>💀 Most <b>kills</b> at ${GAME_TIME / 60}:00 wins the point — steal kills, loot the chests and shrines before they do. Only the killer gets gold and XP.</span>
        <span>⚔ Best of 3: first to 2 points. Dying costs you ${VERSUS_RESPAWN} seconds. Every item is unlocked for both. Leaving forfeits.</span>
        <span>🏆 Win: <b>+100 points</b> and +25 trophies (+10 for a 2-0, + streak bonus). Loss: −100 points. Trophies never go down.</span></div>
      <div class="rk-ladder">${RANK_TIERS.map((t) => `<span style="--rc:${t.color}">${rankEmblem(t.min, 44)}<small>${t.name}<br>${t.min}${t.id === 'ultimate' ? '+' : '–' + (t.min + RANK_STEP - 1)}</small></span>`).join('')}</div>`;
    $('#rk-find')?.addEventListener('click', () => { sfx('ui'); unlockAudio(); Ranked.search(); });
    $('#rk-cancel')?.addEventListener('click', () => { sfx('ui'); Ranked.cancelSearch(); });
    $('#rk-pick')?.addEventListener('click', () => { sfx('ui'); this.rankedPick = true; this.showScreen('select'); });
    clearTimeout(this.rkTimer);
    if (searching) this.rkTimer = setTimeout(() => this.renderRanked(), 1000);
  },
  async loadRankedProfile() {
    const id = await onlineId();
    if (!id) return;
    try {
      this.rkProfile = await rankedProfile(id);
      this.rkSetup = false;
    } catch (e) {
      this.rkSetup = e instanceof RankedNotSetUp;
      if (!this.rkSetup) Ranked.error = e.message;
    }
    this.renderRanked();
  },
  /** The live score tracker (top centre) while a ranked game runs. */
  updateRankedHud(R) {
    const el = $('#ranked-hud');
    if (!el) return;
    const on = R.state === 'playing';
    el.classList.toggle('hidden', !on);
    document.body.classList.toggle('ranked-on', on);
    if (!on) return;
    const myK = R.kills(), opK = R.oppKills();
    const left = Math.max(0, GAME_TIME - (G.run?.time || 0));
    const lead = myK === opK ? 'tie' : myK > opK ? 'me' : 'opp';
    const pips = (w) => [0, 1].map((i) => `<i class="${i < w ? 'on' : ''}"></i>`).join('');
    const oppDead = [...(Coop.remotes?.values() || [])].some((r) => r.dead);
    const html = `<div class="rkh-top">ROUND ${R.game} · BEST OF 3 <span class="rkh-series"><span class="rkh-pips me">${pips(R.wins.me)}</span> ${R.wins.me} – ${R.wins.opp} <span class="rkh-pips opp">${pips(R.wins.opp)}</span></span></div>
      <div class="rkh-score ${lead}"><span class="rkh-me"><small>YOU${G.player?.dead ? ' 💀' : ''}</small><b>${num(myK)}</b></span><span class="rkh-vs">⚔</span><span class="rkh-opp"><b>${num(opK)}</b><small>${esc(R.opp?.name || '')}${oppDead ? ' 💀' : ''}</small></span></div>
      <div class="rkh-bar"><i style="width:${((myK / Math.max(1, myK + opK)) * 100).toFixed(1)}%"></i></div>
      <div class="rkh-time ${left < 30 ? 'hot' : ''}">${formatTime(left)} left${lead === 'tie' ? ' · tied' : lead === 'me' ? ` · you lead by ${myK - opK}` : ` · ${esc(R.opp?.name || '')} leads by ${opK - myK}`}</div>`;
    if (el.innerHTML !== html) el.innerHTML = html;
  },
  /** Countdown, waiting, game result and match result cards. */
  renderRankedOverlay() {
    const el = $('#ranked-overlay');
    if (!el) return;
    const R = Ranked;
    const show = ['matched', 'ready', 'draft', 'countdown', 'round', 'done'].includes(R.state);
    el.classList.toggle('hidden', !show);
    this.updateRankedHud(R);
    if (!show) return;
    const me = R.me, op = R.opp;
    const vs = `<div class="rko-vs"><div class="rko-p">${rankEmblem(me.elo, 64)}<b>${esc(me.name)}</b><small>${esc(CHARACTERS[me.char]?.name || '')} · ${me.elo}</small></div><span class="rko-x">VS</span>
      <div class="rko-p">${rankEmblem(op.elo, 64)}<b>${esc(op.name)}</b><small>${esc(CHARACTERS[op.char]?.name || '')} · ${op.elo}</small></div></div>`;
    const series = `<div class="rko-series">${R.wins.me} – ${R.wins.opp}</div>`;
    let html = '';
    if (R.state === 'matched') html = `<div class="rko-k">OPPONENT FOUND</div>${vs}<div class="rko-sub">Connecting…</div>`;
    else if (R.state === 'ready') {
      // both have to click Ready before anything starts
      const left = Math.max(0, Math.ceil((READY_TIME - (performance.now() - R.readyT0)) / 1000));
      const opReady = !!R.oppSt?.ready;
      html = `<div class="rko-k">OPPONENT FOUND · BEST OF 3</div>
        <div class="rko-vs"><div class="rko-p ${R.readyMe ? 'rdy' : ''}">${rankEmblem(me.elo, 44)}<b>${esc(me.name)}</b><small>${me.elo} points</small><span class="rko-rd">${R.readyMe ? '✔ READY' : 'not ready'}</span></div><span class="rko-x">VS</span>
        <div class="rko-p ${opReady ? 'rdy' : ''}">${rankEmblem(op.elo, 44)}<b>${esc(op.name)}</b><small>${op.elo} points</small><span class="rko-rd">${opReady ? '✔ READY' : 'not ready'}</span></div></div>
        <button class="btn primary rko-ready" id="rko-ready" ${R.readyMe ? 'disabled' : ''}>${R.readyMe ? (opReady ? 'Starting…' : `Waiting for ${esc(op.name)}…`) : '✔ READY'}</button>
        <div class="rko-sub">The match begins when both players are ready · called off in <span id="rko-left">${left}</span>s otherwise</div>
        <div class="rko-btns"><button class="btn small danger" id="rko-leave">Leave</button></div>`;
      this.rkTick();
    } else if (R.state === 'draft') {
      // pick one of the same five random survivors (20 s)
      const left = Math.max(0, Math.ceil((R.draftEnd - performance.now()) / 1000));
      const opPick = R.oppSt?.pick;
      const both = R.myPick && opPick;
      const cards = R.draft.opts.map((id) => {
        const c = CHARACTERS[id];
        const mine = R.myPick === id;
        return `<button class="rko-ch ${mine ? 'on' : ''} ${R.myPick && !mine ? 'off' : ''}" data-pick="${id}" style="--c:${c.color}" ${R.myPick ? 'disabled' : ''}>
          <span class="rko-chi">${characterIcon(id)}</span><b>${esc(c.name)}</b><small>${esc(c.title)}</small><i>${'★'.repeat(c.difficulty || 1)}${'☆'.repeat(3 - (c.difficulty || 1))}</i></button>`;
      }).join('');
      html = `<div class="rko-k">CHOOSE YOUR SURVIVOR</div>
        <div class="rko-sub">Both of you get the same five — pick one (it doesn't have to match). Then you both start on the <b>same map</b>.</div>
        <div class="rko-draft">${cards}</div>
        <div class="rko-dbar"><i id="rko-dbar" style="width:${((left * 1000) / 20000) * 100}%"></i></div>
        <div class="rko-sub">${both ? `<b style="color:${CHARACTERS[R.myPick].color}">${esc(CHARACTERS[R.myPick].name)}</b> vs <b style="color:${CHARACTERS[opPick].color}">${esc(CHARACTERS[opPick].name)}</b> — get ready!`
          : R.myPick ? `Locked in. Waiting for ${esc(op.name)}… (<span id="rko-left">${left}</span>s)` : `<span id="rko-left">${left}</span>s left — otherwise one is picked for you${opPick ? ` · ${esc(op.name)} has picked` : ''}`}</div>`;
      this.rkTick();
    }
    else if (R.state === 'countdown') {
      const n = Math.max(1, Math.ceil((R.countdownEnd - performance.now()) / 1000));
      html = `<div class="rko-k">ROUND ${R.game} · BEST OF 3</div>${vs}${R.game > 1 ? series : ''}<div class="rko-count">${n}</div><div class="rko-sub">One world, ${GAME_TIME / 60} minutes · most kills takes the point</div>`;
      clearTimeout(this.rkCdT);
      this.rkCdT = setTimeout(() => R.state === 'countdown' && this.renderRankedOverlay(), 250);
    } else if (R.state === 'round') {
      // the point goes to the player with more kills: counters roll up, then the point flies onto the board
      const g = R.results[R.results.length - 1];
      const pips = (w, side, fresh) => [0, 1].map((i) => `<i class="${i < w ? 'on' : ''} ${fresh && i === w - 1 ? 'fresh' : ''}"></i>`).join('');
      const over = R.wins.me >= WINS_NEEDED || R.wins.opp >= WINS_NEEDED;
      html = `<div class="rko-k">ROUND ${g.g} · TIME!</div>
        <div class="rko-duel"><div class="rko-side me ${g.won ? 'win' : ''}"><small>YOU</small><b data-count="${g.me}">0</b></div><span class="rko-x">VS</span>
          <div class="rko-side opp ${g.won ? '' : 'win'}"><small>${esc(op.name)}</small><b data-count="${g.opp}">0</b></div></div>
        <div class="rko-point ${g.won ? 'me' : 'opp'}">+1 POINT <span>${g.won ? 'YOU' : esc(op.name)}</span>${g.tie ? '<small>tied on kills — decided by a coin flip</small>' : ''}</div>
        <div class="rko-board"><span class="rkh-pips me big">${pips(R.wins.me, 'me', g.won)}</span><b>${R.wins.me} – ${R.wins.opp}</b><span class="rkh-pips opp big">${pips(R.wins.opp, 'opp', !g.won)}</span></div>
        <div class="rko-sub">${over ? (R.wins.me > R.wins.opp ? 'Match point — you win the match!' : `${esc(op.name)} takes the match…`) : 'Next round starts in a moment…'}</div>`;
    } else if (R.state === 'done') {
      const o = R.outcome || {};
      const rk = rankOf(me.elo);
      const games = R.results.map((g) => `<span class="${g.won ? 'w' : 'l'}">R${g.g}: ${num(g.me)} – ${num(g.opp)}</span>`).join('');
      const elo = o.status === 'done'
        ? `<div class="rko-elo ${o.delta >= 0 ? 'up' : 'down'}">${rankEmblem(me.elo, 40)} ${o.delta >= 0 ? '+' : ''}${o.delta} points <small>→ ${me.elo} · ${rk.label}</small></div>${o.trophies ? `<div class="rko-tro">🏆 +${o.trophies} trophies</div>` : ''}`
        : o.status === 'offline' ? '<div class="rko-sub">This match didn’t count — ranked isn’t set up on the server yet.</div>'
        : o.status === 'void' ? '<div class="rko-sub">The reports didn’t match — this match doesn’t count.</div>'
        : o.status === 'error' ? `<div class="rko-sub">Couldn’t report the result: ${esc(o.err || '')}</div>`
        : '<div class="rko-sub">Waiting for the server to confirm the result… (it counts within a few minutes)</div>';
      html = `<div class="rko-res big ${o.won ? 'win' : 'loss'}">${o.won ? 'VICTORY' : 'DEFEAT'}</div>${vs}<div class="rko-series">${o.games?.[0] ?? R.wins.me} – ${o.games?.[1] ?? R.wins.opp}</div>
        ${o.forfeit ? `<div class="rko-sub">${o.won ? `${esc(op.name)} left the match.` : 'You left the match.'}</div>` : ''}<div class="rko-games">${games}</div>${elo}
        <div class="rko-btns"><button class="btn primary" id="rko-again">⚔ Find another match</button><button class="btn" id="rko-back">Ranked menu</button></div>`;
    }
    el.innerHTML = `<div class="rko-card ${R.state}">${html}</div>`;
    if (R.state === 'round') this.animateRound(el);
    const leave = () => {
      Ranked.reset();
      G.game.enterMenu();
      document.getElementById('hud')?.classList.add('hidden');
      this.showScreen('ranked');
      this.loadRankedProfile();
    };
    $('#rko-back')?.addEventListener('click', () => { sfx('ui'); leave(); });
    $('#rko-ready')?.addEventListener('click', () => R.setReady());
    $('#rko-leave')?.addEventListener('click', () => { sfx('ui'); R.cancelMatch('You left before the match began.'); });
    el.querySelectorAll('[data-pick]').forEach((b) => b.addEventListener('click', () => R.pick(b.dataset.pick)));
    $('#rko-again')?.addEventListener('click', () => { sfx('ui'); leave(); Ranked.search(); });
  },
  /** Round card: roll the kill counters up, then reveal who got the point. */
  animateRound(el) {
    const nums = [...el.querySelectorAll('[data-count]')];
    const card = el.querySelector('.rko-card');
    const t0 = performance.now(), dur = 1400;
    const step = () => {
      const k = Math.min(1, (performance.now() - t0) / dur);
      const e = 1 - Math.pow(1 - k, 3);
      for (const n of nums) n.textContent = num(Math.round(+n.dataset.count * e));
      if (k < 1) requestAnimationFrame(step);
      else {
        card?.classList.add('reveal');
        sfx(el.querySelector('.rko-point.me') ? 'levelup' : 'hit');
      }
    };
    requestAnimationFrame(step);
  },
  /** Ready / draft countdowns tick in place (the buttons aren't rebuilt, so clicks always land). */
  rkTick() {
    clearTimeout(this.rkCdT);
    const R = Ranked;
    if (R.state !== 'ready' && R.state !== 'draft') return;
    this.rkCdT = setTimeout(() => {
      const ms = R.state === 'ready' ? READY_TIME - (performance.now() - R.readyT0) : R.draftEnd - performance.now();
      const el = $('#rko-left');
      if (el) el.textContent = Math.max(0, Math.ceil(ms / 1000));
      const bar = $('#rko-dbar');
      if (bar) bar.style.width = (Math.max(0, ms) / 200).toFixed(1) + '%';
      this.rkTick();
    }, 500);
  },
  /** Ranked board: the highest ratings. */
  async renderRankedBoard() {
    const body = $('#lb-body'), sel = $('#lb-filter');
    $('#lb-sub').textContent = 'The ranked ladder — most points first';
    sel.innerHTML = '<option>All players</option>';
    sel.onchange = null;
    if (!onlineEnabled()) {
      body.innerHTML = `<p class="lb-empty">The online leaderboard isn't set up for this copy of the game.</p>`;
      return;
    }
    const token = (this.lbToken = (this.lbToken || 0) + 1);
    body.innerHTML = `<p class="lb-empty lb-loading">Loading the ranked ladder…</p>`;
    let rows;
    try {
      rows = await fetchRanked();
    } catch (e) {
      if (token !== this.lbToken) return;
      body.innerHTML = e instanceof RankedNotSetUp
        ? `<p class="lb-empty">Ranked isn't switched on on the server yet. (Server owner: run <b>supabase/ranked.sql</b> once in Supabase → SQL Editor.)</p>`
        : `<p class="lb-empty">${esc(e.message)}</p><div class="lb-retry"><button class="btn" id="lb-retry">Try again</button></div>`;
      $('#lb-retry')?.addEventListener('click', () => this.renderLeaderboard());
      return;
    }
    if (token !== this.lbToken || this.screen !== 'leaderboard') return;
    const me = profile().id;
    const medal = (i) => (i < 3 ? `<span class="lb-medal m${i}">${i + 1}</span>` : `<span class="lb-rank">${i + 1}</span>`);
    body.innerHTML = rows.length ? `<div class="lb-row lb-hd ranked"><span>#</span><span>Player</span><span>Rank</span><span>Points</span><span>Trophies</span><span>W – L</span><span>Streak</span></div>` + rows.map((e, i) => {
      const r = rankOf(e.elo);
      return `<div class="lb-row ranked ${e.player_id === me ? 'me' : ''}">${medal(i)}
        <span class="lb-player">${esc(e.name)}${e.player_id === me ? ' <small>(you)</small>' : ''}</span>
        <span class="lb-rk">${rankEmblem(e.elo, 26)}<b style="color:${r.tier.color}">${r.label}</b></span>
        <span class="lb-score">${e.elo}</span><span>🏆 ${num(e.trophies)}</span><span>${e.wins} – ${e.losses}</span><span>${e.streak > 1 ? '🔥 ' + e.streak : e.streak < -1 ? '❄ ' + -e.streak : '—'}</span></div>`;
    }).join('') : `<p class="lb-empty">No ranked matches yet — be the first on the ladder!</p>`;
  },

  // ------------------------------------------------------------ logbook
  renderLogbook(tab) {
    const body = $('#logbook-body');
    if (tab === 'ach') {
      // five difficulty sections (tabs), each grouped into categories; search looks through all of them
      const f = (this.achFilter ||= { mode: 'all', q: '', tier: 0 });
      const isDone = (a) => !!G.save.achievements[a.id];
      const done = ACHIEVEMENTS.filter(isDone).length;
      const tabs = ACH_TIERS.map((t, i) => {
        const all = ACHIEVEMENTS.filter((a) => a.diff === i);
        const d = all.filter(isDone).length;
        return `<button class="ach-tab ${f.tier === i ? 'on' : ''}" data-tier="${i}" style="--tc:${t.color}"><b>${t.name}</b><small>${d} / ${all.length}</small><i style="width:${((d / Math.max(1, all.length)) * 100).toFixed(1)}%"></i></button>`;
      }).join('');
      body.innerHTML = `<div class="lb-bar"><input id="lb-q" placeholder="Search all achievements…" value="${esc(f.q)}">
        ${[['all', 'All'], ['todo', 'In progress'], ['done', 'Completed'], ['reward', 'Unlocks something']].map(([k, t]) => `<button class="chip ${f.mode === k ? 'on' : ''}" data-mode="${k}">${t}</button>`).join('')}
        <div class="lb-count">${done} / ${ACHIEVEMENTS.length} completed</div></div>
        <div class="ach-tabs">${tabs}</div><div id="lb-list"></div>`;
      const row = (a) => {
        const dn = isDone(a);
        const prog = dn ? a.cond.value : achievementProgress(a);
        const pct = Math.min(100, (prog / a.cond.value) * 100);
        const t = ACH_TIERS[a.diff];
        return `<div class="ach ${dn ? 'done' : ''}"><div class="ach-ic">${achievementIcon(a)}</div><div><div class="nm">${esc(a.name)} <span class="ach-diff" style="--tc:${t.color}">${t.name}</span></div><div class="ds">${esc(a.desc)}</div></div>
          <div class="rw">${rewardText(a)}<br><small>${formatNum(prog)} / ${formatNum(a.cond.value)}</small></div>
          <div class="prog"><i style="width:${pct}%"></i></div></div>`;
      };
      const draw = () => {
        const q = f.q.trim().toLowerCase();
        const rows = ACHIEVEMENTS.filter((a) => {
          if (!q && a.diff !== f.tier) return false;
          const dn = isDone(a);
          if (f.mode === 'todo' && dn) return false;
          if (f.mode === 'done' && !dn) return false;
          if (f.mode === 'reward' && !Object.keys(a.reward).length) return false;
          if (q && !(a.name + ' ' + a.desc + ' ' + rewardText(a)).toLowerCase().includes(q)) return false;
          return true;
        });
        let html = '';
        for (const [cat, title] of Object.entries(ACH_CATS)) {
          const list = rows.filter((a) => a.cat === cat);
          if (!list.length) continue;
          const all = ACHIEVEMENTS.filter((a) => a.cat === cat && (q || a.diff === f.tier));
          html += `<h3 class="ach-cat">${title} <small>${all.filter(isDone).length} / ${all.length}</small></h3>` + list.map(row).join('');
        }
        $('#lb-list').innerHTML = html || '<p style="color:var(--muted)">Nothing here.</p>';
      };
      draw();
      $('#lb-q').addEventListener('input', (e) => { f.q = e.target.value; draw(); });
      body.querySelectorAll('.chip').forEach((c) => c.addEventListener('click', () => { f.mode = c.dataset.mode; this.renderLogbook('ach'); }));
      body.querySelectorAll('.ach-tab').forEach((c) => c.addEventListener('click', () => { f.tier = +c.dataset.tier; f.q = ''; this.renderLogbook('ach'); }));
    } else if (tab === 'items') {
      let html = '';
      for (const r of [...RARITY_ORDER, 'mythic']) {
        html += `<h3 class="r-${r}">${RARITY[r].name}${r === 'mythic' ? ' <small>(Red Market only)</small>' : ''}</h3><div class="item-grid">`;
        for (const it of ITEM_LIST.filter((x) => x.rarity === r)) {
          const unlocked = isItemUnlocked(it.id);
          const src = unlockSourceFor('item', it.id);
          const seen = G.save.discovered[it.id];
          html += `<div class="item-entry ${unlocked ? '' : 'locked'}" style="--c:${RARITY[r].color}"><div class="ic">${it.icon}</div><div>
            <div class="nm">${it.name}${seen ? '' : unlocked ? ' <small style="color:#888">(undiscovered)</small>' : ''}</div>
            <div class="ds">${unlocked ? it.desc : '🔒 ' + (src ? `${src.name}: ${src.desc}` : 'Locked')}</div></div></div>`;
        }
        html += '</div>';
      }
      body.innerHTML = html;
    } else {
      const s = G.save.stats;
      const rows = [
        ['Runs started', s.runs || 0], ['Enemies defeated', s.kills || 0], ['Elites defeated', s.eliteKills || 0], ['Bosses defeated', s.bossKills || 0],
        ['Stages cleared', s.stagesCleared || 0], ['Chests opened', s.chests || 0], ['Coins spent', s.coinsSpent || 0],
        ['Highest stage reached', s.stageReached || 0], ['Longest run', formatTime(s.runTime || 0)], ['Highest level', s.level || 0],
        ['Most items in one run', s.itemsHeld || 0], ['Biggest hit', formatNum(s.maxHit || 0)], ['Critical hits', s.crits || 0], ['Enemies frozen', s.freezes || 0],
        ['Ultimates used', s.ultsUsed || 0],
      ];
      body.innerHTML = `<div class="rec">${rows.map(([a, b]) => `<span>${a}</span><b>${typeof b === 'number' ? (Number.isInteger(b) ? num(b) : b.toLocaleString()) : b}</b>`).join('')}</div>`;
    }
  },

  // ------------------------------------------------------------ settings
  renderSettings() {
    const s = G.save.settings;
    const body = $('#settings-body');
    const rows = [
      ['sensitivity', 'Mouse sensitivity', 'range', 0.2, 3, 0.05],
      ['padSensitivity', 'Controller look speed', 'range', 0.3, 3, 0.05],
      ['touchSensitivity', 'Touch look speed', 'range', 0.3, 3, 0.05],
      ['musicVolume', 'Music volume', 'range', 0, 1, 0.05],
      ['volume', 'Sound effects volume', 'range', 0, 1, 0.05],
      ['invertY', 'Invert Y axis', 'toggle'],
      ['aimAssist', 'Aim assist (controller/touch)', 'toggle'],
      ['quality', 'Graphics quality', 'select', [['auto', 'Auto'], ['low', 'Low (phones)'], ['high', 'High']]],
      ['damageNumbers', 'Damage numbers', 'toggle'],
      ['screenShake', 'Screen shake', 'toggle'],
      ['showFps', 'Show FPS', 'toggle'],
    ];
    body.innerHTML = '';
    for (const [key, label, type, a, b, step] of rows) {
      const row = document.createElement('div');
      row.className = 'setting';
      row.innerHTML = `<label>${label}</label>`;
      let ctl;
      if (type === 'range') {
        ctl = document.createElement('input');
        ctl.type = 'range';
        ctl.min = a;
        ctl.max = b;
        ctl.step = step;
        ctl.value = s[key];
        ctl.addEventListener('input', () => {
          s[key] = parseFloat(ctl.value);
          persist();
          if (key === 'musicVolume') Music.applyVolume();
        });
        ctl.dataset.nav = '1';
      } else if (type === 'toggle') {
        ctl = document.createElement('button');
        ctl.className = 'toggle' + (s[key] ? ' on' : '');
        ctl.textContent = s[key] ? 'ON' : 'OFF';
        ctl.addEventListener('click', () => {
          s[key] = !s[key];
          ctl.className = 'toggle' + (s[key] ? ' on' : '');
          ctl.textContent = s[key] ? 'ON' : 'OFF';
          persist();
          if (key === 'showFps') $('#hud-fps').classList.toggle('hidden', !s.showFps);
        });
      } else {
        ctl = document.createElement('select');
        for (const [v, t] of a) {
          const o = document.createElement('option');
          o.value = v;
          o.textContent = t;
          if (s[key] === v) o.selected = true;
          ctl.appendChild(o);
        }
        ctl.addEventListener('change', () => {
          s[key] = ctl.value;
          persist();
          if (key === 'quality') this.toastText('Graphics quality applies after reloading the page.');
        });
        ctl.dataset.nav = '1';
      }
      row.appendChild(ctl);
      body.appendChild(row);
    }
    const reset = document.createElement('div');
    reset.className = 'setting';
    reset.innerHTML = `<label>Reset all progress</label>`;
    const rb = document.createElement('button');
    rb.className = 'toggle';
    rb.textContent = 'Reset…';
    let armed = false;
    rb.addEventListener('click', () => {
      if (!armed) {
        armed = true;
        rb.textContent = 'Click again to confirm';
        return;
      }
      resetSave();
      rb.textContent = 'Progress reset';
      this.buildCharGrid();
      this.selectChar('vanguard');
    });
    reset.appendChild(rb);
    body.appendChild(reset);
    const defaults = document.createElement('div');
    defaults.className = 'setting';
    defaults.innerHTML = `<label>Restore default settings</label>`;
    const db = document.createElement('button');
    db.className = 'toggle';
    db.textContent = 'Restore';
    db.addEventListener('click', () => {
      G.save.settings = { ...DEFAULT_SETTINGS };
      persist();
      this.renderSettings();
    });
    defaults.appendChild(db);
    body.appendChild(defaults);
  },

  // ------------------------------------------------------------ in-run UI
  onStageStart() {
    Minimap.init(G.world);
    $('#hud').classList.remove('hidden');
    this.showScreen('none');
    this.buildAbilityBar();
    this.lastItemCount = -1;
    this.lastTomeKey = null;
    $('#hud-stage').textContent = G.run.stage.name + ` · Stage ${G.run.stageNum + 1}`;
    $('#hud-fps').classList.toggle('hidden', !G.save.settings.showFps);
    this.setBoss(null);
  },

  buildAbilityBar() {
    const bar = $('#hud-abilities');
    const p = G.player;
    if (!p) return;
    const c = p.char;
    const skills = [c.primary, ...c.abilities];
    const keys = KEYS[Input.device] || KEYS.kbm;
    bar.innerHTML = skills.map((s, i) => `<div class="ab ${i === 3 ? 'ult' : ''}" data-slot="${SLOTS[i]}"><span>${s.icon}</span><i class="cd"></i><b class="cdt"></b><span class="key">${keys[i]}</span><span class="chg"></span></div>`).join('');
    // touch buttons get the character's icons
    $('#tb-primary .ic').innerHTML = c.primary.icon;
    $('#tb-a1 .ic').innerHTML = c.abilities[0].icon;
    $('#tb-a2 .ic').innerHTML = c.abilities[1].icon;
    $('#tb-ult .ic').innerHTML = c.abilities[2].icon;
  },

  banner(title, sub, boss = false) {
    const b = $('#hud-banner');
    b.classList.add('hidden');
    void b.offsetWidth;
    b.querySelector('.t').textContent = title;
    b.querySelector('.s').textContent = sub || '';
    b.classList.toggle('boss', boss);
    b.classList.remove('hidden');
    clearTimeout(this.bannerTimer);
    this.bannerTimer = setTimeout(() => b.classList.add('hidden'), 3600);
  },

  setBoss(e, name) {
    this.boss = e;
    $('#hud-boss').classList.toggle('hidden', !e);
    if (e) $('#hud-boss-name').textContent = name || `${e.def.name}${/^of /.test(e.def.title) ? ' ' : ' — '}${e.def.title}`;
    this.bossTrail = undefined;
    this.lastBossHp = undefined;
  },

  // ------------------------------------------------------------ Moai
  showMoai(choices, devil = true) {
    const cards = choices.map((id, i) => {
      const it = ITEMS[id];
      return `<button class="up-card" data-i="${i}" style="--c:${RARITY[it.rarity].color}"><div class="ic">${it.icon}</div><div><div class="rr">${RARITY[it.rarity].name}</div><div class="nm">${esc(it.name)}</div><div class="tx">${esc(it.desc)}</div></div><div class="key">[${i + 1}]</div></button>`;
    });
    if (devil) cards.push(`<button class="up-card devil" data-i="3"><div class="ic">${icon(UI_ICONS.devil)}</div><div><div class="rr">DEVIL'S TRADEMARK</div><div class="nm">Take the Mark</div><div class="tx">A rare currency. What it buys… you'll find out.</div></div><div class="key">[4]</div></button>`);
    $('#moai-cards').innerHTML = cards.join('');
    $$('#moai-cards .up-card').forEach((b) => b.addEventListener('click', () => Game.chooseMoai(+b.dataset.i)));
    this.showScreen('moai');
  },
  hideMoai() {
    this.showScreen('none');
  },

  // ------------------------------------------------------------ Red Market
  showShop(offer) {
    const coins = G.run.coins;
    $('#shop-gold').innerHTML = `${icon(UI_ICONS.coin)} ${Math.floor(coins).toLocaleString('en-US')}`;
    $('#shop-n-items').textContent = `${offer.boughtItems}/${offer.maxItems} bought`;
    $('#shop-n-myth').textContent = `${offer.boughtMythics}/${offer.maxMythics} bought`;
    const card = (o, i, mythic) => {
      const it = ITEMS[o.id], r = RARITY[it.rarity];
      const full = mythic ? offer.boughtMythics >= offer.maxMythics : offer.boughtItems >= offer.maxItems;
      const can = !o.sold && !full && coins >= o.price;
      const body = mythic
        ? `<div class="ds up">✚ ${esc(it.up)}</div><div class="ds down">✖ ${esc(it.down)}</div>`
        : `<div class="ds">${esc(it.desc)}</div>`;
      return `<div class="shop-card ${o.sold ? 'sold' : ''} ${mythic ? 'mythic' : ''}" style="--c:${r.color}">
        <div class="ic">${it.icon}</div><div class="sc-body"><div class="nm">${esc(it.name)}</div><div class="rr">${r.name}</div>${body}</div>
        <button class="btn small buy" data-m="${mythic ? 1 : 0}" data-i="${i}" ${can ? '' : 'disabled'}>${o.sold ? 'SOLD' : `${icon(UI_ICONS.coin)} ${o.price.toLocaleString('en-US')}`}</button></div>`;
    };
    $('#shop-items').innerHTML = offer.items.map((o, i) => card(o, i, false)).join('');
    $('#shop-myth').innerHTML = offer.mythics.length ? offer.mythics.map((o, i) => card(o, i, true)).join('')
      : `<p class="lb-empty">No Mythic items unlocked yet — check the Logbook for how to unlock them.</p>`;
    $$('#screen-shop .buy').forEach((b) => b.addEventListener('click', () => Game.buyShop(b.dataset.m === '1', +b.dataset.i)));
    if (this.screen !== 'shop') this.showScreen('shop');
  },
  hideShop() {
    this.showScreen('none');
  },

  toastItem(id) {
    const it = ITEMS[id];
    const n = G.player.items[id] || 1;
    const t = document.createElement('div');
    t.className = 'toast';
    t.style.setProperty('--c', RARITY[it.rarity].color);
    t.innerHTML = `<div class="ic">${it.icon}</div><div><div class="nm">${it.name}${n > 1 ? ' ×' + n : ''}</div><div class="ds">${it.desc}</div></div>`;
    this.pushToast(t, '#toasts');
  },
  toastText(text) {
    const t = document.createElement('div');
    t.className = 'toast';
    t.style.setProperty('--c', '#aaa');
    t.innerHTML = `<div class="ic">${icon(UI_ICONS.info)}</div><div><div class="ds">${esc(text)}</div></div>`;
    this.pushToast(t, '#toasts');
  },
  // Animated achievement popup (queued so several unlocks play one after another)
  toastAchievement(a) {
    (this.achQueue ||= []).push(a);
    if (!this.achShowing) this.nextAchievement();
  },
  nextAchievement() {
    const a = this.achQueue.shift();
    if (!a) {
      this.achShowing = false;
      return;
    }
    this.achShowing = true;
    sfx('achievement');
    const dur = this.achQueue.length > 2 ? 2600 : 4200;
    let reward = '';
    if (a.reward.character) {
      const c = CHARACTERS[a.reward.character];
      reward = `<div class="ap-reward" style="--c:${c.color}"><div class="ap-ri portrait" style="background:${c.color}">${characterIcon(a.reward.character)}</div><div class="ap-rt"><small>NEW SURVIVOR</small><b style="color:${c.color}">${esc(c.name)}</b><span>${esc(c.title)}</span></div></div>`;
    } else if (a.reward.costume) {
      const [cid, ci] = a.reward.costume.split(':');
      const c = CHARACTERS[cid];
      const sw = skinSwatch(cid, +ci, c.color);
      reward = `<div class="ap-reward" style="--c:${sw}"><div class="ap-ri portrait" style="background:${sw}">${characterIcon(cid)}</div><div class="ap-rt"><small>NEW SKIN</small><b style="color:${sw}">${esc(skinName(cid, +ci))}</b><span>${esc(c.name)} · equip it on the survivor select screen</span></div></div>`;
    } else if (a.reward.item) {
      const it = ITEMS[a.reward.item];
      const col = RARITY[it.rarity].color;
      reward = `<div class="ap-reward" style="--c:${col}"><div class="ap-ri">${it.icon}</div><div class="ap-rt"><small>NEW ${RARITY[it.rarity].name.toUpperCase()} ITEM</small><b style="color:${col}">${esc(it.name)}</b><span>${esc(it.desc)}</span></div></div>`;
    }
    const el = document.createElement('div');
    el.className = 'ach-pop';
    el.style.setProperty('--dur', dur + 'ms');
    el.innerHTML = `<div class="ap-shine"></div><div class="ap-main"><div class="ap-icon">${achievementIcon(a)}</div><div class="ap-text"><div class="ap-k">ACHIEVEMENT UNLOCKED · <span style="color:${ACH_TIERS[a.diff]?.color || '#fff'}">${(ACH_TIERS[a.diff]?.name || '').toUpperCase()}</span></div><div class="ap-n">${esc(a.name)}</div><div class="ap-d">${esc(a.desc)}</div></div></div>${reward}`;
    const root = $('#ach-toasts');
    root.innerHTML = '';
    root.appendChild(el);
    setTimeout(() => {
      el.remove();
      this.nextAchievement();
    }, dur);
  },
  pushToast(el, root, life = 4000) {
    const r = $(root);
    r.appendChild(el);
    while (r.children.length > 4) r.firstChild.remove();
    setTimeout(() => el.remove(), life);
  },

  flashCoins() {
    const c = $('#hud-coins');
    c.classList.remove('flash');
    void c.offsetWidth;
    c.classList.add('flash');
  },
  hurt(frac) {
    this.hurtLevel = Math.min(1, (this.hurtLevel || 0) + frac * 3 + 0.15);
  },

  fade(cb) {
    const f = $('#fade');
    f.classList.add('on');
    setTimeout(() => {
      try { cb(); } finally { setTimeout(() => f.classList.remove('on'), 150); }
    }, 550);
  },

  showPause(on) {
    if (on) {
      // the pause menu shows your stats; items, tomes and weapons have their own screen (Items & Effects)
      this.renderPause();
      this.showScreen('pause');
      if (G.player && G.run) pausePortrait($('#pause-portrait')).show(G.run.charId, selectedCostume(G.run.charId));
    } else this.showScreen('none');
  },

  showLevelUp(choices, level) {
    const p = G.player;
    $('#lvl-num').textContent = level;
    const more = Math.max(0, (p.pendingLevelUps || 1) - 1);
    const golden = (p.pendingGolden || 0) > 0;
    $('#lu-sub').innerHTML = (golden ? '<span class="lu-gold">GOLDEN PILLAR · legendary choices</span> · ' : '') + 'Choose one upgrade' + (more ? ` · <b>${more}</b> more waiting` : '');
    $('#screen-levelup').classList.toggle('golden', golden);
    const keys = Input.device === 'pad' ? ['A', 'A', 'A'] : Input.device === 'touch' ? ['', '', ''] : ['1', '2', '3'];
    const kindName = { tome: 'TOME', weapon: 'WEAPON', newWeapon: 'NEW WEAPON' };
    $('#levelup-cards').innerHTML = choices.map((c, i) => {
      const r = RARITY[c.rarity];
      const lv = /Lv (\d+) → (\d+)/.exec(c.tag || '');
      const slot = /(\d+)\/(\d+)/.exec(c.tag || '');
      const level = lv
        ? `<div class="lu-lv">Lv <b>${lv[1]}</b><i>➜</i><b class="up">${lv[2]}</b></div>`
        : `<div class="lu-lv new">${c.kind === 'newWeapon' ? '' : 'NEW · '}${slot ? `slot ${slot[1]}/${slot[2]}` : 'NEW'}</div>`;
      const target = c.kind === 'tome' ? 't:' + c.id : c.kind === 'weapon' ? 'w:' + c.slot : 'w:new';
      return `<button class="lu-card r-${c.rarity} k-${c.kind}" data-i="${i}" data-target="${target}" style="--c:${r.color};--d:${i * 110}ms">
        <span class="lu-shine"></span>
        <div class="lu-top"><span class="lu-kind">${kindName[c.kind] || 'UPGRADE'}</span><span class="lu-rar">${r.name}</span></div>
        <div class="lu-medal"><span class="lu-mrays"></span><span class="lu-ic">${c.icon}</span></div>
        <div class="lu-name">${esc(c.name)}</div>
        ${level}
        <div class="lu-text${c.kind === 'newWeapon' ? ' long' : ''}">${c.text}</div>
        ${keys[i] ? `<div class="lu-key">${keys[i]}</div>` : ''}
      </button>`;
    }).join('');
    // your build: weapons (gold) | tomes (blue); the slot a card would upgrade lights up
    const wl = p.weaponOrder.map((id) => {
      const def = WEAPONS[id];
      return `<div class="lu-slot weapon" data-key="w:${id}" title="${esc(def ? def.name : p.char.primary.name)}">${def ? icon(def.icon) : p.char.primary.icon}<b>${p.weapons[id].level}</b></div>`;
    });
    for (let k = p.weaponOrder.length; k < WEAPON_SLOTS; k++) wl.push(`<div class="lu-slot weapon empty"${k === p.weaponOrder.length ? ' data-key="w:new"' : ''}></div>`);
    const tids = Object.keys(p.tomes);
    const tl = tids.map((id) => `<div class="lu-slot" data-key="t:${id}" title="${esc(TOME_BY_ID[id].name)}">${icon(TOME_BY_ID[id].icon)}<b>${p.tomes[id].level}</b></div>`);
    for (let k = tids.length; k < TOME_SLOTS; k++) tl.push(`<div class="lu-slot empty"${k === tids.length ? ' data-key="t:new"' : ''}></div>`);
    $('#lu-build').innerHTML = `<span class="lu-build-l">YOUR BUILD</span><div class="lu-row">${wl.join('')}</div><span class="lu-sep"></span><div class="lu-row">${tl.join('')}</div>`;
    $$('#levelup-cards .lu-card').forEach((b) => {
      // Phones: pick on the tap itself (pointerup). A plain 'click' only arrived on the SECOND tap there,
      // because the first tap was taken as a hover (the card highlights a slot of your build on hover).
      // Taps that land right after the cards appeared are ignored, so one tap never picks two level-ups.
      const pick = () => {
        if (performance.now() - (this.levelOpenT || 0) < 300) return;
        Game.chooseUpgrade(+b.dataset.i);
      };
      b.addEventListener('pointerup', (e) => {
        if (e.pointerType === 'mouse') return;
        e.preventDefault();
        pick();
      });
      b.addEventListener('click', (e) => {
        if (e.pointerType && e.pointerType !== 'mouse') return; // already picked on pointerup
        pick();
      });
      const t = b.dataset.target;
      const key = t.startsWith('t:') && !p.tomes[t.slice(2)] ? 't:new' : t;
      const mark = (on) => {
        const s = document.querySelector(`#lu-build .lu-slot[data-key="${key}"]`);
        if (s) s.classList.toggle('target', on);
      };
      if (!G.isTouch && Input.device !== 'touch') {
        b.addEventListener('mouseenter', () => mark(true));
        b.addEventListener('mouseleave', () => mark(false));
        b.addEventListener('focus', () => mark(true));
        b.addEventListener('blur', () => mark(false));
      }
    });
    this.showScreen('levelup');
    this.levelOpenT = performance.now();
  },
  hideLevelUp() {
    this.showScreen('none');
  },

  showVictory(s) {
    const c = CHARACTERS[s.charId];
    $('#victory-body').innerHTML = `<div class="go-stats">
      <div class="go-stat"><b style="color:${c.color}">${c.name}</b>Survivor</div>
      <div class="go-stat"><b>${formatTime(s.time)}</b>Time</div>
      <div class="go-stat"><b>${s.level}</b>Level</div>
      <div class="go-stat"><b>${s.items.reduce((a, [, n]) => a + n, 0)}</b>Items</div>
      <div class="go-stat"><b>${num(s.kills)}</b>Kills</div></div>`;
    sfx('legendary');
    this.showScreen('victory');
  },

  /** The game-over screen's first button: Try Again (solo), New run for the team (co-op host) or a wait note. */
  updateRetry() {
    const b = $('#btn-retry');
    if (!b) return;
    const img = '<img class="pxi" src="assets/textures/raven-fantasy/fa1164.png" alt="">';
    const team = Coop.afterRun && Net.active;
    b.disabled = team && !Net.isHost;
    $('#btn-coop-char')?.classList.toggle('hidden', !team);
    b.innerHTML = !team ? `${img} Try Again` : Net.isHost ? `${img} New co-op run (${Net.count()} player${Net.count() > 1 ? 's' : ''})` : 'Waiting for the host to start a new run…';
  },
  showGameOver(s) {
    const c = CHARACTERS[s.charId];
    const lbl = diffLabel(s.diff);
    let html = `<div class="go-stats">
      <div class="go-stat"><b style="color:${c.color}">${c.name}</b>Survivor</div>
      <div class="go-stat"><b>${formatTime(s.time)}</b>Time survived</div>
      <div class="go-stat"><b>${s.stage}</b>Stage reached</div>
      <div class="go-stat"><b>${s.level}</b>Level</div>
      <div class="go-stat"><b>${num(s.kills)}</b>Kills</div>
      <div class="go-stat"><b style="color:${lbl.color}">${lbl.name}</b>Difficulty</div></div>`;
    if (s.items.length) {
      html += `<h3>Items</h3><div class="go-items">${s.items.map(([id, n]) => {
        const it = ITEMS[id];
        return `<div class="hud-item" style="--c:${RARITY[it.rarity].color}" title="${esc(it.name)}">${it.icon}${n > 1 ? `<b>${n}</b>` : ''}</div>`;
      }).join('')}</div>`;
    }
    if (s.achievements.length) {
      html += `<div class="go-new"><b>${icon(UI_ICONS.trophy)} New this run:</b><br>${s.achievements.map((id) => {
        const a = ACHIEVEMENTS.find((x) => x.id === id);
        return `${achievementIcon(a)} ${a.name} — ${rewardText(a)}`;
      }).join('<br>')}</div>`;
    }
    if (s.lbRank) {
      const medal = s.lbRank <= 3 ? ['🥇', '🥈', '🥉'][s.lbRank - 1] : icon(UI_ICONS.trophy);
      html = `<div class="go-lb">${medal} New <b>#${s.lbRank}</b> on this device's leaderboard!</div>` + html;
    }
    $('#gameover-body').innerHTML = html;
    if (s.coopOnline) {
      s.coopOnline.then((r) => {
        if (!r || this.screen !== 'gameover') return;
        const el = document.createElement('div');
        el.className = 'go-lb go-global';
        el.innerHTML = `👥 Co-op rank <b>#${r.rank}</b> among ${s.coop}-player teams${r.teamBest ? ' — your team’s best!' : ''}`;
        $('#gameover-body').prepend(el);
      });
    }
    if (s.lbOnline) {
      s.lbOnline.then((r) => {
        if (!r || this.screen !== 'gameover') return;
        const el = document.createElement('div');
        el.className = 'go-lb go-global';
        el.innerHTML = `🌍 Global rank <b>#${r.rank}</b>${r.personalBest ? ' — new personal best!' : ''}`;
        $('#gameover-body').prepend(el);
      });
    }
    this.updateRetry();
    const t = $('#screen-gameover .dead');
    t.textContent = s.victory ? 'RUN COMPLETE' : 'YOU DIED';
    t.classList.toggle('won', !!s.victory);
    this.showScreen('gameover');
  },

  /**
   * Your survivor in this run: passive, primary and the three abilities with their keys,
   * base cooldowns and what they are right now (with your cooldown items/tomes).
   */
  survivorHtml() {
    const p = G.player;
    if (!p) return '';
    const c = p.char, s = p.stats;
    const keys = { kbm: ['AUTO', 'RMB / Q', 'SHIFT', 'R'], pad: ['AUTO', 'LT', 'RB', 'Y'], touch: ['AUTO', '⚡', '2nd', 'ULT'] }[Input.device] || ['AUTO', 'RMB / Q', 'SHIFT', 'R'];
    const n1 = (v) => (Math.round(v * 10) / 10).toString();
    let html = `<div class="sv-head" style="--c:${c.color}"><div class="sv-ic">${characterIcon(p.charId)}</div><div>
      <div class="sv-name">${esc(c.name)} <span>Level ${p.level}</span></div><div class="sv-lore">${esc(c.lore || '')}</div></div></div>`;
    html += `<div class="cs-sec"><h4>Passive</h4><div class="cs-card" style="--c:${c.color}"><div class="ico">${c.passive.icon}</div><div>
      <div class="hd">${esc(c.passive.name)}<span class="tag">PASSIVE</span></div><div class="ds">${esc(c.passive.desc)}</div></div></div></div>`;
    html += '<div class="cs-sec"><h4>Abilities</h4>';
    [c.primary, ...c.abilities].forEach((sk, i) => {
      let cd;
      if (i === 0) {
        const now = sk.rate * s.attackSpeed;
        cd = `${n1(sk.rate)}/s${Math.abs(now - sk.rate) > 0.05 ? ` → <b>${n1(now)}/s</b>` : ''}`;
      } else {
        const mult = i === 3 ? s.ultCdMult : s.cdMult;
        const now = sk.cd * mult;
        const charges = (sk.charges || 1) + (s.extraCharges || 0);
        cd = `${n1(sk.cd)}s${Math.abs(now - sk.cd) > 0.05 ? ` → <b>${n1(now)}s</b>` : ''}${charges > 1 ? ` · ${charges} charges` : ''}`;
      }
      const tag = i === 0 ? '<span class="tag auto">AUTO-ATTACK</span>' : `<span class="tag key">${keys[i]}</span>`;
      const slot = ['Primary', 'Ability 1', 'Ability 2', 'Ultimate'][i];
      const lvl = i === 0 && p.weapons?.primary ? ` · weapon Lv ${p.weapons.primary.level}` : '';
      html += `<div class="cs-card ${i === 3 ? 'ult' : ''}" style="--c:${i === 3 ? '#ffb22e' : c.color}"><div class="ico">${sk.icon}</div><div>
        <div class="hd">${esc(sk.name)}<span class="tag">${slot.toUpperCase()}</span>${tag}<span class="cdv">⏱ ${cd}</span></div>
        <div class="ds">${esc(sk.desc)}${i === 0 ? ` Fires automatically at the nearest enemy${lvl}.` : ''}</div></div></div>`;
    });
    html += '</div>';
    return html;
  },

  /** The Items & Effects screen: every item you carry with what it does, your tomes/weapons and stats. */
  renderItems(tab) {
    this.itemsTab = tab;
    $$('[data-itab]').forEach((t) => t.classList.toggle('active', t.dataset.itab === tab));
    const p = G.player, body = $('#items-body');
    if (!p) return (body.innerHTML = '');
    const parts = this.statsParts();
    if (tab === 'survivor') body.innerHTML = this.survivorHtml();
    else if (tab === 'build') body.innerHTML = parts.tomes + parts.weapons;
    else if (tab === 'stats') body.innerHTML = parts.stats;
    else {
      // rarest first, then in the order you found them
      const ids = [...p.itemOrder].sort((a, b) => (RARITY[ITEMS[b].rarity]?.order ?? 0) - (RARITY[ITEMS[a].rarity]?.order ?? 0));
      body.innerHTML = ids.length
        ? `<p class="items-sum">${p.itemCount} item${p.itemCount === 1 ? '' : 's'} · ${ids.length} different — stacks add up (×N)</p><div class="item-cards">${ids.map((id) => {
          const it = ITEMS[id], r = RARITY[it.rarity];
          return `<div class="item-card" style="--c:${r.color}"><div class="ic">${it.icon}${p.items[id] > 1 ? `<b>×${p.items[id]}</b>` : ''}</div>
            <div><div class="nm">${esc(it.name)}</div><div class="rr">${r.name}</div><div class="ds">${it.desc}</div></div></div>`;
        }).join('')}</div>`
        : `<p class="lb-empty">No items yet — open chests with coins, and look out for Moai and elite drops.</p>`;
    }
  },

  statsHtml() {
    const s = this.statsParts();
    return s.stats + s.tomes + s.weapons + s.items;
  },

  /** The pieces of the stats overlay (HTML strings). */
  // ------------------------------------------------------------ online co-op (lobby, team HUD, name tags)
  /** The co-op screen: create / join a room, then the lobby (players, survivors, start). */
  renderCoop() {
    const body = $('#coop-body');
    if (!body) return;
    const inRoom = Coop.lobbyOpen && Net.room;
    if (!inRoom) {
      Rooms.open();
      if (!this._roomsSub) this._roomsSub = Rooms.onChange(() => this.screen === 'coop' && !(Coop.lobbyOpen && Net.room) && this.renderRoomList());
      const me = G.save.profile?.name || 'Player';
      if (!body.querySelector('#coop-rooms')) {
        body.innerHTML = `
          <div class="coop-who">Playing as <b>${esc(me)}</b> with <b>${esc(CHARACTERS[G.save.lastChar || 'vanguard']?.name || '')}</b>
            <button class="btn small" data-act="pick">Change survivor</button></div>
          <div class="coop-grid">
            <form class="coop-card" id="coop-create" autocomplete="off">
              <h3>Create a room</h3>
              <label class="coop-f"><span>Room name</span><input id="coop-rname" maxlength="24" placeholder="${esc(me)}'s room" spellcheck="false"></label>
              <label class="coop-f"><span>Password <small>(optional)</small></span><input id="coop-rpw" type="password" maxlength="32" placeholder="Leave empty for an open room"></label>
              <button class="btn primary" type="submit">Create room</button>
            </form>
            <div class="coop-card">
              <h3>Open rooms <small id="coop-rcount"></small></h3>
              <div class="coop-rooms" id="coop-rooms"></div>
              <form class="coop-joinname" id="coop-joinname" autocomplete="off">
                <input id="coop-jname" maxlength="24" placeholder="Room name" spellcheck="false" aria-label="Room name">
                <input id="coop-jpw" type="password" maxlength="32" placeholder="Password" aria-label="Password">
                <button class="btn" type="submit">Join</button>
              </form>
            </div>
          </div>
          <p class="coop-note">2–4 players. Every extra player makes enemies tougher (×1.6 HP with 2, ×2.2 with 3, ×2.8 with 4; bosses a bit more), hit a little harder and come in bigger hordes — with more gold for the team. Gold, chests, shrines and pillars are shared; Moai are your own.</p>`;
        body.querySelector('#coop-create').addEventListener('submit', (e) => {
          e.preventDefault();
          this.coopAction('create');
        });
        body.querySelector('#coop-joinname').addEventListener('submit', (e) => {
          e.preventDefault();
          this.coopAction('joinname');
        });
      }
      this.renderRoomList();
      return;
    }
    const players = Coop.lobbyPlayers();
    const rows = players.map((p) => {
      const c = CHARACTERS[p.char] || CHARACTERS.vanguard;
      return `<div class="coop-pl" style="--c:${c.color}"><div class="coop-ic">${characterIcon(p.char)}</div>
        <div><div class="coop-nm">${esc(p.name || 'Player')}${p.id === Net.id ? ' <small>(you)</small>' : ''}</div>
        <div class="coop-ch">${esc(c.name)} · ${esc(skinTitle(p.char, p.costume | 0, c.name))}</div></div>
        ${p.host ? '<span class="coop-host">HOST</span>' : ''}</div>`;
    });
    for (let k = players.length; k < 4; k++) rows.push('<div class="coop-pl empty"><div class="coop-ic"></div><div class="coop-nm">Waiting for a player…</div></div>');
    const n = Math.max(1, players.length);
    const st = Net.isHost ? Coop.lobbyState() : Coop.lobby || {};
    body.innerHTML = `
      <div class="coop-code"><span class="coop-rn">${st.locked ? '🔒 ' : ''}${esc(st.name || 'Room')}</span><small>code ${esc(Net.room)}</small></div>
      <div class="coop-list">${rows.join('')}</div>
      <p class="coop-scale">${n} player${n > 1 ? 's' : ''}: enemies have <b>×${Coop.previewHp(n).toFixed(1)}</b> HP, deal <b>+${Math.round((n - 1) * 15)}%</b> damage and come in <b>+${Math.round((n - 1) * 50)}%</b> bigger hordes.</p>
      <div class="coop-actions">
        <button class="btn" data-act="pick">Change survivor</button>
        ${Net.isHost ? '<button class="btn primary" data-act="start">Start run ▶</button>' : '<span class="coop-wait">Waiting for the host to start…</span>'}
        <button class="btn danger" data-act="leave">Leave</button>
      </div>`;
  },
  /** The live list of rooms (from the hosts' announcements). */
  renderRoomList() {
    const box = $('#coop-rooms');
    if (!box) return;
    const list = Rooms.list();
    $('#coop-rcount').textContent = list.length ? `· ${list.length}` : '';
    if (!list.length) {
      this._roomSig = '';
      box.innerHTML = '<p class="coop-wait">No open rooms right now — create one!</p>';
      return;
    }
    const open = this.coopPwFor;
    // only rebuild when something changed (hosts re-announce every 2 s; a password being typed must survive)
    const sig = open + '|' + list.map((r) => [r.code, r.name, r.n, r.locked, r.started].join(',')).join(';');
    if (sig === this._roomSig && box.childElementCount) return;
    this._roomSig = sig;
    const typed = box.querySelector('.cr-pw input')?.value || '';
    box.innerHTML = list.map((r) => `<div class="coop-room${r.started ? ' started' : ''}">
        <div class="cr-main"><b>${r.locked ? '🔒 ' : ''}${esc(r.name)}</b><small>${esc(r.host)} · ${r.n}/${r.max} players${r.started ? ' · in progress' : ''}</small></div>
        ${r.started || r.n >= r.max ? `<span class="cr-tag">${r.started ? 'playing' : 'full'}</span>` : open === r.code
          ? `<form class="cr-pw" data-code="${esc(r.code)}"><input type="password" maxlength="32" placeholder="Password" aria-label="Password for ${esc(r.name)}"><button class="btn small primary" type="submit">Join</button></form>`
          : `<button class="btn small primary" data-act="joinroom" data-code="${esc(r.code)}">Join</button>`}
      </div>`).join('');
    const f = box.querySelector('.cr-pw');
    if (f) {
      f.querySelector('input').value = typed;
      f.querySelector('input').focus();
      f.addEventListener('submit', (e) => {
        e.preventDefault();
        this.coopJoin(f.dataset.code, f.querySelector('input').value);
      });
    }
  },
  coopError(msg) {
    const el = $('#coop-err');
    if (el) el.textContent = msg || '';
  },
  coopStarting() {
    this.coopError('');
    const b = $('#coop-body');
    if (b) b.innerHTML = '<p class="coop-wait">Starting the run…</p>';
  },
  async coopJoin(code, password = '') {
    const r = Rooms.rooms.get(code);
    $('#coop-body').innerHTML = `<p class="coop-wait">Joining ${esc(r?.name || code)}…</p>`;
    this.coopPwFor = null;
    const res = await Coop.joinRoom(code, password);
    if (!res.ok) {
      this.coopError({ password: 'Wrong password.', full: 'That room is full.', started: 'That run has already started.', gone: 'That room is gone.' }[res.reason] || 'Could not join.');
      if (res.reason === 'password') this.coopPwFor = code;
    }
    this.renderCoop();
  },
  async coopAction(act, el) {
    sfx('ui');
    this.coopError('');
    try {
      if (act === 'create') {
        const name = $('#coop-rname')?.value.trim() || '';
        const pw = $('#coop-rpw')?.value || '';
        $('#coop-body').innerHTML = '<p class="coop-wait">Creating the room…</p>';
        await Coop.createRoom(name, pw);
      } else if (act === 'joinroom') {
        const code = el?.dataset.code;
        const r = Rooms.rooms.get(code);
        if (!r) return this.renderCoop();
        if (r.locked) {
          this.coopPwFor = code;
          return this.renderRoomList();
        }
        return this.coopJoin(code);
      } else if (act === 'joinname') {
        const name = ($('#coop-jname')?.value || '').trim().toLowerCase();
        const pw = $('#coop-jpw')?.value || '';
        if (!name) return this.coopError('Enter the room name.');
        const r = Rooms.list().find((x) => x.name.toLowerCase() === name && !x.started);
        if (!r) return this.coopError('No open room with that name right now.');
        return this.coopJoin(r.code, pw);
      } else if (act === 'leave') {
        Coop.leaveLobby();
        $('#coop-body').innerHTML = '';
      } else if (act === 'start') {
        Coop.hostStart();
        return;
      } else if (act === 'pick') {
        this.coopPick = true;
        this.showScreen('select');
        return;
      }
    } catch (err) {
      console.warn('[coop]', err);
      Coop.leaveLobby();
      $('#coop-body').innerHTML = '';
      this.coopError('Could not reach the co-op service. Check your connection and try again.');
    }
    this.renderCoop();
  },

  /** Team HP bars (top left) and name tags over your teammates. */
  updateParty(coop) {
    let box = $('#coop-party');
    if (!coop.active) {
      if (box) box.innerHTML = '';
      for (const r of coop.remotes.values()) r.tag?.remove();
      return;
    }
    if (!box) {
      box = document.createElement('div');
      box.id = 'coop-party';
      $('#hud-tl')?.appendChild(box);
    }
    this.partyT = (this.partyT || 0) - G.dt;
    if (this.partyT <= 0) {
      this.partyT = 0.2;
      box.innerHTML = [...coop.remotes.values()].map((r) => {
        const c = CHARACTERS[r.char];
        const f = r.dead ? 0 : Math.max(0, Math.min(1, r.hp / (r.maxHp || 1)));
        return `<div class="cp-row${r.dead ? ' dead' : ''}" style="--c:${c?.color || '#fff'}"><span class="cp-nm">${esc(r.name)}</span><span class="cp-lv">Lv ${r.lv}</span>
          <div class="cp-bar"><i style="width:${(f * 100).toFixed(0)}%"></i></div></div>`;
      }).join('');
    }
    const cam = G.camera;
    if (!cam) return;
    const w = window.innerWidth, h = window.innerHeight;
    for (const r of coop.remotes.values()) {
      if (!r.seen) continue;
      if (!r.tag) {
        r.tag = document.createElement('div');
        r.tag.className = 'coop-tag';
        r.tag.style.setProperty('--c', CHARACTERS[r.char]?.color || '#fff');
        r.tag.innerHTML = `<span>${esc(r.name)}</span><i><b></b></i>`;
        $('#ui').appendChild(r.tag);
      }
      _tagV.set(r.pos.x, r.pos.y + 3.1, r.pos.z).project(cam);
      const on = _tagV.z < 1 && Math.abs(_tagV.x) < 1.1 && Math.abs(_tagV.y) < 1.1 && G.mode !== 'menu';
      r.tag.style.display = on ? 'block' : 'none';
      if (!on) continue;
      r.tag.style.transform = `translate(${((_tagV.x * 0.5 + 0.5) * w).toFixed(0)}px, ${((-_tagV.y * 0.5 + 0.5) * h).toFixed(0)}px) translate(-50%, -100%)`;
      r.tag.querySelector('b').style.width = (r.dead ? 0 : Math.max(0, Math.min(1, r.hp / (r.maxHp || 1))) * 100).toFixed(0) + '%';
      r.tag.classList.toggle('dead', r.dead);
    }
  },

  /** Pause menu: run header, survivor card, top-impact items, weapons with their stats, all stats. */
  renderPause() {
    const p = G.player, run = G.run;
    if (!p || !run) return;
    const by = run.dmgBy || {}, kills = run.killsBy || {}, total = Math.max(1, run.dmgTotal || 0);
    const lbl = diffLabel(run.diff);
    const runKills = (G.save.stats.kills || 0) - run.kills0;
    $('#pause-run').innerHTML = [
      `<span>${esc(run.stage?.name || '')} · Stage ${run.stageNum + 1}</span>`,
      `<span>Run <b>${formatTime(run.time)}</b></span>`,
      `<span class="pz-diff" style="--c:${lbl.color}">${esc(lbl.name)}</span>`,
      `<span><b>${formatNum(runKills)}</b> kills</span>`,
      `<span><b>${formatNum(run.dps || 0)}</b> DPS</span>`,
      Coop.active ? `<span class="pz-diff" style="--c:#5fd4ff">Online co-op · ${Coop.n} players · the world keeps running</span>` : '',
    ].join('');
    const c = p.char, cid = run.charId, cos = selectedCostume(cid);
    $('#pause-hero').innerHTML = `<div class="pz-name" style="--c:${c.color}">${esc(c.name)}</div>
      <div class="pz-skin">${esc(skinTitle(cid, cos, c.name))} · Lv ${p.level}</div>
      <div class="pz-total"><b>${formatNum(run.dmgTotal || 0)}</b> damage this run</div>`;
    const card = (o) => `<div class="pz-card${o.empty ? ' empty' : ''}" style="--c:${o.color};--share:${(o.share * 100).toFixed(1)}%">
        <div class="pz-ic">${o.icon}${o.badge ? `<b>${o.badge}</b>` : ''}</div>
        <div class="pz-main">
          <div class="pz-top"><span class="pz-nm">${o.name}</span><span class="pz-tag">${o.tag}</span></div>
          ${o.empty ? '' : `<div class="pz-bar"><i></i><span>${(o.share * 100).toFixed(o.share < 0.1 ? 1 : 0)}%</span></div>`}
          <div class="pz-nums">${o.nums}</div>
          ${o.chips ? `<div class="pz-chips">${o.chips}</div>` : ''}
        </div>
      </div>`;
    const nums = (src) => (by[src]
      ? `<span><b>${formatNum(by[src])}</b> dmg</span><span><b>${formatNum(recentDps(src))}</b> DPS</span><span><b>${formatNum(kills[src] || 0)}</b> kills</span>`
      : '<span class="pz-none">no damage yet</span>');
    // items: the 4 with the most damage; items without damage (stats / utility) fill up the rest
    const dmgOf = (id) => by['i:' + id] || 0;
    const ids = p.itemOrder.slice().sort((a, b) => dmgOf(b) - dmgOf(a) || (RARITY[ITEMS[b].rarity]?.order ?? 0) - (RARITY[ITEMS[a].rarity]?.order ?? 0));
    const top = ids.slice(0, 4);
    let ih = top.map((id) => {
      const it = ITEMS[id], r = RARITY[it.rarity], src = 'i:' + id;
      return card({
        icon: it.icon, badge: p.items[id] > 1 ? '×' + p.items[id] : '', name: esc(it.name), color: r.color, tag: dmgOf(id) ? r.name : 'utility',
        share: (by[src] || 0) / total, nums: by[src] ? nums(src) : `<span class="pz-none">${it.desc}</span>`,
      });
    }).join('');
    for (let k = top.length; k < 4; k++) ih += card({ empty: true, icon: '', name: 'Empty', color: '#4a3f62', tag: '', share: 0, nums: '<span class="pz-none">open chests to find items</span>' });
    $('#pause-items').innerHTML = ih;
    // weapons: every slot, with its upgrade stats
    const pct = (v) => `${Math.round(v * 100)}%`;
    let wh = p.weaponOrder.map((id) => {
      const w = p.weapons[id], m = p.weaponMods(id), def = WEAPONS[id], src = 'w:' + id;
      const chips = [`<span>DMG <b>+${pct(m.dmg - 1)}</b></span>`];
      if (w.rate) chips.push(`<span>RATE <b>+${pct(w.rate)}</b></span>`);
      if (w.area) chips.push(`<span>SIZE <b>+${pct(w.area)}</b></span>`);
      if (w.proj) chips.push(`<span>PROJ <b>+${Math.round(w.proj * 100) / 100}</b></span>`);
      if (m.crit) chips.push(`<span>CRIT <b>+${pct(m.crit)}</b></span>`);
      return card({
        icon: def ? icon(def.icon) : c.primary.icon, badge: w.level, name: esc(def ? def.name : c.primary.name), color: id === 'primary' ? c.color : '#ffb22e',
        tag: (id === 'primary' ? 'MAIN · ' : '') + (w.level >= WEAPON_MAX ? 'MAX' : `Lv ${w.level}/${WEAPON_MAX}`),
        share: (by[src] || 0) / total, nums: nums(src), chips: chips.join(''),
      });
    }).join('');
    for (let k = p.weaponOrder.length; k < WEAPON_SLOTS; k++) wh += card({ empty: true, icon: '', name: 'Free slot', color: '#4a3f62', tag: '', share: 0, nums: '<span class="pz-none">pick a new weapon when you level up</span>' });
    $('#pause-weapons').innerHTML = wh;
    const wShare = p.weaponOrder.reduce((a, id) => a + (by['w:' + id] || 0), 0) / total;
    $('#pause-wsum').textContent = `${p.weaponOrder.length}/${WEAPON_SLOTS} slots · ${Math.round(wShare * 100)}% of your damage`;
    $('#pause-stats').innerHTML = this.statsParts().stats;
  },

  statsParts() {
    const p = G.player;
    if (!p) return { stats: '', tomes: '', weapons: '', items: '' };
    const s = p.stats;
    const pct = (v) => `${Math.round(v * 100)}%`;
    const armorRed = s.armor >= 0 ? 1 - 100 / (100 + s.armor) : 0;
    const rows = [
      ['Damage', s.damage.toFixed(1)], ['Attack speed', pct(s.attackSpeed)], ['Max HP', Math.round(s.maxHp)], ['Regen', s.regen.toFixed(1) + '/s'],
      ['Armor', `${Math.round(s.armor)} (${pct(armorRed)})`], ['Crit chance', pct(s.crit)], ['Crit damage', pct(s.critMult)], ['Move speed', s.moveSpeed.toFixed(1)],
      ['Cooldowns', pct(s.cdMult)], ['Jumps', s.jumps], ['Area', pct(s.area)], ['Luck', s.luck.toFixed(2)], ['Pickup range', s.pickup.toFixed(1) + 'm'],
      ['XP gain', pct(s.xpMult)], ['Coin gain', pct(s.coinMult)], ['Dodge', pct(s.dodge)],
      ['Projectiles', '+' + (Math.round(s.projectiles * 100) / 100)], ['Life steal', pct(s.lifesteal)], ['Shield', Math.round(s.maxShield)],
      ['Difficulty', `+${pct(chaosMult(s.difficulty || 0) - 1)}`],
    ];
    const out = { stats: '', tomes: '', weapons: '', items: '' };
    out.stats = `<h3>Stats — Level ${p.level}</h3><div class="st-grid">${rows.map(([a, b]) => `<span>${a} <b>${b}</b></span>`).join('')}</div>`;
    let html = '';
    const tids = Object.keys(p.tomes);
    html += `<h3>Tomes (${tids.length}/${TOME_SLOTS})</h3>`;
    html += tids.length ? `<div class="inv-list">${tids.map((id) => {
      const t = TOME_BY_ID[id], o = p.tomes[id];
      return `<div class="item-entry" style="--c:#7fd6ff"><div class="ic">${icon(t.icon)}</div><div><div class="nm">${t.name} <span class="lvl">Lv ${o.level}${o.level >= TOME_MAX ? ' MAX' : ''}</span></div><div class="ds">${t.fmt(o.value)}${t.note ? ` · ${t.note}` : ''}</div></div></div>`;
    }).join('')}</div>` : `<p style="color:var(--muted)">No tomes yet — pick them when you level up (max ${TOME_SLOTS} different).</p>`;
    out.tomes = html;
    html = '';
    html += `<h3>Weapons (${p.weaponOrder.length}/${WEAPON_SLOTS})</h3><div class="inv-list">${p.weaponOrder.map((id) => {
      const w = p.weapons[id], m = p.weaponMods(id);
      const def = WEAPONS[id];
      const name = def ? def.name : p.char.primary.name;
      const ic = def ? icon(def.icon) : p.char.primary.icon;
      const parts = [`+${pct(m.dmg - 1)} damage`];
      if (w.rate) parts.push(`+${pct(w.rate)} fire rate`);
      if (w.area) parts.push(`+${pct(w.area)} size`);
      if (w.proj) parts.push(`+${Math.round(w.proj * 100) / 100} projectiles`);
      if (m.crit) parts.push(`+${pct(m.crit)} crit`);
      return `<div class="item-entry" style="--c:#ffb22e"><div class="ic">${ic}</div><div><div class="nm">${name} <span class="lvl">Lv ${w.level}${w.level >= WEAPON_MAX ? ' MAX' : ''}${id === 'primary' ? ' · MAIN' : ''}</span></div><div class="ds">${def ? def.desc + '<br>' : ''}${parts.join(' · ')}</div></div></div>`;
    }).join('')}</div>`;
    out.weapons = html;
    html = '';
    if (p.itemOrder.length) {
      html += `<h3>Items (${p.itemCount})</h3><div class="inv-list">${p.itemOrder.map((id) => {
        const it = ITEMS[id];
        return `<div class="item-entry" style="--c:${RARITY[it.rarity].color}"><div class="ic">${it.icon}</div><div><div class="nm">${it.name} ×${p.items[id]}</div><div class="ds">${it.desc}</div></div></div>`;
      }).join('')}</div>`;
    } else html += `<p style="color:var(--muted)">No items yet — open chests with coins!</p>`;
    out.items = html;
    return out;
  },

  // ------------------------------------------------------------ chest roulette
  openRoulette(winnerId, kind, onDone) {
    const N = 56, WIN = 46;
    const ids = Game.rouletteFiller(kind, N);
    ids[WIN] = winnerId;
    // a little near-miss tension: sometimes park a shiny item right next to the winner
    if (Math.random() < 0.4) ids[WIN + (Math.random() < 0.5 ? 1 : -1)] = Game.rouletteFiller('large', 1)[0];
    const strip = $('#rl-strip');
    strip.innerHTML = ids.map((id, i) => {
      const it = ITEMS[id];
      return `<div class="rc" data-i="${i}" style="--c:${RARITY[it.rarity].color}"><div class="ic">${it.icon}</div><div class="nm">${esc(it.name)}</div><i class="bar"></i></div>`;
    }).join('');
    $('#rl-title').innerHTML = kind === 'large' ? `${icon(UI_ICONS.largeChest)} Large Chest` : `${icon(UI_ICONS.chest)} Chest`;
    $('#rl-result').classList.remove('show');
    $('#rl-result').innerHTML = '';
    $('#rl-hint').textContent = '';
    $('#roulette').classList.remove('hidden');
    $('#hud-prompt').classList.add('hidden');
    const card = strip.firstElementChild;
    const cardW = card.getBoundingClientRect().width;
    const step = cardW + 8;
    const winW = $('.rl-window').getBoundingClientRect().width;
    // land somewhere inside the winning card (not always dead centre)
    const inside = cardW * (0.15 + Math.random() * 0.7);
    const target = WIN * step + inside - winW / 2;
    this.rl = { winnerId, onDone, t: 0, dur: 4.6 + Math.random() * 0.8, target, step, winW, lastIdx: -1, done: false, doneT: 0, strip };
    strip.style.transform = 'translateX(0px)';
    $('#roulette').onpointerdown = () => this.skipRoulette();
  },

  skipRoulette() {
    const r = this.rl;
    if (!r) return;
    if (!r.done) r.t = Math.max(r.t, r.dur - 0.05);
    else if (r.doneT > 0.35) this.closeRoulette();
  },

  updateRoulette() {
    const r = this.rl;
    if (!r) return;
    // run on wall-clock time so the spin always takes the same real duration
    const now = performance.now();
    const dt = Math.min(1, (now - (r.last || now)) / 1000);
    r.last = now;
    // ignore the key press that opened the chest; afterwards any confirm-ish input skips
    const skip = Input.pressed.interact || Input.pressed.jump || Input.menu.confirm || Input.pressed.primary || Input.pressed.click;
    if (skip && (r.done || r.t > 0.35)) this.skipRoulette();
    if (!r.done) {
      r.t = Math.min(r.dur, r.t + dt);
      const k = r.t / r.dur;
      const ease = 1 - Math.pow(1 - k, 4); // fast start, long satisfying slowdown
      const x = r.target * ease;
      r.strip.style.transform = `translateX(${-x}px)`;
      const idx = Math.floor((x + r.winW / 2) / r.step);
      if (idx !== r.lastIdx) {
        r.lastIdx = idx;
        sfx('tick', 0.02);
      }
      if (r.t >= r.dur) {
        r.done = true;
        const it = ITEMS[r.winnerId];
        const col = RARITY[it.rarity].color;
        r.strip.querySelector('[data-i="46"]').classList.add('win');
        const res = $('#rl-result');
        res.style.setProperty('--c', col);
        res.innerHTML = `<div class="rr" style="color:${col}">${RARITY[it.rarity].name.toUpperCase()}</div><div class="nm" style="color:${col}">${it.icon} ${esc(it.name)}</div><div class="ds">${esc(it.desc)}</div>`;
        res.classList.add('show');
        sfx(it.rarity === 'legendary' ? 'legendary' : it.rarity === 'epic' ? 'achievement' : 'item');
      }
    } else {
      r.doneT += dt;
      if (r.doneT > 0.35) $('#rl-hint').textContent = Input.device === 'touch' ? 'Tap to continue' : Input.device === 'pad' ? 'Press A to continue' : 'Press E / Space / Click to continue';
      if (r.doneT > 3.2) this.closeRoulette();
    }
  },

  closeRoulette() {
    const r = this.rl;
    if (!r) return;
    this.rl = null;
    $('#roulette').classList.add('hidden');
    r.onDone();
  },

  // ------------------------------------------------------------ per-frame
  update(dt) {
    this.menuNav();
    if (G.mode === 'chest') {
      this.updateRoulette();
      return;
    }
    if (G.save.settings.showFps) {
      this.fpsAcc += dt;
      this.fpsN++;
      if (this.fpsAcc > 0.5) {
        $('#hud-fps').textContent = Math.round(this.fpsN / this.fpsAcc) + ' fps';
        this.fpsAcc = 0;
        this.fpsN = 0;
      }
    }
    if (!G.run || !G.player) return;
    if (G.mode === 'levelup') {
      if (Input.numberPressed >= 1 && Input.numberPressed <= 3) Game.chooseUpgrade(Input.numberPressed - 1);
      return;
    }
    if (G.mode === 'moai') {
      if (Input.numberPressed >= 1 && Input.numberPressed <= 4) Game.chooseMoai(Input.numberPressed - 1);
      return;
    }
    if (G.mode !== 'playing' && G.mode !== 'transition') return;
    this.updateHud(dt);
  },

  updateHud(dt) {
    const run = G.run, p = G.player, s = p.stats;
    const stg = run.stageTime || 0;
    const timerEl = $('#hud-timer');
    if (run.inShop) timerEl.textContent = '⏸ Time stands still';
    else if (run.stage.final) timerEl.textContent = formatTime(stg);
    else if (stg > STAGE_TIME) timerEl.textContent = `OVERTIME +${formatTime(stg - STAGE_TIME)}`;
    else timerEl.textContent = `${formatTime(stg)} / ${formatTime(STAGE_TIME)}`;
    timerEl.classList.toggle('ot', stg > STAGE_TIME && !run.stage.final);
    $('#hud-runtime').textContent = `Run ${formatTime(run.time)}`;
    const dv = $('#hud-devil');
    dv.classList.toggle('hidden', !run.devilMarks);
    if (run.devilMarks) dv.querySelector('b').textContent = run.devilMarks;
    const bh = $('#hud-bhop');
    const hop = p.bhop || 1;
    bh.classList.toggle('hidden', hop < 1.05);
    if (hop >= 1.05) bh.textContent = `🐇 ${Math.round(hop * 100)}% speed`;
    this.minimapT = (this.minimapT || 0) - dt;
    if (this.minimapT <= 0) {
      this.minimapT = 0.1;
      Minimap.draw();
    }
    const lbl = diffLabel(run.diff);
    const idx = DIFF_LABELS.indexOf(lbl);
    const next = DIFF_LABELS[idx + 1];
    const frac = next ? (run.diff - lbl.at) / (next.at - lbl.at) : 1;
    const fill = $('#hud-diff-fill');
    fill.style.width = (frac * 100).toFixed(1) + '%';
    fill.style.background = lbl.color;
    $('#hud-diff-label').textContent = lbl.name;
    $('#hud-coin-val').textContent = formatNum(Math.floor(run.coins));
    // kills this run (the leaderboard ranks runs by kills)
    const kills = Math.max(0, (G.save.stats.kills || 0) - (run.kills0 || 0));
    if (kills !== this.lastKills) {
      this.lastKills = kills;
      const kEl = $('#hud-kill-val');
      kEl.textContent = formatNum(kills);
      kEl.parentElement.classList.remove('bump');
      void kEl.offsetWidth;
      kEl.parentElement.classList.add('bump');
    }

    // hp
    const max = s.maxHp + s.maxShield;
    $('#hud-hp-fill').style.width = ((Math.max(0, p.hp) / max) * 100).toFixed(1) + '%';
    const sh = $('#hud-shield-fill');
    sh.style.left = ((Math.max(0, p.hp) / max) * 100).toFixed(1) + '%';
    sh.style.width = ((p.shield / max) * 100).toFixed(1) + '%';
    $('#hud-barrier-fill').style.width = ((p.barrier / s.maxHp) * 100).toFixed(1) + '%';
    $('#hud-hp-text').textContent = `${Math.ceil(Math.max(0, p.hp + p.shield))} / ${Math.ceil(max)}`;
    $('#hud-level-val').textContent = p.level;
    $('#hud-xp-fill').style.width = ((p.xp / p.xpNext) * 100).toFixed(1) + '%';

    // abilities (desktop bar + touch buttons share data-slot)
    for (let i = 0; i < 4; i++) {
      const slot = SLOTS[i];
      let frac = 0, txt = '', ready = true, chg = '';
      if (i > 0) {
        const max = p.maxCharges(i - 1);
        const cdm = p.cdMax[slot] || 1;
        if (p.charges[slot] <= 0) {
          frac = Math.max(0, p.cd[slot] / cdm);
          txt = p.cd[slot] > 0 ? (p.cd[slot] < 10 ? p.cd[slot].toFixed(1) : Math.ceil(p.cd[slot])) : '';
          ready = false;
        }
        if (max > 1) chg = p.charges[slot];
      }
      for (const el of document.querySelectorAll(`[data-slot="${slot}"]`)) {
        const cd = el.querySelector('.cd');
        if (cd) cd.style.height = (frac * 100).toFixed(0) + '%';
        const t = el.querySelector('.cdt');
        if (t) t.textContent = txt;
        const c = el.querySelector('.chg');
        if (c) c.textContent = chg;
        el.classList.toggle('ready', ready);
      }
    }

    // active power-ups (magnet / time warp) with their remaining time
    const pw = run.powers || {};
    const pkey = Object.keys(POWERUPS).map((k) => Math.ceil(pw[k] || 0)).join();
    if (pkey !== this.lastPowerKey) {
      this.lastPowerKey = pkey;
      $('#hud-buffs').innerHTML = Object.keys(POWERUPS).filter((k) => pw[k] > 0).map((k) => {
        const P = POWERUPS[k];
        return `<div class="hud-buff" style="--c:${P.css}">${icon(P.icon)}<b>${P.name}</b><span>${Math.ceil(pw[k])}s</span></div>`;
      }).join('');
      document.body.classList.toggle('slowmo', pw.slowmo > 0);
    }

    // tomes bar + weapon levels on the ability buttons
    const tkey = Object.entries(p.tomes).map(([k, o]) => k + o.level).join() + '|' + p.weaponOrder.map((id) => id + p.weapons[id].level).join();
    if (tkey !== this.lastTomeKey) {
      this.lastTomeKey = tkey;
      // weapons (gold) | tomes (blue)
      let wh = p.weaponOrder.map((id) => {
        const def = WEAPONS[id];
        const lv = p.weapons[id].level;
        return `<div class="hud-tome weapon" title="${esc(def ? def.name : p.char.primary.name)}">${def ? icon(def.icon) : p.char.primary.icon}<b>${lv >= WEAPON_MAX ? 'MAX' : lv}</b></div>`;
      }).join('');
      for (let k = p.weaponOrder.length; k < WEAPON_SLOTS; k++) wh += '<div class="hud-tome weapon empty"></div>';
      const ids = Object.keys(p.tomes);
      let th = ids.map((id) => `<div class="hud-tome" title="${esc(TOME_BY_ID[id].name)}">${icon(TOME_BY_ID[id].icon)}<b>${p.tomes[id].level}</b></div>`).join('');
      for (let k = ids.length; k < TOME_SLOTS; k++) th += '<div class="hud-tome empty"></div>';
      $('#hud-tomes').innerHTML = `<div class="ht-group">${wh}</div><div class="ht-sep"></div><div class="ht-group">${th}</div>`;
      // the main weapon's level on the primary button
      const pb = $('#hud-abilities .ab[data-slot="primary"]');
      if (pb) {
        let b = pb.querySelector('.wl');
        if (!b) {
          b = document.createElement('span');
          b.className = 'wl';
          pb.appendChild(b);
        }
        const lv = p.weapons.primary.level;
        b.textContent = lv >= WEAPON_MAX ? 'MAX' : 'Lv' + lv;
      }
    }

    // items bar
    if (p.itemCount !== this.lastItemCount) {
      this.lastItemCount = p.itemCount;
      // only the last 8 items picked up (newest first); the pause menu lists everything
      let recent = (p.recentItems || []).filter((id) => p.items[id] > 0);
      if (!recent.length) recent = p.itemOrder.slice(-8).reverse(); // e.g. a resumed run
      const newest = recent[0];
      const fresh = newest && newest !== this.lastNewest;
      this.lastNewest = newest;
      $('#hud-items').innerHTML = recent.map((id) => {
        const it = ITEMS[id];
        const n = p.items[id];
        return `<div class="hud-item${fresh && id === newest ? ' new' : ''}" style="--c:${RARITY[it.rarity].color}" title="${esc(it.name)}">${it.icon}${n > 1 ? `<b>${n}</b>` : ''}</div>`;
      }).join('');
      const more = p.itemOrder.length - recent.length;
      $('#hud-items-more').textContent = more > 0 ? `+${more} more (pause menu)` : '';
    }

    // boss
    if (this.boss) {
      const e = this.boss;
      // the fill covers pixels 4..124 of the 128px bar art
      const f = Math.max(0, Math.min(1, e.hp / e.maxHp));
      const clip = (v) => `inset(0 ${(100 - (4 + v * 120) / 1.28).toFixed(2)}% 0 0)`;
      if (this.bossTrail === undefined || this.bossTrail < f) this.bossTrail = f;
      else this.bossTrail = Math.max(f, this.bossTrail - G.dt * 0.25 * (0.3 + (this.bossTrail - f) * 6));
      const fill = $('#hud-boss-fill');
      fill.style.clipPath = clip(f);
      $('#hud-boss-trail').style.clipPath = clip(this.bossTrail);
      fill.classList.toggle('hit', this.lastBossHp !== undefined && e.hp < this.lastBossHp);
      this.lastBossHp = e.hp;
      $('#hud-boss-pct').textContent = Math.ceil(f * 100) + '%';
      if (e.dead) this.setBoss(null);
    }

    // objective + portal marker
    const P = G.world.portal;
    let obj = '';
    if (run.stage.final) obj = run.finalSpawnT > 0 ? `${icon(1226)} The Apex Sovereign descends in ${Math.ceil(run.finalSpawnT)}s…` : run.won ? `${icon(UI_ICONS.crown)} Victory!` : `${icon(1226)} Defeat the Apex Sovereign`;
    else if (P.state === 'idle') obj = `${icon(UI_ICONS.portal)} Find the portal and activate it to summon the boss`;
    else if (P.state === 'charging') obj = `${icon(1039)} Charging portal: ${Math.floor(P.charge * 100)}%${!run.bossDead ? ' · Defeat the boss' : ''}${Math.hypot(p.pos.x - P.pos.x, p.pos.z - P.pos.z) > G.world.chargeRadius ? ' · Return to the ring!' : ''}`;
    else if (P.state === 'ready') obj = `${icon(1151)} Portal ready — enter it to continue`;
    const objEl = $('#hud-objective');
    if (this.objHtml !== obj) objEl.innerHTML = this.objHtml = obj;
    this.updatePortalMarker(P, p);

    // interaction prompt
    const it = Game.interactable;
    const prompt = $('#hud-prompt');
    const key = Input.device === 'pad' ? 'X' : Input.device === 'touch' ? '✋' : 'E';
    const rv = Coop.revive;
    if (rv) {
      const pct = Math.round((rv.t / REVIVE_TIME) * 100);
      const text = `<span class="k">${key}</span>Hold to revive <b>${esc(rv.r.name)}</b>${pct > 0 ? ` <span class="rv-bar"><i style="width:${pct}%"></i></span>` : ''}`;
      if (prompt.innerHTML !== text) prompt.innerHTML = text;
      prompt.classList.remove('hidden');
    } else if (it) {
      let text = '';
      if (it.kind === 'chest') {
        const cost = Game.chestCost(it.obj);
        const can = run.coins >= cost;
        const tn = { normal: '', large: 'Large ', epic: '<span class="r-epic">Epic</span> ', legendary: '<span class="r-legendary">Legendary</span> ' }[it.obj.tier] || '';
        text = it.obj.free ? `<span class="k">${key}</span>Open ${tn}Chest — <span style="color:#ffd27a">FREE</span>` : `<span class="k">${key}</span>Open ${tn}Chest — <span class="${can ? '' : 'cant'}">${icon(UI_ICONS.coin)} ${cost}</span>`;
      } else if (it.kind === 'shopitem') {
        const o = it.obj.offer, item = ITEMS[o.id], off = run.shopOffer;
        const full = it.obj.mythic ? off.boughtMythics >= off.maxMythics : off.boughtItems >= off.maxItems;
        const can = !full && run.coins >= o.price;
        const left = it.obj.mythic ? `${off.maxMythics - off.boughtMythics} Mythic left` : `${off.maxItems - off.boughtItems} left`;
        text = `<span class="k">${key}</span>Buy <b style="color:${RARITY[item.rarity].color}">${esc(item.name)}</b> — <span class="${can ? '' : 'cant'}">${icon(UI_ICONS.coin)} ${o.price.toLocaleString('en-US')}</span> <span class="cant" style="color:#9aa0b4">(${full ? 'limit reached' : left})</span>`;
      } else if (it.kind === 'portal') {
        const n = run.bossCount || 1;
        text = it.obj.state === 'idle' ? `<span class="k">${key}</span>Activate portal <span class="cant">(summons ${n > 1 ? n + ' bosses' : 'the boss'}!)</span>` : `<span class="k">${key}</span>Enter portal`;
      } else {
        const T = {
          heal: 'Shrine of Healing — restore 50% HP',
          redportal: G.world.portal.state === 'ready' ? "Red Portal — visit the Red Market on the way (uses a Devil's Trademark)" : 'Red Portal — sealed until the stage portal is charged',
          shop: 'Red Market — trade with the merchant',
          pillar: it.obj?.state === 'charging' ? `Pillar — charging ${Math.round((it.obj.charge || 0) * 100)}% (stay in the ring)` : (it.obj?.golden ? 'GOLDEN Pillar — charge it for a LEGENDARY upgrade' : 'Pillar of Ascension — charge it for a free tome / weapon upgrade'), combat: 'Shrine of Combat — summon challengers for loot',
          boss: `Shrine of the Mountain — ${Math.min(8, (run.bossCount || 1) * 2)}x portal bosses (more loot)`, moai: 'Moai — choose a gift',
          magnet: 'Magnet Statue — pull every coin and XP orb to you for 20s',
        };
        text = `<span class="k">${key}</span>${T[it.kind] || it.kind}`;
      }
      if (prompt.innerHTML !== text) prompt.innerHTML = text;
      prompt.classList.remove('hidden');
    } else prompt.classList.add('hidden');
    $('#tb-interact').classList.toggle('hidden', !it && !rv);

    $('#crosshair').classList.toggle('target', !!p.aim.target);

    // hurt vignette (recent damage + low hp)
    this.hurtLevel = Math.max(0, (this.hurtLevel || 0) - dt * 2);
    const low = p.hp / s.maxHp < 0.3 ? 0.35 + Math.sin(G.realTime * 6) * 0.1 : 0;
    $('#hurt-vignette').style.opacity = Math.min(1, Math.max(this.hurtLevel, low)).toFixed(2);

    // inventory / stats overlay
    if (Input.pressed.inventory && Input.device === 'touch') this.invToggle = !this.invToggle;
    const showStats = Input.held.inventory && Input.device !== 'touch' ? true : this.invToggle;
    const st = $('#hud-stats');
    if (showStats) {
      this.statsT = (this.statsT || 0) - dt;
      if (st.classList.contains('hidden') || this.statsT <= 0) {
        st.innerHTML = this.statsHtml();
        this.statsT = 0.5;
      }
      st.classList.remove('hidden');
    } else st.classList.add('hidden');
  },

  updatePortalMarker(P, p) {
    const m = $('#portal-marker');
    if (P.state === 'none') {
      m.classList.add('hidden');
      return;
    }
    if (P.state === 'charging' && Math.hypot(p.pos.x - P.pos.x, p.pos.z - P.pos.z) < G.world.chargeRadius) {
      m.classList.add('hidden');
      return;
    }
    _v.set(P.pos.x, P.pos.y + 6, P.pos.z).project(G.camera);
    const w = window.innerWidth, h = window.innerHeight;
    let x = (_v.x * 0.5 + 0.5) * w, y = (-_v.y * 0.5 + 0.5) * h;
    const behind = _v.z > 1;
    if (behind) {
      x = w - x;
      y = h - 40;
    }
    const pad = 40;
    x = Math.max(pad, Math.min(w - pad, x));
    y = Math.max(pad + 60, Math.min(h - pad - 60, y));
    // keep clear of the on-screen buttons on touch devices
    if (G.isTouch && x > w - 280 && y > h - 300) y = h - 300;
    m.style.left = x + 'px';
    m.style.top = y + 'px';
    m.querySelector('span').textContent = Math.round(p.pos.distanceTo(P.pos)) + 'm';
    m.classList.remove('hidden');
  },

  // ------------------------------------------------------------ controller menu navigation
  menuNav() {
    const nav = Input.menu;
    if (!(nav.up || nav.down || nav.left || nav.right || nav.confirm || nav.back)) return;
    if (G.mode === 'playing' || G.mode === 'transition') return;
    if (this.nameOpen) {
      if (nav.confirm) $('#name-form').requestSubmit();
      return;
    }
    const scr = $('#screen-' + this.screen);
    if (!scr || scr.classList.contains('hidden')) return;
    if (this.screen === 'select') {
      if (nav.left) return this.cycleChar(-1);
      if (nav.right) return this.cycleChar(1);
      if (nav.up) return this.cycleCostume(1);
      if (nav.down) return this.cycleCostume(-1);
      if (nav.confirm) return this.startRun();
      if (nav.back) return this.showScreen('title');
      return;
    }
    if (nav.back) {
      if (this.screen === 'pause') return Game.resume();
      const b = scr.querySelector('[data-back]');
      if (b) {
        b.click();
        return;
      }
    }
    const els = Array.from(scr.querySelectorAll('button:not([disabled]), [data-nav]')).filter((e) => e.offsetParent !== null);
    if (!els.length) return;
    if (!this.focusEl || !els.includes(this.focusEl)) {
      this.setFocus(els[0]);
      if (!nav.confirm) return;
    }
    if (nav.confirm) {
      const f = this.focusEl;
      if (f.tagName === 'SELECT') {
        f.selectedIndex = (f.selectedIndex + 1) % f.options.length;
        f.dispatchEvent(new Event('change'));
      } else f.click();
      return;
    }
    const f = this.focusEl;
    if ((nav.left || nav.right) && f.type === 'range') {
      const st = parseFloat(f.step) || 0.1;
      f.value = parseFloat(f.value) + (nav.right ? st * 2 : -st * 2);
      f.dispatchEvent(new Event('input'));
      return;
    }
    const r0 = f.getBoundingClientRect();
    const cx = r0.left + r0.width / 2, cy = r0.top + r0.height / 2;
    const dir = nav.up ? [0, -1] : nav.down ? [0, 1] : nav.left ? [-1, 0] : [1, 0];
    let best = null, bestScore = Infinity;
    for (const e of els) {
      if (e === f) continue;
      const r = e.getBoundingClientRect();
      const dx = r.left + r.width / 2 - cx, dy = r.top + r.height / 2 - cy;
      const along = dx * dir[0] + dy * dir[1];
      if (along <= 4) continue;
      const perp = Math.abs(dx * dir[1] - dy * dir[0]);
      const score = along + perp * 2.5;
      if (score < bestScore) {
        bestScore = score;
        best = e;
      }
    }
    if (best) this.setFocus(best);
  },
  setFocus(el) {
    if (this.focusEl) this.focusEl.classList.remove('focus');
    this.focusEl = el;
    el.classList.add('focus');
    el.scrollIntoView?.({ block: 'nearest' });
    sfx('ui');
    if (el.dataset.char) this.selectChar(el.dataset.char);
  },
};
