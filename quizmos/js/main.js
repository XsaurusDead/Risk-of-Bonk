// Quizmos – screens, HUD, quiz overlay and the bridge between the Session (rules + network) and the 3D view.
import { generatedCategories } from './quizgen.js';
import { SpaceView } from './scene.js';
import { Session } from './session.js';
import { Rooms, Net } from './net.js';
import { getBoard, BOARD_COUNT } from './boards.js';
import { ITEMS, CHARACTERS, SLOT_COLORS, BOT_LEVELS, coinText } from './data.js';
import { rankOf, ranking } from './engine.js';
import { sfx, getVolumes, setVolumes, setMusic } from './audio.js';
import { playWheel, playSlot } from './casino.js';

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const SPEED = +(new URLSearchParams(location.search).get('speed') || 1);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms / SPEED));

// ---------------------------------------------------------------- settings
const prefs = {
  name: localStorage.getItem('qz.name') || 'Kosmonaut' + Math.floor(Math.random() * 90 + 10),
  char: +(localStorage.getItem('qz.char') ?? Math.floor(Math.random() * 4)) % CHARACTERS.length,
};
const savePrefs = () => {
  localStorage.setItem('qz.name', prefs.name);
  localStorage.setItem('qz.char', String(prefs.char));
};
Session.me = { name: prefs.name, char: prefs.char };

// ---------------------------------------------------------------- 3D + data
const view = new SpaceView($('#view'), $('#tags'));
window.__view = view;
window.__session = Session;
const [db] = await Promise.all([
  fetch('assets/data/questions.json').then((r) => r.json()).then((d) => d.categories),
  view.load((k) => ($('#load-bar').style.width = Math.round(k * 100) + '%')),
]);
db.push(...generatedCategories());
// questions this device already saw (as host) come last, so the quiz stays fresh game after game
const seenKey = 'qz.seen';
db.seen = new Set(JSON.parse(localStorage.getItem(seenKey) || '[]'));
let seenSave = 0;
db.onAsk = (key) => {
  db.seen.delete(key);
  db.seen.add(key);
  clearTimeout(seenSave);
  seenSave = setTimeout(() => {
    const keep = [...db.seen].slice(-6000);
    try {
      localStorage.setItem(seenKey, JSON.stringify(keep));
    } catch {}
  }, 500);
};
Session.db = db;

// ---------------------------------------------------------------- screens
let screen = 'title';
const backTo = { rooms: 'title', rules: 'title', settings: 'title', lobby: 'rooms' };
let returnTo = null; // rules/settings opened from the in-game menu
function show(name) {
  screen = name;
  if (['title', 'rooms', 'lobby', 'rules', 'settings'].includes(name) && !Session.game) setMusic('menu');
  if (name === 'over') setMusic('finale');
  for (const el of $$('.screen')) el.classList.toggle('hidden', el.id !== 's-' + name);
  $('#hud').classList.toggle('hidden', !(Session.game && (name === 'game' || name === 'menu')));
  if (name === 'title') previewTitle();
  if (name === 'rooms') openRooms();
}
$$('[data-back]').forEach((b) =>
  b.addEventListener('click', () => {
    sfx('click');
    if (returnTo) {
      const r = returnTo;
      returnTo = null;
      return show(r);
    }
    show(backTo[screen] || 'title');
  }),
);

function toast(text, ms = 2800) {
  const el = document.createElement('div');
  el.className = 'toast';
  el.textContent = text;
  $('#toasts').appendChild(el);
  while ($('#toasts').children.length > 4) $('#toasts').firstChild.remove();
  setTimeout(() => el.remove(), ms);
}
Session.on('toast', (t) => toast(t));

// ---------------------------------------------------------------- title
function previewPlayers(seats, board) {
  const b = getBoard(board);
  view.setPlayers(seats.map((s, k) => ({ i: k, char: s.char ?? k, slot: s.slot ?? k, name: s.name, space: b.start })).filter((p) => p.name));
}
function previewTitle() {
  const forced = new URLSearchParams(location.search).get('board');
  const board = previewTitle.board ?? (previewTitle.board = forced != null ? +forced % BOARD_COUNT : Math.floor(Math.random() * BOARD_COUNT));
  view.setBoard(board, null, {}, -1);
  previewPlayers(
    [
      { name: prefs.name, char: prefs.char },
      { name: 'Nova', char: (prefs.char + 1) % 4 },
      { name: 'Zorg', char: (prefs.char + 2) % 4 },
      { name: 'Bit-7', char: (prefs.char + 3) % 4 },
    ],
    board,
  );
  view.setCamera({ mode: 'title' });
}
$('#in-name').value = prefs.name;
const charLabel = () => `${CHARACTERS[prefs.char].name}`;
$('#ch-name').textContent = charLabel();
const syncName = () => {
  prefs.name = $('#in-name').value.trim().slice(0, 16) || 'Kosmonaut';
  $('#in-name').value = prefs.name;
  savePrefs();
  Session.setMe(prefs.name, prefs.char);
};
$('#in-name').addEventListener('change', syncName);
const stepChar = (d) => {
  sfx('click');
  prefs.char = (prefs.char + d + CHARACTERS.length) % CHARACTERS.length;
  $('#ch-name').textContent = charLabel();
  savePrefs();
  Session.setMe(prefs.name, prefs.char);
  if (screen === 'title') previewTitle();
};
$('#ch-prev').onclick = () => stepChar(-1);
$('#ch-next').onclick = () => stepChar(1);
$('#b-solo').onclick = () => {
  sfx('click');
  syncName();
  Session.startOffline({ board: previewTitle.board ?? 0 });
  show('lobby');
};
$('#b-online').onclick = () => {
  sfx('click');
  syncName();
  show('rooms');
};
$('#b-rules').onclick = () => {
  sfx('click');
  show('rules');
};
$('#b-settings').onclick = () => {
  sfx('click');
  show('settings');
};
$('#rules-items').innerHTML = Object.values(ITEMS)
  .map((it) => `<li><span>${it.icon}</span><span><b>${esc(it.name)}</b> (${it.price}) – ${esc(it.desc)}</span></li>`)
  .join('');

