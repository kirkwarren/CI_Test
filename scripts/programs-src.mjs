// Program lab: portfolio-level programs on the 10-year deep history.
//
// The strategy lab (lab-src.mjs) tests single-asset timing on a 3-year window
// and finds nothing that survives. This asks a different question: across
// portfolio-level programs that the lab never tested (cross-sectional
// momentum, multi-asset trend, volatility targeting, leverage), what return
// was actually achieved, at what risk, and what would a 30-100%/yr target
// have required?
//
// Honesty contract, fixed before the first run:
//   - The program list below is the whole list. Nothing is added or dropped
//     after seeing results; every trial counts toward the deflated Sharpe.
//   - Weights are decided on the close of day t and earn returns from t+1.
//   - Costs: 10bps per unit of turnover on equities/ETFs, 25bps on crypto.
//     Borrowing above 100% gross costs 5%/yr. Idle cash earns 0.
//   - Prices are not dividend-adjusted, which understates equity and bond
//     programs somewhat (most for TLT).
//   - The stock and crypto names were chosen in hindsight (NVDA, TSLA, BTC
//     were known winners when the universe was built). Programs on the
//     "full" universe inherit that bias; the 12-ETF universe does not.

import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';

import { deflatedSharpe } from '../src/engine/validation';
import { mean, stddev } from '../src/engine/metrics';

const HIST_DIR = path.resolve(process.cwd(), 'data', 'history');
const PPY = 252;
const COST_EQUITY = 0.001;
const COST_CRYPTO = 0.0025;
const BORROW_ANNUAL = 0.05;
const MAX_LEVERAGE = 3;

const ETFS = ['SPY', 'QQQ', 'IWM', 'EFA', 'EEM', 'TLT', 'GLD', 'XLE', 'XLF', 'XLK', 'XLV', 'VNQ'];
const STOCKS = ['AAPL', 'MSFT', 'NVDA', 'GOOGL', 'AMZN', 'META', 'TSLA', 'JPM', 'UNH', 'XOM'];
const CRYPTO = ['BTC-USD', 'ETH-USD', 'LTC-USD', 'SOL-USD', 'ADA-USD', 'DOGE-USD', 'LINK-USD', 'XLM-USD'];
const FULL = [...ETFS, ...STOCKS, ...CRYPTO];

const pct = (x, d = 1) => (x == null || !Number.isFinite(x) ? 'n/a' : `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%`);

async function loadCloses(symbol) {
  const text = await readFile(path.join(HIST_DIR, `${symbol}.csv`), 'utf8');
  const map = new Map();
  for (const line of text.trim().split('\n').slice(1)) {
    const cols = line.split(',');
    const close = Number(cols[4]);
    if (close > 0) map.set(cols[0], close);
  }
  return map;
}

// Align every asset to the equity trading calendar (SPY dates). Crypto closes
// on those dates are used directly; a missing day carries the last close.
async function buildPanel() {
  const closes = {};
  for (const s of FULL) closes[s] = await loadCloses(s);
  const dates = [...closes.SPY.keys()].sort();
  const px = {};
  for (const s of FULL) {
    const series = new Array(dates.length).fill(null);
    let last = null;
    for (let i = 0; i < dates.length; i++) {
      const v = closes[s].get(dates[i]);
      if (v != null) last = v;
      series[i] = last;
    }
    px[s] = series;
  }
  return { dates, px };
}

function trailingReturn(series, i, lookback, skip = 0) {
  const a = series[i - lookback];
  const b = series[i - skip];
  return a != null && b != null ? b / a - 1 : null;
}

function sma(series, i, n) {
  if (i - n + 1 < 0 || series[i - n + 1] == null) return null;
  let s = 0;
  for (let k = i - n + 1; k <= i; k++) s += series[k];
  return s / n;
}

function realizedVol(series, i, n = 60) {
  if (i - n < 0 || series[i - n] == null) return null;
  const rs = [];
  for (let k = i - n + 1; k <= i; k++) rs.push(series[k] / series[k - 1] - 1);
  return stddev(rs) * Math.sqrt(PPY);
}

