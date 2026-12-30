import { cappedInverseVol, growthAt, runBook, sharpeFor } from './bestof';

test('inverse volatility respects caps and passes the excess on', () => {
  const w = cappedInverseVol({ a: 0.1, b: 0.2 });
  expect(w.a).toBeCloseTo(2 / 3);
  const c = cappedInverseVol({ core: 0.15, btc: 0.45, carry: 0.04 }, { btc: 0.25, carry: 0.25 });
  expect(c.carry).toBeCloseTo(0.25);
  expect(c.core / c.btc).toBeCloseTo(3);
  expect(c.core + c.btc + c.carry).toBeCloseTo(1);
  // Passing the excess on can push a second sleeve over its own cap.
  const d = cappedInverseVol({ x: 0.1, y: 0.1, z: 1 }, { x: 0.1, y: 0.5 });
  expect(d).toMatchObject({ x: 0.1, y: 0.5 });
  expect(d.z).toBeCloseTo(0.4);
  expect(Object.values(cappedInverseVol({ x: 0.1 }, { x: 0.25 }))).toEqual([0.25]);
});

test('book earns cash on the idle part and pays to borrow', () => {
  const base = { rets: { a: [0.02] }, cash: [0.001], costs: { a: 0.001 }, spread: 0.0001 };
  expect(runBook({ ...base, decide: () => ({ a: 0.5 }) }).rets[0]).toBeCloseTo(0.01 + 0.0005 - 0.0005, 10);
  expect(runBook({ ...base, decide: () => ({ a: 2 }) }).rets[0]).toBeCloseTo(0.04 - 0.001 - 0.0001 - 0.002, 10);
});

test('weights drift between decisions and a wipe-out is final for the holding', () => {
  const r = runBook({ rets: { a: [0.1, 0, -0.6, 0.5] }, cash: [0, 0, 0, 0], decide: (i) => (i === 0 ? { a: 2 } : null) });
  expect(r.gross[1]).toBeCloseTo((2 * 1.1) / 1.2);
  expect(r.rets[2]).toBe(-1);
  expect(r.rets[3]).toBeCloseTo(0);
});

test('growth peaks where volatility equals the Sharpe ratio', () => {
  expect(growthAt(0.8, 0.8)).toBeGreaterThan(growthAt(0.8, 0.7));
  expect(growthAt(0.8, 0.8)).toBeGreaterThan(growthAt(0.8, 0.9));
  expect(growthAt(sharpeFor(0.3, 0.2, 0.03), 0.2, 0.03)).toBeCloseTo(0.3);
});
