// The gambling animations: a roulette wheel for the Komet, the Schwarzes Loch and the Ereignis space, and the
// three reels of the Glücksautomat. The host has already decided the outcome; this only shows it dramatically.
import { SLOT_COLORS } from './data.js';
import { sfx } from './audio.js';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const SPEED = +(new URLSearchParams(location.search).get('speed') || 1);
const easeOut = (k) => 1 - Math.pow(1 - k, 3);
const FONT = 'Fredoka, "Trebuchet MS", system-ui, sans-serif';

const THEMES = {
  lucky: { title: 'Glücks-Roulette', colors: ['#ffd84d', '#ffb12b'], text: '#3a1a02', ring: '#fff1b0', bg: 'rgba(60, 40, 0, 0.55)' },
  hole: { title: 'Pech-Roulette', colors: ['#5a1b8f', '#2e0b52'], text: '#f4e6ff', ring: '#c58cff', bg: 'rgba(20, 0, 40, 0.65)' },
  event: { title: 'Ereignis-Rad', colors: ['#1fb55a', '#0f7f3f'], text: '#eafff0', ring: '#9dffc0', bg: 'rgba(0, 40, 20, 0.55)' },
};

let root = null;
function mount() {
  if (root) return root;
  root = document.createElement('div');
  root.id = 'casino';
  document.body.appendChild(root);
  return root;
}

function card(inner) {
  const el = mount();
  el.innerHTML = `<div class="casino-card">${inner}</div>`;
  el.classList.add('on');
  return el;
}

function dismiss() {
  if (!root) return;
  root.classList.remove('on');
  root.classList.add('off');
  setTimeout(() => {
    if (!root.classList.contains('on')) {
      root.innerHTML = '';
      root.classList.remove('off');
    }
  }, 320);
}

function setupCanvas(c, size) {
  const dpr = Math.min(devicePixelRatio || 1, 2);
  c.width = size * dpr;
  c.height = size * dpr;
  c.style.width = c.style.height = size + 'px';
  const g = c.getContext('2d');
  g.scale(dpr, dpr);
  return g;
}

/** ev: { p, kind, segs: [{ icon, label, good }], result } */
export async function playWheel(ev, s) {
  const theme = THEMES[ev.kind] || THEMES.event;
  const pl = s.players[ev.p];
  const color = pl ? SLOT_COLORS[pl.slot % 4] : '#fff';
  const size = Math.min(360, innerWidth - 40, innerHeight - 220);
  const el = card(`<div class="casino-head" style="--c:${color}"><b>${theme.title}</b><span>${pl ? pl.name : ''} dreht …</span></div>
    <div class="wheel-wrap" style="width:${size}px;height:${size}px"><canvas class="wheel"></canvas><div class="wheel-pin"></div><div class="wheel-hub">🎯</div></div>
    <div class="casino-result"></div>`);
  const c = el.querySelector('canvas');
  const g = setupCanvas(c, size);
  const segs = ev.segs;
  const n = segs.length;
  const R = size / 2 - 6;
  const cx = size / 2, cy = size / 2;
  const seg = (Math.PI * 2) / n;
  let highlight = -1;

  const draw = (rot) => {
    g.clearRect(0, 0, size, size);
    for (let k = 0; k < n; k++) {
      const a0 = rot + k * seg, a1 = a0 + seg;
      g.beginPath();
      g.moveTo(cx, cy);
      g.arc(cx, cy, R, a0, a1);
      g.closePath();
      const base = theme.colors[k % 2];
      g.fillStyle = k === highlight ? '#ffffff' : base;
      if (segs[k].good < 0 && ev.kind !== 'hole') g.fillStyle = k === highlight ? '#fff' : '#b32a2a';
      g.fill();
      g.strokeStyle = 'rgba(255,255,255,0.35)';
      g.lineWidth = 2;
      g.stroke();
      // icon + label along the radius
      const am = a0 + seg / 2;
      g.save();
      g.translate(cx + Math.cos(am) * R * 0.62, cy + Math.sin(am) * R * 0.62);
      g.rotate(am + Math.PI / 2);
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.font = `${n > 8 ? 20 : 26}px ${FONT}`;
      g.fillStyle = '#000';
      g.fillText(segs[k].icon, 0, -R * 0.1);
      g.font = `600 ${n > 8 ? 10 : 12}px ${FONT}`;
      g.fillStyle = k === highlight ? '#222' : theme.text;
      const label = segs[k].label.length > 14 ? segs[k].label.slice(0, 13) + '…' : segs[k].label;
      g.fillText(label, 0, R * 0.12);
      g.restore();
    }
    g.beginPath();
    g.arc(cx, cy, R, 0, Math.PI * 2);
    g.lineWidth = 6;
    g.strokeStyle = theme.ring;
    g.stroke();
    // little lights on the rim
    for (let k = 0; k < n * 2; k++) {
      const a = rot + (k / (n * 2)) * Math.PI * 2;
      g.beginPath();
      g.arc(cx + Math.cos(a) * (R - 1), cy + Math.sin(a) * (R - 1), 3, 0, Math.PI * 2);
      g.fillStyle = (k + Math.floor(performance.now() / 120)) % 2 ? '#fff' : theme.ring;
      g.fill();
    }
  };

  // the pointer sits at the top (-90°); the result segment's centre must end up there
  const turns = 4 + Math.random() * 1.5;
  const jitter = (Math.random() - 0.5) * seg * 0.6;
  const target = -Math.PI / 2 - (ev.result + 0.5) * seg + jitter;
  const total = turns * Math.PI * 2 + ((target % (Math.PI * 2)) + Math.PI * 2);
  const dur = (ev.kind === 'event' ? 3400 : 3000) / SPEED;
  const t0 = performance.now();
  let lastIdx = -1;
  sfx('whoosh', 0.5);
  await new Promise((res) => {
    const tick = () => {
      const k = Math.min(1, (performance.now() - t0) / dur);
      const rot = easeOut(k) * total;
      draw(rot);
      const idx = Math.floor((((-Math.PI / 2 - rot) % (Math.PI * 2)) + Math.PI * 2) / seg) % n;
      if (idx !== lastIdx) {
        lastIdx = idx;
        if (k < 0.97) sfx('tick', 0.35);
      }
      if (k < 1) requestAnimationFrame(tick);
      else res();
    };
    tick();
  });
  highlight = ev.result;
  draw(total);
  const win = segs[ev.result];
  el.querySelector('.casino-result').innerHTML = `<span class="pill ${win.good > 0 ? 'good' : win.good < 0 ? 'bad' : ''}">${win.icon} ${win.label}</span>`;
  sfx(win.good < 0 ? 'bad' : 'correct', 0.8);
  await sleep(1400 / SPEED);
  dismiss();
}

