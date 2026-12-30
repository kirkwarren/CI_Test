// The parts of the shared X posts that held up best, combined into one book.
// Rules fixed before the first run; nothing below was tuned afterwards.
//  Sleeves  ETFs: long-only maximum Sharpe of 12 ETFs on the past 252 days, monthly.
//           BTC trend: hold BTC above its 200-day average, otherwise T-bills.
//           Carry: hold BTC and ETH, short the same dollars of perpetual, half each.
//  Mix      1/volatility over 90 days, monthly; each crypto sleeve at most 25%.
//  Size     as is (no borrowing), or scaled monthly by a 5-day GARCH forecast to
//           12/20/30/40% volatility, at most 4x, borrowing at T-bills + 1.5%.
//  Timing   every decision uses data one full day older than the price it trades at.
//  Costs    ETFs 0.10%, BTC 0.25%, carry 0.35% of the amount traded.
//  Tests    (1) ETF sleeve on 2005-12 to 2016-12, which this project had never
//           looked at: passes if it beats SPY and equal weight on Sharpe and its
//           alpha to equal weight has t > 2. (2) Combined book against SPY: t > 3.
//  Record   weights are appended to data/bestof/ledger.json once a month and are
//           scored only on prices after the day they were written.
import { mkdir, readFile, writeFile } from 'node:fs/promises';

import { alphaRegression, correlation } from '../src/engine/alphaGate';
import { cappedInverseVol, growthAt, runBook, sharpeFor } from '../src/engine/bestof';
import { toDays } from '../src/engine/funding';
import { mean, stddev } from '../src/engine/metrics';
import { maxSharpe } from '../src/engine/models';
import { makeRng } from '../src/engine/random';
import { garchVol, windowVol } from '../src/engine/volforecast';

const ETFS = ['SPY', 'QQQ', 'IWM', 'EFA', 'EEM', 'TLT', 'GLD', 'XLE', 'XLF', 'XLK', 'XLV', 'VNQ'];
const CAPS = { btc: 0.25, carry: 0.25 };
const COSTS = { etf: 0.001, btc: 0.0025, carry: 0.0035 };
const NAMES = { etf: 'ETFs', btc: 'BTC trend', carry: 'Carry' };
const TARGETS = [0.12, 0.2, 0.3, 0.4];
const MAXLEV = 4;
const SPREAD = 0.015 / 252;
const pct = (x, d = 1) => `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%`;
const f2 = (x) => x.toFixed(2);
const csv = async (f) => (await readFile(f, 'utf8')).trim().split('\n').slice(1).map((l) => l.split(','));
const sum = (a) => a.reduce((x, y) => x + y, 0);

function perf(r, cash) {
  let e = 1; let p = 1; let d = 0;
  for (const x of r) { e *= 1 + x; p = Math.max(p, e); d = Math.min(d, e / p - 1); }
  const ex = r.map((x, i) => x - cash[i]);
  return { cagr: e ** (252 / r.length) - 1, vol: stddev(r) * Math.sqrt(252), sharpe: (mean(ex) / stddev(ex)) * Math.sqrt(252), fall: d, end: e };
}

// 90% range of the yearly return, resampling 21-day blocks.
function range(r) {
  const rnd = makeRng(5);
  const out = [];
  for (let n = 0; n < 2000; n++) {
    let g = 0;
    for (let k = 0; k < r.length; k += 21) { const s = Math.floor(rnd() * r.length); for (let j = 0; j < 21; j++) g += Math.log(Math.max(1e-9, 1 + r[(s + j) % r.length])); }
    out.push(Math.exp((g * 252) / (Math.ceil(r.length / 21) * 21)) - 1);
  }
  out.sort((a, b) => a - b);
  return { lo: out[100], hi: out[1899], p30: out.filter((x) => x >= 0.3).length / out.length };
}

