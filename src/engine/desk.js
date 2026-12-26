// One-person desk: a fixed rule menu, a judge that raises its bar with every
// try, a referee that opens the sealed data once per idea, and a risk gate.

import { mean, stddev } from './metrics';
import { normCdf, normInv } from './validation';

const EULER = 0.5772156649;

// 2,000 rules: 400 momentum (n 1-200, both sides), 1,600 moving-average crosses.
export function ruleMenu() {
  const out = [];
  for (const side of [1, -1]) {
    for (let n = 1; n <= 200; n++) out.push(`momentum_${n}_${side}`);
    for (let f = 2; f <= 40; f += 2) for (let s = 45; s <= 240; s += 5) out.push(`cross_${f}_${s}_${side}`);
  }
  return out;
}

export function parseRule(name) {
  const m = /^momentum_(\d+)_(-?1)$/.exec(name);
  if (m && +m[1] >= 1 && +m[1] <= 200) return { kind: 'momentum', n: +m[1], side: +m[2], warmup: +m[1] };
  const c = /^cross_(\d+)_(\d+)_(-?1)$/.exec(name);
  if (c && +c[1] >= 1 && +c[1] < +c[2]) return { kind: 'cross', fast: +c[1], slow: +c[2], side: +c[3], warmup: +c[2] - 1 };
  throw new Error(`unknown rule: ${name}`);
}

export function prefixSums(closes) {
  const p = new Float64Array(closes.length + 1);
  for (let i = 0; i < closes.length; i++) p[i + 1] = p[i] + closes[i];
  return p;
}

// Position (-1, 0, 1) decided on the close of day i; 0 during warm-up.
export function positionAt(rule, closes, sums, i) {
  if (i < rule.warmup) return 0;
  const d = rule.kind === 'momentum'
    ? closes[i] - closes[i - rule.n]
    : (sums[i + 1] - sums[i + 1 - rule.fast]) / rule.fast - (sums[i + 1] - sums[i + 1 - rule.slow]) / rule.slow;
  return rule.side * Math.sign(d);
}

// Element i is the net return earned from close i to close i+1. Everything
// that needs close i+1 is the market return itself, never the position.
export function ruleReturns(rule, closes, costPerUnit, sums = prefixSums(closes)) {
  const out = new Float64Array(closes.length - 1);
  let prev = 0;
  for (let i = 0; i < out.length; i++) {
    const pos = positionAt(rule, closes, sums, i);
    out[i] = pos * (closes[i + 1] / closes[i] - 1) - Math.abs(pos - prev) * costPerUnit;
    prev = pos;
  }
  return out;
}

// Best daily Sharpe expected from `tries` worthless rules over `days` days.
export function luckBar(tries, days) {
  const n = Math.max(tries, 2);
  return ((1 - EULER) * normInv(1 - 1 / n) + EULER * normInv(1 - 1 / (n * Math.E))) / Math.sqrt(days);
}

export function judge(returns, tries) {
  const r = Array.from(returns);
  const T = r.length;
  const m = mean(r);
  const v = r.reduce((s, x) => s + (x - m) ** 2, 0) / T;
  const bar = luckBar(tries, T);
  if (!(v > 0)) return { sharpe: 0, bar, confidence: 0 };
  const sd = Math.sqrt(v);
  const sr = m / stddev(r);
  const skew = r.reduce((s, x) => s + ((x - m) / sd) ** 3, 0) / T;
  const kurt = r.reduce((s, x) => s + ((x - m) / sd) ** 4, 0) / T;
  const den = Math.sqrt(Math.max(1e-12, 1 - skew * sr + ((kurt - 1) / 4) * sr * sr));
  return { sharpe: sr, bar, confidence: normCdf(((sr - bar) * Math.sqrt(T - 1)) / den) };
}

// The sealed returns are passed as a function so a rejected idea never
// computes them. `alreadyOpened` is the earlier verdict, if there was one.
export function referee({ build, openSealed, tries, alreadyOpened = null }) {
  const j = judge(build, tries);
  if (alreadyOpened) return { ...j, verdict: alreadyOpened.verdict, sealedSharpe: alreadyOpened.sealedSharpe, opened: true };
  if (!(j.confidence > 0.95)) return { ...j, verdict: 'REJECT', opened: false };
  const s = Array.from(openSealed());
  const sd = stddev(s);
  const sealedSharpe = sd > 0 ? mean(s) / sd : 0;
  return { ...j, verdict: sealedSharpe >= j.sharpe / 2 ? 'PAPER' : 'FAILED SEALED', sealedSharpe, opened: true };
}

// Size one paper position or refuse it.
export function riskGate({ equity, dayPnl = 0, open = [], symbol, entry, stop, killed = false }) {
  const no = (reason) => ({ ok: false, reason, units: 0 });
  if (killed) return no('kill switch is on');
  if (!(equity > 0) || !(entry > 0) || !(stop > 0) || entry === stop) return no('bad equity, entry or stop');
  if (dayPnl <= -0.02 * equity) return no('daily loss stop (-2%)');
  if (open.includes(symbol)) return no('already holding this name');
  if (open.length >= 5) return no('five positions already open');
  const units = Math.min((0.005 * equity) / Math.abs(entry - stop), (0.1 * equity) / entry);
  return { ok: true, reason: 'ok', units };
}
