#!/usr/bin/env node
// Hourly funding, index and perpetual closes from Deribit's public API, checked
// against the project's Coinbase daily closes. Writes nothing on a failed check.
// Run: NODE_USE_ENV_PROXY=1 node scripts/fetch-funding.mjs
import { mkdir, readFile, writeFile } from 'node:fs/promises';

const HOUR = 3600000;
const START = Date.UTC(2019, 4, 1);
const END = Math.floor(Date.now() / 86400000) * 86400000; // last completed UTC day
const CHUNK = 25 * 24 * HOUR;

async function call(method, params) {
  const url = `https://www.deribit.com/api/v2/public/${method}?${new URLSearchParams(params)}`;
  for (let k = 0; ; k++) {
    try {
      const res = await fetch(url, { signal: AbortSignal.timeout(20000) });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return (await res.json()).result;
    } catch (e) {
      if (k === 4) throw new Error(`${method}: ${e.message}`);
      await new Promise((r) => setTimeout(r, 1000 * 2 ** k));
    }
  }
}

async function fetchAsset(asset) {
  const instrument_name = `${asset}-PERPETUAL`;
  const starts = [];
  for (let t = START; t < END; t += CHUNK) starts.push(t);
  const rate = new Map();
  const perp = new Map();
  let next = 0;
  await Promise.all(Array.from({ length: 3 }, async () => {
    while (next < starts.length) {
      const t = starts[next++];
      const span = { instrument_name, start_timestamp: t, end_timestamp: Math.min(t + CHUNK, END) };
      const fr = await call('get_funding_rate_history', span);
      for (const x of fr) rate.set(x.timestamp, x);
      const c = await call('get_tradingview_chart_data', { ...span, resolution: 60 });
      // Bars are stamped at their open; store the close at the end of the hour.
      if (c.status === 'ok') c.ticks.forEach((k, i) => perp.set(k + HOUR, c.close[i]));
    }
  }));
  const rows = [...rate.keys()].filter((t) => perp.has(t) && t <= END).sort((a, b) => a - b)
    .map((t) => [t, rate.get(t).index_price, perp.get(t), rate.get(t).interest_1h, rate.get(t).interest_8h]);
  let gaps = 0;
  for (let i = 1; i < rows.length; i++) if (rows[i][0] - rows[i - 1][0] !== HOUR) gaps += 1;
  // Coinbase daily bar for day D closes at 00:00 UTC of D+1.
  const daily = new Map((await readFile(`data/history/${asset}-USD.csv`, 'utf8')).trim().split('\n').slice(1).map((l) => l.split(',')).map((c) => [c[0], Number(c[4])]));
  const diffs = [];
  for (const [t, index] of rows) {
    if (t % 86400000) continue;
    const c = daily.get(new Date(t - 86400000).toISOString().slice(0, 10));
    if (c) diffs.push(Math.abs(index / c - 1));
  }
  diffs.sort((a, b) => a - b);
  const med = diffs[diffs.length >> 1];
  const basis = rows.map((r) => Math.abs(r[2] / r[1] - 1)).sort((a, b) => a - b);
  console.log(`${asset}: ${rows.length} hours ${new Date(rows[0][0]).toISOString()} to ${new Date(rows.at(-1)[0]).toISOString()}, ${gaps} gaps; index vs Coinbase median ${(med * 100).toFixed(3)}%, 99th pct ${(diffs[Math.floor(diffs.length * 0.99)] * 100).toFixed(2)}% over ${diffs.length} days; perp vs index median ${(basis[basis.length >> 1] * 100).toFixed(3)}%, max ${(basis.at(-1) * 100).toFixed(1)}%`);
  if (!(med < 0.003) || diffs.length < 1000 || rows.length < 0.98 * ((END - rows[0][0]) / HOUR)) throw new Error(`${asset}: check failed; nothing written`);
  return rows;
}

const got = {};
for (const a of ['BTC', 'ETH']) got[a] = await fetchAsset(a);
await mkdir('data/funding', { recursive: true });
for (const [a, rows] of Object.entries(got)) {
  await writeFile(`data/funding/${a}.csv`, `time,index,perp,funding_1h,funding_8h\n${rows.map(([t, ...x]) => [new Date(t).toISOString().slice(0, 13), ...x.slice(0, 2), ...x.slice(2).map((v) => v.toPrecision(5))].join(',')).join('\n')}\n`);
}
const bill = (await (await fetch('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3', { signal: AbortSignal.timeout(30000) })).text()).trim().split('\n').slice(1).filter((l) => l >= '2019' && Number(l.split(',')[1]) >= 0 && l.split(',')[1].trim());
if (bill.length < 1500) throw new Error('T-bill series too short');
await writeFile('data/funding/TBILL.csv', `date,rate\n${bill.join('\n')}\n`);
console.log(`T-bill ${bill.length} days to ${bill.at(-1)}`);
