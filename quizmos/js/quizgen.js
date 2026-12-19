// Generated quiz categories: mental arithmetic, number puzzles, clock and calendar.
// Built from a fixed seed, so every client (and a new host after a host change) has exactly the same questions.

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const fmt = (n) => (Number.isInteger(n) ? n.toLocaleString('de-DE') : n.toLocaleString('de-DE', { maximumFractionDigits: 2 }));

function makeGen(seed) {
  const R = mulberry32(seed);
  const int = (a, b) => a + Math.floor(R() * (b - a + 1));
  const pick = (arr) => arr[Math.floor(R() * arr.length)];
  /** Three distinct wrong numbers near `x` (offsets first, then random spread). */
  const near = (x, offsets, spread = Math.max(3, Math.round(Math.abs(x) * 0.15)), allowNeg = false) => {
    const out = new Set();
    for (const o of offsets) {
      const v = x + o;
      if (v !== x && (allowNeg || v >= 0)) out.add(v);
      if (out.size >= 3) break;
    }
    let guard = 0;
    while (out.size < 3 && guard++ < 200) {
      const v = x + int(-spread, spread);
      if (v !== x && (allowNeg || v >= 0)) out.add(v);
    }
    return [...out].slice(0, 3);
  };
  return { R, int, pick, near };
}

// ------------------------------------------------------------------ Rechenrakete
function arithmetic() {
  const { int, pick, near, R } = makeGen(9001);
  const out = [];
  const used = new Set();
  const add = (q, a, wrongs, d) => {
    const answers = [fmt(a), ...wrongs.map(fmt)];
    if (used.has(q) || new Set(answers).size < 4 || answers.length !== 4) return;
    used.add(q);
    out.push({ q, a: answers, d });
  };
  for (let k = 0; k < 90; k++) {
    const a = int(12, 99), b = int(12, 99);
    add(`Wie viel ist ${a} + ${b}?`, a + b, near(a + b, pick([[10, -10, 1], [-1, 1, 11], [10, 1, -9]])), 1);
  }
  for (let k = 0; k < 60; k++) {
    const a = int(120, 999), b = int(45, 499);
    add(`Wie viel ist ${a} + ${b}?`, a + b, near(a + b, [100, -10, 10, -100]), 2);
  }
  for (let k = 0; k < 80; k++) {
    const a = int(40, 199), b = int(11, a - 5);
    add(`Wie viel ist ${a} − ${b}?`, a - b, near(a - b, pick([[10, -10, 2], [-1, 1, 10], [-10, 1, -2]])), a > 100 ? 2 : 1);
  }
  for (let k = 0; k < 90; k++) {
    const a = int(3, 12), b = int(3, 12);
    add(`Wie viel ist ${a} × ${b}?`, a * b, near(a * b, [a, -a, b, -b, 1, -1]), a > 9 || b > 9 ? 2 : 1);
  }
  for (let k = 0; k < 50; k++) {
    const a = int(11, 25), b = int(3, 9);
    add(`Wie viel ist ${a} × ${b}?`, a * b, near(a * b, [b, -b, 10, -10]), 2);
  }
  for (let k = 0; k < 70; k++) {
    const b = int(3, 12), c = int(3, 15);
    add(`Wie viel ist ${b * c} ÷ ${b}?`, c, near(c, [1, -1, 2, -2]), c > 10 ? 2 : 1);
  }
  for (let k = 0; k < 40; k++) {
    const p = pick([10, 20, 25, 50, 75, 5, 15, 30]);
    const base = pick([40, 60, 80, 120, 200, 240, 300, 400, 500, 800, 1000]);
    const v = (p * base) / 100;
    add(`Wie viel sind ${p} % von ${base}?`, v, near(v, [base / 10, -base / 10, v, 5].map((o) => (Number.isInteger(o) ? o : 5))), p % 10 ? 3 : 2);
  }
  for (let k = 0; k < 30; k++) {
    const n = int(11, 25);
    add(`Wie viel ist ${n}² (${n} mal ${n})?`, n * n, near(n * n, [n, -n, 2 * n, 1]), 2);
  }
  for (let k = 0; k < 20; k++) {
    const n = int(4, 15);
    add(`Was ist die Wurzel aus ${n * n}?`, n, near(n, [1, -1, 2]), 2);
  }
  for (let k = 0; k < 40; k++) {
    const a = int(2, 9), b = int(2, 9), c = int(2, 20);
    const v = a * b + c;
    add(`Wie viel ist ${a} × ${b} + ${c}? (Punkt vor Strich)`, v, near(v, [a * (b + c) - v, c, -c, 1].filter((x) => x !== 0)), 2);
  }
  for (let k = 0; k < 30; k++) {
    const den = pick([2, 4, 5, 10]);
    const num = int(1, den - 1);
    const base = den * int(2, 20);
    const v = (base * num) / den;
    add(`Wie viel ist ${num}/${den} von ${base}?`, v, near(v, [base / den, -(base / den), 1].filter((x) => x !== 0)), 2);
  }
  for (let k = 0; k < 20; k++) {
    const a = int(2, 6) * 0.5, b = int(1, 9) * 0.25;
    const v = a + b;
    add(`Wie viel ist ${fmt(a)} + ${fmt(b)}?`, v, [v + 0.25, v - 0.25, v + 1].filter((x) => x > 0 && x !== v).slice(0, 3), 2);
  }
  // keep R used (lint) and return
  void R;
  return out;
}

