// Long-or-cash strategy hunt: signals on the close, fills at the next open,
// volatility sizing, hard account limits, and a second set of books.

import { mean, stddev } from './metrics';

export const LIMITS = { order: 0.25, gross: 0.5, dayLoss: 0.02, totalLoss: 0.1, targetVol: 0.1 };

export const luckLine = (versions, years) => Math.sqrt((2 * Math.log(versions)) / years);

const average = (x, i, n) => (i - n + 1 < 0 || x[i - n + 1] == null ? null : mean(x.slice(i - n + 1, i + 1)));

export function yearlyVol(close, i, n, periodsPerYear) {
  if (i - n < 0 || close[i - n] == null) return null;
  const r = [];
  for (let k = i - n + 1; k <= i; k++) r.push(close[k] / close[k - 1] - 1);
  return stddev(r) * Math.sqrt(periodsPerYear);
}

// Rules return the symbols to hold, using closes up to and including day i.
export const aboveAverage = (n) => (closes, i) =>
  Object.keys(closes).filter((s) => { const a = average(closes[s], i, n); return a != null && closes[s][i] > a; });

const third = (closes, i, score) => {
  const ranked = Object.keys(closes).map((s) => [s, score(closes[s])]).filter(([, v]) => v != null).sort((a, b) => b[1] - a[1]);
  return ranked.slice(0, Math.max(1, Math.floor(ranked.length / 3))).map(([s]) => s);
};
export const strongestThird = (n, market) => (closes, i) => {
  const a = average(closes[market], i, 200);
  if (a == null || closes[market][i] <= a) return [];
  return third(closes, i, (x) => (i - n >= 0 && x[i - n] != null ? x[i] / x[i - n] - 1 : null));
};
export const calmestThird = (n) => (closes, i) =>
  third(closes, i, (x) => { const v = yearlyVol(x, i, n, 1); return v > 0 ? -v : null; });

// Target weights: target vol / own 30-day vol / most positions, then limits.
export function sizes(held, closes, i, maxPositions, periodsPerYear, limits = LIMITS) {
  const w = {};
  for (const s of held) {
    const v = yearlyVol(closes[s], i, 30, periodsPerYear);
    if (v > 0) w[s] = Math.min(limits.order, limits.targetVol / v / maxPositions);
  }
  const gross = Object.values(w).reduce((a, b) => a + b, 0);
  if (gross > limits.gross) for (const s of Object.keys(w)) w[s] *= limits.gross / gross;
  return w;
}

// Decide on close i, trade at open i+1, mark at every open. Trades when the
// holdings change and at each month end. `from`..`to` are decision days.
export function runHunt({ opens, closes, dates }, rule, { from, to, cost, maxPositions, periodsPerYear, limits = LIMITS }) {
  let w = {};
  let last = null;
  let equity = 1;
  let peak = 1;
  let stopped = null;
  let prev = 0;
  const rets = [];
  const journal = []; // { day, target } executed at open of `day`
  for (let i = from; i < to; i++) {
    const held = stopped == null ? rule(closes, i).sort() : [];
    const id = held.join();
    const monthEnd = dates[i].slice(0, 7) !== dates[i + 1].slice(0, 7);
    let fee = 0;
    if (id !== last || monthEnd) {
      const target = sizes(held, closes, i, maxPositions, periodsPerYear, limits);
      if (prev <= -limits.dayLoss) {
        // After a bad day only cuts are allowed.
        for (const s of Object.keys(target)) target[s] = Math.min(target[s], w[s] || 0);
        last = null;
      } else last = id;
      for (const s of new Set([...Object.keys(w), ...Object.keys(target)])) fee += Math.abs((target[s] || 0) - (w[s] || 0)) * cost;
      w = target;
      journal.push({ day: i + 1, target: { ...target } });
    }
    let gain = 0;
    for (const s of Object.keys(w)) gain += w[s] * (opens[s][i + 2] / opens[s][i + 1] - 1);
    const r = (1 - fee) * (1 + gain) - 1;
    for (const s of Object.keys(w)) w[s] = (w[s] * (opens[s][i + 2] / opens[s][i + 1])) / (1 + gain);
    equity *= 1 + r;
    peak = Math.max(peak, equity);
    prev = r;
    rets.push(r);
    if (stopped == null && equity <= peak * (1 - limits.totalLoss)) stopped = i + 2;
  }
  return { rets, equity, journal, stopped };
}

// Second calculation: replay the journal with whole-account cash and units.
export function replay({ opens }, journal, { from, to, cost }) {
  let cash = 1;
  let units = {};
  const byDay = new Map(journal.map((j) => [j.day, j.target]));
  const value = (d) => cash + Object.entries(units).reduce((a, [s, u]) => a + u * opens[s][d], 0);
  for (let d = from + 1; d <= to; d++) {
    const target = byDay.get(d);
    if (!target) continue;
    const before = value(d);
    let traded = 0;
    for (const s of new Set([...Object.keys(units), ...Object.keys(target)])) {
      traded += Math.abs((target[s] || 0) * before - (units[s] || 0) * opens[s][d]);
    }
    const after = before - traded * cost;
    units = Object.fromEntries(Object.entries(target).map(([s, x]) => [s, (x * after) / opens[s][d]]));
    cash = after - Object.values(target).reduce((a, x) => a + x * after, 0);
  }
  return value(to + 1);
}
