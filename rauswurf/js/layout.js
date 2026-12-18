// Where everything sits on the 11 × 11 board grid (col, row; row 0 = far side as seen from seat 3).
import { TRACK, HOME, ringField } from './rules.js';

// the 40 ring fields, clockwise, starting at seat 0's start field
export const RING = [
  [0, 4], [1, 4], [2, 4], [3, 4], [4, 4], [4, 3], [4, 2], [4, 1], [4, 0], [5, 0],
  [6, 0], [6, 1], [6, 2], [6, 3], [6, 4], [7, 4], [8, 4], [9, 4], [10, 4], [10, 5],
  [10, 6], [9, 6], [8, 6], [7, 6], [6, 6], [6, 7], [6, 8], [6, 9], [6, 10], [5, 10],
  [4, 10], [4, 9], [4, 8], [4, 7], [4, 6], [3, 6], [2, 6], [1, 6], [0, 6], [0, 5],
];
export const HOMES = [
  [[0, 0], [1, 0], [0, 1], [1, 1]],
  [[9, 0], [10, 0], [9, 1], [10, 1]],
  [[9, 9], [10, 9], [9, 10], [10, 10]],
  [[0, 9], [1, 9], [0, 10], [1, 10]],
];
export const GOALS = [
  [[1, 5], [2, 5], [3, 5], [4, 5]],
  [[5, 1], [5, 2], [5, 3], [5, 4]],
  [[9, 5], [8, 5], [7, 5], [6, 5]],
  [[5, 9], [5, 8], [5, 7], [5, 6]],
];
// the free square between each home and the middle: where that seat's die lands
export const DICE_SPOT = [[2.5, 2.5], [7.5, 2.5], [7.5, 7.5], [2.5, 7.5]];

export const CELL = 1; // world units per grid step
export const toWorld = ([c, r]) => [(c - 5) * CELL, (r - 5) * CELL];

/** Grid cell of a piece. */
export function cellOf(seat, piece, p) {
  if (p === HOME) return HOMES[seat][piece];
  if (p >= TRACK) return GOALS[seat][p - TRACK];
  return RING[ringField(seat, p)];
}

/** Which way a seat looks at the board from (camera / chair angle around the y axis). */
export const seatAngle = (seat) => ((3 - seat) * Math.PI) / 2;