// ------------------------------------------------------------------ Zahlenrätsel
const ROMAN = [[1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'], [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'], [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']];
const roman = (n) => {
  let s = '';
  for (const [v, r] of ROMAN) while (n >= v) (s += r), (n -= v);
  return s;
};
const isPrime = (n) => {
  if (n < 2) return false;
  for (let d = 2; d * d <= n; d++) if (n % d === 0) return false;
  return true;
};

function puzzles() {
  const { int, pick, near } = makeGen(9002);
  const out = [];
  const used = new Set();
  const add = (q, a, wrongs, d) => {
    const answers = [String(a), ...wrongs.map(String)];
    if (used.has(q) || new Set(answers).size < 4 || answers.length !== 4) return;
    used.add(q);
    out.push({ q, a: answers, d });
  };
  // Roman numerals both ways
  for (let k = 0; k < 90; k++) {
    const n = k < 30 ? int(4, 40) : k < 60 ? int(40, 400) : pick([1066, 1492, 1776, 1815, 1871, 1989, 2024, 1999, 1444, 1648, 1914, 2000, 1900, 1950, 1666]);
    const w = near(n, [1, -1, 10, -10, 5, -5, 100]).filter((x) => x > 0);
    add(`Welche Zahl ist die römische Zahl ${roman(n)}?`, n, w, n > 400 ? 3 : n > 40 ? 2 : 1);
    add(`Wie schreibt man ${n} in römischen Zahlen?`, roman(n), w.map(roman), n > 400 ? 3 : n > 40 ? 2 : 1);
  }
  // sequences
  for (let k = 0; k < 60; k++) {
    const s = int(1, 30), d = int(2, 12);
    const seq = [0, 1, 2, 3, 4].map((i) => s + i * d);
    const v = s + 5 * d;
    add(`Wie geht die Folge weiter: ${seq.join(', ')}, …?`, v, near(v, [1, -1, d, -d]), 1);
  }
  for (let k = 0; k < 40; k++) {
    const s = int(1, 5), f = pick([2, 3]);
    const seq = [0, 1, 2, 3].map((i) => s * f ** i);
    const v = s * f ** 4;
    add(`Wie geht die Folge weiter: ${seq.join(', ')}, …?`, v, near(v, [-s * f ** 3, s * f ** 3, f, 2 * s]), 2);
  }
  for (let k = 0; k < 30; k++) {
    // growing differences
    const s = int(1, 10), d0 = int(1, 4);
    const seq = [s];
    for (let i = 1; i < 5; i++) seq.push(seq[i - 1] + d0 + i - 1);
    const v = seq[4] + d0 + 4;
    add(`Wie geht die Folge weiter: ${seq.join(', ')}, …?`, v, near(v, [-1, 1, 2, -2]), 2);
  }
  for (let k = 0; k < 15; k++) {
    // Fibonacci-like
    const a = int(1, 5), b = int(a, a + 5);
    const seq = [a, b];
    for (let i = 2; i < 6; i++) seq.push(seq[i - 1] + seq[i - 2]);
    const v = seq[5] + seq[4];
    add(`Wie geht die Folge weiter: ${seq.join(', ')}, …?`, v, near(v, [seq[5] - seq[4], -1, 1, seq[4]]), 3);
  }
  // primes
  for (let k = 0; k < 40; k++) {
    let p;
    do p = int(11, 150);
    while (!isPrime(p));
    const w = new Set();
    while (w.size < 3) {
      const c = int(9, 160);
      if (!isPrime(c) && c % 2 === 1 && c % 5 !== 0) w.add(c);
    }
    add(`Welche dieser Zahlen ist eine Primzahl? (${[p, ...w].sort((x, y) => x - y).join(', ')})`, p, [...w], 2);
  }
  // unit conversion
  const conv = [
    ['Meter', 'Zentimeter', 100], ['Kilometer', 'Meter', 1000], ['Kilogramm', 'Gramm', 1000], ['Liter', 'Milliliter', 1000],
    ['Stunden', 'Minuten', 60], ['Minuten', 'Sekunden', 60], ['Tage', 'Stunden', 24], ['Wochen', 'Tage', 7], ['Tonnen', 'Kilogramm', 1000], ['Zentimeter', 'Millimeter', 10],
  ];
  for (let k = 0; k < 80; k++) {
    const [from, to, f] = pick(conv);
    const n = pick([2, 3, 4, 5, 6, 7, 8, 9, 12, 15, 1.5, 2.5, 0.5]);
    const v = n * f;
    if (!Number.isInteger(v)) continue;
    add(`Wie viele ${to} sind ${fmt(n)} ${from}?`, fmt(v), [v * 10, v / 10, v + f].filter((x) => x !== v && Number.isFinite(x)).map((x) => fmt(Math.round(x * 100) / 100)), 1 + (n % 1 ? 1 : 0) + (f === 60 || f === 24 ? 1 : 0));
  }
  // divisibility, even/odd, digits
  for (let k = 0; k < 30; k++) {
    const d = pick([3, 4, 6, 7, 8, 9]);
    const v = d * int(12, 60);
    const w = new Set();
    while (w.size < 3) {
      const c = int(40, 500);
      if (c % d !== 0) w.add(c);
    }
    add(`Welche Zahl ist durch ${d} teilbar? (${[v, ...w].sort((x, y) => x - y).join(', ')})`, v, [...w], 2);
  }
  for (let k = 0; k < 25; k++) {
    const n = int(1000, 99999);
    const s = String(n).split('').reduce((x, c) => x + +c, 0);
    add(`Wie groß ist die Quersumme von ${fmt(n)}?`, s, near(s, [1, -1, 2, -2]), 2);
  }
  return out;
}

// ------------------------------------------------------------------ Uhr und Kalender
const DAYS = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'];
const MONTHS = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];
const MDAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const hm = (m) => {
  m = ((m % 1440) + 1440) % 1440;
  return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')} Uhr`;
};

function clock() {
  const { int, pick } = makeGen(9003);
  const out = [];
  const used = new Set();
  const add = (q, a, wrongs, d) => {
    if (used.has(q) || new Set([a, ...wrongs]).size < 4 || wrongs.length !== 3) return;
    used.add(q);
    out.push({ q, a: [a, ...wrongs], d });
  };
  for (let k = 0; k < 80; k++) {
    const day = int(0, 6), n = pick([2, 3, 4, 5, 8, 9, 10, 12, 15, 20, 23, 30, 100]);
    const a = DAYS[(day + n) % 7];
    const w = [1, -1, 2, 3, -2].map((o) => DAYS[(((day + n + o) % 7) + 7) % 7]).filter((x) => x !== a);
    add(`Heute ist ${DAYS[day]}. Welcher Tag ist in ${n} Tagen?`, a, [...new Set(w)].slice(0, 3), n > 14 ? 3 : n > 7 ? 2 : 1);
  }
  for (let k = 0; k < 40; k++) {
    const day = int(0, 6), n = pick([2, 3, 4, 6, 9, 10, 11, 13]);
    const a = DAYS[(((day - n) % 7) + 7) % 7];
    const w = [1, -1, 2, -2].map((o) => DAYS[(((day - n + o) % 7) + 7) % 7]).filter((x) => x !== a);
    add(`Heute ist ${DAYS[day]}. Welcher Tag war vor ${n} Tagen?`, a, [...new Set(w)].slice(0, 3), 2);
  }
  for (let k = 0; k < 90; k++) {
    const t = int(6, 22) * 60 + pick([0, 5, 10, 15, 20, 30, 40, 45, 50, 55]);
    const add_ = pick([15, 20, 25, 35, 40, 45, 50, 75, 90, 105, 125, 150, 200]);
    const a = hm(t + add_);
    add(`Es ist ${hm(t)}. Wie spät ist es in ${add_} Minuten?`, a, [hm(t + add_ + 10), hm(t + add_ - 10), hm(t + add_ + 60)], add_ > 60 ? 2 : 1);
  }
  for (let k = 0; k < 40; k++) {
    const t1 = int(7, 18) * 60 + pick([0, 15, 30, 45, 10, 50]);
    const dur = pick([25, 35, 45, 50, 70, 85, 95, 110, 135, 150]);
    const a = `${dur} Minuten`;
    add(`Ein Film beginnt um ${hm(t1)} und endet um ${hm(t1 + dur)}. Wie lange dauert er?`, a, [dur - 10, dur + 10, dur + 30].map((x) => `${x} Minuten`), 2);
  }
  for (let k = 0; k < 24; k++) {
    const m = k % 12;
    const a = k < 12 ? String(MDAYS[m]) : MONTHS[(m + 1) % 12];
    if (k < 12) add(`Wie viele Tage hat der ${MONTHS[m]} (kein Schaltjahr)?`, a, ['28', '29', '30', '31'].filter((x) => x !== a).slice(0, 3), m === 1 ? 1 : 2);
    else add(`Welcher Monat folgt auf den ${MONTHS[m]}?`, a, [MONTHS[(m + 2) % 12], MONTHS[(m + 11) % 12], MONTHS[(m + 6) % 12]], 1);
  }
  for (let k = 0; k < 30; k++) {
    const m = int(0, 11), n = pick([2, 3, 4, 5, 7, 8, 10, 14, 18]);
    const a = MONTHS[(m + n) % 12];
    add(`Wir haben ${MONTHS[m]}. Welcher Monat ist in ${n} Monaten?`, a, [1, -1, 2].map((o) => MONTHS[(((m + n + o) % 12) + 12) % 12]), n > 12 ? 3 : 2);
  }
  for (let k = 0; k < 30; k++) {
    const y = pick([1896, 1900, 1904, 1988, 1990, 1996, 2000, 2004, 2010, 2012, 2016, 2019, 2020, 2023, 2024, 2028, 2100, 2032, 2026, 2030]);
    const leap = (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
    const opts = [y, y + 1, y + 2, y + 3].map(String);
    const leapYear = [y, y + 1, y + 2, y + 3].find((v) => (v % 4 === 0 && v % 100 !== 0) || v % 400 === 0);
    if (leapYear == null) continue;
    add(`Welches dieser Jahre ist ein Schaltjahr? (${opts.join(', ')})`, String(leapYear), opts.filter((o) => o !== String(leapYear)), y % 100 === 0 ? 3 : 2);
    void leap;
  }
  for (let k = 0; k < 30; k++) {
    const h = pick([2, 3, 4, 5, 6, 8, 10, 12, 24, 36, 48, 72]);
    add(`Wie viele Minuten sind ${h} Stunden?`, fmt(h * 60), [h * 100, h * 60 + 60, h * 30].map(fmt), h > 12 ? 2 : 1);
  }
  return out;
}

/** The generated categories, appended to the question database by main.js. */
export function generatedCategories() {
  return [
    { id: 'rechenrakete', name: 'Rechenrakete', tagline: 'Kopfrechnen im Warp-Tempo', color: '#3FD1FF', questions: arithmetic(), generated: true },
    { id: 'zahlenraetsel', name: 'Zahlenrätsel', tagline: 'Folgen, römische Zahlen, Primzahlen', color: '#9B7BFF', questions: puzzles(), generated: true },
    { id: 'uhr_kalender', name: 'Uhr und Kalender', tagline: 'Wochentage, Uhrzeiten, Schaltjahre', color: '#FFB547', questions: clock(), generated: true },
  ];
}