const REEL_ICONS = ['🚀', '☄️', '🎯', '🛸', '🪝', '🌀', '🛡️', '✂️', '🧪', '💥', '🧭', '🪙', '💰'];

/** ev: { p, reels: [icon, icon, icon], win, tier } */
export async function playSlot(ev, s) {
  const pl = s.players[ev.p];
  const color = pl ? SLOT_COLORS[pl.slot % 4] : '#fff';
  const el = card(`<div class="casino-head" style="--c:${color}"><b>🎰 Glücksautomat</b><span>${pl ? pl.name : ''} zieht am Hebel …</span></div>
    <div class="slot-box"><div class="slot-lights"></div><div class="slot-reels">${[0, 1, 2].map(() => '<canvas class="reel"></canvas>').join('')}</div><div class="slot-line"></div><div class="slot-lever"><i></i></div></div>
    <div class="casino-result"></div>`);
  const W = Math.min(96, Math.floor((innerWidth - 120) / 3)), H = Math.round(W * 1.9), CELL = Math.round(W * 0.95);
  const canvases = [...el.querySelectorAll('canvas.reel')];
  const gs = canvases.map((c) => {
    const g = setupCanvas(c, 0);
    const dpr = Math.min(devicePixelRatio || 1, 2);
    c.width = W * dpr;
    c.height = H * dpr;
    c.style.width = W + 'px';
    c.style.height = H + 'px';
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    return g;
  });
  // each reel: a strip of icons; the result icon sits at strip index `stopAt`
  const strips = ev.reels.map((icon) => {
    const strip = [];
    for (let k = 0; k < 24; k++) strip.push(REEL_ICONS[Math.floor(Math.random() * REEL_ICONS.length)]);
    strip[20] = icon;
    return strip;
  });
  const stopAt = 20;
  const stops = [1300, 1900, 2500].map((ms) => ms / SPEED);
  const t0 = performance.now();
  const drawReel = (g, strip, offset, lit) => {
    g.clearRect(0, 0, W, H);
    const grd = g.createLinearGradient(0, 0, 0, H);
    grd.addColorStop(0, '#cfd6ea');
    grd.addColorStop(0.5, '#ffffff');
    grd.addColorStop(1, '#cfd6ea');
    g.fillStyle = grd;
    g.fillRect(0, 0, W, H);
    g.font = `${Math.round(CELL * 0.62)}px ${FONT}`;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    const mid = H / 2;
    for (let k = -2; k <= 2; k++) {
      const idx = (((Math.floor(offset) + k) % strip.length) + strip.length) % strip.length;
      const y = mid + (k - (offset - Math.floor(offset))) * CELL;
      g.globalAlpha = Math.max(0.15, 1 - Math.abs(y - mid) / (H / 2));
      g.fillStyle = '#000';
      g.fillText(strip[idx], W / 2, y);
    }
    g.globalAlpha = 1;
    if (lit) {
      g.strokeStyle = '#ffcb3d';
      g.lineWidth = 5;
      g.strokeRect(2.5, mid - CELL / 2 + 2, W - 5, CELL - 4);
    }
  };
  const lever = el.querySelector('.slot-lever');
  lever.classList.add('pull');
  sfx('click', 0.8);
  const done = [false, false, false];
  await new Promise((res) => {
    const tick = () => {
      const now = performance.now() - t0;
      let all = true;
      strips.forEach((strip, r) => {
        const stop = stops[r];
        let offset;
        if (now >= stop) {
          offset = stopAt;
          if (!done[r]) {
            done[r] = true;
            sfx('tick', 0.7);
          }
        } else {
          all = false;
          // fast spin that slows into the stop: position is a decelerating function ending exactly on stopAt
          const k = now / stop;
          const spins = 3 + r;
          offset = stopAt - (1 - easeOut(k)) * spins * strip.length;
        }
        drawReel(gs[r], strip, offset, done[r] && ev.win);
      });
      if (!all) requestAnimationFrame(tick);
      else res();
    };
    tick();
  });
  const lights = el.querySelector('.slot-lights');
  lights.classList.add(ev.win ? 'win' : 'lose');
  el.querySelector('.casino-result').innerHTML = ev.win ? '<span class="pill good">GEWINN!</span>' : '<span class="pill">Niete …</span>';
  if (ev.win) sfx('fanfare', 0.7);
  else sfx('wrong', 0.6);
  await sleep((ev.win ? 1600 : 1100) / SPEED);
  dismiss();
}
