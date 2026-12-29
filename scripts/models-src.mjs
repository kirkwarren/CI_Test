// Three of ten "AI quant team" formulas from an X post that daily prices can
// test, each against the simplest alternative. Fixed before the first run:
// refit every 63 days on all earlier data after a 756-day start; 10bps a side.
import { readFile, writeFile } from 'node:fs/promises';

import { fitGarch, fitHmm, garchPath, hmmForecast, maxSharpe, qlike } from '../src/engine/models';
import { alphaRegression } from '../src/engine/alphaGate';
import { mean, stddev } from '../src/engine/metrics';

const START = 756;
const STEP = 63;
const ETFS = ['SPY', 'QQQ', 'IWM', 'EFA', 'EEM', 'TLT', 'GLD', 'XLE', 'XLF', 'XLK', 'XLV', 'VNQ'];
const pct = (x, d = 1) => `${x >= 0 ? '+' : ''}${(x * 100).toFixed(d)}%`;
const f2 = (x) => x.toFixed(2);
const perf = (r, ppy) => {
  let e = 1; let p = 1; let d = 0;
  for (const x of r) { e *= 1 + x; p = Math.max(p, e); d = Math.min(d, e / p - 1); }
  return { cagr: e ** (ppy / r.length) - 1, sharpe: (mean(r) / stddev(r)) * Math.sqrt(ppy), fall: d };
};
async function load(s) {
  const c = (await readFile(`data/history/${s}.csv`, 'utf8')).trim().split('\n').slice(1).map((l) => l.split(','));
  const close = c.map((x) => +x[4]);
  return { dates: c.slice(1).map((x) => x[0]), r: close.slice(1).map((x, i) => x / close[i] - 1) };
}

