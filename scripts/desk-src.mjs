// Desk runner. State lives in data/desk/: ideas.json is the only file an idea
// generator should write; ledger.json is the referee's memory (every try, and
// which ideas have had their single look at sealed data).
//
// The seal date is set once, at 70% of SPY's history on the first run, and
// then never moves, although the history files roll forward.

import { existsSync } from 'node:fs';
import { readFile, readdir, writeFile } from 'node:fs/promises';
import path from 'node:path';

import { judge, parseRule, prefixSums, referee, riskGate, ruleMenu, ruleReturns } from '../src/engine/desk';
import { makeGaussian, makeRng } from '../src/engine/random';
import { mean, stddev } from '../src/engine/metrics';

const DESK = path.resolve('data', 'desk');
const HIST = path.resolve('data', 'history');
const PRIOR_TRIES = 44; // 20 program-lab + 24 hiring-gate strategies on this data
const MIN_BUILD = 500;
const PAPER_EQUITY = 10000;

const isCrypto = (s) => s.endsWith('-USD');
const costOf = (s) => (isCrypto(s) ? 0.0025 : 0.001);
const ppy = (s) => (isCrypto(s) ? 365 : 252);
const sharpe = (r) => { const a = Array.from(r); const sd = stddev(a); return sd > 0 ? mean(a) / sd : 0; };
const readJson = async (f, fallback) => (existsSync(f) ? JSON.parse(await readFile(f, 'utf8')) : fallback);
const save = (name, x) => writeFile(path.join(DESK, name), `${JSON.stringify(x, null, 2)}\n`);

async function load(symbol) {
  const lines = (await readFile(path.join(HIST, `${symbol}.csv`), 'utf8')).trim().split('\n').slice(1);
  const rows = lines.map((l) => l.split(',')).filter((c) => Number(c[4]) > 0);
  return { dates: rows.map((c) => c[0]), closes: rows.map((c) => Number(c[4])) };
}

async function ledgerState() {
  const saved = await readJson(path.join(DESK, 'ledger.json'), null);
  if (saved) return saved;
  const { dates } = await load('SPY');
  return { sealDate: dates[Math.floor(dates.length * 0.7)], priorTries: PRIOR_TRIES, trials: [], searches: [] };
}
const tryCount = (l) => l.priorTries + l.trials.length + l.searches.reduce((s, x) => s + x.newTries, 0);

// Number of returns whose closing day is before the seal date.
const buildLength = (dates, sealDate) => dates.filter((d) => d < sealDate).length - 1;

async function runIdeas() {
  const ledger = await ledgerState();
  const ideas = await readJson(path.join(DESK, 'ideas.json'), []);
  for (const idea of ideas) {
    parseRule(idea.rule);
    for (const k of ['symbol', 'whoLoses', 'whyTheyKeepLosing', 'whyNotCompetedAway']) {
      if (!idea[k]) throw new Error(`${idea.rule}: missing ${k}`);
    }
  }
  // Log every try before judging any, so all of them face the full count.
  for (const { symbol, rule } of ideas) {
    if (!ledger.trials.some((t) => t.symbol === symbol && t.rule === rule)) {
      ledger.trials.push({ symbol, rule, registered: new Date().toISOString().slice(0, 10) });
    }
  }
  await save('ledger.json', ledger);
  const tries = tryCount(ledger);
  for (const { symbol, rule } of ideas) {
    const trial = ledger.trials.find((t) => t.symbol === symbol && t.rule === rule);
    const { dates, closes } = await load(symbol);
    const cut = buildLength(dates, ledger.sealDate);
    if (cut < MIN_BUILD) throw new Error(`${symbol}: only ${cut} build days`);
    const parsed = parseRule(rule);
    const v = referee({
      build: ruleReturns(parsed, closes.slice(0, cut + 1), costOf(symbol)),
      openSealed: () => ruleReturns(parsed, closes, costOf(symbol)).slice(cut),
      tries,
      alreadyOpened: trial.opened ? trial : null,
    });
    const year = Math.sqrt(ppy(symbol));
    const hold = closes.slice(1, cut + 1).map((c, i) => c / closes[i] - 1);
    Object.assign(trial, v, { tries, judged: new Date().toISOString().slice(0, 10), annualSharpe: v.sharpe * year, annualBar: v.bar * year, holdSharpe: sharpe(hold) * year });
    if (v.verdict === 'PAPER') {
      const last = closes[closes.length - 1];
      const side = Math.sign(ruleReturns(parsed, [...closes, last * 1.01], 0).at(-1));
      const move = stddev(closes.slice(-60).map((c, i, a) => (i ? c / a[i - 1] - 1 : 0)).slice(1));
      if (side) {
        const gate = riskGate({ equity: PAPER_EQUITY, symbol, entry: last, stop: last * (1 - side * 3 * move), killed: existsSync(path.join(DESK, 'KILL')) });
        console.log(`PAPER TICKET ${symbol} ${side > 0 ? 'long' : 'short'}: ${JSON.stringify(gate)}`);
      }
    }
  }
  await save('ledger.json', ledger);
}

