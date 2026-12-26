// Hiring-gate study: the "AI hedge fund" vetting pipeline described in an X
// article (x.com/i/article/2135642206040158208), run on this project's data.
//
// The article supplies the vetting rules but no signals. The rules below are
// its numbers; the candidate list is ours, written from its "hunting grounds"
// (forced selling, fixed-date flows, slow news, crowded leverage, small caps)
// and fixed before the first run.
//
//   Quant          hold back the most recent 30% of days; alpha t > 3 vs SPY
//   Short Seller   double the costs (t must still exceed 3); remove the 5 best
//                  days (alpha must stay positive); expect 58% less alpha
//   Allocator      inverse vol, |corr| <= 0.3, max 25% each, 10% vol, no borrowing
//   Limits         down 10% halves the book, down 15% closes it
//
// Not modelled: the 0.5% per-trade risk limit (no per-trade stops here), the
// 2% bad-day rule and the 10-minute silence rule (both intraday/live). The
// earnings-drift and funding-rate ideas need data this project does not have.
//
// Conventions: weights decided on close t earn from t+1. Costs 10bps per unit
// turnover on equities, 25bps on crypto; 1%/yr on shorts, 5%/yr on gross long
// above 100%. Idle cash earns 0; prices exclude dividends.

import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';

import { alphaRegression, applyDrawdownStops, buildBook, withoutBestDays } from '../src/engine/alphaGate';
import { deflatedSharpe } from '../src/engine/validation';
import { mean, stddev } from '../src/engine/metrics';

const PPY = 252;
const BAR = 3;
const HOLDOUT = 0.3;
const HAIRCUT = 0.58;
const START = 273;

const EQ_ETFS = ['SPY', 'QQQ', 'IWM', 'EFA', 'EEM', 'XLE', 'XLF', 'XLK', 'XLV', 'VNQ'];
const ETFS = [...EQ_ETFS, 'TLT', 'GLD'];
const STOCKS = ['AAPL', 'MSFT', 'NVDA', 'GOOGL', 'AMZN', 'META', 'TSLA', 'JPM', 'UNH', 'XOM'];
const CRYPTO = ['BTC-USD', 'ETH-USD', 'LTC-USD', 'SOL-USD', 'ADA-USD', 'DOGE-USD', 'LINK-USD', 'XLM-USD'];
const ALL = [...ETFS, ...STOCKS, ...CRYPTO];
const isCrypto = (s) => s.endsWith('-USD');

const pct = (x, d = 1) => `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%`;

async function buildPanel() {
  const raw = {};
  for (const s of ALL) {
    const text = await readFile(path.resolve('data', 'history', `${s}.csv`), 'utf8');
    raw[s] = new Map(text.trim().split('\n').slice(1).map((l) => l.split(',')).map((c) => [c[0], Number(c[4])]));
  }
  const dates = [...raw.SPY.keys()].sort();
  const px = {};
  for (const s of ALL) {
    let last = null;
    px[s] = dates.map((d) => {
      const v = raw[s].get(d);
      if (v > 0) last = v;
      return last;
    });
  }
  return { dates, px };
}

// ---- signal helpers

const ret = (x, i, n, skip = 0) => (x[i - n] != null && x[i - skip] != null ? x[i - skip] / x[i - n] - 1 : null);
const sma = (x, i, n) => (x[i - n + 1] == null ? null : mean(x.slice(i - n + 1, i + 1)));
function vol(x, i, n = 60) {
  if (x[i - n] == null) return null;
  const r = [];
  for (let k = i - n + 1; k <= i; k++) r.push(x[k] / x[k - 1] - 1);
  return stddev(r);
}

// Weekdays in the month, before/after a date. Uses only the calendar, so it
// is knowable in advance (exchange holidays are ignored).
function monthPosition(date) {
  const [y, m, d] = date.split('-').map(Number);
  const days = new Date(Date.UTC(y, m, 0)).getUTCDate();
  let before = 0;
  let after = 0;
  for (let k = 1; k <= days; k++) {
    const wd = new Date(Date.UTC(y, m - 1, k)).getUTCDay();
    if (wd === 0 || wd === 6) continue;
    if (k < d) before += 1;
    if (k > d) after += 1;
  }
  return { before, after };
}

