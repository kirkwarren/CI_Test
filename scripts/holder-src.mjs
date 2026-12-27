// Six holder studies (night/day, best days, exits, fear, crashes, weekly
// buying) after a set of public prompt cards, on this project's 10-year data.
// Descriptive only. Choices the cards leave open were fixed before the run:
// all ten stocks in the universe, a 20% target, a 3xATR(14) trailing line,
// one-year windows, and fear-plan levels VIX 25/30/35/40.

import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';

import { atr, crossings, dailyReturns, drip, exitResult, falls, monthlyMix, nightDay, withoutExtremes } from '../src/engine/holder';
import { mean } from '../src/engine/metrics';

const YEAR = 252;
const STOCKS = ['AAPL', 'MSFT', 'NVDA', 'GOOGL', 'AMZN', 'META', 'TSLA', 'JPM', 'UNH', 'XOM'];
const NEEDED = ['SPY', 'QQQ', ...STOCKS, 'GLD', 'TLT', 'XLE', 'XLV', 'EFA', 'BTC-USD'];
const LEVELS = [25, 30, 35, 40];

const pct = (x, d = 0) => (x == null ? '-' : `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%`);
const usd = (x) => `$${x.toFixed(2)}`;
const share = (a) => `${Math.round((100 * a.filter(Boolean).length) / a.length)}%`;
const csv = async (f) => (await readFile(path.resolve('data', f), 'utf8')).trim().split('\n').slice(1).map((l) => l.split(','));

