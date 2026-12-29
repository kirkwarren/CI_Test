// Funding-rate studies on hourly rows: { t, index, perp, f1, f8 }.

// Drops of at least `drop` over one hour, skipping `hold` hours after each.
// `high` marks funding above the `q` quantile of the preceding window.
export function dropEvents(rows, { drop = 0.02, hold = 4, window = 2160, q = 0.9 } = {}) {
  const out = [];
  let free = 0;
  for (let i = window; i + hold < rows.length; i++) {
    if (i < free || rows[i].perp / rows[i - 1].perp - 1 > -drop) continue;
    const past = rows.slice(i - window, i).map((r) => r.f8).sort((a, b) => a - b);
    let paid = 0;
    for (let k = i + 1; k <= i + hold; k++) paid += rows[k].f1;
    out.push({ i, end: i + hold, high: rows[i].f8 > past[Math.floor(q * window)], gross: rows[i + hold].perp / rows[i].perp - 1 - paid });
    free = i + hold + 1;
  }
  return out;
}

// Coin held as collateral, short the same dollar amount of the perpetual.
// The dollar value moves only with the basis and with funding received.
export function carryReturn(a, b, funding) {
  return b.index / b.perp / (a.index / a.perp) - 1 + funding;
}

// Collapse hours to days closing at 00:00 UTC. f1 is summed over the day.
export function toDays(rows) {
  const days = [];
  let f = 0;
  let last = null;
  for (const r of rows) {
    f += r.f1;
    if (r.t % 86400000 === 0) {
      if (last) days.push({ t: r.t, index: r.index, perp: r.perp, funding: f, carry: carryReturn(last, r, f), hold: r.index / last.index - 1 });
      last = r;
      f = 0;
    }
  }
  return days;
}

export function monthly(rets, times) {
  const out = new Map();
  rets.forEach((r, i) => {
    const k = new Date(times[i] - 1).toISOString().slice(0, 7);
    out.set(k, (out.get(k) ?? 1) * (1 + r));
  });
  return [...out.values()].map((v) => v - 1);
}
