// Funding-rate study on Deribit BTC and ETH perpetuals. Fixed before the first run:
//  A. The X article's experiment: perpetual down 2%+ in an hour, bought for
//     four hours, split by whether funding was above the 90th percentile of the
//     prior 90 days. 60/20/20 split; 25bps round trip (its worked example).
//  B. Carry: hold the coin, short the same dollars of the perpetual, collect
//     funding. Always on, and only while the past week's funding beat T-bills.
//     35bps to open and 35bps to close (25 spot + 10 perpetual).
//  C. Step aside from the coin while 3-day funding is above the 90th
//     percentile of the prior 90 days. 25bps a side.
// B and C pass only with a monthly t above 3 on the first 70% and a gain
// over their benchmark on the last 30%.
import { readFile, writeFile } from 'node:fs/promises';

import { dropEvents, monthly, toDays } from '../src/engine/funding';
import { mean, stddev } from '../src/engine/metrics';
import { makeRng } from '../src/engine/random';

const pct = (x, d = 2) => (Number.isFinite(x) ? `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%` : '-');
const f2 = (x) => x.toFixed(2);
const grow = (r) => r.reduce((a, x) => a * (1 + x), 1);
const yearly = (r) => grow(r) ** (365 / r.length) - 1;
const tstat = (m) => (mean(m) / stddev(m)) * Math.sqrt(m.length);
const fall = (r) => { let e = 1; let p = 1; let d = 0; for (const x of r) { e *= 1 + x; p = Math.max(p, e); d = Math.min(d, e / p - 1); } return d; };
const csv = async (n) => (await readFile(`data/funding/${n}.csv`, 'utf8')).trim().split('\n').slice(1).map((l) => l.split(','));

// Difference in means, resampling runs of 10 consecutive events.
function bootDiff(ev, seed) {
  const rnd = makeRng(seed);
  const out = [];
  for (let b = 0; b < 4000; b++) {
    const s = [0, 0];
    const n = [0, 0];
    for (let k = 0; k < ev.length; k += 10) {
      const at = Math.floor(rnd() * ev.length);
      for (let j = 0; j < 10; j++) { const e = ev[(at + j) % ev.length]; s[+e.high] += e.gross; n[+e.high] += 1; }
    }
    if (n[0] && n[1]) out.push(s[1] / n[1] - s[0] / n[0]);
  }
  out.sort((a, b) => a - b);
  return [out[Math.floor(0.025 * out.length)], out[Math.floor(0.975 * out.length)]];
}

