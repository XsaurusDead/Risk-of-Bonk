// Static game data: items, space types, characters, player colours.

export const MAX_PLAYERS = 4;
export const MAX_ITEMS = 3;
export const START_COINS = 10;
export const PLANET_PRICE = 20;
export const QUIZ_QUESTIONS = 7;
export const QUIZ_TIME = 15; // s
export const DUEL_TIME = 12; // s

export const SLOT_COLORS = ['#ff6b14', '#14b4ff', '#ff2ea6', '#74ff26'];
export const SLOT_NAMES = ['Orange', 'Cyan', 'Pink', 'Limette'];

export const CHARACTERS = [
  { id: 'astronaut', name: 'Astronautin', desc: 'Mutige Raumfahrerin mit Goldvisier' },
  { id: 'alien', name: 'Alien', desc: 'Dreiäugiger Besucher vom Planeten Zorg' },
  { id: 'robot', name: 'Roboter', desc: 'Rollender Wissensspeicher' },
  { id: 'jelly', name: 'Sternenqualle', desc: 'Schwebt leuchtend durchs All' },
];

// Space types. `counts`: false = you fly over it without using a step (shops).
export const SPACES = {
  blue: { name: 'Sternenstaub', symbol: '+3', color: '#1a62ff', counts: true },
  red: { name: 'Meteor', symbol: '−3', color: '#ff2219', counts: true },
  event: { name: 'Ereignis', symbol: '?', color: '#26e65a', counts: true },
  item: { name: 'Frachtkiste', symbol: '', color: '#ff8c14', counts: true },
  lucky: { name: 'Komet', symbol: '', color: '#ffd126', counts: true },
  hole: { name: 'Schwarzes Loch', symbol: '', color: '#520a80', counts: true },
  duel: { name: 'Quiz-Duell', symbol: 'VS', color: '#f240d9', counts: true },
  shop: { name: 'Raumstation', symbol: 'SHOP', color: '#33e6f2', counts: false },
  worm: { name: 'Wurmloch', symbol: '', color: '#8040ff', counts: true },
  gacha: { name: 'Glücksautomat', symbol: '', color: '#1fe0a8', counts: true },
  start: { name: 'Startrampe', symbol: 'START', color: '#7d86a8', counts: true },
};

// Items. weight = how often they drop from crates / show up in shops.
export const ITEMS = {
  double: { name: 'Doppel-Rakete', icon: '🚀', desc: 'Wirf diesen Zug zwei Würfel.', price: 5, weight: 14, use: 'board' },
  triple: { name: 'Hyperantrieb', icon: '☄️', desc: 'Wirf diesen Zug drei Würfel!', price: 10, weight: 6, use: 'board' },
  navi: { name: 'Navi-Würfel', icon: '🎯', desc: 'Bestimme deine Augenzahl selbst (1 bis 10).', price: 8, weight: 8, use: 'board' },
  tractor: { name: 'Traktorstrahl', icon: '🛸', desc: 'Saugt einem Mitspieler bis zu 10 Münzen ab.', price: 8, weight: 9, use: 'board', target: true },
  claw: { name: 'Gravitations-Kralle', icon: '🪝', desc: 'Klaut einem Mitspieler einen goldenen Planeten!', price: 30, weight: 1, use: 'board', target: true },
  warp: { name: 'Warp-Tausch', icon: '🌀', desc: 'Tausche deinen Platz mit einem Mitspieler.', price: 6, weight: 8, use: 'board', target: true },
  shield: { name: 'Plasma-Schild', icon: '🛡️', desc: 'Passiv: blockt den nächsten Diebstahl oder Schaden.', price: 7, weight: 8, use: 'passive' },
  fifty: { name: '50:50-Chip', icon: '✂️', desc: 'Im Quiz: entfernt zwei falsche Antworten.', price: 4, weight: 12, use: 'quiz' },
  genius: { name: 'Genie-Serum', icon: '🧪', desc: 'Im Quiz: doppelte Punkte für den Rest des Quiz.', price: 6, weight: 9, use: 'quiz' },
  trap: { name: 'Meteor-Falle', icon: '💥', desc: 'Falle auf dein Feld legen: Wer dort landet, zahlt dir 10 Münzen.', price: 5, weight: 10, use: 'board' },
  compass: { name: 'Sternen-Kompass', icon: '🧭', desc: 'Teleportiert dich direkt vor den goldenen Planeten.', price: 18, weight: 3, use: 'board' },
};
export const ITEM_IDS = Object.keys(ITEMS);

// The Glücksautomat (gacha space): pay, pull the lever, win an item, coins – or a blank.
// outcomes: { kind: 'blank' | 'item' | 'rare' | 'coins' | 'jackpot', w: weight }
export const GACHA = {
  small: { price: 4, name: 'Kleiner Einsatz', outcomes: [['blank', 34], ['item', 48], ['coins', 12], ['rare', 6]] },
  big: { price: 10, name: 'Großer Einsatz', outcomes: [['blank', 18], ['item', 32], ['rare', 32], ['coins', 8], ['jackpot', 10]] },
};
export const GACHA_COINS = { coins: 8, jackpot: 30 };

export const BOT_LEVELS = [
  { name: 'Leicht', skill: 0.45 },
  { name: 'Normal', skill: 0.62 },
  { name: 'Schwer', skill: 0.8 },
];

export const BOT_NAMES = ['Orbit-Olli', 'Nebula-Nina', 'Kommander Keks', 'Professor Pulsar', 'Astro-Anni', 'Kosmo-Kalle', 'Gala-Xia', 'Captain Krater', 'Luna Lexikon', 'Quasar-Quentin'];

export const coinText = (n) => `${n} ${Math.abs(n) === 1 ? 'Münze' : 'Münzen'}`;
