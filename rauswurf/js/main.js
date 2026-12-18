// Rauswurf! — screens, HUD and the bridge between the Session (rules + network) and the 3D view.
import { TableView } from './scene.js';
import { Session, AVATARS } from './session.js';
import { Rooms, Net } from './net.js';
import * as R from './rules.js';
import { sfx, getVolume, setVolume } from './audio.js';

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&quot;' })[c]);
const SPEED = +(new URLSearchParams(location.search).get('speed') || 1);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms / SPEED));
const C = R.COLORS;

// ---------------------------------------------------------------- settings
const prefs = {
  name: localStorage.getItem('rw.name') || 'Spieler' + Math.floor(Math.random() * 90 + 10),
  avatar: localStorage.getItem('rw.avatar') || AVATARS[Math.floor(Math.random() * AVATARS.length)],
  scenery: localStorage.getItem('rw.scenery') || 'room',
  auto: localStorage.getItem('rw.auto') !== '0',
};
const savePrefs = () => {
  localStorage.setItem('rw.name', prefs.name);
  localStorage.setItem('rw.avatar', prefs.avatar);
  localStorage.setItem('rw.scenery', prefs.scenery);
  localStorage.setItem('rw.auto', prefs.auto ? '1' : '0');
};
Session.me = { name: prefs.name, avatar: prefs.avatar };

// ---------------------------------------------------------------- 3D
const view = new TableView($('#view'));
window.__view = view; // for debugging / tests
window.__session = Session;
await Promise.all([view.setScenery(prefs.scenery), view.buildSnacks()]).catch((e) => console.warn(e));
view.setAutoOrbit(true);
$('#loading').classList.add('gone');

// ---------------------------------------------------------------- screens
let screen = 'title';
const backTo = { rooms: 'title', local: 'title', rules: 'title', settings: 'title', lobby: 'rooms' };
let rulesReturn = 'title';
function show(name) {
  screen = name;
  for (const el of $$('.screen')) el.classList.toggle('hidden', el.id !== 's-' + name);
  $('#hud').classList.toggle('hidden', name !== 'game' && name !== 'over');
  if (name === 'title') {
    previewTitle();
    view.setAutoOrbit(true);
  }
  if (name === 'rooms') openRooms();
  updateTags();
}
$$('[data-back]').forEach((b) =>
  b.addEventListener('click', () => {
    sfx('click');
    if (screen === 'rules' && rulesReturn === 'game') return show('game');
    show(backTo[screen] || 'title');
  }),
);

function toast(text, big = false, ms = 2600) {
  const el = document.createElement('div');
  el.className = 'toast' + (big ? ' big' : '');
  el.textContent = text;
  $('#toasts').appendChild(el);
  while ($('#toasts').children.length > 4) $('#toasts').firstChild.remove();
  setTimeout(() => el.remove(), ms);
}
Session.on('toast', (t) => toast(t));

// ---------------------------------------------------------------- title
const avatarLabel = (a) => 'Figur ' + (AVATARS.indexOf(a) + 1) + ' / ' + AVATARS.length;
function previewTitle() {
  // the title shows you on your chair (seat of the bottom side) and a few friends
  view.setPlayers([{ kind: 'bot', avatar: AVATARS[(AVATARS.indexOf(prefs.avatar) + 3) % 12] }, { kind: 'bot', avatar: AVATARS[(AVATARS.indexOf(prefs.avatar) + 6) % 12] }, { kind: 'empty' }, { kind: 'human', avatar: prefs.avatar }]);
  view.setState(null);
}
$('#in-name').value = prefs.name;
$('#av-name').textContent = avatarLabel(prefs.avatar);
$('#in-name').addEventListener('change', () => {
  prefs.name = $('#in-name').value.trim().slice(0, 16) || 'Spieler';
  $('#in-name').value = prefs.name;
  savePrefs();
  Session.setMe(prefs.name, prefs.avatar);
});
const stepAvatar = (d) => {
  sfx('click');
  prefs.avatar = AVATARS[(AVATARS.indexOf(prefs.avatar) + d + AVATARS.length) % AVATARS.length];
  $('#av-name').textContent = avatarLabel(prefs.avatar);
  savePrefs();
  Session.setMe(prefs.name, prefs.avatar);
  previewTitle();
};
$('#av-prev').onclick = () => stepAvatar(-1);
$('#av-next').onclick = () => stepAvatar(1);
const syncName = () => {
  const v = $('#in-name').value.trim().slice(0, 16);
  if (v && v !== prefs.name) {
    prefs.name = v;
    savePrefs();
  }
  Session.me = { name: prefs.name, avatar: prefs.avatar };
};
$('#b-online').onclick = () => {
  sfx('click');
  syncName();
  show('rooms');
};
$('#b-local').onclick = () => {
  sfx('click');
  syncName();
  renderLocal();
  show('local');
};
$('#b-rules').onclick = () => {
  sfx('click');
  rulesReturn = 'title';
  show('rules');
};
$('#b-settings').onclick = () => {
  sfx('click');
  show('settings');
};