// settings
{
  const v = getVolumes();
  $('#vol-sfx').value = v.sfx;
  $('#vol-music').value = v.music;
  $('#quality').value = view.quality;
  const upd = () => setVolumes(+$('#vol-sfx').value, +$('#vol-music').value);
  $('#vol-sfx').oninput = upd;
  $('#vol-music').oninput = upd;
  $('#quality').onchange = () => view.setQuality($('#quality').value);
}

// ---------------------------------------------------------------- online: rooms
let roomsOff = null;
function openRooms() {
  Rooms.open();
  roomsOff?.();
  roomsOff = Rooms.onChange(renderRooms);
  renderRooms();
}
function renderRooms() {
  const st = { connecting: '(verbinde …)', on: '', error: '(keine Verbindung)', off: '' }[Rooms.status] || '';
  $('#dir-status').textContent = st;
  const list = Rooms.list();
  $('#room-list').innerHTML = list.length
    ? list
        .map(
          (r) => `<div class="room ${r.started ? 'started' : ''}" data-code="${esc(r.code)}" data-locked="${r.locked ? 1 : 0}">
        <span>${r.locked ? '🔒' : '🚀'}</span><span class="nm"><b>${esc(r.name)}</b><span>Host: ${esc(r.host)} · ${r.n}/${r.max} Spieler${r.bots ? ` · ${r.bots} Bots` : ''}${r.started ? ' · läuft' : ''}</span></span></div>`,
        )
        .join('')
    : '<p class="muted">Noch keine offenen Lobbys. Starte selbst eine!</p>';
  for (const el of $$('#room-list .room')) {
    el.onclick = () => {
      if (el.classList.contains('started')) return;
      $('#in-code').value = el.dataset.code;
      if (el.dataset.locked === '1') {
        $('#in-joinpw').focus();
        $('#rooms-msg').textContent = 'Passwort eingeben, dann „Beitreten“.';
      } else joinRoom(el.dataset.code, '');
    };
  }
}
async function joinRoom(code, pw) {
  sfx('click');
  syncName();
  $('#rooms-msg').textContent = 'Verbinde …';
  const err = await Session.join(code, pw);
  $('#rooms-msg').textContent = err || '';
  if (!err && !Session.game) show('lobby');
}
$('#b-join-code').onclick = () => joinRoom($('#in-code').value, $('#in-joinpw').value);
$('#b-create').onclick = async () => {
  sfx('click');
  syncName();
  $('#rooms-msg').textContent = 'Erstelle Lobby …';
  try {
    await Session.host($('#in-room').value.trim(), $('#in-pw').value, { board: previewTitle.board ?? 0 });
    $('#rooms-msg').textContent = '';
    show('lobby');
  } catch (e) {
    $('#rooms-msg').textContent = 'Keine Verbindung zum Server.';
  }
};