// ---- weight rules: (panel, i) -> { symbol: weight } decided on close of day i

const hold = (weights) => () => weights;

function xsMomentum(universe, lookback, topK, { absFilter = false } = {}) {
  return ({ px }, i) => {
    const scored = [];
    for (const s of universe) {
      const r = trailingReturn(px[s], i, lookback, 21); // skip the latest month
      if (r != null) scored.push([s, r]);
    }
    scored.sort((a, b) => b[1] - a[1]);
    const w = {};
    for (const [s, r] of scored.slice(0, topK)) {
      if (absFilter && r <= 0) continue; // slot stays in cash
      w[s] = 1 / topK;
    }
    return w;
  };
}

// Long every asset trading above its 200-day average, sized by inverse
// volatility across the eligible universe; filtered-out slots stay in cash.
function trendInvVol(universe) {
  return ({ px }, i) => {
    const inv = {};
    let total = 0;
    for (const s of universe) {
      const vol = realizedVol(px[s], i);
      const avg = sma(px[s], i, 200);
      if (vol == null || avg == null || vol === 0) continue;
      inv[s] = { iv: 1 / vol, on: px[s][i] > avg };
      total += 1 / vol;
    }
    const w = {};
    for (const [s, v] of Object.entries(inv)) if (v.on) w[s] = v.iv / total;
    return w;
  };
}

function cryptoTrend(symbols) {
  return ({ px }, i) => {
    const w = {};
    for (const s of symbols) {
      const avg = sma(px[s], i, 200);
      if (avg != null && px[s][i] > avg) w[s] = 1 / symbols.length;
    }
    return w;
  };
}

function blend(parts) {
  return (panel, i) => {
    const w = {};
    for (const [share, rule] of parts) {
      for (const [s, v] of Object.entries(rule(panel, i))) w[s] = (w[s] || 0) + share * v;
    }
    return w;
  };
}

// ---- simulator: monthly rebalance, costs on turnover, optional vol targeting

function simulate(panel, rule, startIdx, { volTarget = null } = {}) {
  const { dates, px } = panel;
  let w = {};
  let scale = 1;
  const rets = [];
  const base = []; // unlevered daily returns, for the vol-target estimate
  let turnoverSum = 0;
  let levSum = 0;

  for (let i = startIdx; i < dates.length - 1; i++) {
    const newMonth = dates[i].slice(0, 7) !== dates[i + 1].slice(0, 7);
    let cost = 0;
    if (i === startIdx || newMonth) {
      const target = rule(panel, i);
      if (volTarget != null) {
        const recent = base.slice(-60);
        const vol = recent.length >= 20 ? stddev(recent) * Math.sqrt(PPY) : null;
        scale = vol ? Math.min(MAX_LEVERAGE, volTarget / vol) : 1;
      }
      const scaled = {};
      for (const [s, v] of Object.entries(target)) scaled[s] = v * scale;
      for (const s of new Set([...Object.keys(w), ...Object.keys(scaled)])) {
        const d = Math.abs((scaled[s] || 0) - (w[s] || 0));
        cost += d * (CRYPTO.includes(s) ? COST_CRYPTO : COST_EQUITY);
        turnoverSum += d;
      }
      w = scaled;
    }
    let r = 0;
    let gross = 0;
    for (const [s, v] of Object.entries(w)) {
      r += v * (px[s][i + 1] / px[s][i] - 1);
      gross += v;
    }
    base.push(scale > 0 ? r / scale : 0);
    const borrow = Math.max(0, gross - 1) * (BORROW_ANNUAL / PPY);
    rets.push(r - cost - borrow);
    levSum += gross;
    // drift weights with prices between rebalances
    const grow = 1 + r;
    if (grow > 0) for (const s of Object.keys(w)) w[s] = (w[s] * (px[s][i + 1] / px[s][i])) / grow;
  }
  const years = rets.length / PPY;
  return { rets, dates: dates.slice(startIdx + 1), turnoverPerYear: turnoverSum / years, avgGross: levSum / rets.length };
}