// ---------------------------------------------------------------- settings
$('#in-scenery').value = prefs.scenery;
$('#in-vol').value = getVolume();
$('#in-auto').checked = prefs.auto;
$('#in-scenery').onchange = async () => {
  prefs.scenery = $('#in-scenery').value;
  savePrefs();
  await view.setScenery(prefs.scenery);
};
$('#in-vol').oninput = () => setVolume(parseFloat($('#in-vol').value));
$('#in-auto').onchange = () => {
  prefs.auto = $('#in-auto').checked;
  savePrefs();
};

// ---------------------------------------------------------------- local game setup
const localKinds = ['me', 'bot', 'bot', 'bot'];
const LOCAL_LABEL = { me: 'Du', local: 'Mitspieler', bot: 'Bot', empty: 'leer' };
function renderLocal() {
  $('#local-seats').innerHTML = localKinds
    .map((k, i) => `<div class="seat ${k === 'empty' ? 'closed' : ''} ${k === 'me' ? 'me' : 'open'}" style="--c:${C[i].css}" data-i="${i}">
      <div class="dot"></div><div class="who">${C[i].name}</div><div class="kind">${LOCAL_LABEL[k]}</div></div>`)
    .join('');
  $$('#local-seats .seat').forEach((el) =>
    el.addEventListener('click', () => {
      const i = +el.dataset.i;
      if (localKinds[i] === 'me') return;
      sfx('click');
      localKinds[i] = { bot: 'local', local: 'empty', empty: 'bot' }[localKinds[i]];
      renderLocal();
    }),
  );
  $('#b-start-local').disabled = localKinds.filter((k) => k !== 'empty').length < 2;
}
$('#b-start-local').onclick = () => {
  sfx('click');
  Session.startOffline(localKinds, { forceCapture: $('#in-force-local').checked });
};

// ---------------------------------------------------------------- online: room list
let roomsOff = null;
function openRooms() {
  Rooms.open();
  roomsOff?.();
  roomsOff = Rooms.onChange(renderRooms);
  renderRooms();
}
function renderRooms() {
  if (screen !== 'rooms') return;
  const st = Rooms.status;
  $('#dir-status').textContent = st === 'on' ? '● live' : st === 'connecting' ? '… verbinde' : st === 'error' ? '⚠ keine Verbindung' : '';
  const list = Rooms.list().filter((r) => r.code !== Session.lobby?.code);
  $('#room-list').innerHTML = list.length
    ? list
        .map(
          (r) => `<div class="room ${r.started ? 'started' : ''}" data-code="${esc(r.code)}" data-locked="${r.locked ? 1 : 0}">
        <div class="nm"><b>${r.locked ? '🔒 ' : ''}${esc(r.name)}</b><span>Host: ${esc(r.host)} · ${r.started ? 'läuft' : 'wartet'}${r.bots ? ' · ' + r.bots + ' Bot' + (r.bots > 1 ? 's' : '') : ''}</span></div>
        <div>${r.n}/${r.max} 👤</div></div>`,
        )
        .join('')
    : `<div class="empty">Gerade ist kein Tisch offen.<br />Eröffne einfach selbst einen!</div>`;
  $$('#room-list .room').forEach((el) =>
    el.addEventListener('click', async () => {
      if (el.classList.contains('started')) return;
      let pw = '';
      if (el.dataset.locked === '1') {
        pw = prompt('Passwort für diesen Tisch:') ?? null;
        if (pw === null) return;
      }
      joinRoom(el.dataset.code, pw);
    }),
  );
}
async function joinRoom(code, pw) {
  sfx('click');
  $('#rooms-msg').textContent = 'Verbinde …';
  const err = await Session.join(code, pw);
  $('#rooms-msg').textContent = err || '';
  if (!err && !Session.game) show('lobby');
}
$('#b-join-code').onclick = () => joinRoom($('#in-code').value, $('#in-joinpw').value);
$('#b-create').onclick = async () => {
  sfx('click');
  $('#rooms-msg').textContent = 'Eröffne Tisch …';
  try {
    await Session.host($('#in-room').value.trim(), $('#in-pw').value, { forceCapture: $('#in-force').checked, turnTime: +$('#in-timer').value });
    $('#rooms-msg').textContent = '';
    show('lobby');
  } catch (e) {
    $('#rooms-msg').textContent = 'Keine Verbindung zum Server. (' + e.message + ')';
  }
};

