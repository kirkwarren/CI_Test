#!/usr/bin/env node
// Daily closes and cash dividends for the 12 ETFs since December 2004 (Yahoo), plus
// 3-month T-bill rates (FRED). Checked against the project's Nasdaq closes and
// against Yahoo's own adjusted close. Writes nothing if any check fails.
// Run: NODE_USE_ENV_PROXY=1 node scripts/fetch-total.mjs
import { mkdir, readFile, writeFile } from 'node:fs/promises';

const ETFS = ['SPY', 'QQQ', 'IWM', 'EFA', 'EEM', 'TLT', 'GLD', 'XLE', 'XLF', 'XLK', 'XLV', 'VNQ'];
const FROM = Date.UTC(2004, 11, 1) / 1000;
const today = new Date().toISOString().slice(0, 10);
const day = (t) => new Date((t - 5 * 3600) * 1000).toISOString().slice(0, 10);

async function get(url) {
  for (let k = 0; ; k++) {
    try {
      const r = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(30000) });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return await r.text();
    } catch (e) {
      if (k === 3) throw new Error(`${new URL(url).host}: ${e.message}`);
      await new Promise((f) => setTimeout(f, 1500 * 2 ** k));
    }
  }
}

async function etf(s) {
  const j = JSON.parse(await get(`https://query1.finance.yahoo.com/v8/finance/chart/${s}?period1=${FROM}&period2=${Math.floor(Date.now() / 1000)}&interval=1d&events=div%2Csplit`)).chart.result[0];
  const div = new Map(Object.values(j.events?.dividends ?? {}).map((d) => [day(d.date), d.amount]));
  const rows = [];
  let holes = 0;
  j.timestamp.forEach((t, i) => {
    const c = j.indicators.quote[0].close[i];
    if (day(t) >= today) return; // unfinished session
    if (!(c > 0)) { holes += 1; return; }
    rows.push({ d: day(t), c, div: div.get(day(t)) ?? 0, adj: j.indicators.adjclose[0].adjclose[i] });
  });
  if (new Set(rows.map((r) => r.d)).size !== rows.length) throw new Error(`${s}: repeated dates`);
  const paid = rows.filter((r) => r.div).length;
  if (paid !== [...div.keys()].filter((d) => d < today).length) throw new Error(`${s}: a dividend has no price row`);
  const nas = new Map((await readFile(`data/history/${s}.csv`, 'utf8')).trim().split('\n').slice(1).map((l) => l.split(',')).map((x) => [x[0], +x[4]]));
  const diff = rows.filter((r) => nas.has(r.d)).map((r) => ({ d: r.d, x: Math.abs(r.c / nas.get(r.d) - 1) })).sort((a, b) => b.x - a.x);
  const missing = [...nas.keys()].filter((d) => !rows.some((r) => r.d === d));
  const years = rows.length / 252;
  let g = 1;
  for (let i = 1; i < rows.length; i++) g *= (rows[i].c + rows[i].div) / rows[i - 1].c;
  const gap = g ** (1 / years) - (rows.at(-1).adj / rows[0].adj) ** (1 / years);
  const price = (rows.at(-1).c / rows[0].c) ** (1 / years) - 1;
  console.log(`${s}: ${rows.length} days from ${rows[0].d} to ${rows.at(-1).d}, ${holes} holes, ${paid} dividends worth ${((g ** (1 / years) - 1 - price) * 100).toFixed(2)}%/yr; worst close gap to Nasdaq ${(diff[0].x * 100).toFixed(3)}% (${diff[0].d}) over ${diff.length} days, ${missing.length} missing; vs Yahoo adjusted ${(gap * 100).toFixed(3)}%/yr`);
  const bad = diff.filter((x) => x.x > 0.002).length;
  if (diff.length < 2000 || bad > 2 || missing.length > 2 || holes > 2 || Math.abs(gap) > 0.0005) throw new Error(`${s}: check failed (${bad} closes differ); nothing written`);
  return rows;
}

const got = {};
for (const s of ETFS) got[s] = await etf(s);
const dates = got.SPY.map((r) => r.d).join();
for (const s of ETFS) if (got[s].map((r) => r.d).join() !== dates) throw new Error(`${s}: dates differ from SPY`);
const bill = (await get('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3')).trim().split('\n').slice(1).filter((l) => l >= '2004-11' && l.split(',')[1].trim() && Number.isFinite(+l.split(',')[1]));
if (bill.length < 5000) throw new Error('T-bill series too short');
await mkdir('data/total', { recursive: true });
for (const s of ETFS) await writeFile(`data/total/${s}.csv`, `date,close,dividend\n${got[s].map((r) => `${r.d},${+r.c.toFixed(4)},${r.div}`).join('\n')}\n`);
await writeFile('data/total/TBILL.csv', `date,rate\n${bill.join('\n')}\n`);
console.log(`T-bill ${bill.length} days to ${bill.at(-1)}`);
