// Three ways to estimate a portfolio's current yearly volatility from its
// daily returns, oldest first. The live overlay uses `window`.

import { fitGarch, garchPath } from './models';
import { mean, stddev } from './metrics';

export const windowVol = (r, n = 90, ppy = 252) => stddev(r.slice(-n)) * Math.sqrt(ppy);

export function ewmaVol(r, lambda = 0.94, ppy = 252) {
  let h = mean(r.slice(0, 60).map((x) => x * x));
  for (const x of r) h = lambda * h + (1 - lambda) * x * x;
  return Math.sqrt(h * ppy);
}

// Average GARCH(1,1) variance over the next `days`, which fades from the
// next-day forecast toward the long-run level.
export function garchVol(r, days = 5, ppy = 252) {
  const p = fitGarch(r);
  const path = garchPath(r, p);
  const long = p.omega / (1 - p.alpha - p.beta);
  let s = 0;
  for (let k = 0; k < days; k++) s += long + (p.alpha + p.beta) ** k * (path[r.length] - long);
  return Math.sqrt((s / days) * ppy);
}

// Daily returns of fixed weights over shared dates: `closes[s]` are aligned.
export function portfolioReturns(closes, weights, from, to) {
  const names = Object.keys(weights);
  const out = [];
  for (let i = from + 1; i <= to; i++) out.push(names.reduce((a, s) => a + weights[s] * (closes[s][i] / closes[s][i - 1] - 1), 0));
  return out;
}
