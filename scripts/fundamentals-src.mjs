// Does picking stocks by their accounts pay? And what growth do today's prices
// need? Fixed before the first run:
//  1. A factor is "alive" if its monthly t is above 3 since 1963 and above 2
//     since 2010.
//  2. Its ETF passes if its alpha to SPY has t above 2 since launch. Only a
//     passing ETF would be tried in the combined book.
//  3. Valuation: free cash flow less stock pay, last twelve months; 9% required
//     return; ten years of growth, then 3% for ever. A company is left out if its
//     filings are over 200 days old or the cash statement does not add up to 2%.
import { readFile, writeFile } from 'node:fs/promises';

import { alphaRegression, correlation } from '../src/engine/alphaGate';
import { impliedGrowth, trailingYear } from '../src/engine/filings';
import { mean, stddev } from '../src/engine/metrics';

const pct = (x, d = 1) => (x == null || !Number.isFinite(x) ? '-' : `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%`);
const f2 = (x) => x.toFixed(2);
const csv = async (f) => (await readFile(f, 'utf8')).trim().split('\n').map((l) => l.split(','));
const tstat = (r) => (mean(r) / stddev(r)) * Math.sqrt(r.length);
const day = (d) => Date.parse(d) / 86400000;
function fall(r) {
  let e = 1;
  let p = 1;
  let d = 0;
  for (const x of r) { e *= 1 + x; p = Math.max(p, e); d = Math.min(d, e / p - 1); }
  return d;
}

const ERAS = [['1963-1992', '1963', '1993'], ['1993-2009', '1993', '2010'], ['2010-now', '2010', '2100']];
const FACTORS = [
  ['value', 'Value', 'cheap against book value', 'accounts'],
  ['profitability', 'Profitability', 'high operating profit', 'accounts'],
  ['investment', 'Investment', 'slow asset growth', 'accounts'],
  ['momentum', 'Momentum', 'best past year', 'price'],
];
const FUNDS = [['QUAL', 'profitability'], ['VLUE', 'value'], ['MTUM', 'momentum'], ['USMV', 'calm stocks']];

function factorSection(months, col) {
  const part = (r, a, z) => r.filter((_, i) => months[i] >= a && months[i] < z);
  const line = (name, what, uses, r) => {
    const late = part(r, '2010', '2100');
    const eras = ERAS.map(([, a, z]) => pct(mean(part(r, a, z)) * 12)).join(' | ');
    const alive = tstat(r) > 3 && tstat(late) > 2;
    return `| ${name} | ${what} | ${uses} | ${pct(mean(r) * 12)} | ${f2(tstat(r))} | ${eras} | ${f2(tstat(late))} | ${pct(fall(r), 0)} | ${alive ? '**yes**' : 'no'} |`;
  };
  const all = FACTORS.map(([k]) => col(k));
  const blend = months.map((_, i) => mean(all.map((r) => r[i])));
  return [
    '## 1. Does it pay across all US stocks?', '',
    `Each row buys the stocks that score well and bets against those that score badly. ${months[0]} to ${months.at(-1)}, before trading costs.`, '',
    `| Factor | Picks stocks with | Uses | Yearly, whole period | t | ${ERAS.map((e) => e[0]).join(' | ')} | t since 2010 | Worst fall | Alive? |`,
    '|---|---|---|---|---|---|---|---|---|---|---|',
    ...FACTORS.map(([, name, what, uses], i) => line(name, what, uses, all[i])),
    line('All four, equal', '', '', blend), '',
    `Correlation of the four-factor mix with the market: ${f2(correlation(blend, col('market')))}.`, '',
  ];
}

function fundSection(head, rows, rf) {
  const L = ['## 2. Can you buy it?', '', 'Funds that follow these ideas, against SPY over the same months, dividends included.', '',
    '| Fund | Idea | Since | Yearly return | SPY | Sharpe | SPY | Alpha | t | Result |', '|---|---|---|---|---|---|---|---|---|---|'];
  let passed = 0;
  for (const [s, idea] of FUNDS) {
    const c = head.indexOf(s);
    const x = [];
    for (let i = 1; i < rows.length; i++) {
      if (!rows[i - 1][c] || !rows[i][c] || !rf.has(rows[i][0])) continue;
      x.push({ m: rows[i][0], a: rows[i][c] / rows[i - 1][c] - 1, b: rows[i][1] / rows[i - 1][1] - 1, f: rf.get(rows[i][0]) });
    }
    const yearly = (k) => x.reduce((g, r) => g * (1 + r[k]), 1) ** (12 / x.length) - 1;
    const excess = (k) => x.map((r) => r[k] - r.f);
    const sharpe = (k) => (mean(excess(k)) / stddev(excess(k))) * Math.sqrt(12);
    const a = alphaRegression(excess('a'), excess('b'), 12);
    if (a.t > 2) passed += 1;
    L.push(`| ${s} | ${idea} | ${x[0].m} | ${pct(yearly('a'))} | ${pct(yearly('b'))} | ${f2(sharpe('a'))} | ${f2(sharpe('b'))} | ${pct(a.alpha)} | ${f2(a.t)} | ${a.t > 2 ? '**pass**' : 'fail'} |`);
  }
  L.push('', passed ? `${passed} passed and should be tried in the combined book.` : 'None passed, so nothing was added to the combined book.', '');
  return L;
}