// ---------------------------------------------------------------- lobby
Session.on('lobby', (L) => {
  if (uiState && !L.started) endGameUi();
  if (screen !== 'lobby' && !uiState && !['rules', 'settings'].includes(screen)) show('lobby');
  renderLobby(L);
});
function renderLobby(L) {
  if (!L) return;
  const host = Session.isHost;
  $('#lobby-name').textContent = L.name;
  $('#lobby-online').classList.toggle('hidden', !L.code);
  $('#lobby-code').textContent = L.code || '';
  $('#lobby-lock').textContent = L.ph ? '🔒 mit Passwort' : '';
  $('#seats').innerHTML = L.seats
    .map((s, i) => {
      const c = SLOT_COLORS[i];
      const me = s.kind === 'human' && s.id === Net.id;
      let who = '', what = '';
      if (s.kind === 'human') (who = esc(s.name) + (me ? ' (Du)' : '')), (what = CHARACTERS[s.char ?? 0].name + (s.id === Session.hostId ? ' · Host' : '') + (me ? ' · tippen: Figur' : ''));
      else if (s.kind === 'bot') (who = '🤖 ' + esc(s.name)), (what = CHARACTERS[s.char ?? 0].name + ' · Bot');
      else if (s.kind === 'open') (who = 'Freier Platz'), (what = host ? (Session.online ? 'tippen: Bot' : 'tippen: Bot') : 'tippen zum Hinsetzen');
      else (who = 'Geschlossen'), (what = host ? 'tippen: öffnen' : '');
      const dot = s.kind === 'human' || s.kind === 'bot' ? `style="background-image:url(assets/ui/avatar_${CHARACTERS[s.char ?? 0].id}.png)"` : '';
      return `<div class="seat ${s.kind} ${me ? 'me' : ''}" style="--c:${c}" data-i="${i}"><div class="dot" ${dot}></div><div class="who">${who}</div><div class="what">${what}</div></div>`;
    })
    .join('');
  for (const el of $$('#seats .seat')) {
    el.onclick = () => {
      const i = +el.dataset.i;
      const s = L.seats[i];
      sfx('click');
      if (s.kind === 'human' && s.id === Net.id) stepChar(1); // your own seat: next figure
      else if (s.kind === 'open' && !host) Session.pickSeat(i);
      else if (host && s.kind !== 'human') Session.cycleSeat(i);
      else if (s.kind === 'open') Session.pickSeat(i);
    };
  }
  const o = L.opts;
  const b = getBoard(o.board);
  const opt = (k, label, value, dec, inc) =>
    `<div class="opt"><div class="lbl">${label}</div><div class="ctl">${host ? `<button class="btn small" data-k="${k}" data-d="-1">◀</button>` : ''}<span class="val">${esc(value)}</span>${host ? `<button class="btn small" data-k="${k}" data-d="1">▶</button>` : ''}</div></div>`;
  $('#lobby-opts').innerHTML =
    opt('board', 'Spielbrett', b.name) + opt('rounds', 'Runden', o.rounds) + opt('botLevel', 'Bot-Stärke', BOT_LEVELS[o.botLevel].name);
  for (const el of $$('#lobby-opts button')) {
    el.onclick = () => {
      sfx('click');
      const d = +el.dataset.d;
      const k = el.dataset.k;
      if (k === 'board') Session.setOpt('board', (o.board + d + BOARD_COUNT) % BOARD_COUNT);
      if (k === 'rounds') Session.setOpt('rounds', Math.max(5, Math.min(30, o.rounds + d)));
      if (k === 'botLevel') Session.setOpt('botLevel', Math.max(0, Math.min(2, o.botLevel + d)));
    };
  }
  $('#board-desc').textContent = `${b.desc} Brett-Ereignis „${b.event}“: ${b.eventDesc}`;
  $('#b-start').classList.toggle('hidden', !host);
  $('#b-start').disabled = !Session.canStart();
  $('#lobby-msg').textContent = host ? (Session.canStart() ? '' : 'Mindestens 2 Teilnehmer (Bots zählen mit).') : 'Der Host wählt Brett und Regeln und startet das Spiel.';
  // 3D preview: the chosen board with everyone on the start
  view.setBoard(o.board, null, {}, -1);
  previewPlayers(L.seats.map((s, k) => (s.kind === 'human' || s.kind === 'bot' ? { ...s, slot: k } : {})), o.board);
  view.setCamera({ mode: 'title' });
}
$('#b-start').onclick = () => {
  sfx('click');
  Session.start();
};
$('#b-leave-lobby').onclick = () => {
  sfx('click');
  const online = Session.online;
  Session.leave();
  show(online ? 'rooms' : 'title');
};
$('#b-copy').onclick = async () => {
  const url = location.origin + location.pathname + '?room=' + Session.lobby?.code;
  try {
    await navigator.clipboard.writeText(url);
    toast('Einladungslink kopiert!');
  } catch (_) {
    toast(url, 6000);
  }
};
Session.on('leftRoom', (d) => {
  endGameUi();
  toast(d.reason || 'Raum verlassen.');
  show('title');
});

// ---------------------------------------------------------------- the game: event queue
let uiState = null; // the last state shown
const queue = [];
let pumping = false;
const idleWaiters = [];
Session.whenIdle = () => (pumping || queue.length ? new Promise((r) => idleWaiters.push(r)) : Promise.resolve());

Session.on('start', ({ s }) => {
  queue.length = 0;
  uiState = null;
  shownPrompt = -1;
  lastLog = [];
  $('#log').innerHTML = '';
  view.setBoard(s.board, s.types, s.traps, s.golden);
  view.setPlayers(s.players.map((p) => ({ i: p.i, char: p.char, slot: p.slot, name: p.name, space: p.space })));
  view.mapView = false;
  show('game');
  applyState(s, 0);
});
Session.on('ev', (d) => {
  queue.push(d);
  pump();
});

async function pump() {
  if (pumping) return;
  pumping = true;
  while (queue.length) {
    const { e, s, tl } = queue.shift();
    const hurry = queue.length > 3; // a slow tab catches up without animations
    for (const ev of e || []) await playEffect(ev, s, hurry);
    applyState(s, tl);
  }
  pumping = false;
  idleWaiters.splice(0).forEach((r) => r());
}

const myIndex = (s) => {
  const p = s?.players.find((x) => x.kind === 'human' && x.id === Net.id);
  return p ? p.i : -1;
};

