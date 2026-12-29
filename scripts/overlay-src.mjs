// Should the weekly allocation measure volatility differently? Replays the
// live rules (src/engine/allocation.js) every week on the deep history and
// swaps only the volatility estimate behind the 12% overlay.
//
// Decision rule, fixed before the first run. Recommend a change only if the
// new estimate (1) forecasts next week's variance better with t > 2, and (2)
// after costs has a Sharpe and a worst fall no worse than the live overlay.
import { readFile, readdir, writeFile } from 'node:fs/promises';
import path from 'node:path';

import { ALLOCATION_RULES, buildAllocation } from '../src/engine/allocation';
import { inferPeriodsPerYear, parseCsvBars } from '../src/engine/loader';
import { mean, stddev } from '../src/engine/metrics';
import { makeRng } from '../src/engine/random';
import { qlike } from '../src/engine/models';
import { rankAssets, screenAsset } from '../src/engine/screener';
import { ewmaVol, garchVol, portfolioReturns, windowVol } from '../src/engine/volforecast';

const HIST = path.resolve('data/history');
const LOOK = 752; // the live screen's three-year window
const pct = (x, d = 1) => `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%`;
const f2 = (x) => x.toFixed(2);
const isCrypto = (s) => s.endsWith('-USD');
const week = (d) => Math.floor((Date.parse(d) / 86400000 + 3) / 7);
const METHODS = [
  ['No overlay', null],
  ['Live: 90-day window', (r) => windowVol(r, ALLOCATION_RULES.volLookbackDays)],
  ['Exponential (0.94)', (r) => ewmaVol(r)],
  ['GARCH(1,1), 5 days ahead', (r) => garchVol(r)],
];

function perf(r) {
  let e = 1; let p = 1; let d = 0;
  for (const x of r) { e *= 1 + x; p = Math.max(p, e); d = Math.min(d, e / p - 1); }
  return { cagr: e ** (252 / r.length) - 1, vol: stddev(r) * Math.sqrt(252), sharpe: (mean(r) / stddev(r)) * Math.sqrt(252), fall: d };
}

// 95% range of a Sharpe difference, resampling the same 21-day blocks of both.
function sharpeGap(a, b) {
  const rnd = makeRng(21);
  const out = [];
  for (let n = 0; n < 2000; n++) {
    const x = [];
    const y = [];
    while (x.length < a.length) {
      const s = Math.floor(rnd() * a.length);
      for (let k = 0; k < 21; k++) { x.push(a[(s + k) % a.length]); y.push(b[(s + k) % a.length]); }
    }
    out.push(perf(x).sharpe - perf(y).sharpe);
  }
  out.sort((p, q) => p - q);
  return `${f2(out[50])} to ${f2(out[1949])}`;
}

