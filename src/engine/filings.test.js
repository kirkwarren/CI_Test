import { impliedGrowth, latestPerPeriod, presentValue, trailingYear } from './filings';

const row = (start, end, val, form = '10-Q', filed = end) => ({ start, end, val, form, filed });

test('trailing year combines the annual and part-year reports', () => {
  const rows = [
    row('2025-01-01', '2025-12-31', 100, '10-K'), row('2025-01-01', '2025-09-30', 70), row('2026-01-01', '2026-09-30', 90),
    row('2026-07-01', '2026-09-30', 33), row('2025-07-01', '2025-09-30', 25),
  ];
  expect(trailingYear(rows)).toEqual({ end: '2026-09-30', val: 120 });
  expect(trailingYear(rows, '2025-12-31').val).toBe(100);
  expect(trailingYear(rows.filter((r) => r.val !== 70))).toBeNull();
});

test('a restated figure replaces the original', () => {
  const r = latestPerPeriod([row('a', 'b', 1, '10-K', '2025-01-01'), row('a', 'b', 2, '10-K', '2026-01-01')]);
  expect(r.map((x) => x.val)).toEqual([2]);
});

test('implied growth inverts the valuation', () => {
  expect(presentValue(100, 0.03)).toBeCloseTo((100 * 1.03) / 0.06, 6);
  expect(impliedGrowth(presentValue(50, 0.17), 50)).toBeCloseTo(0.17, 6);
  expect(impliedGrowth(1000, -5)).toBeNull();
});