async function runSearch() {
  const ledger = await ledgerState();
  const menu = ruleMenu().map((name) => [name, parseRule(name)]);
  const symbols = (await readdir(HIST)).filter((f) => f.endsWith('.csv')).map((f) => f.slice(0, -4)).sort();
  const assets = [];
  const skipped = [];
  for (const symbol of symbols) {
    const { dates, closes } = await load(symbol);
    const cut = buildLength(dates, ledger.sealDate);
    if (cut < MIN_BUILD) skipped.push(symbol);
    else assets.push({ symbol, build: closes.slice(0, cut + 1) });
  }
  const size = assets.length * menu.length;
  if (!ledger.searches.some((s) => s.id === 'menu')) {
    const overlap = ledger.trials.filter((t) => assets.some((a) => a.symbol === t.symbol) && menu.some(([n]) => n === t.rule)).length;
    ledger.searches.push({ id: 'menu', date: new Date().toISOString().slice(0, 10), newTries: size - overlap });
  }
  const tries = tryCount(ledger);
  const best = assets.map(({ symbol, build }) => {
    const sums = prefixSums(build);
    let top = null;
    for (const [name, rule] of menu) {
      const r = ruleReturns(rule, build, costOf(symbol), sums);
      const s = sharpe(r);
      if (!top || s > top.s) top = { s, name, r };
    }
    const year = Math.sqrt(ppy(symbol));
    const j = judge(top.r, tries);
    return { symbol, rule: top.name, annualSharpe: j.sharpe * year, annualBar: j.bar * year, confidence: j.confidence, confidenceIfOnlyTry: judge(top.r, 2).confidence, days: top.r.length };
  }).sort((a, b) => b.confidence - a.confidence);
  Object.assign(ledger.searches.find((s) => s.id === 'menu'), { tries, assets: assets.length, skipped, best });
  await save('ledger.json', ledger);
}

