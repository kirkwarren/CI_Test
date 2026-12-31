// Reading company filings (SEC "company facts" rows: { start, end, val, form,
// filed }) and the growth a share price implies.

const DAY = 86400000;
const len = (r) => Math.round((Date.parse(r.end) - Date.parse(r.start)) / DAY);
const near = (a, b, d) => Math.abs((Date.parse(a) - Date.parse(b)) / DAY) <= d;

// One row per period, keeping the value filed last (restatements win).
export function latestPerPeriod(rows) {
  const m = new Map();
  for (const r of rows) {
    const k = `${r.start ?? ''}|${r.end}`;
    if (!m.has(k) || r.filed >= m.get(k).filed) m.set(k, r);
  }
  return [...m.values()];
}

// Twelve months ending at `end` (default: newest): the full year if that is
// what ends there, otherwise last year + this year to date - the same part of
// last year. Null when a piece is missing.
export function trailingYear(rows, end) {
  const all = latestPerPeriod(rows.filter((r) => r.start && /^10-[KQ]/.test(r.form)));
  const newest = end ?? all.reduce((a, r) => (r.end > a ? r.end : a), '');
  const here = all.filter((r) => near(r.end, newest, 4)).sort((a, b) => len(b) - len(a))[0];
  if (!here) return null;
  if (len(here) > 340) return { end: here.end, val: here.val };
  const year = all.find((r) => len(r) > 340 && len(r) < 385 && near(r.end, here.start, 8));
  const before = all.find((r) => Math.abs(len(r) - len(here)) <= 8 && year && near(r.start, year.start, 8));
  return year && before ? { end: here.end, val: year.val + here.val - before.val } : null;
}

// Value of cash that grows at g for `years`, then at `last` for ever.
export function presentValue(cash, g, { rate = 0.09, last = 0.03, years = 10 } = {}) {
  let v = 0;
  let c = cash;
  for (let y = 1; y <= years; y++) { c *= 1 + g; v += c / (1 + rate) ** y; }
  return v + (c * (1 + last)) / (rate - last) / (1 + rate) ** years;
}

// The yearly growth that makes presentValue equal the price. Null without cash.
export function impliedGrowth(price, cash, opts) {
  if (!(cash > 0) || !(price > 0)) return null;
  let lo = -0.5;
  let hi = 2;
  for (let k = 0; k < 80; k++) { const m = (lo + hi) / 2; if (presentValue(cash, m, opts) < price) lo = m; else hi = m; }
  return (lo + hi) / 2;
}
