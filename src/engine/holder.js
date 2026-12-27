// What holding, and interrupting it, did: six descriptive studies on daily
// bars. bars: { open, high, low, close } as equal-length arrays.

import { mean } from './metrics';

const growth = (rs) => rs.reduce((a, r) => a * (1 + r), 1);

// $1 held only close-to-open, or only open-to-close. Two trades a day.
export function nightDay({ open, close }, costPerTrade = 0) {
  let night = 1;
  let day = 1;
  for (let i = 1; i < close.length; i++) {
    night *= (open[i] / close[i - 1]) * (1 - costPerTrade) ** 2;
    day *= (close[i] / open[i]) * (1 - costPerTrade) ** 2;
  }
  return { night, day };
}

export function dailyReturns(close) {
  return close.slice(1).map((c, i) => c / close[i] - 1);
}

// Growth of $1 with the k best or k worst days removed.
export function withoutExtremes(rets, k, which = 'best') {
  const order = rets.map((r, i) => i).sort((a, b) => (which === 'best' ? rets[b] - rets[a] : rets[a] - rets[b]));
  const drop = new Set(order.slice(0, k));
  return growth(rets.filter((_, i) => !drop.has(i)));
}

export function atr({ high, low, close }, n = 14) {
  const tr = close.map((c, i) => (i ? Math.max(high[i], close[i - 1]) - Math.min(low[i], close[i - 1]) : high[i] - low[i]));
  return close.map((_, i) => (i < n ? null : mean(tr.slice(i - n + 1, i + 1))));
}

// Buy at close i, look `horizon` bars ahead, exit at a close, then sit in cash.
export function exitResult(bars, atrs, i, { horizon = 252, target = null, trailAtr = null } = {}) {
  const { close } = bars;
  let line = -Infinity;
  let top = close[i];
  for (let k = i; k <= i + horizon; k++) {
    if (k > i) {
      if (target != null && close[k] >= close[i] * (1 + target)) return { ret: close[k] / close[i] - 1, exit: k };
      if (trailAtr != null && close[k] < line) return { ret: close[k] / close[i] - 1, exit: k };
    }
    if (trailAtr != null) {
      top = Math.max(top, close[k]);
      line = Math.max(line, top - trailAtr * atrs[k]); // never moves down
    }
  }
  return { ret: close[i + horizon] / close[i] - 1, exit: null };
}

// Peak-to-trough falls of at least `depth`; an episode ends at a new high.
export function falls(close, depth = 0.1) {
  const out = [];
  let peak = 0;
  let trough = 0;
  const flush = () => {
    if (1 - close[trough] / close[peak] >= depth) out.push({ peak, trough, fall: close[trough] / close[peak] - 1 });
  };
  for (let i = 1; i < close.length; i++) {
    if (close[i] >= close[peak]) {
      flush();
      peak = i;
      trough = i;
    } else if (close[i] < close[trough]) trough = i;
  }
  flush();
  return out;
}

// First day of each spell at or above `level`; a new spell needs `gap` bars below it.
export function crossings(series, level, gap = 63) {
  const out = [];
  let last = -Infinity;
  series.forEach((v, i) => {
    if (v == null || v < level) return;
    if (i - last > gap) out.push(i);
    last = i;
  });
  return out;
}

// Fixed-weight mix reset on the last bar of each month.
export function monthlyMix(closes, weights, dates) {
  const names = Object.keys(weights);
  let eq = 1;
  let peak = 1;
  let fall = 0;
  let units = Object.fromEntries(names.map((s) => [s, weights[s] / closes[s][0]]));
  for (let i = 1; i < dates.length; i++) {
    eq = names.reduce((a, s) => a + units[s] * closes[s][i], 0);
    peak = Math.max(peak, eq);
    fall = Math.min(fall, eq / peak - 1);
    if (i + 1 < dates.length && dates[i].slice(0, 7) !== dates[i + 1].slice(0, 7)) {
      const now = eq;
      units = Object.fromEntries(names.map((s) => [s, (now * weights[s]) / closes[s][i]]));
    }
  }
  return { growth: eq, fall };
}

// Same amount at each index in `buys`, valued at close `end`.
export function drip(close, buys, end, amount = 100) {
  const paid = buys.length * amount;
  const value = buys.reduce((a, b) => a + (amount / close[b]) * close[end], 0);
  return { paid, value, ret: value / paid - 1 };
}