async function playEffect(ev, s, hurry) {
  const fig = view.figures[ev.p];
  switch (ev.t) {
    case 'say':
      if (ev.dur > 0) banner(ev.title, ev.text, ev.color, ev.dur);
      log(ev.title ? `${ev.title}${ev.text ? ' – ' + ev.text.replace(/\n/g, ' ') : ''}` : ev.text, ev.color);
      break;
    case 'sfx':
      sfx(ev.s);
      break;
    case 'pop':
      view.popup(ev.p, ev.text, ev.color);
      break;
    case 'step':
      if (!fig) break;
      if (ev.p === myIndex(s)) view.setCamera({ mode: 'ego', fig: ev.p });
      if (hurry) {
        fig.space = ev.to;
        fig.snap();
      } else await fig.step(ev.to, ev.ms);
      break;
    case 'tele':
      if (!fig) break;
      if (hurry) {
        fig.space = ev.to;
        fig.snap();
      } else await fig.teleport(ev.to);
      break;
    case 'cheer':
      fig?.cheer();
      break;
    case 'roll':
      fig?.setDice('spin');
      break;
    case 'rolled':
      fig?.setDice(ev.total);
      break;
    case 'golden':
      view.setGolden(ev.to, !hurry);
      break;
    case 'quake':
      view.quake();
      break;
    case 'traps':
      view.setTraps(s.traps);
      break;
    case 'switches':
      view.setSwitches(s.switches, true);
      break;
    case 'wheel':
      if (!hurry) await playWheel(ev, s);
      break;
    case 'slot':
      view.spinGacha(s.players[ev.p]?.space, 2.6);
      if (!hurry) await playSlot(ev, s);
      break;
  }
}

// ---------------------------------------------------------------- applying a state
let shownPrompt = -1;
let quizKey = '';
let qDeadline = 0;
let qPhaseStart = 0;
let lastPhase = '';
let overTimer = 0;

function applyState(s, tl) {
  const prev = uiState;
  uiState = s;
  const me = myIndex(s);
  if (s.phase !== lastPhase) {
    qPhaseStart = performance.now();
    lastPhase = s.phase;
  }
  view.setTypes(s.types);
  view.setTraps(s.traps);
  view.setSwitches(s.switches);
  if (view.golden && view.golden.space !== s.golden) view.setGolden(s.golden, !!prev);
  // figures that are somewhere else than the state says (resync, rejoin)
  for (const p of s.players) {
    const f = view.figures[p.i];
    if (!f) continue;
    if (f.space !== p.space && !f.walk && !f.tele) {
      f.space = p.space;
      f.snap();
    }
    const name = p.name + (p.kind === 'bot' && p.was ? ' (Bot)' : '');
    if (f.tag.textContent !== name) f.setName(name);
  }
  // dice above the active figure
  view.figures.forEach((f, i) => {
    if (!f) return;
    if (i !== s.active || !s.dice) return f.setDice(null);
    if (s.phase === 'roll') f.setDice(s.dice.shown ? s.dice.total : 'spin');
    else if (s.steps > 0 && (s.phase === 'move' || (s.phase === 'prompt' && s.prompt?.kind !== 'turn'))) f.setDice(s.steps);
    else f.setDice(null);
  });
  // music: the world's track, the quiz track during quizzes, the fanfare at the end
  const quizPhase = ['quizintro', 'question', 'reveal', 'results'].includes(s.phase);
  setMusic(s.phase === 'over' ? 'finale' : quizPhase ? 'quiz' : getBoard(s.board).theme);
  // camera
  let cam = { mode: 'orbit' };
  if (quizPhase) cam = { mode: 'quiz' };
  else if (s.phase === 'over') cam = s.focus >= 0 ? { mode: 'focus', space: s.focus } : { mode: 'title' };
  else if (s.focus >= 0) cam = { mode: 'focus', space: s.focus };
  else if (s.phase === 'intro') cam = { mode: 'title' };
  else if (s.active >= 0) {
    const walkView = s.phase === 'move' || (s.phase === 'prompt' && ['path', 'shop', 'planet'].includes(s.prompt?.kind));
    if (s.active === me && walkView) cam = { mode: 'ego', fig: me, lookDown: s.prompt?.kind === 'path', lookAtGolden: s.prompt?.kind === 'planet' };
    else cam = { mode: 'chase', fig: s.active };
  }
  view.setCamera(cam);
  // path arrows
  if (s.phase === 'prompt' && s.prompt?.kind === 'path') {
    if (shownPrompt !== s.prompt.serial) view.setPathChoices(s.prompt.choices, SLOT_COLORS[s.players[s.prompt.p].slot % 4]);
  } else if (view.arrows?.length) view.setPathChoices(null);

  renderCards(s);
  renderRound(s);
  renderPrompt(s, me);
  renderStatus(s, me);
  renderQuiz(s, me, tl);
  if (s.phase === 'over') {
    clearTimeout(overTimer);
    overTimer = setTimeout(() => uiState?.phase === 'over' && showOver(uiState), 2600 / SPEED);
  }
}