// ---- metrics

function stats(rets, dates) {
  let eq = 1;
  let peak = 1;
  let maxDd = 0;
  const byYear = {};
  for (let i = 0; i < rets.length; i++) {
    eq *= 1 + rets[i];
    if (eq > peak) peak = eq;
    maxDd = Math.max(maxDd, 1 - eq / peak);
    const y = dates[i].slice(0, 4);
    byYear[y] = (byYear[y] || 1) * (1 + rets[i]);
  }
  const years = rets.length / PPY;
  const sd = stddev(rets);
  const yearly = Object.fromEntries(Object.entries(byYear).map(([y, v]) => [y, v - 1]));
  const half = Math.floor(rets.length / 2);
  const cagrOf = (xs) => Math.pow(xs.reduce((a, r) => a * (1 + r), 1), PPY / xs.length) - 1;
  let hit30 = 0;
  let windows = 0;
  for (let i = PPY; i <= rets.length; i += 21) {
    const win = rets.slice(i - PPY, i).reduce((a, r) => a * (1 + r), 1) - 1;
    windows += 1;
    if (win >= 0.3) hit30 += 1;
  }
  return {
    cagr: eq > 0 ? Math.pow(eq, 1 / years) - 1 : -1,
    vol: sd * Math.sqrt(PPY),
    sharpe: sd === 0 ? 0 : (mean(rets) / sd) * Math.sqrt(PPY),
    maxDrawdown: maxDd,
    worstYear: Math.min(...Object.values(yearly)),
    yearly,
    cagrFirstHalf: cagrOf(rets.slice(0, half)),
    cagrSecondHalf: cagrOf(rets.slice(half)),
    share12mAbove30: windows ? hit30 / windows : 0,
  };
}

// Seeded block bootstrap of annualized growth: resample 21-day blocks.
function bootstrapCagr(rets, seed, n = 2000, block = 21) {
  let state = seed >>> 0;
  const rand = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 4294967296;
  };
  const out = [];
  for (let b = 0; b < n; b++) {
    let logSum = 0;
    let count = 0;
    while (count < rets.length) {
      const start = Math.floor(rand() * (rets.length - block));
      for (let k = 0; k < block && count < rets.length; k++, count++) {
        logSum += Math.log(Math.max(1e-9, 1 + rets[start + k]));
      }
    }
    out.push(Math.exp((logSum / rets.length) * PPY) - 1);
  }
  out.sort((a, b) => a - b);
  const q = (p) => out[Math.floor(p * (n - 1))];
  return { p05: q(0.05), p50: q(0.5), p95: q(0.95), pAbove30: out.filter((x) => x >= 0.3).length / n };
}

// ---- the pre-registered program list

const SIXTY_FORTY = hold({ SPY: 0.6, TLT: 0.4 });
const ETF_TREND = trendInvVol(ETFS);
const FULL_TREND = trendInvVol(FULL);
const BTC_TREND = cryptoTrend(['BTC-USD']);