async function main() {
  const assets = {};
  for (const f of (await readdir(HIST)).filter((x) => x.endsWith('.csv'))) {
    const s = f.slice(0, -4);
    const bars = parseCsvBars(await readFile(path.join(HIST, f), 'utf8'), s);
    assets[s] = { s, bars, ppy: inferPeriodsPerYear(bars), at: new Map(bars.map((b, i) => [b.date, i])) };
  }
  const dates = assets.SPY.bars.map((b) => b.date);
  const closes = {};
  for (const a of Object.values(assets)) {
    let last = null;
    closes[a.s] = dates.map((d) => { const i = a.at.get(d); if (i != null) last = a.bars[i].close; return last; });
  }
  const live = METHODS.map(() => ({ w: {}, rets: [], scales: [], loss: [], turnover: 0 }));
  const days = [];
  const weeks = [];
  for (let i = LOOK; i < dates.length - 1; i++) {
    if (week(dates[i]) === week(dates[i + 1])) continue;
    let end = i + 1;
    while (end + 1 < dates.length && week(dates[end + 1]) === week(dates[i + 1])) end += 1;
    const screens = [];
    for (const a of Object.values(assets)) {
      const k = a.at.get(dates[i]);
      const n = isCrypto(a.s) ? 1095 : LOOK;
      if (k == null || k < n - 1) continue;
      screens.push(screenAsset(a.bars.slice(k - n + 1, k + 1), { symbol: a.s, assetClass: isCrypto(a.s) ? 'crypto' : 'equity', periodsPerYear: a.ppy }));
    }
    const ranked = rankAssets(screens).assets;
    const alloc = buildAllocation({
      volsBySymbol: Object.fromEntries(ranked.map((a) => [a.symbol, a.annVol])),
      screenTop: ranked.filter((a) => a.assetClass !== 'crypto').map((a) => a.symbol),
      cryptoAbove200d: ranked.find((a) => a.symbol === 'BTC-USD')?.above200d ?? false,
    });
    const base = Object.fromEntries(alloc.allocations.map((l) => [l.symbol, l.weight]));
    const past = portfolioReturns(closes, base, i - LOOK + 2, i);
    const next = portfolioReturns(closes, base, i, end);
    weeks.push(dates[i + 1]);
    const real = Math.max(1e-8, mean(next.map((x) => x * x)));
    METHODS.forEach(([, est], m) => {
      const L = live[m];
      const v = est ? est(past) : null;
      const scale = v ? Math.min(1, ALLOCATION_RULES.portfolioVolTarget / v) : 1;
      if (v) L.loss.push(qlike(real, v ** 2 / 252));
      L.scales.push(scale);
      const target = Object.fromEntries(Object.entries(base).map(([s, x]) => [s, x * scale]));
      let fee = 0;
      for (const s of new Set([...Object.keys(L.w), ...Object.keys(target)])) {
        const d = Math.abs((target[s] || 0) - (L.w[s] || 0));
        L.turnover += d;
        fee += d * (isCrypto(s) ? 0.0025 : 0.001);
      }
      L.w = target;
      for (let k = i + 1; k <= end; k++) {
        let g = 0;
        for (const s of Object.keys(L.w)) g += L.w[s] * (closes[s][k] / closes[s][k - 1] - 1);
        for (const s of Object.keys(L.w)) L.w[s] = (L.w[s] * (closes[s][k] / closes[s][k - 1])) / (1 + g);
        L.rets.push(g - (k === i + 1 ? fee : 0));
        if (m === 0) days.push(dates[k]);
      }
    });
  }
  const years = days.length / 252;
  const now = perf(live[1].rets);
  const rows = METHODS.map(([name, est], m) => {
    const L = live[m];
    const p = perf(L.rets);
    const gain = est && m > 1 ? live[1].loss.map((x, k) => x - L.loss[k]) : null;
    const t = gain ? (mean(gain) / stddev(gain)) * Math.sqrt(gain.length) : null;
    const change = gain ? t > 2 && p.sharpe >= now.sharpe && p.fall >= now.fall : null;
    return { name, p, L, t, change };
  });
  const cut = Math.floor(days.length / 2);
  const md = ['# Overlay study: how should the weekly allocation measure risk?', '',
    `*The live rules replayed for ${live[0].scales.length} weeks, ${days[0]} to ${days.at(-1)}, after costs. Only the volatility estimate changes. Regenerate: \`./scripts/overlay.sh\`.*`, '',
    'A change is recommended only if the new estimate forecasts next week\'s variance better (t above 2) and its Sharpe and worst fall are no worse than now. That rule was fixed before the first run.', '',
    '| Volatility estimate | Forecast loss | t vs live | Yearly return | Volatility | Sharpe | Worst fall | Traded per year | Average size | Verdict |', '|---|---|---|---|---|---|---|---|---|---|',
    ...rows.map((r) => `| ${r.name} | ${r.L.loss.length ? mean(r.L.loss).toFixed(3) : '-'} | ${r.t == null ? '-' : f2(r.t)} | ${pct(r.p.cagr)} | ${pct(r.p.vol).slice(1)} | ${f2(r.p.sharpe)} | ${pct(r.p.fall)} | ${f2(r.L.turnover / years)}x | ${pct(mean(r.L.scales), 0).slice(1)} | ${r.change == null ? '-' : r.change ? '**recommend**' : 'keep live'} |`),
    '', '## Consistency', '', `| Volatility estimate | Sharpe, to ${days[cut - 1]} | Sharpe, after | Fall in Feb-Mar 2020 | Fall in 2022 | Fall since Oct 2026 |`, '|---|---|---|---|---|---|',
    ...rows.map((r) => { const part = (a, b) => perf(r.L.rets.filter((_, k) => days[k] >= a && days[k] <= b)).fall; return `| ${r.name} | ${f2(perf(r.L.rets.slice(0, cut)).sharpe)} | ${f2(perf(r.L.rets.slice(cut)).sharpe)} | ${pct(part('2020-02-19', '2020-03-31'))} | ${pct(part('2022-01-01', '2022-12-31'))} | ${pct(part('2026-10-01', '2027-12-31'))} |`; }),
    '', '## Added after seeing the results', '', 'The change passes the rule, so these checks ask how solid that is.', '', '| Volatility estimate | Sharpe minus live, 95% range | Sharpe without 2020 | t of the forecast gain without 2020 |', '|---|---|---|---|',
    ...rows.map((r, m) => {
      const keep = r.L.rets.filter((_, k) => !days[k].startsWith('2020'));
      const g = m > 1 ? live[1].loss.map((x, k) => x - r.L.loss[k]).filter((_, k) => !weeks[k].startsWith('2020')) : null;
      return `| ${r.name} | ${m === 1 ? '-' : sharpeGap(r.L.rets, live[1].rets)} | ${f2(perf(keep).sharpe)} | ${g ? f2((mean(g) / stddev(g)) * Math.sqrt(g.length)) : '-'} |`;
    }),
    '', '## Limits', '', '1. The stock universe was chosen knowing which names did well, and the momentum tilt can pick from it. That flatters every row, not the differences between them.', '2. The live screen covers 38 assets; this replay has 30, and fewer in the early years for crypto.', '3. Cash earns 0 and prices exclude dividends. Not a forecast or a recommendation to invest.', ''].join('\n');
  await writeFile('OVERLAY.md', md);
  console.log(md);
}
main().catch((e) => { console.error(e); process.exit(1); });