// a link with ?room=CODE joins directly
const urlRoom = new URLSearchParams(location.search).get('room');

// ---------------------------------------------------------------- lobby
const KIND_LABEL = { human: 'Spieler', bot: 'Bot', open: 'frei', closed: 'geschlossen' };
function renderLobby() {
  const L = Session.lobby;
  if (!L) return;
  $('#lobby-name').textContent = L.name;
  $('#lobby-code').textContent = L.code;
  $('#lobby-lock').textContent = L.ph ? '🔒 mit Passwort' : '';
  const host = Session.isHost;
  $('#seats').innerHTML = L.seats
    .map((s, i) => {
      const me = s.kind === 'human' && s.id === Net.id;
      const isHostSeat = s.kind === 'human' && s.id === Session.hostId;
      let who = s.kind === 'human' || s.kind === 'bot' ? esc(s.name) : s.kind === 'open' ? 'Freier Platz' : '—';
      let sub = KIND_LABEL[s.kind] + (isHostSeat ? ' · Host 👑' : '') + (me ? ' · du' : '');
      if (s.kind === 'open' && !me) sub = host ? 'frei – wartet auf Mitspieler' : 'frei – hier hinsetzen';
      const btn = host && s.kind !== 'human' ? `<button class="btn tiny" data-cycle="${i}">${{ open: '➜ Bot', bot: '➜ schließen', closed: '➜ öffnen' }[s.kind]}</button>` : '';
      return `<div class="seat ${s.kind} ${me ? 'me' : ''}" style="--c:${C[i].css}" data-i="${i}"><div class="dot"></div><div class="who">${who}</div><div class="kind">${C[i].name} · ${sub}</div>${btn}</div>`;
    })
    .join('');
  $$('#seats [data-cycle]').forEach((b) =>
    b.addEventListener('click', (e) => {
      e.stopPropagation();
      sfx('click');
      Session.cycleSeat(+b.dataset.cycle);
    }),
  );
  $$('#seats .seat.open').forEach((el) =>
    el.addEventListener('click', () => {
      sfx('click');
      Session.pickSeat(+el.dataset.i);
    }),
  );
  const o = L.opts;
  $('#lobby-opts').innerHTML = host
    ? `<label class="check"><input type="checkbox" id="lo-force" ${o.forceCapture ? 'checked' : ''}/> Schlagzwang</label>
       <label>Zug-Timer <select id="lo-timer">${[0, 30, 45, 90].map((v) => `<option value="${v}" ${o.turnTime === v ? 'selected' : ''}>${v ? v + ' s' : 'aus'}</option>`).join('')}</select></label>`
    : `<span>Schlagzwang: <b>${o.forceCapture ? 'an' : 'aus'}</b></span><span>Zug-Timer: <b>${o.turnTime ? o.turnTime + ' s' : 'aus'}</b></span>`;
  if (host) {
    $('#lo-force').onchange = (e) => Session.setOpt('forceCapture', e.target.checked);
    $('#lo-timer').onchange = (e) => Session.setOpt('turnTime', +e.target.value);
  }
  $('#b-start').classList.toggle('hidden', !host);
  $('#b-start').disabled = !Session.canStart();
  const humans = L.seats.filter((s) => s.kind === 'human').length;
  $('#lobby-msg').textContent = host
    ? Session.canStart()
      ? humans < 2 && L.seats.some((s) => s.kind === 'open')
        ? 'Warte auf Mitspieler – oder setz Bots auf freie Plätze und starte.'
        : ''
      : 'Mindestens 2 Teilnehmer (Spieler oder Bots) nötig. Teile den Raum-Code oder setze Bots auf freie Plätze.'
    : 'Warte, bis der Host das Spiel startet …';
  // the 3D table shows who sits where
  view.setPlayers(L.seats);
  view.setState(null);
  view.setAutoOrbit(false);
  view.viewFrom(Session.mySeat());
}
Session.on('lobby', () => {
  if (Session.game) return;
  if (screen === 'game' || screen === 'over') {
    // the host sent everyone back to the lobby
    $('#hud').classList.add('hidden');
  }
  if (screen !== 'lobby') show('lobby');
  renderLobby();
});
Session.on('host', () => {
  if (screen === 'lobby') renderLobby();
  refreshHud();
});
$('#b-start').onclick = () => {
  sfx('click');
  Session.start();
};
$('#b-leave-lobby').onclick = () => {
  sfx('click');
  Session.leave();
  show('rooms');
};
$('#b-copy').onclick = async () => {
  const url = location.origin + location.pathname + '?room=' + Session.lobby.code;
  try {
    await navigator.clipboard.writeText(url);
    toast('Einladungslink kopiert!');
  } catch (_) {
    prompt('Einladungslink:', url);
  }
};
Session.on('leftRoom', (d) => {
  if (d?.reason) toast(d.reason, true, 4000);
  queue.length = 0;
  shown = null;
  view.clearSelectable();
  show(Session.mode === 'offline' ? 'local' : 'title');
  Session.leave();
});

