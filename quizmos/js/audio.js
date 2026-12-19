// Sounds: synthesized effects (assets/audio/*.wav, made by quizmos-unreal/Tools/make_sounds.py) and a
// looping ambient track. WebAudio for the effects (low latency), an <audio> element for the music.

const FILES = {
  click: 'SFX_Click', tick: 'SFX_Tick', dice: 'SFX_Dice', step: 'SFX_Step', coin: 'SFX_Coin', coinloss: 'SFX_CoinLoss',
  correct: 'SFX_Correct', wrong: 'SFX_Wrong', fanfare: 'SFX_Fanfare', whoosh: 'SFX_Whoosh', item: 'SFX_Item', event: 'SFX_Event', bad: 'SFX_Bad',
};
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
      fetch(`assets/audio/${f}.wav`)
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