async function main() {
  const raw = {};
  for (const s of NEEDED) raw[s] = new Map((await csv(`history/${s}.csv`)).map((c) => [c[0], c.slice(1, 5).map(Number)]));
  const dates = [...raw.SPY.keys()].sort();
  const bars = {};
  for (const s of NEEDED) {
    let last = null;
    const rows = dates.map((d) => (last = raw[s].get(d) || last));
    // Crypto can start a day after the first equity session; use its first bar.
    const first = rows.find(Boolean);
    const [open, high, low, close] = [0, 1, 2, 3].map((k) => rows.map((r) => (r || first)[k]));
    bars[s] = { open, high, low, close };
  }
  const n = dates.length;
  const spy = bars.SPY.close;
  const vixRaw = new Map((await csv('vix/VIX.csv')).map(([d, c]) => [d, Number(c)]));
  const vix = dates.map((d) => vixRaw.get(d) ?? null);
  const missingVix = vix.filter((v) => v == null).length;
  const L = [];
  const table = (head, rows) => L.push(`| ${head.join(' | ')} |`, `|${head.map(() => '---').join('|')}|`, ...rows.map((r) => `| ${r.join(' | ')} |`), '');

  // 1
  L.push('## 1. Night and day', '', 'What $1 became held only overnight (close to open) or only during the session.', '');
  const nd = ['SPY', 'QQQ', ...STOCKS].map((s) => [s, nightDay(bars[s])]);
  table(['Asset', 'Only the night', 'Only the day'], nd.map(([s, r]) => [s, usd(r.night), usd(r.day)]));
  L.push(`${nd.filter(([, r]) => r.night > r.day).length} of ${nd.length} earned more overnight. Trading SPY to collect only the night, by cost per trade:`, '');
  table(['Cost', 'SPY nights'], [0, 0.0001, 0.0002, 0.0005, 0.001].map((c) => [`${(c * 100).toFixed(2)}%`, pct(nightDay(bars.SPY, c).night - 1)]));

  // 2
  const rets = dailyReturns(spy);
  const byRet = rets.map((_, i) => i).sort((a, b) => rets[b] - rets[a]);
  const best = byRet.slice(0, 10);
  const worst = byRet.slice(-10);
  const dayNo = (i) => Date.parse(dates[i + 1]) / 86400000;
  const near = best.filter((b) => worst.some((w) => Math.abs(dayNo(b) - dayNo(w)) <= 14));
  const below = best.filter((b) => b >= 199 && spy[b] < mean(spy.slice(b - 199, b + 1)));
  L.push('## 2. The ten best days', '');
  table(['Asset', 'All days', 'Without 10 best', 'Without 10 worst'], ['SPY', 'QQQ', ...STOCKS, 'GLD', 'BTC-USD'].map((s) => {
    const r = dailyReturns(bars[s].close);
    return [s, usd(withoutExtremes(r, 0)), usd(withoutExtremes(r, 10)), usd(withoutExtremes(r, 10, 'worst'))];
  }));
  L.push(`Of SPY's ten best days, ${near.length} came within two weeks of one of its ten worst, and ${below.length} came with the index below its 200-day average. Best: ${best.slice(0, 3).map((i) => `${dates[i + 1]} (${pct(rets[i], 1)})`).join(', ')}.`, '');

  // 3
  L.push('## 3. Selling early', '', 'Bought at every close, judged one year later. After an exit the money sits in cash.', '');
  const wins = { target: 0, trail: 0 };
  const exitRows = ['SPY', 'QQQ', ...STOCKS].map((s) => {
    const a = atr(bars[s]);
    const got = { hold: [], target: [], trail: [] };
    const after = [];
    for (let i = 14; i + YEAR < n; i++) {
      got.hold.push(exitResult(bars[s], a, i).ret);
      const t = exitResult(bars[s], a, i, { target: 0.2 });
      got.target.push(t.ret);
      if (t.exit) after.push(bars[s].close[i + YEAR] > bars[s].close[t.exit]);
      got.trail.push(exitResult(bars[s], a, i, { trailAtr: 3 }).ret);
    }
    const m = Object.fromEntries(Object.entries(got).map(([k, v]) => [k, mean(v)]));
    if (m.target > m.hold) wins.target += 1;
    if (m.trail > m.hold) wins.trail += 1;
    const worstOf = (v) => pct(v.reduce((x, y) => Math.min(x, y), 0));
    return [s, pct(m.target), pct(m.trail), pct(m.hold), `${share(got.target.map((x) => x > 0))} / ${share(got.trail.map((x) => x > 0))} / ${share(got.hold.map((x) => x > 0))}`, `${worstOf(got.target)} / ${worstOf(got.trail)} / ${worstOf(got.hold)}`, after.length ? share(after) : '-'];
  });
  table(['Asset', 'Sell at +20%', '3xATR trailing line', 'Hold one year', 'Ended green (target / trail / hold)', 'Worst (target / trail / hold)', 'Higher at year end than at the +20% sale'], exitRows);
  L.push(`On average return, the +20% target beat holding on ${wins.target} of ${exitRows.length} and the trailing line on ${wins.trail} of ${exitRows.length}. The trailing line cuts the worst case; it does not raise the average.`, '');

  // 4
  L.push('## 4. The fear gauge', '');
  const cross = crossings(vix, 30);
  const groups = [[0, 15], [15, 20], [20, 30], [30, 40], [40, Infinity]];
  const fwd = (i, h) => (i + h < n ? spy[i + h] / spy[i] - 1 : null);
  table(['VIX on the day', 'Days', 'Separate spells', 'SPY 1 month', '3 months', '12 months', 'Green after 12'], groups.map(([lo, hi]) => {
    const inGroup = vix.map((v) => (v != null && v >= lo && v < hi ? 1 : 0));
    const idx = inGroup.map((v, i) => (v ? i : -1)).filter((i) => i >= 0);
    const avg = (h) => { const x = idx.map((i) => fwd(i, h)).filter((v) => v != null); return x.length ? pct(mean(x), 1) : '-'; };
    const y = idx.map((i) => fwd(i, YEAR)).filter((v) => v != null);
    return [hi === Infinity ? `above ${lo}` : lo ? `${lo} to ${hi}` : `below ${hi}`, idx.length, crossings(inGroup, 1).length, avg(21), avg(63), avg(YEAR), y.length ? share(y.map((v) => v > 0)) : '-'];
  }));
  const crossRows = cross.map((i) => {
    const end = Math.min(n - 1, i + YEAR);
    const low = spy.slice(i, end + 1).reduce((a, b) => Math.min(a, b), Infinity);
    return [dates[i], pct(low / spy[i] - 1), pct(fwd(i, YEAR))];
  });
  table(['First close at 30+', 'Deepest further fall within a year', 'SPY one year later'], crossRows);

  // Cash plan: a quarter in at each VIX level, at most one part a week, against
  // investing at once. Starts monthly; three years to run. Cash earns 0.
  const plan = [];
  for (let s = 0; s + 3 * YEAR < n; s += 21) {
    let part = 0;
    let lastBuy = -Infinity;
    let units = 0;
    for (let i = s; i < s + 3 * YEAR && part < 4; i++) {
      if (vix[i] != null && vix[i] >= LEVELS[part] && i - lastBuy >= 5) {
        units += 0.25 / spy[i];
        part += 1;
        lastBuy = i;
      }
    }
    const end = spy[s + 3 * YEAR];
    plan.push({ fear: units * end + (4 - part) * 0.25 - 1, now: end / spy[s] - 1, part });
  }
  const fearWon = plan.filter((p) => p.fear > p.now).length;
  L.push(`**Waiting for fear versus investing at once** (a quarter at each of VIX ${LEVELS.join(', ')}; ${plan.length} monthly starts, three years each, idle cash earns 0): waiting averaged ${pct(mean(plan.map((p) => p.fear)))}, investing at once ${pct(mean(plan.map((p) => p.now)))}. Waiting won ${fearWon} of ${plan.length}. All four parts were used in ${plan.filter((p) => p.part === 4).length}.`, '');

  // 5
  const eps = falls(spy);
  const mapAssets = ['SPY', 'QQQ', 'NVDA', 'EFA', 'XLV', 'XLE', 'GLD', 'TLT', 'BTC-USD'];
  L.push('## 5. Crash map', '', 'Every SPY fall of 10% or more, top to bottom, and what else did on the same dates.', '');
  table(['Fall', ...mapAssets], eps.map((e) => [`${dates[e.peak]} to ${dates[e.trough]}`, ...mapAssets.map((s) => pct(bars[s].close[e.trough] / bars[s].close[e.peak] - 1))]));
  const closes = Object.fromEntries(NEEDED.map((s) => [s, bars[s].close]));
  table(['Mix (reset monthly)', '$1 became', 'Deepest fall'], [
    ['100 SPY', { SPY: 1 }], ['80 SPY / 20 GLD', { SPY: 0.8, GLD: 0.2 }], ['60 SPY / 20 GLD / 20 TLT', { SPY: 0.6, GLD: 0.2, TLT: 0.2 }],
  ].map(([name, w]) => { const r = monthlyMix(closes, w, dates); return [name, usd(r.growth), pct(r.fall)]; }));

  // 6
  const week = (d) => Math.floor((Date.parse(d) / 86400000 + 3) / 7);
  const buys = dates.map((_, i) => i).filter((i) => i === 0 || week(dates[i]) !== week(dates[i - 1]));
  L.push('## 6. The same amount every week', '');
  const drips = ['SPY', 'QQQ', ...STOCKS, 'GLD', 'TLT', 'BTC-USD'].map((s) => {
    const c = bars[s].close;
    const all = drip(c, buys, n - 1);
    const win = [];
    let wl = 0;
    let ww = 0;
    for (let b = 0; b + 52 < buys.length; b++) {
      const end = buys[b + 52];
      const lump = c[end] / c[buys[b]] - 1;
      const weekly = drip(c, buys.slice(b, b + 52), end).ret;
      win.push(weekly > lump);
      wl = Math.min(wl, lump);
      ww = Math.min(ww, weekly);
    }
    return [s, `$${Math.round(all.value).toLocaleString('en-US')}`, share(win), pct(wl), pct(ww)];
  });
  table([`Asset`, `$100 a week, $${(buys.length * 100).toLocaleString('en-US')} paid in`, 'One-year periods where weekly beat all at once', 'Worst year, all at once', 'Worst year, weekly'], drips);

  const md = [
    '# Holder studies',
    '',
    `*Six studies on daily prices, ${dates[0]} to ${dates[n - 1]}. Prices exclude dividends. VIX from Cboe, cross-checked against FRED (${missingVix} sessions without a value). Regenerate: \`NODE_USE_ENV_PROXY=1 node scripts/fetch-vix.mjs && ./scripts/holder.sh\`.*`,
    '',
    'The stocks are ones we know today did well, so results for "just hold" are flattered. This describes one decade that was mostly rising. It is not a forecast or a recommendation.',
    '',
    ...L,
  ].join('\n');
  await writeFile(path.resolve('HOLDER.md'), md);
  console.log(md);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