// ---------------------------------------------------------------- the game: event queue
const queue = [];
let shown = null; // the state the view currently shows
let draining = false;
Session.whenIdle = () =>
  new Promise((res) => {
    const chk = () => (!draining && !queue.length && !view.busy ? res() : setTimeout(chk, 60));
    chk();
  });

Session.on('start', ({ s }) => {
  queue.length = 0;
  shown = s;
  view.setPlayers(s.seats);
  view.setState(s);
  view.dieRest(s.turn, 1, true);
  view.setAutoOrbit(false);
  view.viewFrom(firstMine(s), false);
  $('#chat-log').innerHTML = '';
  show('game');
  const who = s.seats[s.turn];
  toast(`${who.name} beginnt!`, true);
  lastTurnKey = '';
  refreshHud();
});
Session.on('ev', (d) => {
  queue.push(d);
  drain();
});

async function drain() {
  if (draining) return;
  draining = true;
  view.clearSelectable();
  view.setDiceActive(false);
  $('#b-roll').classList.add('hidden');
  try {
    while (queue.length) {
      const { e, s } = queue.shift();
      if (!shown || s.seq <= shown.seq) continue;
      const contiguous = s.seq === shown.seq + 1;
      if (e && contiguous) await playEvent(e, s);
      else {
        view.setPlayers(s.seats);
        view.setState(s);
      }
      shown = s;
      refreshHud();
    }
  } catch (err) {
    console.error(err);
  }
  draining = false;
  refreshHud();
}

