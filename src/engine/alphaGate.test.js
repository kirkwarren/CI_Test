import { alphaRegression, applyDrawdownStops, buildBook, correlation, withoutBestDays } from './alphaGate';
import { makeGaussian, makeRng } from './random';

function normals(seed, n) {
  const g = makeGaussian(makeRng(seed));
  return Array.from({ length: n }, () => g());
}

const N = 2016; // eight years of days
const market = normals(1, N).map((z) => 0.0005 + 0.01 * z);

describe('alphaRegression', () => {
  test('recovers exact alpha and beta from a near-noiseless line', () => {
    const e = normals(2, N).map((z) => 1e-7 * z);
    const r = alphaRegression(market.map((m, i) => 0.0002 + 1.5 * m + e[i]), market);
    expect(r.beta).toBeCloseTo(1.5, 3);
    expect(r.alpha).toBeCloseTo(0.0002 * 252, 4);
    expect(r.t).toBeGreaterThan(100);
  });

  test('matches a hand-computed t-stat', () => {
    // x=[-1,0,1], y=[0,1,1]: slope 0.5, intercept 2/3, rss 1/6, se sqrt(1/18)
    const r = alphaRegression([0, 1, 1], [-1, 0, 1], 1);
    expect(r.beta).toBeCloseTo(0.5, 10);
    expect(r.alpha).toBeCloseTo(2 / 3, 10);
    expect(r.t).toBeCloseTo(2 / 3 / Math.sqrt(1 / 18), 10);
  });

  test('rejects a leveraged-market bot and hires a quiet planted edge', () => {
    const z = normals(3, N);
    const loud = market.map((m, i) => 1.8 * m + 0.004 * z[i]);
    const quiet = market.map((m, i) => 0.0005 + 0.1 * m + 0.004 * z[i]);
    expect(alphaRegression(loud, market).t).toBeLessThan(3);
    expect(alphaRegression(quiet, market).t).toBeGreaterThan(3);
  });

  test('pure noise clears t > 3 only rarely', () => {
    let hired = 0;
    for (let k = 0; k < 300; k++) {
      if (alphaRegression(normals(100 + k, 500), market.slice(0, 500)).t > 3) hired += 1;
    }
    expect(hired).toBeLessThanOrEqual(3);
  });
});

test('withoutBestDays drops the best days and keeps pairs aligned', () => {
  const r = withoutBestDays([1, 9, 2, 8, 3], [10, 90, 20, 80, 30], 2);
  expect(r).toEqual({ strategy: [1, 2, 3], market: [10, 20, 30] });
});

describe('buildBook', () => {
  const s = (seed, vol) => normals(seed, 1000).map((z) => vol * z);

  test('skips a hidden copy and keeps the stronger original', () => {
    const a = s(11, 0.005);
    const noise = s(12, 0.0005);
    const copy = a.map((r, i) => r + noise[i]);
    expect(correlation(a, copy)).toBeGreaterThan(0.9);
    const book = buildBook([{ key: 'a', rets: a }, { key: 'copy', rets: copy }]);
    expect(Object.keys(book.weights)).toEqual(['a']);
    expect(book.skipped).toEqual([{ key: 'copy', clashesWith: 'a' }]);
  });

  test('caps weights, leaves the rest in cash and never borrows', () => {
    const book = buildBook([{ key: 'a', rets: s(21, 0.001) }, { key: 'b', rets: s(22, 0.001) }]);
    expect(book.weights.a).toBe(0.25);
    expect(book.cash).toBeCloseTo(0.5, 10);
  });

  test('scales a wild book down to the volatility target', () => {
    const book = buildBook([31, 32, 33, 34].map((k) => ({ key: `${k}`, rets: s(k, 0.05) })));
    expect(book.vol).toBeCloseTo(0.1, 6);
  });

  test('nothing hired means all cash', () => {
    expect(buildBook([])).toEqual({ weights: {}, skipped: [], cash: 1, vol: 0 });
  });
});

test('drawdown stops halve at 10%, close at 15%, and act the next day', () => {
  const r = applyDrawdownStops([-0.11, -0.04, -0.06, 0.5, 0.5]);
  expect(r.halvedOn).toBe(0);
  expect(r.rets.slice(0, 3)).toEqual([-0.11, -0.02, -0.03]);
  expect(r.closedOn).toBe(2);
  expect(r.rets.slice(3)).toEqual([0, 0]);
});