// Is the judge any good? 2,520 random days, 70% build, 2bps costs.
async function runNoise() {
  const menu = ruleMenu().map((name) => [name, parseRule(name)]);
  const planted = 'momentum_5_1';
  const plantedRule = parseRule(planted);
  const picker = makeRng(77);
  const short = [plantedRule, ...Array.from({ length: 19 }, () => menu[Math.floor(picker() * menu.length)][1])];
  const DAYS = 2520;
  const CUT = 1764;
  const MARKETS = 60;
  const median = (a) => { const s = [...a].sort((x, y) => x - y); return (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2; };
  const result = [];
  for (const edge of [0, 1, 2]) {
    const rec = { edge, markets: MARKETS, growth: [], sealed: [], fullPass: 0, fullFound: 0, shortPass: 0, onePass: 0 };
    for (let k = 0; k < MARKETS; k++) {
      const g = makeGaussian(makeRng(5000 + k)); // same noise at every edge size
      const closes = [100];
      for (let i = 0; i < DAYS; i++) {
        const drift = i >= 5 ? Math.sign(closes[i] - closes[i - 5]) * (edge / Math.sqrt(252)) * 0.01 : 0;
        closes.push(closes[i] * (1 + drift + 0.01 * g()));
      }
      const sums = prefixSums(closes);
      const bestOf = (rules) => {
        let top = null;
        for (const rule of rules) {
          const r = ruleReturns(rule, closes, 0.0002, sums);
          const s = sharpe(r.subarray(0, CUT));
          if (!top || s > top.s) top = { s, rule, r };
        }
        return top;
      };
      const full = bestOf(menu.map(([, r]) => r));
      const few = bestOf(short);
      const one = bestOf([plantedRule]);
      rec.growth.push(full.r.slice(0, CUT).reduce((a, x) => a * (1 + x), 1));
      rec.sealed.push(sharpe(full.r.slice(CUT)) * Math.sqrt(252));
      const pass = (t, n) => judge(t.r.slice(0, CUT), n).confidence > 0.95;
      if (pass(full, 2000)) { rec.fullPass += 1; if (full.rule.kind === 'momentum' && full.rule.n === 5) rec.fullFound += 1; }
      if (pass(few, 20)) rec.shortPass += 1;
      if (pass(one, 2)) rec.onePass += 1;
    }
    result.push({ edge, markets: MARKETS, medianGrowthOf10k: 10000 * median(rec.growth), medianSealedSharpe: median(rec.sealed), fullPass: rec.fullPass, fullFound: rec.fullFound, shortPass: rec.shortPass, onePass: rec.onePass });
  }
  await save('noise.json', result);
}

async function report() {
  const ledger = await ledgerState();
  const ideas = await readJson(path.join(DESK, 'ideas.json'), []);
  const noise = await readJson(path.join(DESK, 'noise.json'), null);
  const f = (x) => (x == null ? '-' : x.toFixed(2));
  const pc = (x) => `${(x * 100).toFixed(1)}%`;
  const judged = ledger.trials.filter((t) => t.verdict);
  const search = ledger.searches.find((s) => s.id === 'menu');
  const passed = search ? search.best.filter((b) => b.confidence > 0.95) : [];
  const md = [
    '# One-person desk',
    '',
    `*A rule menu, a judge and a referee, after an X article (article 2132097729333469184). Build data ends before ${ledger.sealDate}; later data is sealed and opened once per idea, only if the idea passes. Paper only: no broker, no keys, no orders. Commands: \`./scripts/desk.sh ideas | search | noise\`.*`,
    '',
    `**Tries counted so far: ${tryCount(ledger).toLocaleString('en-US')}** (including ${ledger.priorTries} strategies from PROGRAMS.md and HEDGE-FUND-TEST.md). Approved for paper: **${judged.filter((t) => t.verdict === 'PAPER').length}**.`,
    '',
    '## Ideas with a reason',
    '',
    '| Asset | Rule | Sharpe (build) | Buy-and-hold | Luck bar | Confidence | Tries at judging | Sealed Sharpe | Verdict |',
    '|---|---|---|---|---|---|---|---|---|',
    ...judged.map((t) => `| ${t.symbol} | ${t.rule} | ${f(t.annualSharpe)} | ${f(t.holdSharpe)} | ${f(t.annualBar)} | ${pc(t.confidence)} | ${t.tries} | ${t.opened ? f(t.sealedSharpe * Math.sqrt(ppy(t.symbol))) : 'not opened'} | ${t.verdict} |`),
    '',
    ...ideas.map((i) => `- **${i.symbol} ${i.rule}.** Who loses: ${i.whoLoses} ${i.priorKnowledge || ''}`),
    '',
    ...(search ? [
      '## Every rule on every asset',
      '',
      `${ruleMenu().length.toLocaleString('en-US')} rules on ${search.assets} assets (${search.skipped.length ? `skipped for short history: ${search.skipped.join(', ')}` : 'none skipped'}). **${passed.length}** asset${passed.length === 1 ? '' : 's'} had a best rule above 95% confidence after counting all ${search.tries.toLocaleString('en-US')} tries. ${search.best.filter((b) => b.confidenceIfOnlyTry > 0.95).length} would have "passed" if the search were hidden and the winner shown as a lone idea.`,
      '',
      '| Asset | Best of 2,000 | Sharpe (build) | Luck bar | Confidence | Confidence if the search were hidden |',
      '|---|---|---|---|---|---|',
      ...search.best.slice(0, 10).map((b) => `| ${b.symbol} | ${b.rule} | ${f(b.annualSharpe)} | ${f(b.annualBar)} | ${pc(b.confidence)} | ${pc(b.confidenceIfOnlyTry)} |`),
      '',
      'Top 10 shown; the rest are in `data/desk/ledger.json`. Sealed data was not opened for any of these.',
      '',
    ] : []),
    ...(noise ? [
      '## Does the judge work?',
      '',
      `Simulated markets, ${noise[0].markets} per row, 10 years each. The planted edge follows \`momentum_5_1\` at the stated yearly Sharpe before costs.`,
      '',
      '| Planted Sharpe | $10,000 in the best of 2,000 (7y build) | Its Sharpe on the last 3y | Passed: 2,000 rules | Passed: 20 rules incl. the real one | Passed: the real one alone |',
      '|---|---|---|---|---|---|',
      ...noise.map((n) => `| ${n.edge === 0 ? 'none (pure noise)' : f(n.edge)} | $${Math.round(n.medianGrowthOf10k).toLocaleString('en-US')} | ${f(n.medianSealedSharpe)} | ${n.fullPass}/${n.markets} | ${n.shortPass}/${n.markets} | ${n.onePass}/${n.markets} |`),
      '',
    ] : []),
    '## Limits',
    '',
    '1. The sealed data is sealed only from this desk. Earlier studies in this repo already looked at the same years.',
    '2. Tries are counted by name, so near-identical rules each count. That makes the bar stricter than it needs to be.',
    '3. Costs are 10bps per unit traded on equities and 25bps on crypto (a flip is two units). Short borrow fees and dividends are not modelled.',
    '4. Nothing here is a forecast or recommendation.',
    '',
  ].join('\n');
  await writeFile(path.resolve('DESK.md'), md);
  console.log(md);
}

const cmd = process.argv[2];
const jobs = { ideas: runIdeas, search: runSearch, noise: runNoise, report: async () => {} };
if (!jobs[cmd]) {
  console.error('usage: desk.sh ideas|search|noise|report');
  process.exit(1);
}
jobs[cmd]().then(report).catch((err) => {
  console.error(err);
  process.exit(1);
});
