// Three textbook models in walk-forward form: GARCH(1,1) volatility, the
// long-only maximum-Sharpe portfolio, and a Gaussian hidden Markov model.

import { mean, stddev } from './metrics';

const variance = (r) => r.reduce((s, x) => s + x * x, 0) / r.length;

export function garchPath(r, { omega, alpha, beta }) {
  const h = new Float64Array(r.length + 1);
  h[0] = omega / (1 - alpha - beta);
  for (let i = 0; i < r.length; i++) h[i + 1] = omega + alpha * r[i] * r[i] + beta * h[i];
  return h; // h[i] is the variance forecast for day i, made from days before it
}

// Gaussian likelihood with the long-run variance pinned to the sample's.
export function fitGarch(r) {
  const v = variance(r);
  const loss = (alpha, beta) => {
    if (alpha < 0 || beta < 0 || alpha + beta >= 0.9995) return Infinity;
    const h = garchPath(r, { omega: v * (1 - alpha - beta), alpha, beta });
    let s = 0;
    for (let i = 0; i < r.length; i++) s += Math.log(h[i]) + (r[i] * r[i]) / h[i];
    return s;
  };
  let best = [Infinity, 0.05, 0.9];
  for (const a of [0.03, 0.06, 0.1, 0.15, 0.2]) for (const b of [0.6, 0.7, 0.8, 0.85, 0.9, 0.94]) { const l = loss(a, b); if (l < best[0]) best = [l, a, b]; }
  for (let step = 0.03; step > 0.001; step /= 2) {
    for (let moved = true; moved;) {
      moved = false;
      for (const [da, db] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, -1], [-1, 1]]) {
        const a = best[1] + da * step;
        const b = best[2] + db * step;
        const l = loss(a, b);
        if (l < best[0] - 1e-9) { best = [l, a, b]; moved = true; }
      }
    }
  }
  const [, alpha, beta] = best;
  return { omega: v * (1 - alpha - beta), alpha, beta };
}

// Forecast loss for variance: 0 is perfect, and under-forecasts cost most.
export const qlike = (r2, h) => r2 / h - Math.log(Math.max(r2, 1e-12) / h) - 1;

// max mu'w / sqrt(w'Sw), w >= 0, sum 1. Coordinate descent on the equivalent
// min w'Sw/2 - mu'w. All means non-positive gives an empty portfolio.
export function maxSharpe(columns) {
  const n = columns.length;
  const mu = columns.map(mean);
  const S = columns.map((a, i) => columns.map((b, j) => {
    let s = 0;
    for (let k = 0; k < a.length; k++) s += (a[k] - mu[i]) * (b[k] - mu[j]);
    return s / (a.length - 1);
  }));
  const w = Array(n).fill(0);
  for (let it = 0; it < 2000; it++) {
    let change = 0;
    for (let i = 0; i < n; i++) {
      let g = mu[i];
      for (let j = 0; j < n; j++) if (j !== i) g -= S[i][j] * w[j];
      const x = Math.max(0, g / S[i][i]);
      change = Math.max(change, Math.abs(x - w[i]));
      w[i] = x;
    }
    if (change < 1e-9) break;
  }
  const t = w.reduce((a, b) => a + b, 0);
  return t > 0 ? w.map((x) => x / t) : w;
}

const dens = (x, m, s) => Math.exp(-0.5 * ((x - m) / s) ** 2) / s + 1e-300;

export function fitHmm(r, k = 3, iters = 60) {
  const n = r.length;
  const m0 = mean(r);
  const s0 = stddev(r);
  let sd = Array.from({ length: k }, (_, j) => s0 * [0.5, 1, 2][j]);
  let mu = Array(k).fill(m0);
  let A = Array.from({ length: k }, (_, i) => Array.from({ length: k }, (_u, j) => (i === j ? 0.94 : 0.06 / (k - 1))));
  let pi = Array(k).fill(1 / k);
  for (let it = 0; it < iters; it++) {
    const a = [];
    const c = [];
    for (let t = 0; t < n; t++) {
      const row = pi.map((p, j) => (t ? a[t - 1].reduce((s, x, i) => s + x * A[i][j], 0) : p) * dens(r[t], mu[j], sd[j]));
      const z = row.reduce((x, y) => x + y, 0);
      c.push(z);
      a.push(row.map((x) => x / z));
    }
    let b = Array(k).fill(1);
    const g = Array(n);
    const xi = A.map((row) => row.map(() => 0));
    g[n - 1] = a[n - 1];
    for (let t = n - 2; t >= 0; t--) {
      const e = b.map((x, j) => (x * dens(r[t + 1], mu[j], sd[j])) / c[t + 1]);
      for (let i = 0; i < k; i++) for (let j = 0; j < k; j++) xi[i][j] += a[t][i] * A[i][j] * e[j];
      b = A.map((row) => row.reduce((s, x, j) => s + x * e[j], 0));
      g[t] = a[t].map((x, i) => x * b[i]);
    }
    const w = pi.map((_, j) => g.reduce((s, x) => s + x[j], 0));
    pi = g[0].slice();
    A = xi.map((row) => { const z = row.reduce((x, y) => x + y, 0); return row.map((x) => x / z); });
    const nm = w.map((x, j) => g.reduce((s, y, t) => s + y[j] * r[t], 0) / x);
    sd = w.map((x, j) => Math.max(0.1 * s0, Math.sqrt(g.reduce((s, y, t) => s + y[j] * (r[t] - nm[j]) ** 2, 0) / x)));
    mu = nm;
  }
  return { pi, A, mu, sd };
}

// Expected next-day return after each day, using only days up to it.
export function hmmForecast(model, r) {
  let p = model.pi;
  return r.map((x) => {
    const row = p.map((v, j) => v * dens(x, model.mu[j], model.sd[j]));
    const z = row.reduce((a, b) => a + b, 0);
    p = model.mu.map((_, j) => row.reduce((s, v, i) => s + (v / z) * model.A[i][j], 0));
    return p.reduce((s, v, j) => s + v * model.mu[j], 0);
  });
}
