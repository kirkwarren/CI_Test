import { carryReturn, dropEvents, monthly, toDays } from './funding';
import { fitGarch, fitHmm, garchPath, hmmForecast, maxSharpe, qlike } from './models';
import { makeGaussian, makeRng } from './random';

test('carry ignores price moves and earns basis and funding', () => {
  expect(carryReturn({ index: 100, perp: 100 }, { index: 50, perp: 50 }, 0.001)).toBeCloseTo(0.001, 12);
  expect(carryReturn({ index: 100, perp: 102 }, { index: 100, perp: 100 }, 0)).toBeCloseTo(0.02, 12);
});

test('drop events use past funding only, skip the hold, and charge funding', () => {
  const rows = Array.from({ length: 30 }, (_, i) => ({ t: i, index: 100, perp: 100, f1: 0.0001, f8: i / 1e4 }));
  for (let i = 12; i < 30; i++) rows[i].perp = 97;
  for (let i = 14; i < 30; i++) rows[i].perp = 94; // inside the hold: ignored
  const ev = dropEvents(rows, { window: 10, hold: 4 });
  expect(ev.map((e) => e.i)).toEqual([12]);
  expect(ev[0].high).toBe(true);
  expect(ev[0].gross).toBeCloseTo(94 / 97 - 1 - 0.0004, 12);
  rows[13].f8 = 99; // later funding cannot change the label
  expect(dropEvents(rows, { window: 10, hold: 4 })[0].high).toBe(true);
});

test('days sum hourly funding and months compound', () => {
  const H = 3600000;
  const rows = Array.from({ length: 49 }, (_, i) => ({ t: i * H, index: 100, perp: 100, f1: 0.001, f8: 0 }));
  const d = toDays(rows);
  expect(d).toHaveLength(2);
  expect(d[0].funding).toBeCloseTo(0.024, 12);
  expect(monthly([0.1, 0.1], [86400000, 2 * 86400000])[0]).toBeCloseTo(0.21, 12);
});

test('GARCH recovers planted parameters', () => {
  const g = makeGaussian(makeRng(4));
  const r = [];
  let h = 1e-4;
  for (let i = 0; i < 6000; i++) { const x = Math.sqrt(h) * g(); r.push(x); h = 5e-6 + 0.1 * x * x + 0.85 * h; }
  const p = fitGarch(r);
  expect(Math.abs(p.alpha - 0.1)).toBeLessThan(0.03);
  expect(Math.abs(p.beta - 0.85)).toBeLessThan(0.05);
  expect(garchPath(r, p)).toHaveLength(6001);
  expect(qlike(1, 1)).toBe(0);
});

test('max Sharpe matches the closed form for independent assets', () => {
  const a = [0.03, -0.01, 0.03, -0.01]; // mean .01
  const b = [0.03, 0.03, -0.01, -0.01]; // same, uncorrelated
  expect(maxSharpe([a, b]).map((x) => +x.toFixed(6))).toEqual([0.5, 0.5]);
  expect(maxSharpe([a, b.map((x) => x - 0.02)])).toEqual([1, 0]);
  expect(maxSharpe([a.map((x) => x - 0.02)])).toEqual([0]);
});

test('the hidden Markov model separates calm from wild and does not look ahead', () => {
  const g = makeGaussian(makeRng(8));
  const r = Array.from({ length: 1200 }, (_, i) => (Math.floor(i / 200) % 2 ? -0.002 + 0.03 * g() : 0.001 + 0.005 * g()));
  const m = fitHmm(r);
  expect(Math.min(...m.sd)).toBeLessThan(0.007);
  expect(Math.max(...m.sd)).toBeGreaterThan(0.025);
  const f = hmmForecast(m, r);
  const bent = r.map((x, i) => (i > 700 ? 5 * x : x));
  expect(hmmForecast(m, bent).slice(0, 700)).toEqual(f.slice(0, 700));
});