async function main() {
  // ETF total returns and cash on one calendar.
  const px = {};
  for (const s of ETFS) px[s] = await csv(`data/total/${s}.csv`);
  const dates = px.SPY.map((r) => r[0]);
  const n = dates.length;
  const R = Object.fromEntries(ETFS.map((s) => [s, px[s].map((r, i) => (i ? (+r[1] + +r[2]) / +px[s][i - 1][1] - 1 : 0))]));
  const bills = await csv('data/total/TBILL.csv');
  let b = 0;
  const cash = dates.map((d, i) => {
    while (b + 1 < bills.length && bills[b + 1][0] < d) b += 1;
    return i ? (+bills[b][1] / 100) * ((Date.parse(d) - Date.parse(dates[i - 1])) / 86400000 / 365) : 0;
  });
  const newMonth = dates.map((d, i) => i > 0 && d.slice(0, 7) !== dates[i - 1].slice(0, 7));
  const START = 254;

  // Sleeve 1. `etfW[i]` is held from the close of day i-1, from data to i-2.
  const etfTarget = (i) => maxSharpe(ETFS.map((s) => R[s].slice(i - 253, i - 1).map((x, k) => x - cash[i - 253 + k])));
  const etfRule = (rule) => runBook({ rets: R, cash, from: START, costs: Object.fromEntries(ETFS.map((s) => [s, COSTS.etf])), decide: (i) => (i === START || newMonth[i] ? Object.fromEntries(rule(i).map((x, k) => [ETFS[k], x])) : null) }).rets;
  const pad = (r) => [...Array(START).fill(0), ...r];
  const etf = pad(etfRule(etfTarget));
  const equal = pad(etfRule(() => ETFS.map(() => 1 / ETFS.length)));
  const invvol = pad(etfRule((i) => { const v = ETFS.map((s) => 1 / stddev(R[s].slice(i - 253, i - 1))); return v.map((x) => x / sum(v)); }));
  const mix = pad(runBook({ rets: { SPY: R.SPY, TLT: R.TLT }, cash, from: START, costs: { SPY: 0.001, TLT: 0.001 }, decide: (i) => (i === START || newMonth[i] ? { SPY: 0.6, TLT: 0.4 } : null) }).rets);

  // Sleeves 2 and 3 are daily including weekends; compound onto the ETF calendar.
  const onto = (map) => dates.map((d, i) => {
    if (!i) return null;
    let g = 1;
    for (let t = Date.parse(dates[i - 1]) + 86400000; t <= Date.parse(d); t += 86400000) { const x = map.get(new Date(t).toISOString().slice(0, 10)); if (x == null) return null; g *= 1 + x; }
    return g - 1;
  });
  // Deep weekly file, then the newer days from the daily file.
  const deep = await csv('data/history/BTC-USD.csv');
  const btcBars = [...deep, ...(await csv('data/BTC-USD.csv')).filter((x) => x[0] > deep.at(-1)[0])];
  btcBars.forEach((x, i) => { if (i && Date.parse(x[0]) - Date.parse(btcBars[i - 1][0]) !== 86400000) throw new Error(`BTC: gap before ${x[0]}`); });
  const bc = btcBars.map((r) => +r[4]);
  const btcMap = new Map();
  let held = 0;
  b = 0;
  let btcNow = 0;
  for (let i = 201; i < bc.length; i++) {
    while (b + 1 < bills.length && bills[b + 1][0] < btcBars[i][0]) b += 1;
    const want = bc[i - 2] > mean(bc.slice(i - 201, i - 1)) ? 1 : 0;
    btcMap.set(btcBars[i][0], (want ? bc[i] / bc[i - 1] - 1 : +bills[b][1] / 36500) - Math.abs(want - held) * COSTS.btc);
    held = want;
    btcNow = bc[i] > mean(bc.slice(i - 199, i + 1)) ? 1 : 0;
  }
  const btc = onto(btcMap);
  const legs = [];
  for (const c of ['BTC', 'ETH']) legs.push(new Map(toDays((await csv(`data/funding/${c}.csv`)).map(([t, index, perp, f1, f8]) => ({ t: Date.parse(`${t}:00:00Z`), index: +index, perp: +perp, f1: +f1, f8: +f8 }))).map((d) => [new Date(d.t - 1).toISOString().slice(0, 10), d.carry])));
  const carryMap = new Map([...legs[0]].filter(([d]) => legs[1].has(d)).map(([d, x]) => [d, (x + legs[1].get(d)) / 2]));
  const carry = onto(carryMap);

  // Test 1: the ETF sleeve, on years never used here before and since.
  const era = (a, z) => dates.map((d, i) => i).filter((i) => i >= START && dates[i] >= a && dates[i] <= z);
  const pick = (r, ix) => ix.map((i) => r[i]);
  const unseen = era('2005-12-01', '2016-12-23');
  const later = era('2016-12-24', '2099');
  const L = [];
  const books1 = [['Maximum Sharpe', etf], ['Equal weight', equal], ['Inverse volatility', invvol], ['60% SPY, 40% TLT', mix], ['SPY', R.SPY]];
  const t1 = alphaRegression(pick(etf, unseen).map((x, k) => x - cash[unseen[k]]), pick(equal, unseen).map((x, k) => x - cash[unseen[k]]));
  const s1 = books1.map(([, r]) => perf(pick(r, unseen), pick(cash, unseen)).sharpe);
  const pass1 = s1[0] > s1[1] && s1[0] > s1[4] && t1.t > 2;
  L.push('## Test 1: the ETF part on years we had never looked at', '', `The maximum-Sharpe rule looked best on 2017-2026 data in MODELS.md. ${dates[unseen[0]]} to ${dates[unseen.at(-1)]} is a fair test because no earlier study here used it.`, '', '| Portfolio | Unseen years: yearly return | Sharpe | Worst fall | Since then: yearly return | Sharpe | Worst fall |', '|---|---|---|---|---|---|---|');
  for (const [name, r] of books1) { const x = perf(pick(r, unseen), pick(cash, unseen)); const y = perf(pick(r, later), pick(cash, later)); L.push(`| ${name} | ${pct(x.cagr)} | ${f2(x.sharpe)} | ${pct(x.fall)} | ${pct(y.cagr)} | ${f2(y.sharpe)} | ${pct(y.fall)} |`); }
  L.push('', `Alpha to equal weight in the unseen years: ${pct(t1.alpha)} a year, t ${f2(t1.t)} (needed 2). **Result: ${pass1 ? 'pass' : 'fail'}.**`, '');

  // The combined book, from the first day all sleeves have 90 days of history.
  const S = { etf, btc, carry };
  const first = Math.max(...Object.values(S).map((r) => r.findIndex((x, i) => i >= START && x != null)));
  let last = n - 1;
  while (Object.values(S).some((r) => r[last] == null)) last -= 1;
  for (let i = first; i <= last; i++) for (const [k, r] of Object.entries(S)) if (r[i] == null) throw new Error(`${k}: no return on ${dates[i]}`);
  const start = first + 92;
  const mixAt = (i) => cappedInverseVol(Object.fromEntries(Object.entries(S).map(([k, r]) => [k, windowVol(r.slice(i - 91, i - 1))])), CAPS); // data to i-2
  const scaleAt = (i, w, target) => {
    const past = [];
    for (let k = Math.max(first, i - 1 - 756); k <= i - 2; k++) past.push(sum(Object.keys(w).map((s) => w[s] * S[s][k])));
    return Math.min(MAXLEV, target / garchVol(past));
  };
  const cut = Object.fromEntries(Object.entries(S).map(([k, r]) => [k, r.slice(0, last + 1)]));
  const C = cash.slice(0, last + 1);
  const mixes = {};
  for (let i = start; i <= last; i++) if (i === start || newMonth[i]) mixes[i] = mixAt(i);
  const book = (target) => runBook({ rets: cut, cash: C, from: start, costs: COSTS, spread: SPREAD, decide: (i) => { const w = mixes[i]; if (!w) return null; const x = target ? scaleAt(i, w, target) : 1; return Object.fromEntries(Object.entries(w).map(([s, v]) => [s, v * x])); } });
  const c = C.slice(start);
  const seg = (r) => r.slice(start, last + 1);
  const plain = book(null);
  const levels = TARGETS.map((t) => [t, book(t)]);
  const row = (name, r, gross) => { const p = perf(r, c); const g = range(r); return `| ${name} | ${pct(p.cagr)} | ${pct(p.vol).slice(1)} | ${f2(p.sharpe)} | ${pct(p.fall)} | ${pct(g.lo)} to ${pct(g.hi)} | ${Math.round(g.p30 * 100)}% | ${gross ? `${f2(mean(gross))}x` : '1.00x'} |`; };
  const a = alphaRegression(plain.rets.map((x, i) => x - c[i]), seg(R.SPY).map((x, i) => x - c[i]));
  const p0 = perf(plain.rets, c);
  L.push('## Test 2: the parts combined', '', `${dates[start]} to ${dates[last]}, ${(plain.rets.length / 252).toFixed(1)} years. The start is set by funding data.`, '', '| Book | Yearly return | Volatility | Sharpe | Worst fall | 90% range of yearly return | Chance of 30%+ a year | Average exposure |', '|---|---|---|---|---|---|---|---|');
  L.push(row('**Combined, no borrowing**', plain.rets, plain.gross));
  for (const [t, x] of levels) L.push(row(`Combined at ${t * 100}% volatility`, x.rets, x.gross));
  for (const k of Object.keys(S)) L.push(row(`Only ${NAMES[k]}`, seg(S[k])));
  L.push(row('60% SPY, 40% TLT', seg(mix)), row('SPY', seg(R.SPY)));
  L.push('', `Alpha to SPY without borrowing: ${pct(a.alpha)} a year, t ${f2(a.t)} (needed 3), beta ${f2(a.beta)}. **Result: ${a.t > 3 ? 'pass' : 'fail'}.**`, '');
  // Stress checks: rebuild the book with one thing made worse.
  const rebuild = (parts, { caps = CAPS, target = null, spread = SPREAD, mult = 1 } = {}) => {
    const T = Object.fromEntries(Object.entries(parts).map(([k, r]) => [k, r.slice(0, last + 1)]));
    return runBook({ rets: T, cash: C, from: start, costs: Object.fromEntries(Object.entries(COSTS).map(([k, x]) => [k, x * mult])), spread,
      decide: (i) => {
        if (i !== start && !newMonth[i]) return null;
        const w = cappedInverseVol(Object.fromEntries(Object.entries(T).map(([k, r]) => [k, windowVol(r.slice(i - 91, i - 1))])), caps);
        if (!target) return w;
        const past = [];
        for (let k = Math.max(first, i - 757); k <= i - 2; k++) past.push(sum(Object.keys(w).map((q) => w[q] * T[q][k])));
        const x = Math.min(MAXLEV, target / garchVol(past));
        return Object.fromEntries(Object.entries(w).map(([q, v]) => [q, v * x]));
      } }).rets;
  };
  const deadCarry = carry.map((x, i) => (x == null ? null : x - 0.06 / 252));
  const checks = [
    ['As tested', plain.rets, levels[2][1].rets],
    ['Without BTC trend', ...[null, 0.3].map((target) => rebuild({ etf, carry }, { target }))],
    ['Without carry', ...[null, 0.3].map((target) => rebuild({ etf, btc }, { target }))],
    ['Carry earns 6 points a year less (about zero)', ...[null, 0.3].map((target) => rebuild({ etf, btc, carry: deadCarry }, { target }))],
    ['Equal-weight ETFs instead of maximum Sharpe', ...[null, 0.3].map((target) => rebuild({ etf: equal, btc, carry }, { target }))],
    ['Costs doubled, borrowing at T-bills + 5%', ...[null, 0.3].map((target) => rebuild(S, { target, mult: 2, spread: 0.05 / 252 }))],
  ];
  const cells = (r, ix) => { const q = perf(ix ? ix.map((i) => r[i]) : r, ix ? ix.map((i) => c[i]) : c); return `${pct(q.cagr)} | ${f2(q.sharpe)} | ${pct(q.fall)}`; };
  const no2020 = plain.rets.map((_, i) => i).filter((i) => !dates[start + i].startsWith('2020'));
  L.push('**Added after seeing the result, to try to break it:**', '', '| Change | No borrowing: yearly return | Sharpe | Worst fall | At 30% volatility: yearly return | Sharpe | Worst fall |', '|---|---|---|---|---|---|---|',
    ...checks.map(([name, x, y]) => `| ${name} | ${cells(x)} | ${cells(y)} |`), `| Leaving out 2020 | ${cells(plain.rets, no2020)} | ${cells(levels[2][1].rets, no2020)} |`, `| SPY leaving out 2020 | ${cells(seg(R.SPY), no2020)} | - | - | - |`, '');
  const half = Math.floor(plain.rets.length / 2);
  const ys = [...new Set(dates.slice(start, last + 1).map((d) => d.slice(0, 4)))];
  const yr = (r, y) => pct(r.filter((_, i) => dates[start + i].startsWith(y)).reduce((g, x) => g * (1 + x), 1) - 1);
  L.push(`Sharpe in the first half ${f2(perf(plain.rets.slice(0, half), c.slice(0, half)).sharpe)}, second half ${f2(perf(plain.rets.slice(half), c.slice(half)).sharpe)}. Correlations: ETFs and BTC trend ${f2(correlation(seg(etf), seg(btc)))}, ETFs and carry ${f2(correlation(seg(etf), seg(carry)))}, BTC trend and carry ${f2(correlation(seg(btc), seg(carry)))}.`, '',
    `| Year | ${ys.join(' | ')} |`, `|---|${ys.map(() => '---').join('|')}|`, `| Combined | ${ys.map((y) => yr(plain.rets, y)).join(' | ')} |`, `| SPY | ${ys.map((y) => yr(seg(R.SPY), y)).join(' | ')} |`, '', `First and last years are partial.`, '');
  const rf = Math.log(perf(c, c.map(() => 0)).end) / (c.length / 252);
  L.push('## What 30% and 60% a year would take', '', `Compound growth is roughly cash + Sharpe x volatility - volatility squared / 2. Cash averaged ${pct(rf).slice(1)} here. The combined book's Sharpe is ${f2(p0.sharpe)}.`, '', '| Volatility | Sharpe needed for 30% a year | For 60% a year |', '|---|---|---|', ...[0.1, 0.2, 0.3, 0.4].map((v) => `| ${v * 100}% | ${f2(sharpeFor(0.3, v, rf))} | ${f2(sharpeFor(0.6, v, rf))} |`), '',
    `Backtested Sharpes usually shrink. If this one halves to ${f2(p0.sharpe / 2)}, the 30% volatility version would grow about ${pct(growthAt(p0.sharpe / 2, 0.3, rf))} a year, before the extra cost of borrowing.`, '');

  // Forward record.
  await mkdir('data/bestof', { recursive: true });
  let ledger = [];
  try { ledger = JSON.parse(await readFile('data/bestof/ledger.json', 'utf8')); } catch (e) { if (e.code !== 'ENOENT') throw e; }
  const written = new Date().toISOString().slice(0, 10);
  if ((Date.parse(written) - Date.parse(dates[last])) / 86400000 > 6) throw new Error(`data ends ${dates[last]}; refresh before recording`);
  if (!ledger.length || ledger.at(-1).written.slice(0, 7) !== written.slice(0, 7)) {
    const next = last + 2; // mixAt and scaleAt read data up to next-2 = last
    const w = mixAt(next);
    const inner = maxSharpe(ETFS.map((s) => R[s].slice(last - 251, last + 1).map((x, k) => x - cash[last - 251 + k])));
    const r4 = (x) => Math.round(x * 1e4) / 1e4;
    ledger.push({ written, dataTo: dates[last], sleeves: Object.fromEntries(Object.entries(w).map(([k, x]) => [k, r4(x)])), etfs: Object.fromEntries(ETFS.map((s, k) => [s, r4(inner[k])]).filter(([, x]) => x > 0)), btcHeld: Boolean(btcNow), scaleTo20: r4(scaleAt(next, w, 0.2)) });
    await writeFile('data/bestof/ledger.json', `${JSON.stringify(ledger, null, 1)}\n`);
  }
  // Bought at the first close after the entry was written, so nothing is known early.
  const buy = ledger.map((e) => dates.findIndex((d) => d > e.written));
  const live = (scaled) => {
    if (buy[0] < 0 || buy[0] >= last) return null;
    const from = buy[0] + 1;
    const etfLive = [...Array(from).fill(0), ...runBook({ rets: Object.fromEntries(ETFS.map((s) => [s, R[s].slice(0, last + 1)])), cash: C, from, costs: Object.fromEntries(ETFS.map((s) => [s, COSTS.etf])), decide: (i) => { const k = buy.lastIndexOf(i - 1); return k < 0 ? null : ledger[k].etfs; } }).rets];
    return { from, r: runBook({ rets: { ...cut, etf: etfLive }, cash: C, from, costs: COSTS, spread: SPREAD, decide: (i) => { const k = buy.lastIndexOf(i - 1); if (k < 0) return null; const x = scaled ? ledger[k].scaleTo20 : 1; return Object.fromEntries(Object.entries(ledger[k].sleeves).map(([s, v]) => [s, v * x])); } }).rets };
  };
  const now = ledger.at(-1);
  const p = live(false);
  L.push('## Paper record', '', `Started ${ledger[0].written}. Weights are written once a month, bought at the next close, and never edited. This is the only part that cannot be flattered by hindsight.`, '', `| Written ${now.written} | Share |`, '|---|---|',
    ...Object.entries(now.etfs).sort((x, y) => y[1] - x[1]).map(([s, x]) => `| ${s} | ${pct(x * now.sleeves.etf).slice(1)} |`), `| ${now.btcHeld ? 'BTC (above its 200-day average)' : 'T-bills (BTC is below its 200-day average)'} | ${pct(now.sleeves.btc).slice(1)} |`, `| BTC and ETH carry | ${pct(now.sleeves.carry).slice(1)} |`, '', `The 20% volatility version holds ${f2(now.scaleTo20)} times these amounts.`, '');
  if (p) { const q = live(true); const g = (r) => pct(r.reduce((x, y) => x * (1 + y), 1) - 1, 2); L.push(`Since ${dates[p.from - 1]} (${p.r.length} trading days): combined ${g(p.r)}, 20% volatility version ${g(q.r)}, SPY ${g(R.SPY.slice(p.from, last + 1))}.`, ''); } else L.push('No results yet.', '');
  const md = ['# Best-of book: the strongest parts of the shared posts, combined', '', '*Total returns with dividends and T-bill interest, after costs. Regenerate: `NODE_USE_ENV_PROXY=1 node scripts/fetch-total.mjs && NODE_USE_ENV_PROXY=1 node scripts/fetch-funding.mjs && ./scripts/bestof.sh`.*', '', 'Parts used: the maximum-Sharpe portfolio and GARCH sizing ("AI quant team" post), Bitcoin and Ether funding carry ("one-person quant lab" post), the Bitcoin 200-day trend (closest to passing the "AI hedge fund" gate), and that gate\'s position caps and pass marks.', '', 'An independent rebuild in Python (`scripts/bestof_verify.py`) gives the same results: within 0.1 points a year without borrowing and 0.2 with it.', '', ...L,
    '## Limits', '', '1. The three parts were chosen because they tested best on 2017-2026 data, so Test 2 is flattered. Only Test 1 and the paper record are not.', '2. "Chance of 30%+" reshuffles this same 7-year history. It is not the chance of earning 30% in future.', '3. The 12 ETFs are funds that exist and are popular today.', '4. Carry keeps coins on one exchange. An exchange failure would not show here, which is why it is capped.', '5. Borrowing at T-bills + 1.5% with no forced selling is generous for an individual, above all against crypto.', '6. Taxes are ignored. Not a forecast or a recommendation.', ''].join('\n');
  await writeFile('BEST-OF.md', md);
  console.log(md);
}
main().catch((e) => { console.error(e); process.exit(1); });