async function main() {
  const L = ['# Three "AI quant team" models, tested', '', '*Walk-forward on the 10-year daily history: fitted only on earlier days, refitted every 63. The X post gives formulas and sample outputs, but no data or test. Regenerate: `./scripts/models.sh`.*', ''];

  L.push('## GARCH: does it forecast volatility better?', '', 'Average forecast loss for next-day variance (QLIKE, lower is better). The project\'s allocation overlay uses a simple trailing window.', '', '| Asset | 60-day window | Exponential (0.94) | GARCH(1,1) | GARCH vs window | t of the gain |', '|---|---|---|---|---|---|');
  for (const s of ['SPY', 'QQQ', 'TLT', 'GLD', 'BTC-USD', 'ETH-USD']) {
    const { r } = await load(s);
    let ew = mean(r.slice(0, START).map((x) => x * x));
    const loss = [[], [], []];
    let p = null;
    for (let i = START; i < r.length; i++) {
      if ((i - START) % STEP === 0) p = garchPath(r, fitGarch(r.slice(0, i)));
      const r2 = Math.max(r[i] ** 2, 1e-8);
      const win = mean(r.slice(i - 60, i).map((x) => x * x));
      [win, ew, p[i]].forEach((h, k) => loss[k].push(qlike(r2, h)));
      ew = 0.94 * ew + 0.06 * r[i] ** 2;
    }
    const gain = loss[0].map((x, i) => x - loss[2][i]);
    const m = loss.map(mean);
    L.push(`| ${s} | ${m[0].toFixed(3)} | ${m[1].toFixed(3)} | ${m[2].toFixed(3)} | ${pct(m[2] / m[0] - 1)} | ${f2((mean(gain) / stddev(gain)) * Math.sqrt(gain.length))} |`);
  }

  const all = {};
  for (const s of ETFS) all[s] = await load(s);
  const { dates } = all.SPY;
  if (ETFS.some((s) => all[s].dates.join() !== dates.join())) throw new Error('ETF dates differ');
  const run = (rule) => {
    let w = ETFS.map(() => 0);
    const out = [];
    for (let i = 252; i < dates.length; i++) {
      let fee = 0;
      if (i === 252 || dates[i].slice(0, 7) !== dates[i - 1].slice(0, 7)) {
        const t = rule(ETFS.map((s) => all[s].r.slice(i - 252, i)));
        fee = t.reduce((a, x, k) => a + Math.abs(x - w[k]), 0) * 0.001;
        w = t;
      }
      const g = w.reduce((a, x, k) => a + x * all[ETFS[k]].r[i], 0);
      out.push(g - fee);
      w = w.map((x, k) => (x * (1 + all[ETFS[k]].r[i])) / (1 + g));
    }
    return out;
  };
  let promised = [];
  const ms = run((c) => {
    const w = maxSharpe(c);
    const past = c[0].map((_, d) => w.reduce((a, x, k) => a + x * c[k][d], 0));
    if (stddev(past) > 0) promised.push((mean(past) / stddev(past)) * Math.sqrt(252));
    return w;
  });
  const books = [['Maximum Sharpe (the frontier)', ms], ['Inverse volatility', run((c) => { const v = c.map((x) => 1 / stddev(x)); const t = v.reduce((a, b) => a + b, 0); return v.map((x) => x / t); })], ['Equal weight', run((c) => c.map(() => 1 / c.length))], ['SPY', all.SPY.r.slice(252)]];
  L.push('', '## Efficient frontier: do the "best" weights stay best?', '', `Twelve ETFs, reweighted monthly from the past year, ${dates[252]} to ${dates.at(-1)}.`, '', '| Portfolio | Yearly return | Sharpe | Worst fall |', '|---|---|---|---|');
  for (const [n, r] of books) { const x = perf(r, 252); L.push(`| ${n} | ${pct(x.cagr)} | ${f2(x.sharpe)} | ${pct(x.fall)} |`); }
  L.push('', `The optimiser's weights had an average Sharpe of ${f2(mean(promised))} on the year they were fitted to. They delivered ${f2(perf(ms, 252).sharpe)}.`);
  const cut = Math.floor(ms.length * 0.7);
  const vs = (r, a, b) => { const x = alphaRegression(ms.slice(a, b), r.slice(a, b)); return `${pct(x.alpha)} (t ${f2(x.t)})`; };
  L.push('', 'Added after seeing that result, to check whether it could be luck. Yearly alpha of the frontier portfolio:', '', '| Against | Whole period | First 70% | Last 30% |', '|---|---|---|---|');
  for (const [n, r] of books.slice(1)) L.push(`| ${n} | ${vs(r, 0, r.length)} | ${vs(r, 0, cut)} | ${vs(r, cut, r.length)} |`);

  L.push('', '## Hidden Markov model: does knowing the regime help?', '', 'Three regimes. Hold the asset only when the expected next-day return is positive.', '', '| Asset | Yearly return, model | Holding | Sharpe, model | Holding | Worst fall, model | Holding | Days invested |', '|---|---|---|---|---|---|---|---|');
  for (const [s, ppy, cost] of [['SPY', 252, 0.001], ['QQQ', 252, 0.001], ['GLD', 252, 0.001], ['BTC-USD', 365, 0.0025]]) {
    const { r } = await load(s);
    const out = [];
    let pos = 0;
    let inn = 0;
    let fc = null;
    for (let i = START; i < r.length; i++) {
      if ((i - START) % STEP === 0) fc = hmmForecast(fitHmm(r.slice(0, i)), r);
      const want = fc[i - 1] > 0 ? 1 : 0;
      out.push(want * r[i] - Math.abs(want - pos) * cost);
      pos = want;
      inn += want;
    }
    const a = perf(out, ppy);
    const h = perf(r.slice(START), ppy);
    L.push(`| ${s} | ${pct(a.cagr)} | ${pct(h.cagr)} | ${f2(a.sharpe)} | ${f2(h.sharpe)} | ${pct(a.fall)} | ${pct(h.fall)} | ${Math.round((100 * inn) / out.length)}% |`);
  }
  L.push('', '## Not tested', '', 'Order flow and Avellaneda-Stoikov need live order books; Heston needs option prices. The neural network, MCMC, diffusion and topology items give no trading rule to test.', '', 'Prices exclude dividends. Not a forecast or a recommendation.', '');
  await writeFile('MODELS.md', L.join('\n'));
  console.log(L.join('\n'));
}
main().catch((e) => { console.error(e); process.exit(1); });
