import { atr, crossings, dailyReturns, drip, exitResult, falls, monthlyMix, nightDay, withoutExtremes } from './holder';

test('night and day multiply back to buy-and-hold, and costs hit both', () => {
  const b = { open: [10, 12, 9], close: [10, 11, 12] };
  const r = nightDay(b);
  expect(r.night).toBeCloseTo((12 / 10) * (9 / 11), 12);
  expect(r.night * r.day).toBeCloseTo(12 / 10, 12);
  expect(nightDay(b, 0.01).night).toBeCloseTo(r.night * 0.99 ** 4, 12);
});

test('removing extremes', () => {
  const rets = dailyReturns([100, 110, 99, 99]);
  expect(withoutExtremes(rets, 1)).toBeCloseTo(0.9, 12);
  expect(withoutExtremes(rets, 1, 'worst')).toBeCloseTo(1.1, 12);
});

describe('exitResult', () => {
  const flat = (close) => ({ close, high: close, low: close });
  const ones = (n) => Array(n).fill(1);
  test('target sells at the first close at or above it', () => {
    const b = flat([100, 110, 121, 200]);
    expect(exitResult(b, ones(4), 0, { horizon: 3, target: 0.2 })).toEqual({ ret: 121 / 100 - 1, exit: 2 });
    expect(exitResult(b, ones(4), 0, { horizon: 3 }).ret).toBeCloseTo(1, 12);
  });
  test('trailing line uses only earlier closes and never moves down', () => {
    const b = flat([100, 110, 108, 106, 150]);
    // widening ATR on bar 2 must not lower the line set at 107
    expect(exitResult(b, [1, 1, 5, 5, 5], 0, { horizon: 4, trailAtr: 3 }).exit).toBe(3);
  });
});

test('atr includes gaps', () => {
  const a = atr({ high: [10, 20], low: [9, 19], close: [10, 20] }, 1);
  expect(a).toEqual([null, 10]);
});

test('falls finds separate episodes, including an unfinished one', () => {
  expect(falls([100, 85, 100, 95, 101, 80]).map((f) => [f.peak, f.trough])).toEqual([[0, 1], [4, 5]]);
});

test('crossings merges nearby spells', () => {
  expect(crossings([10, 31, 10, 31, 10, 10, 10, 31], 30, 2)).toEqual([1, 7]);
});

test('monthly mix resets at month end', () => {
  const dates = ['2020-01-30', '2020-01-31', '2020-02-03'];
  const r = monthlyMix({ a: [1, 2, 4], b: [1, 1, 1] }, { a: 0.5, b: 0.5 }, dates);
  expect(r.growth).toBeCloseTo(1.5 * 1.5, 12);
});

test('drip buys more units when cheap', () => {
  expect(drip([10, 5, 10], [0, 1], 2)).toEqual({ paid: 200, value: 300, ret: 0.5 });
});
