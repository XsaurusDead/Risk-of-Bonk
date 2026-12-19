// Sounds: effects from the "400 Sounds Pack" in this repository (assets/music/Sound effects, converted to mp3) plus
// two synthesized ones (tick, whoosh – made by quizmos-unreal/Tools/make_sounds.py), and the music: seven loopable
// tracks composed by tools/music/compose.py (menu, one per world, quiz, finale) that cross-fade into each other.
// Everything runs through WebAudio.

const FILES = {
  click: 'pack_click.mp3', tick: 'SFX_Tick.wav', dice: 'pack_dice.mp3', step: 'pack_step.mp3', coin: 'pack_coin.mp3', coinloss: 'pack_coinloss.mp3',
  correct: 'pack_correct.mp3', wrong: 'pack_wrong.mp3', fanfare: 'pack_fanfare.mp3', whoosh: 'SFX_Whoosh.wav', item: 'pack_item.mp3', event: 'pack_event.mp3', bad: 'pack_bad.mp3',
};
const OFFLINE = !!document.querySelector('meta[name="quizmos:offline"]');
// the solo preview build (meta quizmos:offline) ships only the synthesized effects
if (OFFLINE) {
  for (const k of Object.keys(FILES)) FILES[k] = `SFX_${{ coinloss: 'CoinLoss' }[k] || k[0].toUpperCase() + k.slice(1)}.wav`;
}
export const MUSIC = ['menu', 'moon', 'asteroids', 'blackhole', 'sun', 'quiz', 'finale'];

let ctx = null, master = null, musicBus = null;
const buffers = {};
const musicBuffers = {};
const loading = {};
let sfxVolume = parseFloat(localStorage.getItem('qz.sfx') ?? '0.8');
let musicVolume = parseFloat(localStorage.getItem('qz.music') ?? '0.35');
let wanted = 'menu'; // the track that should be playing
let playing = null; // { name, src, gain }
let fading = [];

function ensure() {
  if (!ctx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    master = ctx.createGain();
    master.gain.value = sfxVolume;
    master.connect(ctx.destination);
    musicBus = ctx.createGain();
    musicBus.gain.value = musicVolume;
    musicBus.connect(ctx.destination);
    for (const [k, f] of Object.entries(FILES)) {
      fetch(`assets/audio/${f}`)
        .then((r) => r.arrayBuffer())
        .then((b) => ctx.decodeAudioData(b))
        .then((buf) => (buffers[k] = buf))
        .catch(() => {});
    }
  }
  if (ctx.state !== 'running') ctx.resume();
  startMusic();
}
// browsers only allow audio after a user gesture
for (const ev of ['pointerdown', 'keydown', 'touchstart']) window.addEventListener(ev, ensure, { passive: true });

export function sfx(name, vol = 1) {
  if (!ctx || !buffers[name] || sfxVolume <= 0) return;
  const src = ctx.createBufferSource();
  src.buffer = buffers[name];
  const g = ctx.createGain();
  g.gain.value = vol;
  src.connect(g).connect(master);
  src.start();
}

// ------------------------------------------------------------------ music
function loadMusic(name) {
  if (musicBuffers[name]) return Promise.resolve(musicBuffers[name]);
  if (!loading[name]) {
    loading[name] = fetch(`assets/audio/music_${name}.mp3`)
      .then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(new Error(r.status))))
      .then((b) => ctx.decodeAudioData(b))
      .then((buf) => (musicBuffers[name] = buf))
      .catch(() => null);
  }
  return loading[name];
}

/** Ask for a track; it starts (or cross-fades in) as soon as it is loaded. */
export function setMusic(name) {
  if (!MUSIC.includes(name)) name = 'menu';
  wanted = name;
  if (ctx) startMusic();
}

async function startMusic() {
  if (!ctx || musicVolume <= 0) return;
  const name = wanted;
  if (playing?.name === name) return;
  const buf = await loadMusic(name);
  if (!buf || wanted !== name || playing?.name === name) return;
  const now = ctx.currentTime;
  const FADE = playing ? 1.6 : 0.8;
  if (playing) {
    const old = playing;
    old.gain.gain.cancelScheduledValues(now);
    old.gain.gain.setValueAtTime(old.gain.gain.value, now);
    old.gain.gain.linearRampToValueAtTime(0, now + FADE);
    fading.push(old);
    setTimeout(() => {
      try {
        old.src.stop();
      } catch (_) {}
      fading = fading.filter((f) => f !== old);
    }, FADE * 1000 + 100);
  }
  const src = ctx.createBufferSource();
  src.buffer = buf;
  src.loop = true;
  const gain = ctx.createGain();
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(1, now + FADE);
  src.connect(gain).connect(musicBus);
  src.start(now, 0);
  playing = { name, src, gain };
  // warm the next likely tracks
  if (name === 'menu') for (const t of ['quiz', 'moon']) loadMusic(t);
  if (name !== 'menu' && name !== 'quiz') loadMusic('quiz');
}

function stopMusic() {
  for (const p of [playing, ...fading]) {
    try {
      p?.src.stop();
    } catch (_) {}
  }
  playing = null;
  fading = [];
}

export const getVolumes = () => ({ sfx: sfxVolume, music: musicVolume });
export function setVolumes(s, m) {
  sfxVolume = s;
  musicVolume = m;
  localStorage.setItem('qz.sfx', String(s));
  localStorage.setItem('qz.music', String(m));
  if (master) master.gain.value = s;
  if (musicBus) musicBus.gain.value = m;
  if (m <= 0) stopMusic();
  else if (ctx) startMusic();
}