const avatar = (char) => `<span class="av"><img src="assets/ui/avatar_${CHARACTERS[(char ?? 0) % CHARACTERS.length].id}.png" alt="" draggable="false" /></span>`;
const CAT_ICONS = {
  sternenkunde: '🔭', planet_erde: '🌍', tierisch_verrueckt: '🦒', zeitreise: '⏳', laborkittel: '🧪', koerperwelten: '🫀', galaktische_kueche: '🍜',
  erfinderwerkstatt: '💡', sprachgewirr: '💬', sportarena: '🏆', mythen_legenden: '🐉', zahlenzauber: '🔢', pixel_joystick: '🎮', kinogalaxie: '🎬',
  ohrwurm: '🎵', kurioses: '🤯', weltreise: '✈️', vokabel_vulkan: '🌋', buecher_bilder: '🖼️', abkuerzungen: '🔤', rechenrakete: '🚀', zahlenraetsel: '🧩', uhr_kalender: '🕰️',
  technik: '💻', wirtschaft: '💶', politik: '🏛️', philosophie: '🧠', religionen: '🕌', medizin: '🩺', umwelt: '🌱', architektur: '🏗️', serien: '📺',
  comics: '🦸', fahrzeuge: '🚗', deutsch: '📝', redewendungen: '🗣️', zitate: '💬', flaggen: '🚩', antike: '🏺', zwanzigstes: '📰', physik_chemie: '⚗️',
  ozeane_wetter: '🌊', instrumente: '🎻', zeitstrahl: '📅', vergleich: '⚖️', logik: '🔍',
};

function renderCards(s) {
  const order = s.order.map((i) => s.players[i]);
  $('#cards').innerHTML = order
    .map((p) => {
      const items = p.items.map((it) => `<span title="${esc(ITEMS[it].name)}: ${esc(ITEMS[it].desc)}">${ITEMS[it].icon}</span>`).join('');
      const tag = p.i === s.active ? 'AM ZUG' : p.skip ? 'SETZT AUS' : p.kind === 'bot' ? 'BOT' : '';
      const rk = rankOf(s, p.i);
      return `<div class="pcard ${p.i === s.active ? 'active' : ''}" style="--c:${SLOT_COLORS[p.slot % 4]}">
        ${avatar(p.char)}<span class="tag2 ${tag === 'BOT' ? 'bot' : ''}">${tag}</span>
        <div class="top"><span class="nm">${esc(p.name)}${p.i === myIndex(s) ? ' (Du)' : ''}</span><span class="rk r${rk}">${rk}.</span></div>
        <div class="stats"><span><i class="coin"></i>${p.coins}</span><span><i class="planet"></i>${p.planets}</span></div>
        ${items ? `<div class="items">${items}</div>` : ''}</div>`;
    })
    .join('');
}

function renderRound(s) {
  const b = getBoard(s.board);
  $('#round').innerHTML = `<b>${s.round ? `Runde ${s.round} / ${s.rounds}` : 'Los geht’s!'}</b>
    ${s.final ? '<span class="final">ENDSPURT – Felder zählen doppelt!</span><br>' : ''}
    <span>🪐 Goldener Planet: ${s.price} Münzen<br>${esc(b.name)}${view.mapView ? ' · Karte' : ''}</span>`;
}

function renderPrompt(s, me) {
  const pr = s.phase === 'prompt' ? s.prompt : null;
  $('#prompt').classList.toggle('hidden', !pr);
  if (!pr) {
    shownPrompt = -1;
    return;
  }
  if (shownPrompt === pr.serial) return;
  shownPrompt = pr.serial;
  const decider = s.players[pr.p];
  const mine = pr.p === me;
  $('#prompt').style.setProperty('--pc', SLOT_COLORS[decider.slot % 4]);
  $('#prompt-title').textContent = mine && pr.kind === 'turn' ? 'Du bist am Zug!' : pr.title;
  $('#prompt-text').textContent = mine ? pr.text : `${decider.name} entscheidet …`;
  if (mine && pr.kind === 'turn') sfx('event', 0.5);
  $('#choices').innerHTML = mine
    ? pr.choices
        .map((c, k) => {
          const key = k < 9 ? k + 1 : k === 9 ? 0 : '';
          return `<button class="choice ${pr.kind === 'number' ? 'number' : ''}" style="--cc:${c.color}" data-k="${k}" ${c.on ? '' : 'disabled'}>
          <span class="key">${key}</span>${esc(c.label)}${c.detail && pr.kind !== 'number' ? `<small>${esc(c.detail)}</small>` : ''}</button>`;
        })
        .join('')
    : '';
  for (const el of $$('#choices .choice')) el.onclick = () => choose(+el.dataset.k);
}

function choose(k) {
  const s = uiState;
  if (!s || s.phase !== 'prompt' || s.prompt.p !== myIndex(s)) return;
  const c = s.prompt.choices[k];
  if (!c || !c.on) return;
  sfx('click');
  Session.act({ a: 'choose', serial: s.prompt.serial, i: k });
  $('#choices').innerHTML = '';
}

function renderStatus(s, me) {
  let text = '';
  const a = s.players[s.active];
  if (a && s.phase === 'roll') {
    text = !s.dice?.shown ? (s.active === me ? 'Du würfelst …' : `${a.name} würfelt …`) : `${s.active === me ? 'Du würfelst' : a.name + ' würfelt'} ${s.dice.text}!`;
  } else if (a && s.phase === 'move') text = s.active === me ? `Noch ${s.steps} ${s.steps === 1 ? 'Schritt' : 'Schritte'}` : `${a.name} fliegt · noch ${s.steps}`;
  $('#status').classList.toggle('hidden', !text);
  $('#status').textContent = text;
  if (a) $('#status').style.color = SLOT_COLORS[a.slot % 4];
}