async function main() {
  const bills = (await csv('TBILL')).map(([d, r]) => [Date.parse(d), Number(r) / 100]);
  const L = [];
  let span = '';
  for (const coin of ['BTC', 'ETH']) {
    const rows = (await csv(coin)).map(([t, index, perp, f1, f8]) => ({ t: Date.parse(`${t}:00:00Z`), index: +index, perp: +perp, f1: +f1, f8: +f8 }));
    L.push(`## ${coin}`, '');

    // A
    const ev = dropEvents(rows);
    const c1 = Math.floor(rows.length * 0.6);
    const c2 = Math.floor(rows.length * 0.8);
    const parts = [['First 60%', ev.filter((e) => e.end < c1)], ['Next 20%', ev.filter((e) => e.i >= c1 && e.end < c2)]];
    const both = parts.flatMap(([, e]) => e);
    const ci = bootDiff(both, 11);
    const good = parts.every(([, e]) => mean(e.filter((x) => x.high).map((x) => x.gross)) > 0.0025) && ci[0] > 0;
    if (good) parts.push(['Final 20%', ev.filter((e) => e.i >= c2)]);
    L.push('**A. Buy a 2% hourly drop, hold four hours**', '', '| Period | High funding: trades | Mean before costs | After 0.25% costs | Other drops: trades | Mean before costs | After costs |', '|---|---|---|---|---|---|---|');
    for (const [n, e] of parts) {
      const [h, o] = [true, false].map((k) => e.filter((x) => x.high === k).map((x) => x.gross));
      const cells = (x) => (x.length ? `${x.length} | ${pct(mean(x))} | ${pct(mean(x) - 0.0025)}` : '0 | - | -');
      L.push(`| ${n} | ${cells(h)} | ${cells(o)} |`);
    }
    L.push('', `High minus other: 95% range ${pct(ci[0])} to ${pct(ci[1])}. ${good ? 'Conditions met, so the final 20% was opened.' : 'Not a reliable gain, so the final 20% stays closed.'}`, '');

    // B and C on days
    const days = toDays(rows);
    span = `${new Date(days[0].t).toISOString().slice(0, 10)} to ${new Date(days.at(-1).t - 1).toISOString().slice(0, 10)}`;
    let b = 0;
    const rf = days.map((d) => { while (b + 1 < bills.length && bills[b + 1][0] < d.t - 86400000) b += 1; return bills[b][1] / 365; });
    const from = 93; // three days plus the 90-day window
    const sum = (i, n) => days.slice(i - n + 1, i + 1).reduce((s, d) => s + d.funding, 0);
    const always = [];
    const picky = [];
    const aside = [];
    let on = false;
    let held = 1;
    let switches = 0;
    let outDays = 0;
    for (let i = from; i < days.length; i++) {
      always.push(days[i].carry - (i === from || i === days.length - 1 ? 0.0035 : 0));
      const want = sum(i - 1, 7) / 7 > rf[i - 1];
      picky.push((want ? days[i].carry : rf[i]) - (want !== on ? 0.0035 : 0));
      if (want !== on) switches += 1;
      on = want;
      const past = [];
      for (let k = i - 91; k <= i - 2; k++) past.push(sum(k, 3));
      past.sort((x, y) => x - y);
      const keep = sum(i - 1, 3) > past[80] ? 0 : 1;
      if (!keep) outDays += 1;
      aside.push(keep * days[i].hold - Math.abs(keep - held) * 0.0025);
      held = keep;
    }
    const base = rf.slice(from);
    const hold = days.slice(from).map((d) => d.hold);
    const times = days.slice(from).map((d) => d.t);
    const cut = Math.floor(base.length * 0.7);
    const line = (name, r, ref) => {
      const ex = r.map((x, i) => x - ref[i]);
      const t = tstat(monthly(ex.slice(0, cut), times.slice(0, cut)));
      const late = yearly(r.slice(cut)) - yearly(ref.slice(cut));
      return `| ${name} | ${pct(yearly(r.slice(0, cut)), 1)} | ${pct(yearly(ref.slice(0, cut)), 1)} | ${f2(t)} | ${pct(yearly(r.slice(cut)), 1)} | ${pct(yearly(ref.slice(cut)), 1)} | ${pct(fall(r), 1)} | ${t > 3 && late > 0 ? '**PASS**' : 'fail'} |`;
    };
    L.push('**B and C. Daily rules**', '', '| Rule | Yearly, first 70% | Benchmark | Monthly t of the difference | Yearly, last 30% | Benchmark | Worst fall | Result |', '|---|---|---|---|---|---|---|---|');
    L.push(line('B1. Carry, always on (vs T-bills)', always, base), line(`B2. Carry when funding beats T-bills (${switches} switches)`, picky, base), line(`C. Step aside when crowded (${pct(outDays / base.length, 0).slice(1)} of days; vs holding)`, aside, hold), '');
    L.push(`The last 30% starts ${new Date(times[cut] - 1).toISOString().slice(0, 10)}. Always-on carry by year, against T-bills:`, '');
    const ys = [...new Set(times.map((t) => new Date(t - 1).getUTCFullYear()))];
    const yr = (r, y) => pct(grow(r.filter((_, i) => new Date(times[i] - 1).getUTCFullYear() === y)) - 1, 1);
    L.push(`| | ${ys.map((y) => (y === ys[0] ? `${y} (part)` : y)).join(' | ')} |`, `|---|${ys.map(() => '---').join('|')}|`, `| Carry | ${ys.map((y) => yr(always, y)).join(' | ')} |`, `| T-bills | ${ys.map((y) => yr(base, y)).join(' | ')} |`, '');
  }
  const md = ['# Funding-rate study', '', `*Deribit BTC and ETH perpetuals, hourly, daily rules over ${span}. Experiment A follows an X article ("How to Build a One-Person Quant Trading Lab"); B and C are ours. Regenerate: \`NODE_USE_ENV_PROXY=1 node scripts/fetch-funding.mjs && ./scripts/funding.sh\`.*`, '', 'Funding is a fee paid between holders of perpetual futures. When it is positive, buyers pay sellers.', '', ...L,
    '## Limits', '', '1. Carry leaves the coins and the profit on one exchange. An exchange failure, a frozen account or a forced closure is the main risk, and none of it shows in these numbers.', '2. One exchange. Funding on others differs, and this history includes no exchange failure.', '3. Prices are hourly closes, not quotes, and fills in a crash would be worse than assumed.', '4. Taxes, transfer fees and US access limits are ignored. Not a forecast or a recommendation.', ''].join('\n');
  await writeFile('FUNDING.md', md);
  console.log(md);
}
main().catch((e) => { console.error(e); process.exit(1); });