// ---- rules: ({px, dates}, i) -> signed weights decided on close i

// Hold for `days` after any close at which the 5-day return broke `thr`.
const dip = (symbols, thr, days) => ({ px }, i) => {
  const w = {};
  for (const s of symbols) {
    for (let k = 0; k < days; k++) {
      const r = ret(px[s], i - k, 5);
      if (r != null && r < thr) { w[s] = 1 / symbols.length; break; }
    }
  }
  return w;
};
const longShort = (symbols, score, k) => ({ px }, i) => {
  const ranked = symbols.map((s) => [s, score(px[s], i)]).filter(([, v]) => v != null).sort((a, b) => b[1] - a[1]);
  const w = {};
  if (ranked.length < 2 * k) return w;
  for (const [s] of ranked.slice(0, k)) w[s] = 0.5 / k;
  for (const [s] of ranked.slice(-k)) w[s] = -0.5 / k;
  return w;
};
// Hold overnight sessions falling in the last `a` / first `b` weekdays.
const turnOfMonth = (weights, a, b) => ({ dates }, i) => {
  const { before, after } = monthPosition(dates[i]);
  return (after >= 1 && after <= a) || (b > 0 && after === 0) || before + 1 < b ? weights : {};
};
const trend = (symbols, n = 200) => ({ px }, i) => {
  const w = {};
  for (const s of symbols) {
    const a = sma(px[s], i, n);
    if (a != null && px[s][i] > a) w[s] = 1 / symbols.length;
  }
  return w;
};
const invVol = (symbols, sign) => ({ px }, i) => {
  const v = symbols.map((s) => [s, vol(px[s], i), sign(px[s], i)]).filter(([, x, g]) => x > 0 && g != null);
  const total = v.reduce((t, [, x]) => t + 1 / x, 0);
  return Object.fromEntries(v.filter(([, , g]) => g !== 0).map(([s, x, g]) => [s, g / x / total]));
};
const above200 = (x, i) => { const a = sma(x, i, 200); return a == null ? null : x[i] > a ? 1 : 0; };
const sign12m = (x, i) => { const r = ret(x, i, 252); return r == null ? null : Math.sign(r); };
const topMomentum = (symbols, look, k) => ({ px }, i) => {
  const r = symbols.map((s) => [s, ret(px[s], i, look)]).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  return Object.fromEntries(r.slice(0, k).map(([s]) => [s, 1 / k]));
};
const rebalanceFlow = ({ px, dates }, i) => {
  const { after } = monthPosition(dates[i]);
  if (after < 1 || after > 5) return {};
  let k = i;
  while (monthPosition(dates[k]).after < 6 && k > 0) k -= 1; // signal frozen before the window
  const spread = ret(px.SPY, k, 15) - ret(px.TLT, k, 15);
  return spread > 0 ? { TLT: 0.5, SPY: -0.5 } : { SPY: 0.5, TLT: -0.5 };
};
// dir 1 backs the recent winner, dir -1 the recent loser.
const relative = (a, b, look, dir) => ({ px }, i) =>
  dir * (ret(px[a], i, look) - ret(px[b], i, look)) > 0 ? { [a]: 0.5, [b]: -0.5 } : { [a]: -0.5, [b]: 0.5 };

const mom = (x, i) => ret(x, i, 252, 21);
const rev5 = (x, i) => { const r = ret(x, i, 5); return r == null ? null : -r; };
const lowVol = (x, i) => { const v = vol(x, i); return v == null ? null : -v; };