// ---------------------------------------------------------------- banner & log
let bannerQueue = [];
let bannerBusy = false;
function banner(title, text, color, dur) {
  bannerQueue.push({ title, text, color, dur });
  if (bannerQueue.length > 3) bannerQueue.shift();
  runBanner();
}
async function runBanner() {
  if (bannerBusy) return;
  bannerBusy = true;
  while (bannerQueue.length) {
    const b = bannerQueue.shift();
    const el = $('#banner');
    $('#banner-title').textContent = b.title;
    $('#banner-title').classList.toggle('hidden', !b.title);
    $('#banner-text').textContent = b.text;
    el.style.setProperty('--bc', b.color);
    el.classList.remove('hidden');
    el.style.animation = 'none';
    void el.offsetWidth;
    el.style.animation = '';
    await sleep(bannerQueue.length ? Math.min(b.dur, 1500) : b.dur);
    el.classList.add('hidden');
  }
  bannerBusy = false;
}
let lastLog = [];
function log(text, color) {
  if (!text) return;
  const el = document.createElement('div');
  el.textContent = text;
  el.style.color = color;
  $('#log').appendChild(el);
  while ($('#log').children.length > 6) $('#log').firstChild.remove();
  setTimeout(() => (el.style.opacity = '0'), 14000);
  setTimeout(() => el.remove(), 15500);
}

// ---------------------------------------------------------------- quiz
function renderQuiz(s, me, tl) {
  const phases = ['quizintro', 'question', 'reveal', 'results'];
  const on = phases.includes(s.phase) && !!s.quiz;
  $('#quiz').classList.toggle('hidden', !on);
  if (!on) return;
  const q = s.quiz;
  const parts = q.parts.map((i) => s.players[i]);
  const myQ = me >= 0 ? s.players[me].q : null;
  const inQuiz = !!myQ?.in;
  let modeTitle = '';
  if (q.mode === 'duel') modeTitle = `QUIZ-DUELL: ${parts[0]?.name} gegen ${parts[1]?.name}`;
  if (q.mode === 'blitz') modeTitle = `QUIZ-BLITZ für ${parts[0]?.name}`;
  $('#q-head').style.setProperty('--qc', q.color + 'cc');
  if (s.phase !== 'quizintro') {
    $('#q-cat').textContent = q.name;
    $('#q-tag').textContent = modeTitle || q.tagline;
  }
  // timer
  const key = `${q.num}|${s.phase}`;
  if (s.phase === 'question') {
    if (quizKey !== key) qDeadline = performance.now() + (tl || q.dur);
    else if (tl) qDeadline = performance.now() + tl;
  }
  quizKey = key;
  $('#q-progress').classList.toggle('hidden', s.phase === 'results');
  $('#q-icon').textContent = s.phase === 'quizintro' ? '🎲' : CAT_ICONS[Session.db[q.cat]?.id] || '❓';
  const dots = q.count > 1 && s.phase !== 'quizintro' ? Array.from({ length: q.count }, (_, k) => `<i class="dot ${k + 1 < q.num ? 'done' : k + 1 === q.num ? 'now' : ''}"></i>`).join('') : '';
  if ($('#q-dots').innerHTML !== dots) $('#q-dots').innerHTML = dots;
  $('#q-num').textContent = s.phase === 'quizintro' ? 'Gleich geht’s los …' : q.count > 1 ? `Frage ${q.num} von ${q.count}` : q.mode === 'duel' ? 'Duell-Frage' : 'Bonusfrage';
  $('#q-question').classList.toggle('hidden', s.phase === 'results');
  $('#q-question').textContent =
    s.phase === 'quizintro'
      ? q.mode === 'full'
        ? `${q.count} Fragen – wer am schnellsten richtig liegt, holt die meisten Punkte und Münzen!`
        : q.mode === 'duel'
          ? 'Eine Frage. Wer schneller richtig antwortet, gewinnt bis zu 5 Münzen!'
          : 'Eine Bonusfrage – richtig = 5 Münzen!'
      : q.q;
  // answers
  const showAnswers = s.phase === 'question' || s.phase === 'reveal';
  $('#q-answers').classList.toggle('hidden', !showAnswers);
  const answerSig = showAnswers
    ? JSON.stringify([q.num, s.phase, q.a, q.correct, myQ?.ans, myQ?.hide, inQuiz, s.phase === 'reveal' ? parts.map((p) => p.q.ans) : 0])
    : '';
  if (showAnswers && answerSig !== shownAnswers) {
    const L = ['A', 'B', 'C', 'D'];
    $('#q-answers').innerHTML = q.a
      .map((text, k) => {
        const hidden = myQ && myQ.hide & (1 << k) && s.phase === 'question';
        let cls = '';
        if (s.phase === 'reveal') cls = k === q.correct ? 'right' : myQ?.ans === k ? 'wrong' : 'dim';
        else if (myQ?.ans === k) cls = 'mine';
        if (hidden) cls += ' gone';
        const pickers = s.phase === 'reveal' ? parts.filter((p) => p.q.ans === k).map((p) => p.name).join(', ') : myQ?.ans === k ? 'deine Antwort' : '';
        const can = s.phase === 'question' && inQuiz && myQ.ans < 0 && !hidden;
        return `<button class="answer ${cls}" data-k="${k}" ${can ? '' : 'disabled'}><span class="letter">${L[k]}</span><span>${esc(text)}${pickers ? `<span class="who">${esc(pickers)}</span>` : ''}</span></button>`;
      })
      .join('');
    for (const el of $$('#q-answers .answer')) el.onclick = () => answer(+el.dataset.k);
  }
  shownAnswers = answerSig;
  if (s.phase === 'reveal' && revealSoundFor !== q.num && inQuiz) {
    revealSoundFor = q.num;
    sfx(myQ.ans === q.correct ? 'correct' : 'wrong');
  }
  $('#q-fact').textContent = s.phase === 'reveal' && q.fact ? '💡 Wusstest du? ' + q.fact : '';
  // jokers
  const jokerTime = s.phase === 'question' && inQuiz && myQ.ans < 0;
  const mineP = me >= 0 ? s.players[me] : null;
  const jokers = [];
  if (jokerTime && mineP.items.includes('fifty') && !myQ.hide) jokers.push(`<button class="btn" data-item="fifty">✂️ 50:50-Chip <small>[F]</small></button>`);
  if (jokerTime && mineP.items.includes('genius') && !myQ.gen && q.mode === 'full') jokers.push(`<button class="btn" data-item="genius">🧪 Genie-Serum <small>[G]</small></button>`);
  if ($('#q-jokers').dataset.sig !== jokers.join('')) {
    $('#q-jokers').dataset.sig = jokers.join('');
    $('#q-jokers').innerHTML = jokers.join('');
    for (const el of $$('#q-jokers button')) el.onclick = () => useJoker(el.dataset.item);
  }
  // players
  $('#q-players').innerHTML = parts
    .map((p) => {
      let st = '', sc = 'var(--muted)';
      if (s.phase === 'question') (st = p.q.ans >= 0 ? 'hat geantwortet' : 'überlegt …'), (sc = p.q.ans >= 0 ? 'var(--gold)' : 'var(--muted)');
      if (s.phase === 'reveal') (st = p.q.gain > 0 ? `richtig +${p.q.gain}` : p.q.ans < 0 ? 'keine Antwort' : 'falsch'), (sc = p.q.gain > 0 ? '#59ff73' : '#ff6a5a');
      return `<div class="chip" style="--c:${SLOT_COLORS[p.slot % 4]};--sc:${sc}">${avatar(p.char)}<div><b>${esc(p.name)}${p.q.gen ? ' 🧪×2' : ''}</b><span>${q.mode === 'full' ? `${p.q.pts} Punkte · ` : ''}<span class="st">${st}</span></span></div></div>`;
    })
    .join('');
  $('#q-players').classList.toggle('hidden', s.phase === 'results');
  // results
  if (s.phase === 'results') {
    const sorted = [...parts].sort((a, b) => a.q.rank - b.q.rank || b.q.pts - a.q.pts);
    $('#q-results').innerHTML =
      `<h2 style="text-align:center">${q.mode === 'full' ? 'Quiz-Wertung' : 'Ergebnis'}</h2>` +
      sorted
        .map(
          (p) => `<div class="qres" style="--c:${SLOT_COLORS[p.slot % 4]}">${avatar(p.char)}<span class="rk">${p.q.rank}.</span><span class="nm">${esc(p.name)}</span>
          ${q.mode === 'full' ? `<span class="muted">${p.q.pts} Punkte · ${p.q.ok}/${q.count} richtig</span>` : ''}
          <span class="co">${p.q.coins > 0 ? '+' + coinText(p.q.coins) : p.q.coins < 0 ? coinText(p.q.coins) : '±0'}</span></div>`,
        )
        .join('');
  } else $('#q-results').innerHTML = '';
}
let revealSoundFor = -1;
let shownAnswers = '';