const PROGRAMS = [
  { key: 'SPY hold', group: 'benchmark', rule: hold({ SPY: 1 }) },
  { key: '60/40 SPY/TLT', group: 'benchmark', rule: SIXTY_FORTY },
  { key: 'Equal-weight 12 ETFs', group: 'benchmark', rule: hold(Object.fromEntries(ETFS.map((s) => [s, 1 / ETFS.length]))) },
  { key: 'BTC hold', group: 'benchmark', rule: hold({ 'BTC-USD': 1 }) },

  { key: 'ETF momentum top3 12m', group: 'etf', rule: xsMomentum(ETFS, 252, 3) },
  { key: 'ETF momentum top3 6m', group: 'etf', rule: xsMomentum(ETFS, 126, 3) },
  { key: 'ETF momentum top5 12m', group: 'etf', rule: xsMomentum(ETFS, 252, 5) },
  { key: 'ETF dual momentum top3', group: 'etf', rule: xsMomentum(ETFS, 252, 3, { absFilter: true }) },
  { key: 'ETF trend inv-vol', group: 'etf', rule: ETF_TREND },
  { key: 'ETF trend, 10% vol target', group: 'etf', rule: ETF_TREND, opts: { volTarget: 0.1 } },

  { key: 'Full momentum top5 12m', group: 'full (hindsight universe)', rule: xsMomentum(FULL, 252, 5) },
  { key: 'Full momentum top5 6m', group: 'full (hindsight universe)', rule: xsMomentum(FULL, 126, 5) },
  { key: 'Full dual momentum top5', group: 'full (hindsight universe)', rule: xsMomentum(FULL, 252, 5, { absFilter: true }) },
  { key: 'Full trend inv-vol', group: 'full (hindsight universe)', rule: FULL_TREND },

  { key: 'BTC 200d trend', group: 'crypto', rule: BTC_TREND },
  { key: 'BTC+ETH 200d trend', group: 'crypto', rule: cryptoTrend(['BTC-USD', 'ETH-USD']) },
  { key: '80% ETF trend + 20% BTC trend', group: 'blend', rule: blend([[0.8, ETF_TREND], [0.2, BTC_TREND]]) },

  { key: '60/40 @ 20% vol', group: 'leveraged', rule: SIXTY_FORTY, opts: { volTarget: 0.2 } },
  { key: '60/40 @ 30% vol', group: 'leveraged', rule: SIXTY_FORTY, opts: { volTarget: 0.3 } },
  { key: 'ETF trend @ 20% vol', group: 'leveraged', rule: ETF_TREND, opts: { volTarget: 0.2 } },
  { key: 'ETF trend @ 30% vol', group: 'leveraged', rule: ETF_TREND, opts: { volTarget: 0.3 } },
  { key: 'Full trend @ 20% vol', group: 'leveraged', rule: FULL_TREND, opts: { volTarget: 0.2 } },
  { key: 'Full trend @ 30% vol', group: 'leveraged', rule: FULL_TREND, opts: { volTarget: 0.3 } },
  { key: 'Full trend @ 40% vol', group: 'leveraged', rule: FULL_TREND, opts: { volTarget: 0.4 } },
];