// every: 'day' trades whenever the target changes; 'week'/'month' re-decide on
// the last session of the period.
const CANDIDATES = [
  ['SPY dip-buy (5d < -3%, 5d hold)', 'forced selling', 'day', dip(['SPY'], -0.03, 5)],
  ['ETF dip-buy (5d < -5%, 10d hold)', 'forced selling', 'day', dip(ETFS, -0.05, 10)],
  ['Stock dip-buy (5d < -8%, 10d hold)', 'forced selling', 'day', dip(STOCKS, -0.08, 10)],
  ['ETF weekly reversal L/S', 'forced selling', 'week', longShort(ETFS, rev5, 3)],
  ['Stock weekly reversal L/S', 'forced selling', 'week', longShort(STOCKS, rev5, 3)],
  ['BTC flush-buy (5d < -15%, 10d hold)', 'crowded leverage', 'day', dip(['BTC-USD'], -0.15, 10)],
  ['Crypto flush-buy (5d < -20%, 10d hold)', 'crowded leverage', 'day', dip(CRYPTO, -0.2, 10)],
  ['SPY turn of month', 'fixed-date flows', 'day', turnOfMonth({ SPY: 1 }, 1, 3)],
  ['IWM turn of month', 'fixed-date flows', 'day', turnOfMonth({ IWM: 1 }, 1, 3)],
  ['TLT month end', 'fixed-date flows', 'day', turnOfMonth({ TLT: 1 }, 5, 0)],
  ['Stock/bond rebalancing flow', 'fixed-date flows', 'day', rebalanceFlow],
  ['SPY 200d trend', 'slow news', 'month', trend(['SPY'])],
  ['GLD 200d trend', 'slow news', 'month', trend(['GLD'])],
  ['ETF trend inv-vol', 'slow news', 'month', invVol(ETFS, above200)],
  ['ETF 12m trend long/short', 'slow news', 'month', invVol(ETFS, sign12m)],
  ['ETF momentum L/S', 'slow news', 'month', longShort(ETFS, mom, 3)],
  ['Stock momentum L/S', 'slow news', 'month', longShort(STOCKS, mom, 3)],
  ['BTC 200d trend', 'slow news', 'month', trend(['BTC-USD'])],
  ['BTC 50d trend', 'slow news', 'week', trend(['BTC-USD'], 50)],
  ['Crypto 200d trend', 'slow news', 'month', trend(CRYPTO)],
  ['Crypto 30d momentum top2', 'slow news', 'week', topMomentum(CRYPTO, 21, 2)],
  ['IWM vs SPY relative trend', 'small caps', 'month', relative('IWM', 'SPY', 63, 1)],
  ['IWM vs SPY relative reversal', 'small caps', 'week', relative('IWM', 'SPY', 5, -1)],
  ['Low-vol minus high-vol ETFs', 'other', 'month', longShort(EQ_ETFS, lowVol, 3)],
].map(([key, ground, every, rule]) => ({ key, ground, every, rule }));

function isoWeek(date) {
  return Math.floor((Date.parse(date) / 86400000 + 3) / 7);
}

// Gross returns and the cost stream separately, so costs can be doubled.
function simulate(panel, { rule, every }) {
  const { dates, px } = panel;
  const gross = [];
  const cost = [];
  let w = {};
  let lastTarget = null;
  let turnover = 0;
  for (let i = START; i < dates.length - 1; i++) {
    const due =
      i === START || every === 'day' ||
      (every === 'week' && isoWeek(dates[i]) !== isoWeek(dates[i + 1])) ||
      (every === 'month' && dates[i].slice(0, 7) !== dates[i + 1].slice(0, 7));
    let c = 0;
    if (due) {
      const target = rule(panel, i);
      const id = JSON.stringify(target);
      if (every !== 'day' || id !== lastTarget) {
        for (const s of new Set([...Object.keys(w), ...Object.keys(target)])) {
          const d = Math.abs((target[s] || 0) - (w[s] || 0));
          c += d * (isCrypto(s) ? 0.0025 : 0.001);
          turnover += d;
        }
        w = { ...target };
        lastTarget = id;
      }
    }
    let r = 0;
    let long = 0;
    let short = 0;
    for (const [s, v] of Object.entries(w)) {
      r += v * (px[s][i + 1] / px[s][i] - 1);
      if (v > 0) long += v; else short -= v;
    }
    c += (short * 0.01 + Math.max(0, long - 1) * 0.05) / PPY;
    gross.push(r);
    cost.push(c);
    for (const s of Object.keys(w)) w[s] = (w[s] * (px[s][i + 1] / px[s][i])) / (1 + r);
  }
  return {
    net: gross.map((r, i) => r - cost[i]),
    doubled: gross.map((r, i) => r - 2 * cost[i]),
    turnover: (turnover / gross.length) * PPY,
  };
}

