// Twelve-gate strategy hunt, after a set of public cards (an unofficial guide
// with no link to the firm it names). Three ideas, nine versions, one pick on
// the first 70% of days, one look at the last 30% with doubled costs.
//
// Fixed before the first run: both universes, the nine versions, 10bps
// (equity) and 25bps (crypto) per side, and the cards' own limits (25% per
// order, 50% invested, 2% daily loss, 10% total loss, 10% target volatility).

import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';

import { LIMITS, aboveAverage, calmestThird, luckLine, replay, runHunt, strongestThird } from '../src/engine/hunt';
import { mean, stddev } from '../src/engine/metrics';

const AI_CUTOFF = '2026-10-31'; // training data of the AI that chose nothing here but wrote the code
const UNIVERSES = [
  { id: 'crypto', name: 'Crypto', symbols: ['BTC-USD', 'ETH-USD', 'LTC-USD', 'SOL-USD', 'ADA-USD', 'DOGE-USD', 'LINK-USD', 'XLM-USD'], market: 'BTC-USD', cost: 0.0025, ppy: 365 },
  { id: 'etf', name: 'ETFs', symbols: ['SPY', 'QQQ', 'IWM', 'EFA', 'EEM', 'TLT', 'GLD', 'XLE', 'XLF', 'XLK', 'XLV', 'VNQ'], market: 'SPY', cost: 0.001, ppy: 252 },
];
const OTHER_SIDE = {
  'Above its average': 'holders who sell a small gain too early',
  'Strongest third': 'people who sell winners to buy what has not moved',
  'Calmest third': 'people who pay up for wild, lottery-like assets',
};
const versions = (market) => [
  ...[20, 50, 100].map((n) => ({ idea: 'Above its average', n, rule: aboveAverage(n), share: 1 })),
  ...[90, 120, 180].map((n) => ({ idea: 'Strongest third', n, rule: strongestThird(n, market), share: 1 / 3 })),
  ...[90, 120, 180].map((n) => ({ idea: 'Calmest third', n, rule: calmestThird(n), share: 1 / 3 })),
];

const pct = (x, d = 1) => `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%`;
const f = (x) => x.toFixed(2);
const sharpe = (r, ppy) => { const sd = stddev(r); return sd > 0 ? (mean(r) / sd) * Math.sqrt(ppy) : 0; };
const grow = (r) => r.reduce((a, x) => a * (1 + x), 1) - 1;
const worst = (r) => { let e = 1; let p = 1; let d = 0; for (const x of r) { e *= 1 + x; p = Math.max(p, e); d = Math.min(d, e / p - 1); } return d; };

async function load(u) {
  const raw = {};
  for (const s of u.symbols) {
    const text = await readFile(path.resolve('data', 'history', `${s}.csv`), 'utf8');
    raw[s] = new Map(text.trim().split('\n').slice(1).map((l) => l.split(',')).map((c) => [c[0], [Number(c[1]), Number(c[4])]]));
  }
  // Start once five symbols trade; a missing day carries the last close.
  const all = [...raw[u.market].keys()].sort();
  const firsts = u.symbols.map((s) => [...raw[s].keys()].sort()[0]).sort();
  const dates = all.filter((d) => d >= firsts[4]);
  const opens = {};
  const closes = {};
  let filled = 0;
  for (const s of u.symbols) {
    let last = null;
    opens[s] = [];
    closes[s] = [];
    for (const d of dates) {
      const b = raw[s].get(d);
      if (!b && last != null) filled += 1;
      opens[s].push(b ? b[0] : last);
      if (b) last = b[1];
      closes[s].push(last);
    }
  }
  return { dates, opens, closes, filled };
}

