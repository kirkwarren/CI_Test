#!/usr/bin/env node
// Monthly US stock factors (Kenneth French's library), monthly total returns of
// the matching ETFs (Yahoo), and the filing figures behind FUNDAMENTALS.md (SEC).
// Run: NODE_USE_ENV_PROXY=1 node scripts/fetch-fundamentals.mjs
import { mkdir, writeFile } from 'node:fs/promises';
import { inflateRawSync } from 'node:zlib';

const CIK = { AAPL: 320193, MSFT: 789019, NVDA: 1045810, GOOGL: 1652044, AMZN: 1018724, META: 1326801, TSLA: 1318605, UNH: 731766, XOM: 34088 };
const TAGS = {
  revenue: ['RevenueFromContractWithCustomerExcludingAssessedTax', 'Revenues', 'RevenueFromContractWithCustomerIncludingAssessedTax', 'SalesRevenueNet'],
  operating: ['NetCashProvidedByUsedInOperatingActivities'],
  investing: ['NetCashProvidedByUsedInInvestingActivities'],
  financing: ['NetCashProvidedByUsedInFinancingActivities'],
  fx: ['EffectOfExchangeRateOnCashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents'],
  cashChange: ['CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsPeriodIncreaseDecreaseIncludingExchangeRateEffect'],
  capex: ['PaymentsToAcquirePropertyPlantAndEquipment', 'PaymentsToAcquireProductiveAssets'],
  stockPay: ['ShareBasedCompensation'],
  shares: ['WeightedAverageNumberOfDilutedSharesOutstanding'],
};
const ETFS = ['SPY', 'QUAL', 'VLUE', 'MTUM', 'USMV'];

async function get(url, agent = 'research-client/1.0') {
  for (let k = 0; ; k++) {
    try {
      const r = await fetch(url, { headers: { 'User-Agent': agent }, signal: AbortSignal.timeout(40000) });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return Buffer.from(await r.arrayBuffer());
    } catch (e) {
      if (k === 3 || /HTTP 4/.test(e.message)) throw new Error(`${url}: ${e.message}`);
      await new Promise((f) => setTimeout(f, 1500 * 2 ** k));
    }
  }
}

// First file of a zip archive.
function unzip(b) {
  const end = b.lastIndexOf(Buffer.from('PK\x05\x06', 'latin1'));
  const dir = b.readUInt32LE(end + 16);
  const at = b.readUInt32LE(dir + 42);
  const from = at + 30 + b.readUInt16LE(at + 26) + b.readUInt16LE(at + 28);
  return inflateRawSync(b.subarray(from, from + b.readUInt32LE(dir + 20))).toString('latin1');
}

async function factor(name) {
  const text = unzip(await get(`https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/${name}_CSV.zip`));
  return new Map(text.split('\n').map((l) => l.trim().split(',').map((x) => x.trim())).filter((c) => /^\d{6}$/.test(c[0])).map((c) => [`${c[0].slice(0, 4)}-${c[0].slice(4)}`, c.slice(1).map(Number)]));
}

await mkdir('data/fundamentals', { recursive: true });
const [five, mom] = await Promise.all([factor('F-F_Research_Data_5_Factors_2x3'), factor('F-F_Momentum_Factor')]);
const rows = [...five].filter(([m]) => mom.has(m)).map(([m, x]) => [m, ...x, mom.get(m)[0]]);
if (rows.length < 740 || rows.some((r) => r.length !== 8 || r.slice(1).some((x) => !(x > -99)))) throw new Error('factor file failed its check');
await writeFile('data/fundamentals/factors.csv', `month,market,size,value,profitability,investment,tbill,momentum\n${rows.map((r) => r.join(',')).join('\n')}\n`);
console.log(`factors: ${rows.length} months ${rows[0][0]} to ${rows.at(-1)[0]}`);

// Month-end adjusted closes from daily data; the unfinished month is dropped.
const month = new Date().toISOString().slice(0, 7);
const etf = await Promise.all(ETFS.map(async (s) => {
  const j = JSON.parse(await get(`https://query1.finance.yahoo.com/v8/finance/chart/${s}?period1=1230768000&period2=${Math.floor(Date.now() / 1000)}&interval=1d&events=div%2Csplit`, 'Mozilla/5.0')).chart.result[0];
  const m = new Map();
  j.timestamp.forEach((t, i) => { const c = j.indicators.adjclose[0].adjclose[i]; const k = new Date((t - 18000) * 1000).toISOString().slice(0, 7); if (c > 0 && k < month) m.set(k, c); });
  return m;
}));
await writeFile('data/fundamentals/etfs.csv', `month,${ETFS.join(',')}\n${[...etf[0].keys()].map((m) => [m, ...etf.map((e) => (e.has(m) ? e.get(m).toFixed(4) : ''))].join(',')).join('\n')}\n`);
console.log(`ETFs: ${etf.map((e, i) => `${ETFS[i]} from ${[...e.keys()][0]}`).join(', ')}`);

const out = {};
for (const [s, cik] of Object.entries(CIK)) {
  const f = JSON.parse(await get(`https://data.sec.gov/api/xbrl/companyfacts/CIK${String(cik).padStart(10, '0')}.json`)).facts['us-gaap'];
  out[s] = {};
  for (const [k, tags] of Object.entries(TAGS)) {
    // The accepted tag with the most recent period; others only fill periods it lacks.
    const [best, ...others] = tags.map((t) => ({ t, r: Object.values(f[t]?.units ?? {})[0] ?? [] })).filter((x) => x.r.length).sort((a, b) => (a.r.reduce((m, y) => (y.end > m ? y.end : m), '') < b.r.reduce((m, y) => (y.end > m ? y.end : m), '') ? 1 : -1));
    const has = new Set((best?.r ?? []).map((r) => `${r.start}|${r.end}`));
    const merged = [...(best?.r ?? []), ...others.flatMap((o) => o.r.filter((r) => { const key = `${r.start}|${r.end}`; if (has.has(key)) return false; has.add(key); return true; }))];
    out[s][k] = merged.filter((r) => r.start && r.end >= '2019' && /^10-[KQ]/.test(r.form)).map(({ start, end, val, form, filed }) => ({ start, end, val, form, filed }));
  }
  console.log(`${s}: ${Object.entries(out[s]).map(([k, r]) => `${k} ${r.reduce((m, y) => (y.end > m ? y.end : m), '-')}`).join(', ')}`);
  await new Promise((r) => setTimeout(r, 300));
}
await writeFile('data/fundamentals/filings.json', `${JSON.stringify(out).replace(/\},\{/g, '},\n{')}\n`);