function answer(k) {
  const s = uiState;
  const me = myIndex(s);
  if (!s || s.phase !== 'question' || me < 0) return;
  const myQ = s.players[me].q;
  if (!myQ.in || myQ.ans >= 0 || myQ.hide & (1 << k)) return;
  sfx('click');
  Session.act({ a: 'answer', num: s.quiz.num, i: k });
  // show it right away
  for (const el of $$('#q-answers .answer')) {
    el.disabled = true;
    if (+el.dataset.k === k) el.classList.add('mine');
  }
}
function useJoker(item) {
  const s = uiState;
  if (!s || s.phase !== 'question') return;
  sfx('item');
  Session.act({ a: 'item', item });
}

// quiz clock + category roulette (every frame)
let lastTick = -1;
function quizTick() {
  requestAnimationFrame(quizTick);
  const s = uiState;
  if (!s?.quiz || $('#quiz').classList.contains('hidden')) return;
  const q = s.quiz;
  if (s.phase === 'question') {
    const left = Math.max(0, qDeadline - performance.now());
    const sec = Math.ceil(left / 1000);
    const k = left / q.dur;
    const tEl = $('#q-time');
    if (tEl.dataset.sec !== String(sec)) {
      tEl.dataset.sec = sec;
      tEl.innerHTML = `<span>${sec}</span>`;
    }
    tEl.classList.remove('off');
    tEl.style.setProperty('--tk', k.toFixed(3));
    tEl.style.setProperty('--tc', k > 0.5 ? '#3ce07a' : k > 0.25 ? '#ffcb3d' : '#ff4d3d');
    if (sec <= 5 && sec > 0 && sec !== lastTick) {
      lastTick = sec;
      sfx('tick', 0.6);
    }
  } else $('#q-time').classList.add('off');
  if (s.phase === 'quizintro') {
    const spin = (q.mode === 'full' ? 3800 : 2400) / SPEED;
    const t = Math.min(1, (performance.now() - qPhaseStart) / spin);
    const R = q.roulette;
    const idx = t < 1 ? Math.min(R.length - 1, Math.floor((1 - Math.pow(1 - t, 3)) * (R.length - 1))) : R.length - 1;
    if ($('#q-cat').textContent !== R[idx]) {
      $('#q-cat').textContent = R[idx];
      if (t < 1) sfx('tick', 0.35);
    }
    $('#q-tag').textContent = t < 1 ? 'Die Kategorie wird ausgelost …' : (q.mode === 'full' ? '' : (q.mode === 'duel' ? 'Quiz-Duell · ' : 'Quiz-Blitz · ')) + q.tagline;
  }
}
quizTick();