async function hunt(u, triesBefore) {
  const data = await load(u);
  const n = data.dates.length;
  const from = 200;
  const end = n - 2; // decisions stop two days early: fill, then mark
  const cut = from + Math.floor((end - from) * 0.7);
  const list = versions(u.market);
  const base = { periodsPerYear: u.ppy };
  const pos = (v) => Math.max(1, Math.floor(u.symbols.length * v.share));
  const yearsIn = (cut - from) / u.ppy;
  const built = list.map((v) => {
    const o = { ...base, from, to: cut, cost: u.cost, maxPositions: pos(v) };
    const r = runHunt(data, v.rule, o);
    return { ...v, build: r, sharpe: sharpe(r.rets, u.ppy) };
  });
  const pick = [...built].sort((a, b) => b.sharpe - a.sharpe)[0];
  const luck = luckLine(list.length, yearsIn);
  const luckAll = luckLine(triesBefore + 18, yearsIn);
  const early = pick.sharpe <= 3 && pick.sharpe > luck;
  const g = [
    [1, 'Sharpe is not too good to be true (3 or less)', pick.sharpe <= 3, f(pick.sharpe)],
    [3, 'The other side has a name', true, OTHER_SIDE[pick.idea]],
    [5, 'No number comes from the future', true, 'signal on the close, fill at the next open; covered by a test'],
    [6, `Beats luck for ${list.length} versions`, pick.sharpe > luck, `${f(pick.sharpe)} against ${f(luck)}`],
  ];
  let out = null;
  if (early) {
    const o = { ...base, from: cut, to: end, cost: 2 * u.cost, maxPositions: pos(pick) };
    const r = runHunt(data, pick.rule, o);
    const again = replay(data, r.journal, o);
    // Equal parts of everything trading at the start of the window, bought once.
    const live = u.symbols.filter((s) => data.closes[s][cut] != null);
    const eq = [];
    for (let d = cut + 1; d <= end + 1; d++) eq.push(mean(live.map((s) => data.opens[s][d] / data.opens[s][cut + 1])));
    const hold = eq.slice(1).map((x, k) => x / eq[k] - 1);
    const noBest = grow([...r.rets].sort((a, b) => b - a).slice(5));
    const days = data.dates.filter((d) => d > AI_CUTOFF).length;
    out = { ret: grow(r.rets), sharpe: sharpe(r.rets, u.ppy), worst: worst(r.rets), stopped: r.stopped, hold: grow(hold), holdSharpe: sharpe(hold, u.ppy), holdWorst: worst(hold), noBest, gap: Math.abs(again / r.equity - 1), days };
    g.push([4, 'Makes money after the AI\'s training date', null, `only ${days} days exist, 90 needed`]);
    g.push([7, 'Makes money on the last 30% at double cost', out.ret > 0, pct(out.ret)]);
    g.push([8, 'Two calculations agree within 0.1%', out.gap < 0.001, `differ by ${(out.gap * 100).toFixed(4)}%`]);
    g.push([9, 'Size falls when volatility rises', true, 'target volatility / 30-day volatility; covered by a test']);
    g.push(['-', 'Better Sharpe than holding, last 30%', out.sharpe > out.holdSharpe, `${f(out.sharpe)} against ${f(out.holdSharpe)}`]);
  }
  const failed = g.some(([, , ok]) => ok === false);
  const verdict = failed ? 'NO TRADE' : out.days < 90 || out.noBest <= 0 ? 'KEEP TESTING' : 'PAPER TRADE';
  const d = (i) => data.dates[i];
  return { u, built, pick, luck, luckAll, g, out, verdict, data, span: [d(from + 1), d(cut), d(cut + 1), d(end + 1)], yearsIn };
}

