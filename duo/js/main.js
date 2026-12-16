// Menus and lobby: create / join a room, pick Nico or Eileen, start the chapter on both screens.
// An invite link (…/duo/?room=K7QF) joins straight away.
import { Input } from './input.js';
import { Net } from './net.js';
import { Game } from './game.js';
import { Audio } from './audio.js';
import { CHAPTERS, EXTRA, loadChapter } from './chapters/index.js';
import { preloadModels } from './models.js';
const $ = (id) => document.getElementById(id);
const canvas = $('game');
Input.init(canvas);
preloadModels(); // the character models download while the menu is open

let game = null;
let myChar = null;

const SAVE_KEY = 'reel-of-us';
const save = JSON.parse(localStorage.getItem(SAVE_KEY) || '{"done":[],"photos":[]}');
// ?all unlocks every chapter (for testing)
const ALL = new URLSearchParams(location.search).has('all');
let chapterId = null;
// a chapter opens once the previous *playable* chapter is done (chapters still in the making are skipped)
const unlocked = (i) => {
  if (ALL || i === 0 || save.done.includes(CHAPTERS[i].id)) return true;
  for (let j = i - 1; j >= 0; j--) if (CHAPTERS[j].ready) return save.done.includes(CHAPTERS[j].id);
  return true;
};
/** Fill a chapter picker; `onPick(id)` when one is chosen. */
function renderChapters(el, onPick, enabled = true) {
  el.innerHTML = '';
  const list = [...CHAPTERS, ...EXTRA];
  list.forEach((c, i) => {
    const open = c.ready && (i >= CHAPTERS.length || unlocked(i));
    const b = document.createElement('button');
    b.className = 'chap' + (open ? '' : ' locked') + (c.id === chapterId ? ' sel' : '');
    b.innerHTML = `${save.done.includes(c.id) ? '<span class="done">✓</span>' : ''}<small>${i < CHAPTERS.length ? (i === 0 ? 'Prologue' : 'Chapter ' + i) : 'Extra'}</small><b>${open ? c.title : '???'}</b><small>${!c.ready ? 'in the making…' : open ? c.subtitle : 'locked'}</small>`;
    b.disabled = !open || !enabled;
    b.onclick = () => {
      chapterId = c.id;
      onPick(c.id);
      renderChapters(el, onPick, enabled);
    };
    el.appendChild(b);
  });
}
function firstOpenChapter() {
  for (let i = CHAPTERS.length - 1; i >= 0; i--) if (CHAPTERS[i].ready && unlocked(i) && !save.done.includes(CHAPTERS[i].id)) return CHAPTERS[i].id;
  return CHAPTERS[0].id;
}
const store = () => localStorage.setItem(SAVE_KEY, JSON.stringify(save));

// ------------------------------------------------------------------ screens
function show(id) {
  $('menu').classList.remove('hidden');
  for (const s of document.querySelectorAll('#menu .screen')) s.classList.toggle('hidden', s.id !== id);
}
for (const b of document.querySelectorAll('#menu .back')) {
  b.onclick = () => {
    if (Net.room) Net.leave();
    history.replaceState(null, '', location.pathname);
    show('scr-title');
  };
}
$('btn-join').onclick = () => {
  show('scr-join');
  $('join-code').focus();
};
$('btn-solo').onclick = () => {
  chapterId = chapterId || firstOpenChapter();
  renderChapters($('solo-chapters'), () => {});
  show('scr-solo');
};
for (const c of document.querySelectorAll('[data-solo]')) c.onclick = () => startGame({ me: c.dataset.solo, solo: true, chapter: chapterId });