const nameOf = (s, seat) => (Session.mine(seat, s) && Session.online ? 'Du' : s.seats[seat]?.name || C[seat].name);
async function playEvent(e, s) {
  if (e.kind === 'roll') {
    lastRoll = { seat: e.seat, value: e.value };
    setStatus(`${nameOf(shown, e.seat)} würfelt …`);
    await view.playRoll(e.seat, e.value);
    if (e.then === 'again' && e.value !== 6) {
      setStatus(`${e.value} – kein Zug möglich. Noch ${s.tries} Versuch${s.tries > 1 ? 'e' : ''}.`);
      await sleep(550);
    } else if (e.then === 'again') {
      setStatus('6 – aber kein Zug möglich. Nochmal würfeln!');
      await sleep(650);
    } else if (e.then === 'next') {
      setStatus(`${e.value} – kein Zug möglich.`);
      await sleep(650);
    }
  } else if (e.kind === 'move') {
    await view.playMove(e, s);
    if (e.cap) {
      const a = nameOf(shown, e.seat), b = nameOf(shown, e.cap.seat);
      toast(`💥 ${a} wirft ${b} raus!`, true);
    }
    if (e.finished) {
      const place = s.places.indexOf(e.seat) + 1;
      toast(place === 1 ? `🏆 ${nameOf(shown, e.seat)} gewinnt!` : `${nameOf(shown, e.seat)} ist fertig – Platz ${place}!`, true, 4000);
      if (place === 1) sfx('win');
    }
    if (e.over) await sleep(900);
  } else if (e.kind === 'seat') {
    view.setPlayers(s.seats);
    const p = s.seats[e.seat];
    if (e.left) toast(`${p?.name || 'Ein Spieler'} ist weg – ein Bot spielt weiter.`);
    if (e.back) toast(`${p?.name} ist wieder da!`);
  }
  view.setState(s);
}

// ---------------------------------------------------------------- HUD
let lastTurnKey = '';
let lastRoll = { seat: -1, value: 0 };
const firstMine = (s) => {
  const i = s.seats.findIndex((x, k) => Session.mine(k, s));
  return i < 0 ? 3 : i;
};
function setStatus(t) {
  $('#status').textContent = t;
}
function refreshHud() {
  const s = shown;
  if (!s || (screen !== 'game' && screen !== 'over')) return;
  // player chips
  $('#players').innerHTML = R.playing(s)
    .map((i) => {
      const p = s.seats[i];
      const goal = s.pieces[i].filter((x) => x >= R.TRACK).length;
      const place = s.places.indexOf(i);
      const mine = Session.mine(i, s);
      return `<div class="pchip ${s.turn === i && s.phase !== 'over' ? 'turn' : ''} ${place >= 0 ? 'done' : ''}" style="--c:${C[i].css}" data-seat="${i}">
        <div class="dot">${place >= 0 ? place + 1 : ''}</div><span class="nm">${esc(p.name)}${mine && Session.online ? ' (du)' : ''}${p.kind === 'bot' ? ' 🤖' : ''}</span><span class="goal">${goal}/4</span><div class="clock"></div></div>`;
    })
    .join('');
  updateTags();
  if (s.phase === 'over') {
    view.clearSelectable();
    view.setDiceActive(false);
    $('#b-roll').classList.add('hidden');
    setStatus('');
    if (!draining && !queue.length) showOver(s);
    return;
  }
  if (draining || queue.length) return;
  const seat = s.turn;
  const mine = Session.mine(seat, s);
  const key = s.seq + ':' + seat;
  const newTurn = lastTurnKey.split(':')[1] !== String(seat);
  if (lastTurnKey !== key) {
    lastTurnKey = key;
    if (mine && newTurn && Session.online) sfx('turn');
    // hot-seat: the camera follows whoever plays on this device
    const locals = s.seats.filter((x, k) => Session.mine(k, s)).length;
    if (mine && locals > 1 && newTurn) view.viewFrom(seat);
  }
  view.dieRest(seat);
  const who = nameOf(s, seat);
  if (!mine) {
    view.clearSelectable();
    view.setDiceActive(false);
    $('#b-roll').classList.add('hidden');
    setStatus(s.phase === 'roll' ? `${who} ist dran …` : `${who} zieht …`);
    return;
  }
  const you = Session.online || s.seats.filter((x, k) => Session.mine(k, s)).length === 1 ? 'Du bist' : `${s.seats[seat].name} ist`;
  if (s.phase === 'roll') {
    view.clearSelectable();
    view.setDiceActive(true);
    $('#b-roll').classList.remove('hidden');
    const three = R.triesFor(s, seat) === 3;
    const extra = three ? ` (Versuch ${4 - s.tries}/3)` : lastRoll.seat === seat && lastRoll.value === 6 ? ' Nochmal nach der 6!' : '';
    setStatus(`${you} dran – würfeln!${extra}`);
  } else if (s.phase === 'move') {
    view.setDiceActive(false);
    $('#b-roll').classList.add('hidden');
    const moves = R.legalMoves(s, seat, s.dice);
    view.setSelectable(seat, moves);
    const distinct = new Set(moves.map((m) => m.from + '>' + m.to));
    setStatus(`${s.dice} gewürfelt – wähle eine Figur.`);
    if (prefs.auto && distinct.size === 1) {
      const k = s.seq;
      setTimeout(() => {
        if (shown === s && shown.seq === k && !draining) doMove(moves[0].piece);
      }, 450);
    }
  }
}
function updateTags() {
  const s = shown;
  const inGame = (screen === 'game' || screen === 'over') && s;
  const seats = inGame ? s.seats : screen === 'lobby' && Session.lobby ? Session.lobby.seats : null;
  const box = $('#tags');
  if (!seats) {
    box.innerHTML = '';
    return;
  }
  box.innerHTML = seats
    .map((p, i) => {
      if (!p || !(p.kind === 'human' || p.kind === 'bot')) return '';
      // no tag over your own head (it would sit in front of the camera)
      const own = p.kind === 'human' && p.id === Net.id;
      const localHumans = seats.filter((x) => x.kind === 'human' && x.id === Net.id).length;
      if (own && localHumans === 1) return '';
      const turn = inGame && s.turn === i && s.phase !== 'over';
      return `<div class="tag ${turn ? 'turn' : ''}" data-seat="${i}" style="--c:${C[i].css}"><span class="nm">${esc(p.name)}</span></div>`;
    })
    .join('');
}
const tagPos = {};
view.onFrame = () => {
  for (const el of $('#tags').children) {
    view.headScreen(+el.dataset.seat, tagPos);
    el.style.left = tagPos.x + 'px';
    el.style.top = Math.max(84, tagPos.y) + 'px';
    el.style.opacity = tagPos.visible ? 1 : 0;
  }
  // the turn clock
  const left = Session.timeLeft();
  const s = shown;
  if (s && s.opts.turnTime && Session.online) {
    const chip = $(`.pchip[data-seat="${s.turn}"] .clock`);
    if (chip) chip.style.width = Math.min(100, (left / (s.opts.turnTime * 1000)) * 100) + '%';
  }
};
function bubble(seat, text, emo = false) {
  const el = $(`.tag[data-seat="${seat}"]`);
  if (!el) return;
  el.querySelector('.bubble')?.remove();
  const b = document.createElement('div');
  b.className = 'bubble' + (emo ? ' emo' : '');
  b.textContent = text;
  el.appendChild(b);
  setTimeout(() => b.remove(), emo ? 2200 : 4500);
}

