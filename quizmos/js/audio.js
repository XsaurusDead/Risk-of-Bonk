// Sounds: effects from the "400 Sounds Pack" in this repository (assets/music/Sound effects, converted to mp3)
// plus two synthesized ones (tick, whoosh – made by quizmos-unreal/Tools/make_sounds.py) and a looping ambient track.
// WebAudio for the effects (low latency), an <audio> element for the music.

const FILES = {
  click: 'pack_click.mp3', tick: 'SFX_Tick.wav', dice: 'pack_dice.mp3', step: 'pack_step.mp3', coin: 'pack_coin.mp3', coinloss: 'pack_coinloss.mp3',
  correct: 'pack_correct.mp3', wrong: 'pack_wrong.mp3', fanfare: 'pack_fanfare.mp3', whoosh: 'SFX_Whoosh.wav', item: 'pack_item.mp3', event: 'pack_event.mp3', bad: 'pack_bad.mp3',
};
// the solo preview build (meta quizmos:offline) ships only the synthesized effects
if (document.querySelector('meta[name="quizmos:offline"]')) {
  for (const k of Object.keys(FILES)) FILES[k] = `SFX_${{ coinloss: 'CoinLoss' }[k] || k[0].toUpperCase() + k.slice(1)}.wav`;
}
let ctx = null, master = null;
const buffers = {};
let sfxVolume = parseFloat(localStorage.getItem('qz.sfx') ?? '0.8');
let musicVolume = parseFloat(localStorage.getItem('qz.music') ?? '0.35');
const music = new Audio('assets/audio/music.mp3');
music.loop = true;
music.volume = musicVolume;

function ensure() {
  if (!ctx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    master = ctx.createGain();
    master.gain.value = sfxVolume;
    master.connect(ctx.destination);
    for (const [k, f] of Object.entries(FILES)) {
      fetch(`assets/audio/${f}`)
        .then((r) => r.arrayBuffer())
        .then((b) => ctx.decodeAudioData(b))
        .then((buf) => (buffers[k] = buf))
        .catch(() => {});
    }
  }
  if (ctx.state !== 'running') ctx.resume();
  if (musicVolume > 0 && music.paused) music.play().catch(() => {});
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

export const getVolumes = () => ({ sfx: sfxVolume, music: musicVolume });
export function setVolumes(s, m) {
  sfxVolume = s;
  musicVolume = m;
  localStorage.setItem('qz.sfx', String(s));
  localStorage.setItem('qz.music', String(m));
  if (master) master.gain.value = s;
  music.volume = m;
  if (m <= 0) music.pause();
  else if (ctx && music.paused) music.play().catch(() => {});
}
