// Pieces of the combined book: risk-balanced sleeve weights, a leveraged
// portfolio of sleeves over cash, and the growth a Sharpe ratio can support.

// Weights proportional to 1/vol, summing to 1. A sleeve above its cap is held
// there and the excess goes to the others in the same proportion.
export function cappedInverseVol(vols, caps = {}) {
  const names = Object.keys(vols).filter((s) => vols[s] > 0);
  const w = {};
  let open = names;
  let left = 1;
  while (open.length) {
    const total = open.reduce((a, s) => a + 1 / vols[s], 0);
    const over = open.filter((s) => (left / vols[s]) / total > (caps[s] ?? 1) + 1e-12);
    if (!over.length) { for (const s of open) w[s] = left / vols[s] / total; break; }
    for (const s of over) { w[s] = caps[s]; }
    left -= over.reduce((a, s) => a + caps[s], 0);
    open = open.filter((s) => !over.includes(s));
  }
  return w; // may sum below 1 when every sleeve is capped; the rest is cash
}

// Sleeves over cash. `rets[s][i]` and `cash[i]` are returns of period i;
// `decide(i)` gives target weights from data before period i, or null to keep
// holding. Weights above 1 in total borrow at cash + spread (per period).
export function runBook({ rets, cash, decide, costs = {}, spread = 0, from = 0 }) {
  const names = Object.keys(rets);
  let w = Object.fromEntries(names.map((s) => [s, 0]));
  const out = [];
  const gross = [];
  for (let i = from; i < cash.length; i++) {
    const t = decide(i);
    let fee = 0;
    if (t) {
      for (const s of names) { fee += Math.abs((t[s] ?? 0) - w[s]) * (costs[s] ?? 0); w[s] = t[s] ?? 0; }
    }
    const lev = names.reduce((a, s) => a + w[s], 0);
    const g = cash[i] + names.reduce((a, s) => a + w[s] * (rets[s][i] - cash[i]), 0) - Math.max(0, lev - 1) * spread - fee;
    out.push(Math.max(-1, g));
    gross.push(lev);
    if (1 + g <= 0) { w = Object.fromEntries(names.map((s) => [s, 0])); continue; }
    w = Object.fromEntries(names.map((s) => [s, (w[s] * (1 + rets[s][i])) / (1 + g)]));
  }
  return { rets: out, gross };
}

// Compound yearly growth of a book with this Sharpe run at this volatility:
// r + S*v - v^2/2. It peaks at v = S.
export const growthAt = (sharpe, vol, cash = 0) => Math.exp(cash + sharpe * vol - (vol * vol) / 2) - 1;

// Lowest Sharpe that reaches `target` yearly growth at this volatility.
export const sharpeFor = (target, vol, cash = 0) => (Math.log(1 + target) - cash + (vol * vol) / 2) / vol;