async function valuationSection() {
  const F = JSON.parse(await readFile('data/fundamentals/filings.json', 'utf8'));
  const table = [];
  const skipped = [];
  let priced = '';
  for (const [s, f] of Object.entries(F)) {
    const bar = (await csv(`data/${s}.csv`)).at(-1);
    priced = bar[0];
    const now = Object.fromEntries(['revenue', 'operating', 'capex', 'stockPay'].map((k) => [k, trailingYear(f[k])]));
    const end = now.operating?.end;
    if (!end || day(bar[0]) - day(end) > 200) { skipped.push(`${s} (last filing data ${end ?? 'missing'})`); continue; }
    if (Object.values(now).some((x) => !x || Math.abs(day(x.end) - day(end)) > 4)) { skipped.push(`${s} (figures from different periods)`); continue; }
    const same = (k) => trailingYear(f[k], end)?.val ?? null;
    const gap = (same('cashChange') - same('operating') - same('investing') - same('financing') - (same('fx') ?? 0)) / Math.abs(same('operating'));
    if (!(Math.abs(gap) < 0.02)) { skipped.push(`${s} (cash statement off by ${pct(gap)})`); continue; }
    const shares = f.shares.filter((r) => r.end === end).sort((a, b) => day(b.start) - day(a.start) || (a.filed < b.filed ? 1 : -1))[0];
    if (!shares) { skipped.push(`${s} (no share count)`); continue; }
    const cap = shares.val * Number(bar[4]);
    const fcf = now.operating.val - now.capex.val - now.stockPay.val;
    // Fiscal quarters can end up to a week apart from one year to the next.
    const back = day(`${Number(end.slice(0, 4)) - 5}${end.slice(4)}`);
    const oldEnd = f.revenue.map((r) => r.end).filter((d) => Math.abs(day(d) - back) <= 8)[0];
    const old = oldEnd ? trailingYear(f.revenue, oldEnd) : null;
    table.push({
      s, end, cap, fcf, gap, cfo: now.operating.val, capex: now.capex.val,
      need: impliedGrowth(cap, fcf), needNoCapex: impliedGrowth(cap, now.operating.val - now.stockPay.val),
      past: old ? (now.revenue.val / old.val) ** 0.2 - 1 : null,
    });
  }
  table.sort((a, b) => (b.need ?? 9) - (a.need ?? 9));
  const bn = (x) => `${x < 0 ? '-' : ''}$${Math.abs(x / 1e9).toFixed(0)}bn`;
  return [
    '## 3. What growth do today\'s prices need?', '',
    `Prices of ${priced}, filings from the SEC. "Growth needed" is how fast free cash flow must grow each year for ten years to earn a buyer 9% a year.`, '',
    '| Company | Accounts to | Market value | Cash from operations | Investment spending | Free cash flow after stock pay | Growth needed | Sales growth, last 5 years | Growth needed if investment spending were zero |',
    '|---|---|---|---|---|---|---|---|---|',
    ...table.map((r) => `| ${r.s} | ${r.end} | ${bn(r.cap)} | ${bn(r.cfo)} | ${bn(r.capex)} | ${bn(r.fcf)} | ${r.need == null ? 'no free cash flow' : pct(r.need, 0)} | ${pct(r.past, 0)} | ${pct(r.needNoCapex, 0)} |`), '',
    `Checks: every cash statement shown adds up to within ${(Math.max(...table.map((r) => Math.abs(r.gap))) * 100).toFixed(1)}% of operating cash.${skipped.length ? ` Left out: ${skipped.join('; ')}.` : ''} JPM is left out because free cash flow does not describe a bank.`, '',
  ];
}

async function main() {
  const [head, ...rows] = await csv('data/fundamentals/factors.csv');
  const months = rows.map((r) => r[0]);
  const col = (n) => rows.map((r) => Number(r[head.indexOf(n)]) / 100);
  const bills = col('tbill');
  const [fundHead, ...fundRows] = await csv('data/fundamentals/etfs.csv');
  const md = [
    '# Company accounts: does the data help?', '',
    '*An X post (@zhanx888) listing five free research tools prompted this. It gives no strategy or results, so the tests are ours. Regenerate: `NODE_USE_ENV_PROXY=1 node scripts/fetch-fundamentals.mjs && ./scripts/fundamentals.sh`.*', '',
    'Sources: Kenneth French\'s data library (all US stocks, including those that failed), SEC company facts, Yahoo.', '',
    ...factorSection(months, col),
    ...fundSection(fundHead, fundRows, new Map(months.map((m, i) => [m, bills[i]]))),
    ...(await valuationSection()),
    '## Limits', '',
    '1. Factor returns are before costs and include betting against stocks, which is expensive for an individual.',
    '2. The valuation is one formula. A point more or less on the 9% changes every answer, and cash held and debt are ignored.',
    '3. The companies were chosen as past winners. The table describes prices; it has not been tested as a trading signal.',
    '4. Not a forecast or a recommendation.', '',
  ].join('\n');
  await writeFile('FUNDAMENTALS.md', md);
  console.log(md);
}
main().catch((e) => { console.error(e); process.exit(1); });