async function main() {
  // Every version tried on this data raises the bar for the desk's next idea.
  const file = path.resolve('data', 'desk', 'ledger.json');
  const ledger = JSON.parse(await readFile(file, 'utf8'));
  const others = ledger.searches.filter((s) => s.id !== 'twelve-gate-hunt');
  const before = ledger.priorTries + ledger.trials.length + others.reduce((a, s) => a + s.newTries, 0);
  const results = [];
  for (const u of UNIVERSES) results.push(await hunt(u, before));
  if (others.length === ledger.searches.length) {
    ledger.searches.push({ id: 'twelve-gate-hunt', date: new Date().toISOString().slice(0, 10), newTries: 18 });
    await writeFile(file, `${JSON.stringify(ledger, null, 2)}\n`);
  }

  const L = [
    '# Twelve-gate hunt',
    '',
    '*Three ideas, nine versions each on crypto and on ETFs. One version is picked on the first 70% of days, then judged once on the last 30% with doubled costs. Rules after a public card set by an X account (@51bodila); it describes itself as unofficial and not affiliated with the firm it names. Regenerate: `./scripts/hunt.sh`.*',
    '',
    `Limits: ${LIMITS.order * 100}% per position, ${LIMITS.gross * 100}% invested, no new risk after a ${LIMITS.dayLoss * 100}% daily loss, stopped for good ${LIMITS.totalLoss * 100}% below the top. Size is ${LIMITS.targetVol * 100}% target volatility / 30-day volatility / most positions.`,
    '',
  ];
  for (const r of results) {
    L.push(`## ${r.u.name}: ${r.verdict}`, '', `First 70%: ${r.span[0]} to ${r.span[1]}. Last 30%: ${r.span[2]} to ${r.span[3]}. Costs ${r.u.cost * 1e4}bps a side (${r.u.cost * 2e4} in the last 30%).`, '');
    L.push('| Idea | Days | Sharpe, first 70% | Return | Stopped by the 10% limit |', '|---|---|---|---|---|');
    for (const v of r.built) L.push(`| ${v.idea}${v === r.pick ? ' **(picked)**' : ''} | ${v.n} | ${f(v.sharpe)} | ${pct(grow(v.build.rets))} | ${v.build.stopped ? r.data.dates[v.build.stopped] : 'no'} |`);
    L.push('', '| Gate | Check | Result | Detail |', '|---|---|---|---|');
    for (const [k, name, ok, detail] of r.g) L.push(`| ${k} | ${name} | ${ok == null ? 'too early' : ok ? 'pass' : '**FAIL**'} | ${detail} |`);
    L.push('');
    if (r.out) {
      L.push('| Last 30%, double costs | Return | Sharpe | Worst fall |', '|---|---|---|---|', `| ${r.pick.idea}, ${r.pick.n} days | ${pct(r.out.ret)} | ${f(r.out.sharpe)} | ${pct(r.out.worst)}${r.out.stopped ? ` (stopped ${r.data.dates[r.out.stopped]})` : ''} |`, `| Holding everything equally | ${pct(r.out.hold)} | ${f(r.out.holdSharpe)} | ${pct(r.out.holdWorst)} |`, '', `Without its five best days: ${pct(r.out.noBest)}.`, '');
    } else L.push('The last 30% was not opened.', '');
    L.push(`Counting every rule ever tried on this data (${(before + 18).toLocaleString('en-US')}), the luck line would be ${f(r.luckAll)}, which ${r.pick.sharpe > r.luckAll ? 'the pick also beats' : 'the pick does not reach'}.`, '');
  }
  L.push('## Notes', '',
    '1. Gate 2 (a person approves the plan) and gates 10 to 12 (limits, limit changes, broker records) concern live operation and were not scored. Nothing here can place an order.',
    '2. The last 30% is not pristine: other studies in this repo already covered those dates.',
    '3. The limits keep half the account in cash, which earns 0 here, so returns look small next to holding. Sharpe is the fairer comparison.',
    '4. The crypto list was chosen knowing these coins survived. The strongest-third idea needs its market (BTC or SPY) above its 200-day average.',
    '5. Not a forecast or a recommendation.', '');
  await writeFile(path.resolve('HUNT.md'), L.join('\n'));
  console.log(L.join('\n'));
  for (const r of results) console.log(r.u.id, 'days', r.data.dates.length, 'filled gaps', r.data.filled);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
