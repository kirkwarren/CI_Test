#!/usr/bin/env node
// VIX daily closes from Cboe, cross-checked against FRED's copy. Writes
// nothing if the two disagree. Run: NODE_USE_ENV_PROXY=1 node scripts/fetch-vix.mjs
import { mkdir, writeFile } from 'node:fs/promises';

const get = async (url) => {
  const res = await fetch(url, { signal: AbortSignal.timeout(40000) });
  if (!res.ok) throw new Error(`${res.status} from ${new URL(url).host}`);
  return (await res.text()).trim().split('\n').slice(1).map((l) => l.trim().split(','));
};
const [cboe, fred] = await Promise.all([
  get('https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv'),
  get('https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS'),
]);
const rows = cboe
  .map(([d, , , , c]) => [`${d.slice(6)}-${d.slice(0, 2)}-${d.slice(3, 5)}`, Number(c)])
  .filter(([d, c]) => d >= '2016-01-01' && c > 0);
const other = new Map(fred.filter(([, v]) => Number(v) > 0).map(([d, v]) => [d, Number(v)]));
let overlap = 0;
const bad = [];
for (const [d, c] of rows) {
  if (!other.has(d)) continue;
  overlap += 1;
  if (Math.abs(c - other.get(d)) > 0.05) bad.push(`${d}: ${c} vs ${other.get(d)}`);
}
console.log(`VIX ${rows.length} days to ${rows.at(-1)[0]}; ${overlap} checked against FRED, ${bad.length} differ by more than 0.05`);
bad.slice(0, 10).forEach((b) => console.log(' ', b));
if (overlap < 2000 || bad.length > overlap * 0.002) throw new Error('VIX cross-check failed; nothing written');
await mkdir('data/vix', { recursive: true });
await writeFile('data/vix/VIX.csv', `date,close\n${rows.map((r) => r.join(',')).join('\n')}\n`);