function perf(rets) {
  let eq = 1;
  let peak = 1;
  let dd = 0;
  for (const r of rets) {
    eq *= 1 + r;
    peak = Math.max(peak, eq);
    dd = Math.max(dd, 1 - eq / peak);
  }
  const sd = stddev(rets);
  return { cagr: eq ** (PPY / rets.length) - 1, vol: sd * Math.sqrt(PPY), sharpe: sd > 0 ? (mean(rets) / sd) * Math.sqrt(PPY) : 0, dd };
}

async function main() {
  const panel = await buildPanel();
  const { dates, px } = panel;
  const spy = [];
  for (let i = START; i < dates.length - 1; i++) spy.push(px.SPY[i + 1] / px.SPY[i] - 1);
  const cut = Math.floor(spy.length * (1 - HOLDOUT));
  const day = (k) => dates[START + 1 + k];
  const spyIn = spy.slice(0, cut);
  const spyOut = spy.slice(cut);

  const rows = CANDIDATES.map((c) => {
    const sim = simulate(panel, c);
    const inn = sim.net.slice(0, cut);
    const fit = alphaRegression(inn, spyIn);
    const dbl = alphaRegression(sim.doubled.slice(0, cut), spyIn);
    const trimmed = withoutBestDays(inn, spyIn, 5);
    const noBest = alphaRegression(trimmed.strategy, trimmed.market);
    const out = alphaRegression(sim.net.slice(cut), spyOut);
    const quant = fit.t > BAR;
    const short = dbl.t > BAR && noBest.alpha > 0;
    return { ...c, ...sim, inn, fit, dbl, noBest, out, quant, hired: quant && short };
  }).sort((a, b) => b.fit.t - a.fit.t);

  // Every trial counts, including the 20 earlier program-lab ones.
  const lab = JSON.parse(await readFile(path.resolve('src', 'data', 'programs.json'), 'utf8'));
  const old = lab.programs.filter((p) => p.group !== 'benchmark').map((p) => p.sharpe / Math.sqrt(PPY));
  const sr = (r) => mean(r) / stddev(r);
  const trials = [...rows.map((r) => sr(r.inn)), ...old];
  for (const r of rows) r.dsr = deflatedSharpe(trials, r.inn).dsr;

  // The article's book, plus two looser bars fixed in advance as sensitivity.
  const books = [
    ['As written (t > 3 + Short Seller)', rows.filter((r) => r.hired)],
    ['Looser: t > 2, no Short Seller', rows.filter((r) => r.fit.t > 2)],
    ['Loosest: any positive alpha', rows.filter((r) => r.fit.alpha > 0)],
  ].map(([name, picks]) => {
    const book = buildBook(picks.map((r) => ({ key: r.key, rets: r.inn })));
    const run = (from, to) => spy.slice(from, to).map((_, k) =>
      Object.entries(book.weights).reduce((s, [key, w]) => s + w * rows.find((r) => r.key === key).net[from + k], 0));
    const stopped = applyDrawdownStops(run(cut, spy.length));
    return { name, picks: picks.length, book, inn: perf(run(0, cut)), out: perf(stopped.rets), fit: alphaRegression(stopped.rets, spyOut), stopped };
  });

  const hired = rows.filter((r) => r.hired);
  const quant = rows.filter((r) => r.quant);
  const yrs = cut / PPY;
  const pos = rows.filter((r) => r.fit.alpha > 0);
  const inAvg = mean(pos.map((r) => r.fit.alpha));
  const outAvg = mean(pos.map((r) => r.out.alpha));
  const sIn = perf(spyIn);
  const sOut = perf(spyOut);
  const f = (x) => x.toFixed(2);

  const md = [
    '# Hiring gate: the "AI hedge fund" pipeline, tested',
    '',
    `*${rows.length} candidate strategies, fixed before the first run. Selection window ${day(0)} to ${day(cut - 1)} (${f(yrs)} years); holdout ${day(cut)} to ${day(spy.length - 1)}. Rules from an X article (x.com/i/article/2135642206040158208); it names no signals, so the candidate list is ours. Regenerate: \`./scripts/hedgefund.sh\`.*`,
    '',
    '## Result',
    '',
    `- **Quant gate (alpha t > 3 vs SPY):** ${quant.length} of ${rows.length} passed${quant.length ? ` (${quant.map((r) => r.key).join(', ')})` : ''}.`,
    `- **After the Short Seller (doubled costs, 5 best days removed):** ${hired.length} hired${hired.length ? ` (${hired.map((r) => r.key).join(', ')})` : '. The book as written is 100% cash'}.`,
    `- **Alpha decay:** the ${pos.length} candidates with positive selection alpha averaged ${pct(inAvg)}/yr before the cut and ${pct(outAvg)}/yr in the holdout. The article's 58% haircut would have predicted ${pct(inAvg * (1 - HAIRCUT))}.`,
    `- **Deflated Sharpe > 0.95** (${trials.length} trials, including the 20 from PROGRAMS.md): ${rows.filter((r) => r.dsr > 0.95).length}.`,
    '',
    '## Books in the holdout',
    '',
    '| Book | Picked | Held after 0.3 correlation cut | Cash | Holdout CAGR | Vol | Sharpe | Max DD | Alpha (t) | Stops hit |',
    '|---|---|---|---|---|---|---|---|---|---|',
    ...books.map((b) => `| ${b.name} | ${b.picks} | ${Object.entries(b.book.weights).map(([k, w]) => `${k} ${(w * 100).toFixed(0)}%`).join('; ') || 'none'} | ${(b.book.cash * 100).toFixed(0)}% | ${pct(b.out.cagr)} | ${pct(b.out.vol)} | ${f(b.out.sharpe)} | ${pct(-b.out.dd)} | ${pct(b.fit.alpha)} (${f(b.fit.t)}) | ${b.stopped.closedOn != null ? 'closed' : b.stopped.halvedOn != null ? 'halved' : 'none'} |`),
    `| SPY hold | - | - | 0% | ${pct(sOut.cagr)} | ${pct(sOut.vol)} | ${f(sOut.sharpe)} | ${pct(-sOut.dd)} | - | - |`,
    '',
    `SPY in the selection window: ${pct(sIn.cagr)} CAGR, Sharpe ${f(sIn.sharpe)}.`,
    '',
    '## Every candidate',
    '',
    '| Candidate | Hunting ground | Alpha | Beta | t | t, costs x2 | Alpha w/o 5 best days | Holdout alpha | Holdout t | Turnover/yr | DSR | Verdict |',
    '|---|---|---|---|---|---|---|---|---|---|---|---|',
    ...rows.map((r) => `| ${r.key} | ${r.ground} | ${pct(r.fit.alpha)} | ${f(r.fit.beta)} | ${f(r.fit.t)} | ${f(r.dbl.t)} | ${pct(r.noBest.alpha)} | ${pct(r.out.alpha)} | ${f(r.out.t)} | ${r.turnover.toFixed(0)}x | ${f(r.dsr)} | ${r.hired ? 'HIRE' : r.quant ? 'Short Seller reject' : 'reject'} |`),
    '',
    '## What the design can and cannot deliver',
    '',
    `- **The bar is high for this much data.** Over ${f(yrs)} years, t > 3 needs an information ratio of about ${f(BAR / Math.sqrt(yrs))}. A real but ordinary edge (0.5) would need about 36 years to clear it. A rejection means "not proven", not "proven worthless".`,
    '- **It cannot target 30-100% a year.** The Allocator caps volatility at 10% and never borrows, so a 30% return needs a Sharpe ratio near 3.',
    '',
    '## Limits of this test',
    '',
    '1. The holdout is not pristine: PROGRAMS.md already reported full-period results for trend and momentum programs, and those informed the candidate list.',
    '2. The stock and crypto names are hindsight winners. SPY is also a poor yardstick for crypto, so crypto "alpha" here is largely crypto going up.',
    '3. Not tested: the 0.5% per-trade risk limit, the 2% bad-day rule, the 10-minute silence rule, earnings drift and funding rates (no intraday, earnings or funding data here).',
    '4. Two candidates were corrected after the first run because the code did not match the name: "IWM vs SPY relative reversal" was trading momentum (t -3.58), and "TLT month end" held one extra day (t 0.23). No candidate was added, dropped or retuned.',
    '5. Backtest only. Nothing here places orders, and nothing here is a forecast or recommendation.',
    '',
  ].join('\n');
  await writeFile(path.resolve('HEDGE-FUND-TEST.md'), md);
  console.log(md);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
