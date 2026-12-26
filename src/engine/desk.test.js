import { judge, luckBar, parseRule, referee, riskGate, ruleMenu, ruleReturns } from './desk';
import { makeGaussian, makeRng } from './random';

const noise = (seed, n, mu = 0) => {
  const g = makeGaussian(makeRng(seed));
  return Array.from({ length: n }, () => mu + 0.01 * g());
};

test('the menu holds 2,000 distinct, parseable rules', () => {
  const menu = ruleMenu();
  expect(new Set(menu).size).toBe(2000);
  menu.forEach(parseRule);
  expect(() => parseRule('momentum_0_1')).toThrow();
  expect(() => parseRule('buy_the_dip')).toThrow();
});

test('returns are lagged one day and charge costs on position changes', () => {
  const r = ruleReturns(parseRule('momentum_1_1'), [100, 110, 99, 99], 0.001);
  expect(r[0]).toBe(0); // warm-up
  expect(r[1]).toBeCloseTo(-0.1 - 0.001, 10); // long after the rise, loses the fall
  expect(r[2]).toBeCloseTo(0 - 0.002, 10); // flips to short: two units
});

test('changing a future price never changes earlier returns', () => {
  const closes = noise(5, 400).reduce((p, x) => [...p, p[p.length - 1] * (1 + x)], [100]);
  const bent = closes.map((c, i) => (i > 300 ? c * 3 : c));
  for (const name of ['momentum_20_1', 'cross_10_50_-1']) {
    const a = ruleReturns(parseRule(name), closes, 0.001).slice(0, 300);
    expect(Array.from(ruleReturns(parseRule(name), bent, 0.001).slice(0, 300))).toEqual(Array.from(a));
  }
});

test('the luck bar rises with tries', () => {
  expect(luckBar(2000, 1764)).toBeGreaterThan(luckBar(20, 1764));
  // about 3.4 standard errors for 2,000 tries
  expect(luckBar(2000, 1764) * Math.sqrt(1764)).toBeCloseTo(3.43, 1);
});

test('the same track record passes after few tries and fails after many', () => {
  const r = noise(9, 1764, 0.0011);
  expect(judge(r, 2).confidence).toBeGreaterThan(0.95);
  expect(judge(r, 1e6).confidence).toBeLessThan(0.95);
});

describe('referee', () => {
  test('never touches sealed data for a rejected idea', () => {
    const openSealed = jest.fn();
    expect(referee({ build: noise(1, 1000), openSealed, tries: 50 }).verdict).toBe('REJECT');
    expect(openSealed).not.toHaveBeenCalled();
  });
  test('judges sealed data once, then keeps the first verdict', () => {
    const build = noise(2, 1764, 0.002);
    expect(referee({ build, openSealed: () => noise(3, 700, 0.002), tries: 3 }).verdict).toBe('PAPER');
    const failed = referee({ build, openSealed: () => noise(4, 700, -0.001), tries: 3 });
    expect(failed.verdict).toBe('FAILED SEALED');
    const openSealed = jest.fn();
    expect(referee({ build, openSealed, tries: 3, alreadyOpened: failed }).verdict).toBe('FAILED SEALED');
    expect(openSealed).not.toHaveBeenCalled();
  });
});

describe('riskGate', () => {
  const base = { equity: 10000, symbol: 'SPY', entry: 100, stop: 90 };
  test('risks 0.5% of equity and caps a name at 10%', () => {
    expect(riskGate(base).units).toBeCloseTo(5, 10);
    expect(riskGate({ ...base, stop: 99 }).units).toBeCloseTo(10, 10);
  });
  test('refuses on every limit', () => {
    for (const bad of [{ killed: true }, { dayPnl: -200 }, { open: ['SPY'] }, { open: ['a', 'b', 'c', 'd', 'e'] }, { stop: 100 }, { stop: NaN }]) {
      expect(riskGate({ ...base, ...bad }).ok).toBe(false);
    }
  });
});
