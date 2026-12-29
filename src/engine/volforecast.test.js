import { ewmaVol, garchVol, portfolioReturns, windowVol } from './volforecast';
import { makeGaussian, makeRng } from './random';

const g = makeGaussian(makeRng(3));
const calm = Array.from({ length: 700 }, () => 0.01 * g());

test('all three agree in a steady market', () => {
  const truth = 0.01 * Math.sqrt(252);
  for (const f of [windowVol, ewmaVol, garchVol]) expect(Math.abs(f(calm) / truth - 1)).toBeLessThan(0.25);
});

test('the reactive estimates rise faster after a shock and the window lags', () => {
  const shock = [...calm, ...Array.from({ length: 8 }, () => 0.04 * g())];
  expect(ewmaVol(shock)).toBeGreaterThan(1.3 * windowVol(shock));
  expect(garchVol(shock)).toBeGreaterThan(garchVol(calm));
});

test('portfolio returns weight each asset', () => {
  const r = portfolioReturns({ a: [100, 110, 110], b: [100, 100, 50] }, { a: 0.5, b: 0.2 }, 0, 2);
  expect(r[0]).toBeCloseTo(0.05, 12);
  expect(r[1]).toBeCloseTo(-0.1, 12);
});
