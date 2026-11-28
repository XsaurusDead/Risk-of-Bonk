// Red Market wares on their pedestals: a floating item icon above each pedestal and an
// info card (name, rarity, price, description) that shows when you walk up to it.
import * as THREE from 'three';
import { ITEMS } from '../data/items.js';
import { RARITY } from '../core/util.js';
import { ITEM_ICONS, iconImage } from '../data/icons.js';

const whenLoaded = (img, fn) => {
  if (img.complete && img.naturalWidth) fn();
  else img.addEventListener('load', fn, { once: true });
};

function spriteFromCanvas(cv, w, h) {
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
  sp.scale.set(w, h, 1);
  sp.userData.dispose = () => { tex.dispose(); sp.material.dispose(); };
  return sp;
}

/** The item's pixel icon in a rarity-coloured glow disc. */
export function makeWareIcon(id) {
  const it = ITEMS[id], r = RARITY[it.rarity];
  const cv = document.createElement('canvas');
  cv.width = cv.height = 128;
  const ctx = cv.getContext('2d');
  const draw = () => {
    ctx.clearRect(0, 0, 128, 128);
    const grd = ctx.createRadialGradient(64, 64, 8, 64, 64, 62);
    grd.addColorStop(0, r.color + 'cc');
    grd.addColorStop(0.6, r.color + '55');
    grd.addColorStop(1, r.color + '00');
    ctx.fillStyle = grd;
    ctx.beginPath();
    ctx.arc(64, 64, 62, 0, Math.PI * 2);
    ctx.fill();
    const px = ITEM_ICONS[id];
    if (px !== undefined) {
      const img = iconImage(px);
      if (img.complete && img.naturalWidth) {
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(img, 24, 24, 80, 80);
      }
    } else {
      ctx.font = '64px serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(it.icon || '?', 64, 68);
    }
  };
  draw();
  const sp = spriteFromCanvas(cv, 1.5, 1.5);
  if (ITEM_ICONS[id] !== undefined) whenLoaded(iconImage(ITEM_ICONS[id]), () => { draw(); sp.material.map.needsUpdate = true; });
  return sp;
}

function wrap(ctx, text, maxW) {
  const words = String(text).split(/\s+/), lines = [];
  let line = '';
  for (const w of words) {
    const t = line ? line + ' ' + w : w;
    if (ctx.measureText(t).width > maxW && line) {
      lines.push(line);
      line = w;
    } else line = t;
  }
  if (line) lines.push(line);
  return lines;
}

/** Info card: name, rarity, price and the full description (mythics: upside and downside). */
export function makeWareCard(offer, mythic) {
  const it = ITEMS[offer.id], r = RARITY[it.rarity];
  const W = 640, cv = document.createElement('canvas');
  const ctx = cv.getContext('2d');
  const body = mythic ? [['✚ ' + it.up, '#7dff9a'], ['✖ ' + it.down, '#ff8a8a']] : [[it.desc, '#e4e8f2']];
  ctx.font = '26px Inter, Arial, sans-serif';
  const lines = [];
  for (const [t, c] of body) for (const l of wrap(ctx, t, W - 60)) lines.push([l, c]);
  const H = 150 + lines.length * 34 + 20;
  cv.width = W;
  cv.height = H;
  const draw = () => {
    ctx.clearRect(0, 0, W, H);
    // panel
    const rr = 22;
    ctx.beginPath();
    ctx.roundRect(4, 4, W - 8, H - 8, rr);
    ctx.fillStyle = mythic ? 'rgba(40, 6, 14, 0.88)' : 'rgba(12, 12, 22, 0.86)';
    ctx.fill();
    ctx.lineWidth = 5;
    ctx.strokeStyle = r.color;
    ctx.stroke();
    // icon
    const px = ITEM_ICONS[offer.id];
    if (px !== undefined) {
      const img = iconImage(px);
      if (img.complete && img.naturalWidth) {
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(img, 24, 22, 72, 72);
      }
    }
    // name + rarity
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 36px Inter, Arial, sans-serif';
    ctx.fillText(it.name, 112, 58);
    ctx.fillStyle = r.color;
    ctx.font = 'bold 22px Inter, Arial, sans-serif';
    ctx.fillText(r.name.toUpperCase(), 114, 90);
    // price
    ctx.textAlign = 'right';
    ctx.font = 'bold 34px Inter, Arial, sans-serif';
    ctx.fillStyle = offer.sold ? '#8a8f9e' : '#ffd36b';
    ctx.fillText(offer.sold ? 'SOLD' : `${offer.price.toLocaleString('en-US')} ¢`, W - 28, 60);
    ctx.textAlign = 'left';
    // description
    ctx.font = '26px Inter, Arial, sans-serif';
    lines.forEach(([l, c], i) => {
      ctx.fillStyle = c;
      ctx.fillText(l, 30, 140 + i * 34);
    });
  };
  draw();
  const w = 4.2;
  const sp = spriteFromCanvas(cv, w, (w * H) / W);
  sp.userData.redraw = () => { draw(); sp.material.map.needsUpdate = true; };
  if (ITEM_ICONS[offer.id] !== undefined) whenLoaded(iconImage(ITEM_ICONS[offer.id]), sp.userData.redraw);
  return sp;
}