// ------------------------------------------------------------------ lobby
function renderLobby() {
  const theirs = Net.partner?.char || null;
  for (const card of document.querySelectorAll('#scr-lobby .card')) {
    const ch = card.dataset.char;
    card.classList.toggle('mine', ch === myChar);
    card.classList.toggle('taken', ch === theirs && ch !== myChar);
    card.querySelector('em').textContent = ch === myChar ? 'you' : ch === theirs ? 'your partner' : '';
  }
  const ready = Net.partner && myChar && theirs && myChar !== theirs;
  $('btn-start').disabled = !(Net.isHost && ready);
  $('btn-start').textContent = Net.isHost ? 'Start' : 'Waiting for the host to start…';
  const cl = $('lobby-chapters');
  cl.classList.toggle('hidden', !Net.isHost);
  if (Net.isHost && !cl.childElementCount) renderChapters(cl, () => {});
  $('lobby-status').textContent = !Net.connected
    ? 'Connecting…'
    : !Net.partner
      ? 'Waiting for your partner to join…'
      : !myChar || !theirs
        ? 'Pick who you play.'
        : myChar === theirs
          ? 'You both picked the same one: one of you switch!'
          : Net.isHost
            ? 'Ready!'
            : 'Ready! Waiting for the host…';
}
for (const card of document.querySelectorAll('#scr-lobby .card')) {
  card.onclick = () => {
    if (Net.partner?.char === card.dataset.char) return; // taken
    myChar = card.dataset.char;
    Net.setInfo({ char: myChar });
    renderLobby();
  };
}
Net.on('info', renderLobby);
Net.on('partnerJoin', () => {
  if (!game) renderLobby();
});
Net.on('partnerLeave', () => {
  if (!game) renderLobby();
});
// the host lets the second player in and tells them what's picked
Net.on('hello', (d, from) => {
  if (!Net.isHost) return;
  Net.send('welcome', { char: myChar, inGame: !!game, chapter: game?.opts.chapterId }, from);
  Net.send('info', Net.info); // so the newcomer's lobby shows what we picked
  if (game) Net.send('start', { chapter: game.opts.chapterId, chars: { [Net.id]: myChar } }, from);
  renderLobby();
});
Net.on('start', (d) => {
  if (Net.isHost) return;
  // take whatever the host didn't
  const hostChar = Object.values(d.chars)[0];
  myChar = hostChar === 'nico' ? 'eileen' : 'nico';
  if (!game) startGame({ me: myChar, chapter: d.chapter });
  else if (game.opts.chapterId !== d.chapter) game.exit({ next: d.chapter });
});

$('btn-create').onclick = async () => {
  show('scr-lobby');
  $('lobby-title').textContent = 'Your room';
  $('lobby-code').textContent = '····';
  myChar = null;
  chapterId = chapterId || firstOpenChapter();
  $('lobby-chapters').innerHTML = '';
  renderLobby();
  try {
    const code = await Net.create({ char: null });
    $('lobby-code').textContent = code;
    history.replaceState(null, '', '?room=' + code);
    renderLobby();
  } catch (e) {
    $('lobby-status').textContent = 'Could not connect: ' + e.message;
  }
};
$('btn-copy').onclick = async () => {
  const url = location.origin + location.pathname + '?room=' + Net.room;
  try {
    if (navigator.share && Input.device === 'touch') await navigator.share({ title: 'Reel of Us', url });
    else await navigator.clipboard.writeText(url);
    $('btn-copy').textContent = 'Copied ✓';
  } catch (_) {
    $('btn-copy').textContent = url;
  }
  setTimeout(() => ($('btn-copy').textContent = 'Copy invite link'), 2500);
};

async function join(code) {
  code = code.toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (code.length !== 4) {
    $('join-err').textContent = 'The code has 4 characters.';
    return;
  }
  $('join-err').textContent = 'Connecting…';
  try {
    const w = await Net.join(code, { char: null });
    if (!w) {
      $('join-err').textContent = 'Nobody answered in that room. Check the code (and that the room is still open).';
      Net.leave(true);
      show('scr-join');
      return;
    }
    if (w.full) {
      $('join-err').textContent = 'That room already has two players.';
      Net.leave(true);
      return;
    }
    $('join-err').textContent = '';
    history.replaceState(null, '', '?room=' + code);
    show('scr-lobby');
    $('lobby-title').textContent = 'Joined room';
    $('lobby-code').textContent = code;
    if (Net.partner && w.char) Net.partner.char = w.char;
    // pick whatever the host hasn't
    myChar = w.char === 'nico' ? 'eileen' : w.char === 'eileen' ? 'nico' : null;
    if (myChar) Net.setInfo({ char: myChar });
    renderLobby();
  } catch (e) {
    $('join-err').textContent = 'Could not connect: ' + e.message;
  }
}
$('btn-join-go').onclick = () => join($('join-code').value);
$('join-code').addEventListener('keydown', (e) => {
  if (e.key === 'Enter') join($('join-code').value);
});