function showOver(s) {
  if (screen === 'over') return;
  screen = 'over';
  $('#s-over').classList.remove('hidden');
  const medals = ['🥇', '🥈', '🥉', '4.'];
  const first = s.places[0];
  $('#over-title').textContent = Session.mine(first, s) && Session.online ? '🏆 Du hast gewonnen!' : `🏆 ${s.seats[first].name} gewinnt!`;
  $('#places').innerHTML = s.places.map((seat, k) => `<li style="--c:${C[seat].css}"><span class="medal">${medals[k]}</span><span class="dot"></span>${esc(s.seats[seat].name)}</li>`).join('');
  const host = Session.isHost;
  $('#b-again').classList.toggle('hidden', !host);
  $('#over-msg').textContent = host ? '' : 'Der Host kann eine neue Runde starten.';
}
$('#b-again').onclick = () => {
  sfx('click');
  $('#s-over').classList.add('hidden');
  if (Session.online) Session.backToLobby();
  else {
    const kinds = Session.lobby.seats.map((x, i) => (x.kind === 'empty' ? 'empty' : x.kind === 'bot' ? 'bot' : i === firstMine(shown) ? 'me' : 'local'));
    Session.startOffline(kinds, { forceCapture: Session.lobby.opts.forceCapture });
  }
};
$('#b-over-leave').onclick = () => leaveGame();