async function main() {
  const panel = await buildPanel();
  const startIdx = 273; // 252-day lookback + 21-day skip, same start for every program
  const results = PROGRAMS.map((p, k) => {
    const sim = simulate(panel, p.rule, startIdx, p.opts);
    return {
      key: p.key,
      group: p.group,
      ...stats(sim.rets, sim.dates),
      turnoverPerYear: sim.turnoverPerYear,
      avgGross: sim.avgGross,
      bootstrap: bootstrapCagr(sim.rets, 1000 + k),
      rets: sim.rets,
    };
  });

  // Deflated Sharpe: every non-benchmark program is a trial.
  const trials = results.filter((r) => r.group !== 'benchmark');
  const trialSharpes = trials.map((r) => mean(r.rets) / stddev(r.rets));
  for (const r of trials) r.dsr = deflatedSharpe(trialSharpes, r.rets).dsr;
  const survivors = trials.filter((r) => r.dsr != null && r.dsr > 0.95);

  const spy = results.find((r) => r.key === 'SPY hold');
  const span = `${panel.dates[startIdx + 1]} to ${panel.dates[panel.dates.length - 1]}`;
  const years = (results[0].rets.length / PPY).toFixed(1);
  const above30 = results.filter((r) => r.cagr >= 0.3);

  const row = (r) =>
    `| ${r.key} | ${pct(r.cagr)} | ${pct(r.vol)} | ${r.sharpe.toFixed(2)} | ${pct(-r.maxDrawdown)} | ${pct(r.worstYear)} | ${pct(r.cagrFirstHalf)} / ${pct(r.cagrSecondHalf)} | ${pct(r.bootstrap.p05)} to ${pct(r.bootstrap.p95)} | ${(r.bootstrap.pAbove30 * 100).toFixed(0)}% | ${r.avgGross.toFixed(2)}x | ${r.dsr == null ? '-' : r.dsr.toFixed(2)} |`;
  const header =
    '| Program | CAGR | Vol | Sharpe | Max DD | Worst year | CAGR 1st / 2nd half | Bootstrap 5-95% CAGR | P(CAGR ≥ 30%) | Avg gross | DSR |\n|---|---|---|---|---|---|---|---|---|---|---|';
  const groups = [...new Set(results.map((r) => r.group))];

  const md = [
    '# Program Lab — what portfolio-level programs actually returned',
    '',
    `*${results.length} pre-registered programs on the 10-year deep history (${span}, ${years} years after the lookback warm-up). Monthly rebalance, signals from the prior close, costs and borrowing charged. Regenerate: \`./scripts/programs.sh\`.*`,
    '',
    '## Verdict on the 30-100% target',
    '',
    above30.length === 0
      ? 'No program reached a 30% compound annual return over the full period.'
      : `${above30.length} of ${results.length} programs compounded at 30% or more: ${above30.map((r) => `${r.key} (${pct(r.cagr)}, max drawdown ${pct(-r.maxDrawdown)}, worst year ${pct(r.worstYear)})`).join('; ')}.`,
    '',
    `Deflated Sharpe survivors (DSR > 0.95 across the ${trials.length} non-benchmark trials): **${survivors.length}**${survivors.length ? ` — ${survivors.map((r) => r.key).join(', ')}` : ''}. SPY buy-and-hold over the same period: ${pct(spy.cagr)} CAGR, Sharpe ${spy.sharpe.toFixed(2)}, max drawdown ${pct(-spy.maxDrawdown)}.`,
    '',
    '## Results',
    '',
    ...groups.flatMap((g) => [`### ${g}`, '', header, ...results.filter((r) => r.group === g).map(row), '']),
    '## How to read this',
    '',
    '1. **CAGR 1st / 2nd half** splits the period in two. A program whose return sits mostly in one half was riding one regime, not a repeatable edge.',
    '2. **Bootstrap 5-95%** resamples 21-day blocks of the program\'s own history. A wide band means the headline CAGR is one draw from a wide range.',
    '3. **The "full" universe was picked in hindsight.** Its stock and crypto names were known winners when the list was built, so momentum and trend programs on it are flattered. The ETF rows are the fair test.',
    '4. **Leverage scales return and drawdown together.** It raises CAGR only while Sharpe holds up, and the borrowing cost and volatility drag grow with it.',
    '5. **Prices exclude dividends and cash earns 0**, which understates the equity and bond programs by roughly their yield. The leveraged rows pay 5%/yr to borrow but collect no dividends or coupons, so they are biased low; read them as a floor, not a fair estimate.',
    '6. **Nothing here is a forecast or a recommendation.** It describes one 9-year path that included a long equity bull market and two crypto cycles.',
    '',
  ].join('\n');

  await writeFile(path.resolve(process.cwd(), 'PROGRAMS.md'), md);
  const json = {
    generatedAt: new Date().toISOString(),
    span,
    assumptions: { costEquity: COST_EQUITY, costCrypto: COST_CRYPTO, borrowAnnual: BORROW_ANNUAL, maxLeverage: MAX_LEVERAGE, rebalance: 'monthly' },
    dsrSurvivors: survivors.map((r) => r.key),
    programs: results.map(({ rets, ...rest }) => rest),
  };
  await writeFile(path.resolve(process.cwd(), 'src', 'data', 'programs.json'), JSON.stringify(json, null, 2));

  console.log(md.split('## How to read this')[0]);
  console.log(`Wrote PROGRAMS.md and src/data/programs.json`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
