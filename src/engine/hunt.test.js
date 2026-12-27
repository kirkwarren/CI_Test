import { aboveAverage, calmestThird, luckLine, replay, runHunt, sizes, strongestThird } from './hunt';
import { makeGaussian, makeRng } from './random';

const N = 600;
const dates = Array.from({ length: N }, (_, i) => new Date(Date.UTC(2020, 0, 1 + i)).toISOString().slice(0, 10));
function market(vols, seed = 1, drift = 0.0005) {
  const opens = {};
  const closes = {};
  vols.forEach((v, k) => {
    const g = makeGaussian(makeRng(seed + k));
    let p = 100;
    opens[`s${k}`] = [];
    closes[`s${k}`] = [];
    for (let i = 0; i < N; i++) {
      p *= 1 + drift / 2 + (v / 2) * g();
      opens[`s${k}`].push(p);
      p *= 1 + drift / 2 + v * g();
      closes[`s${k}`].push(p);
    }
  });
  return { opens, closes, dates };
}
const opt = { from: 210, to: N - 2, cost: 0.001, maxPositions: 2, periodsPerYear: 365 };

test('luck line matches the published table', () => {
  expect(luckLine(10, 1)).toBeCloseTo(2.15, 2);
  expect(luckLine(1000, 5)).toBeCloseTo(1.66, 2);
  expect(luckLine(100000, 10)).toBeCloseTo(1.52, 2);
});

test('the two sets of books agree', () => {
  for (const rule of [aboveAverage(20), calmestThird(90), strongestThird(90, 's0')]) {
    const m = market([0.01, 0.02, 0.03, 0.04, 0.02, 0.01]);
    const a = runHunt(m, rule, opt);
    expect(a.journal.length).toBeGreaterThan(3);
    expect(Math.abs(replay(m, a.journal, opt) / a.equity - 1)).toBeLessThan(1e-9);
  }
});

test('no decision uses a later price', () => {
  const m = market([0.01, 0.02, 0.03]);
  const bent = market([0.01, 0.02, 0.03]);
  for (const s of Object.keys(bent.opens)) for (let i = 400; i < N; i++) { bent.opens[s][i] *= 2; bent.closes[s][i] *= 0.3; }
  for (const rule of [aboveAverage(20), calmestThird(90), strongestThird(90, 's0')]) {
    const a = runHunt(m, rule, { ...opt, to: 398 });
    const b = runHunt(bent, rule, { ...opt, to: 398 });
    expect(b.rets).toEqual(a.rets);
    expect(b.journal).toEqual(a.journal);
  }
});

test('calmest third picks the calmest, sizes fall as volatility rises and respect limits', () => {
  const m = market([0.03, 0.005, 0.03]);
  expect(calmestThird(90)(m.closes, 300)).toEqual(['s1']);
  const w = sizes(['s0', 's1', 's2'], m.closes, 300, 1, 365);
  expect(w.s1).toBeGreaterThan(w.s0);
  expect(Math.max(...Object.values(w))).toBeLessThanOrEqual(0.25);
  const many = market(Array(6).fill(0.001));
  const g = sizes(Object.keys(many.closes), many.closes, 300, 1, 365);
  expect(Object.values(g).reduce((a, b) => a + b, 0)).toBeCloseTo(0.5, 10);
});

test('a 10% fall from the top stops the strategy for good', () => {
  const m = market([0.002, 0.002, 0.002], 5, -0.01);
  const r = runHunt(m, () => ['s0', 's1', 's2'], opt);
  expect(r.stopped).not.toBeNull();
  const k = r.stopped - opt.from;
  expect(r.rets.slice(k).every((x) => x === 0)).toBe(true);
  expect(r.equity).toBeGreaterThan(0.88);
});