// ---------------------------------------------------------------- input
function doRoll() {
  const s = shown;
  if (!s || draining || queue.length || s.phase !== 'roll' || !Session.mine(s.turn, s)) return;
  view.setDiceActive(false);
  $('#b-roll').classList.add('hidden');
  Session.act('roll');
}
function doMove(piece) {
  const s = shown;
  if (!s || draining || queue.length || s.phase !== 'move' || !Session.mine(s.turn, s)) return;
  if (!R.legalMoves(s, s.turn, s.dice).some((m) => m.piece === piece)) return;
  view.clearSelectable();
  Session.act('move', piece);
}
view.onDice = doRoll;
view.onPick = doMove;
$('#b-roll').onclick = doRoll;
window.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
  if (screen !== 'game') return;
  if (e.code === 'Space' || e.code === 'Enter') {
    e.preventDefault();
    doRoll();
  }
  const n = parseInt(e.key, 10);
  if (n >= 1 && n <= 4 && shown) {
    // the n-th movable piece, counted along the track (furthest first)
    const moves = R.legalMoves(shown, shown.turn, shown.dice).sort((a, b) => b.from - a.from);
    const m = moves[n - 1];
    if (m) doMove(m.piece);
  }
});

// menu, chat, emotes
$('#b-menu').onclick = () => $('#menu').classList.toggle('hidden');
$('#m-close').onclick = () => $('#menu').classList.add('hidden');
$('#m-rules').onclick = () => {
  $('#menu').classList.add('hidden');
  rulesReturn = 'game';
  for (const el of $$('.screen')) el.classList.toggle('hidden', el.id !== 's-rules');
  screen = 'rules';
};
$('#m-scenery').onclick = async () => {
  prefs.scenery = prefs.scenery === 'room' ? 'garden' : 'room';
  $('#in-scenery').value = prefs.scenery;
  savePrefs();
  await view.setScenery(prefs.scenery);
};
$('#m-mute').onclick = () => {
  setVolume(getVolume() > 0 ? 0 : 0.7);
  $('#in-vol').value = getVolume();
  toast(getVolume() > 0 ? '🔊 Ton an' : '🔇 Ton aus');
};
$('#m-leave').onclick = () => {
  if (confirm('Spiel wirklich verlassen?' + (Session.online ? ' Ein Bot übernimmt deinen Platz.' : ''))) leaveGame();
};
$('#b-cam').onclick = () => view.viewFrom(shown ? (Session.mine(shown.turn, shown) ? shown.turn : firstMine(shown)) : 3);
function leaveGame() {
  $('#menu').classList.add('hidden');
  $('#s-over').classList.add('hidden');
  const wasOnline = Session.online;
  Session.leave();
  queue.length = 0;
  shown = null;
  view.clearSelectable();
  view.setDiceActive(false);
  show(wasOnline ? 'rooms' : 'title');
}
$('#b-chat').onclick = () => {
  $('#chat').classList.toggle('hidden');
  if (!$('#chat').classList.contains('hidden')) $('#chat-in').focus();
};
$('#chat-form').onsubmit = (e) => {
  e.preventDefault();
  Session.chat($('#chat-in').value);
  $('#chat-in').value = '';
};
Session.on('chat', (d) => {
  const seat = d.seat ?? 0;
  const line = document.createElement('div');
  line.innerHTML = `<b style="--c:${C[seat]?.css || '#fff'}">${esc(d.name)}:</b> ${esc(d.text)}`;
  $('#chat-log').appendChild(line);
  $('#chat-log').scrollTop = 1e6;
  bubble(seat, d.text);
  if (d.from !== Net.id) sfx('chat');
});
$$('.emotes [data-emote]').forEach((b) => (b.onclick = () => Session.emote(b.dataset.emote)));
Session.on('emote', (d) => {
  bubble(d.seat, d.e, true);
  view.playAnim(d.seat, d.e === '😡' ? 'emote-no' : 'emote-yes', { once: true });
});

window.addEventListener('beforeunload', () => {
  if (Session.online) Session.leave();
});

// ---------------------------------------------------------------- go
show('title');
if (urlRoom) {
  syncName();
  show('rooms');
  $('#in-code').value = urlRoom.toUpperCase();
  $('#rooms-msg').textContent = 'Einladung zu Tisch ' + urlRoom.toUpperCase() + ' – Name prüfen und „Beitreten“ drücken.';
}