// ---------------------------------------------------------------- game over
function showOver(s) {
  const list = ranking(s);
  $('#over-list').innerHTML = list
    .map((p) => {
      const r = rankOf(s, p.i);
      return `<div class="orow ${r === 1 ? 'first' : ''}" style="--c:${SLOT_COLORS[p.slot % 4]}">${avatar(p.char)}<span class="rk">${r}.</span><span class="nm">${esc(p.name)}</span>
        <span><i class="planet"></i>${p.planets}</span><span><i class="coin"></i>${p.coins}</span></div>`;
    })
    .join('');
  $('#over-awards').innerHTML = s.awards.length ? '<b>Bonus-Planeten</b>' + s.awards.map((a) => `<div>🏅 ${esc(a)}</div>`).join('') : '';
  $('#b-again').classList.toggle('hidden', !Session.isHost);
  show('over');
}
$('#b-again').onclick = () => {
  sfx('click');
  endGameUi();
  if (Session.online) Session.backToLobby();
  else {
    Session.backToLobby();
    show('lobby');
    renderLobby(Session.lobby);
  }
};
$('#b-over-menu').onclick = () => leaveGame();

function endGameUi() {
  uiState = null;
  queue.length = 0;
  clearTimeout(overTimer);
  $('#hud').classList.add('hidden');
  $('#quiz').classList.add('hidden');
  view.setPathChoices(null);
  view.mapView = false;
  for (const f of view.figures) f?.setDice(null);
}
function leaveGame() {
  sfx('click');
  const online = Session.online;
  Session.leave();
  endGameUi();
  show(online ? 'rooms' : 'title');
}

// ---------------------------------------------------------------- menu & keys
const toggleMap = () => {
  view.mapView = !view.mapView;
  if (uiState) renderRound(uiState);
};
$('#b-map').onclick = () => {
  sfx('click');
  toggleMap();
};
$('#b-menu').onclick = () => {
  sfx('click');
  show('menu');
};
$('#m-resume').onclick = () => {
  sfx('click');
  show('game');
};
$('#m-map').onclick = () => {
  toggleMap();
  show('game');
};
$('#m-rules').onclick = () => {
  returnTo = 'menu';
  show('rules');
};
$('#m-settings').onclick = () => {
  returnTo = 'menu';
  show('settings');
};
$('#m-leave').onclick = () => leaveGame();

addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;
  const s = uiState;
  if (e.key === 'Escape') {
    if (screen === 'menu') show('game');
    else if (s && screen === 'game') show('menu');
    return;
  }
  if (!s || screen !== 'game') return;
  if (e.key === 'm' || e.key === 'M') return toggleMap();
  const n = '1234567890'.indexOf(e.key);
  if (s.phase === 'prompt' && s.prompt.p === myIndex(s)) {
    if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault();
      return choose(s.prompt.def);
    }
    if (n >= 0) return choose(n);
  }
  if (s.phase === 'question') {
    const k = n >= 0 && n < 4 ? n : 'abcd'.indexOf(e.key.toLowerCase());
    if (k >= 0 && k < 4) return answer(k);
    if (e.key === 'f' || e.key === 'F') return useJoker('fifty');
    if (e.key === 'g' || e.key === 'G') return useJoker('genius');
  }
});

// ---------------------------------------------------------------- go
$('#loading').classList.add('gone');
// a copy of the game that may not open connections (e.g. a sandboxed preview): solo only
if (document.querySelector('meta[name="quizmos:offline"]')) {
  $('#b-online').disabled = true;
  $('#b-online').innerHTML = '🌐 Online spielen <small>(nur in der GitHub-Pages-Version)</small>';
}
const invite = new URLSearchParams(location.search).get('room');
show('title');
if (invite) {
  show('rooms');
  $('#in-code').value = invite.toUpperCase();
  // join right away; a locked room answers "Falsches Passwort" and the field is ready to type it in
  setTimeout(() => joinRoom(invite, '').then(() => {
    if (/Passwort/.test($('#rooms-msg').textContent)) $('#rooms-msg').textContent = 'Der Raum hat ein Passwort: eingeben und „Beitreten“ drücken.';
  }), 300);
}