$('btn-start').onclick = () => {
  if (!Net.isHost || $('btn-start').disabled) return;
  Net.send('start', { chapter: chapterId, chars: { [Net.id]: myChar } });
  startGame({ me: myChar, chapter: chapterId });
};

// ------------------------------------------------------------------ game
async function startGame({ me, solo = false, chapter }) {
  $('menu').classList.add('hidden');
  tryFullscreen();
  let mod;
  try {
    mod = await loadChapter(chapter);
  } catch (e) {
    alert('Could not load the chapter: ' + e.message);
    show('scr-title');
    return;
  }
  game = new Game({
    canvas,
    chapter: mod,
    chapterId: chapter,
    me,
    solo,
    onCollect: (f) => {
      if (!save.photos.includes(f)) save.photos.push(f);
      store();
    },
    onComplete: (id) => {
      if (!save.done.includes(id)) save.done.push(id);
      store();
      // the host (or a solo player) chooses to go on; the partner follows
      const i = CHAPTERS.findIndex((c) => c.id === id);
      const next = i >= 0 ? CHAPTERS.slice(i + 1).find((c) => c.ready) || null : null;
      const lead = solo || Net.isHost;
      $('complete-next').classList.toggle('hidden', !next || !lead);
      $('complete-wait').classList.toggle('hidden', !next || lead);
      $('complete-next').onclick = () => {
        if (!solo) Net.send('start', { chapter: next.id, chars: { [Net.id]: myChar } });
        game.exit({ next: next.id });
      };
    },
    onExit: (o = {}) => {
      game = null;
      if (o.next) {
        startGame({ me: solo ? me : myChar, solo, chapter: o.next });
        return;
      }
      if (!solo && Net.room) {
        Net.leave();
        history.replaceState(null, '', location.pathname);
      }
      show('scr-title');
    },
  });
  window.game = game; // handy for debugging in the console
}

// ------------------------------------------------------------------ fullscreen (phones)
function tryFullscreen() {
  if (Input.device !== 'touch' || document.fullscreenElement) return;
  const el = document.documentElement;
  (el.requestFullscreen || el.webkitRequestFullscreen)?.call(el)?.then?.(() => screen.orientation?.lock?.('landscape').catch(() => {})).catch?.(() => {});
}
$('fs-btn').onclick = () => {
  if (document.fullscreenElement) document.exitFullscreen();
  else {
    const el = document.documentElement;
    (el.requestFullscreen || el.webkitRequestFullscreen)?.call(el)?.then?.(() => screen.orientation?.lock?.('landscape').catch(() => {})).catch?.(() => {});
  }
};
if (!document.fullscreenEnabled && !document.webkitFullscreenEnabled) $('fs-btn').classList.add('hidden');

// ------------------------------------------------------------------ sound: starts with the first touch / key
const unlockAudio = () => Audio.unlock();
addEventListener('pointerdown', unlockAudio, { capture: true });
addEventListener('keydown', unlockAudio, { capture: true });
Audio.music('menu');
document.addEventListener('click', (e) => {
  if (e.target.closest?.('.btn, .card, .chap, #lock .wheel button')) Audio.sfx('click', { vol: 0.5 });
});
for (const k of ['music', 'sfx']) {
  const el = $('vol-' + k);
  el.value = Audio.vol[k];
  el.oninput = () => Audio.setVolume(k, +el.value);
}

// ------------------------------------------------------------------ boot
const params = new URLSearchParams(location.search);
if (params.get('dev')) {
  // straight into a chapter, solo (testing): ?dev=subway&as=eileen
  startGame({ me: params.get('as') || 'nico', solo: true, chapter: params.get('dev') });
} else if (params.get('room')) {
  show('scr-join');
  $('join-code').value = params.get('room');
  join(params.get('room'));
} else show('scr-title');
addEventListener('beforeunload', () => Net.room && Net.leave());
