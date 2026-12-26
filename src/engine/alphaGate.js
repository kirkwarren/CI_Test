// Hiring gate for strategies: is a return stream more than market exposure,
// does it survive hostile assumptions, and how much of a book may it take?

import { mean, stddev } from './metrics';

// OLS of strategy returns on a constant and the market. Alpha is the daily
// intercept; annualised by multiplying by periodsPerYear.
export function alphaRegression(strategy, market, periodsPerYear = 252) {
  const n = strategy.length;
  if (n !== market.length) throw new Error('strategy and market lengths differ');
  if (n < 3) return { n, alpha: 0, beta: 0, t: 0 };
  const mx = mean(market);
  const my = mean(strategy);
  let sxx = 0;
  let sxy = 0;
  for (let i = 0; i < n; i++) {
    sxx += (market[i] - mx) ** 2;
    sxy += (market[i] - mx) * (strategy[i] - my);
  }
  const beta = sxx > 0 ? sxy / sxx : 0;
  const a = my - beta * mx;
  let rss = 0;
  for (let i = 0; i < n; i++) rss += (strategy[i] - a - beta * market[i]) ** 2;
  const s2 = rss / (n - 2);
  const se = Math.sqrt(s2 * (1 / n + (sxx > 0 ? (mx * mx) / sxx : 0)));
  return { n, alpha: a * periodsPerYear, beta, t: se > 0 ? a / se : 0 };
}

export function correlation(a, b) {
  const ma = mean(a);
  const mb = mean(b);
  let ab = 0;
  let aa = 0;
  let bb = 0;
  for (let i = 0; i < a.length; i++) {
    ab += (a[i] - ma) * (b[i] - mb);
    aa += (a[i] - ma) ** 2;
    bb += (b[i] - mb) ** 2;
  }
  return aa > 0 && bb > 0 ? ab / Math.sqrt(aa * bb) : 0;
}

// Drop the k best days (strategy and market together, so pairs stay aligned).
export function withoutBestDays(strategy, market, k = 5) {
  const drop = new Set(
    strategy.map((r, i) => [r, i]).sort((x, y) => y[0] - x[0]).slice(0, k).map(([, i]) => i)
  );
  return {
    strategy: strategy.filter((_, i) => !drop.has(i)),
    market: market.filter((_, i) => !drop.has(i)),
  };
}

// candidates: [{ key, rets }], strongest first. Skips anything too correlated
// with a strategy already accepted, weights by inverse volatility, clips
// (excess goes to cash) and scales down, never up, to the volatility target.
export function buildBook(candidates, { maxCorr = 0.3, maxWeight = 0.25, targetVol = 0.1, periodsPerYear = 252 } = {}) {
  const accepted = [];
  const skipped = [];
  for (const c of candidates) {
    const clash = accepted.find((a) => Math.abs(correlation(a.rets, c.rets)) > maxCorr);
    if (clash) skipped.push({ key: c.key, clashesWith: clash.key });
    else if (stddev(c.rets) > 0) accepted.push(c);
  }
  if (!accepted.length) return { weights: {}, skipped, cash: 1, vol: 0 };
  const inv = accepted.map((c) => 1 / stddev(c.rets));
  const total = inv.reduce((s, x) => s + x, 0);
  let w = inv.map((x) => Math.min(maxWeight, x / total));
  const port = accepted[0].rets.map((_, i) => accepted.reduce((s, c, k) => s + w[k] * c.rets[i], 0));
  const vol = stddev(port) * Math.sqrt(periodsPerYear);
  const scale = vol > 0 ? Math.min(1, targetVol / vol) : 1;
  w = w.map((x) => x * scale);
  return {
    weights: Object.fromEntries(accepted.map((c, k) => [c.key, w[k]])),
    skipped,
    cash: 1 - w.reduce((s, x) => s + x, 0),
    vol: vol * scale,
  };
}

// Down 10% from peak: half size. Down 15%: flat for good (a person restarts).
// A breach seen at the close of day i changes exposure from day i+1.
export function applyDrawdownStops(rets, { halveAt = 0.1, closeAt = 0.15 } = {}) {
  let eq = 1;
  let peak = 1;
  let exposure = 1;
  let halvedOn = null;
  let closedOn = null;
  const out = rets.map((r, i) => {
    const x = exposure * r;
    eq *= 1 + x;
    peak = Math.max(peak, eq);
    const dd = 1 - eq / peak;
    if (closedOn == null && dd >= closeAt) {
      closedOn = i;
      exposure = 0;
    } else if (halvedOn == null && dd >= halveAt) {
      halvedOn = i;
      exposure = 0.5;
    }
    return x;
  });
  return { rets: out, halvedOn, closedOn };
}
