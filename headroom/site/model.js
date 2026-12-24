/* Headroom model, browser port of src/headroom/model.py.
 * Pure functions on typed arrays; tests/test_js_parity.py checks them against Python. */
(function (root) {
  "use strict";

  const NAN = -32768;

  function decode(b64, scale) {
    const bin = typeof atob === "function" ? atob(b64) : Buffer.from(b64, "base64").toString("binary");
    const n = bin.length / 2;
    const out = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      let v = bin.charCodeAt(2 * i) | (bin.charCodeAt(2 * i + 1) << 8);
      if (v >= 32768) v -= 65536;
      out[i] = v === NAN ? NaN : v * scale;
    }
    return out;
  }

  /* Margin (MW) available to a new load each hour. Reserve-based methods subtract the floor. */
  function margin(yearData, method, floor) {
    const raw = yearData[method];
    if (!["reserve", "rebuilt", "ready"].includes(method)) return raw;   // only reserve totals take a floor
    const m = new Float64Array(raw.length);
    for (let i = 0; i < raw.length; i++) m[i] = raw[i] - floor;
    return m;
  }

  function curtailRate(m, L) {
    if (L <= 0) return 0;
    let sum = 0, n = 0;
    for (let i = 0; i < m.length; i++) {
      const x = m[i];
      if (x !== x) continue;
      n++;
      const c = L - x;
      sum += c <= 0 ? 0 : c >= L ? L : c;
    }
    return n ? sum / n / L : 0;
  }

  function headroom(m, rate) {
    let n = 0, below = 0;
    for (let i = 0; i < m.length; i++) { const x = m[i]; if (x === x) { n++; if (x <= 0) below++; } }
    if (!n) return NaN;
    if (below / n > rate) return 0;
    let lo = 0, hi = 200000;
    for (let k = 0; k < 60; k++) {
      const mid = (lo + hi) / 2;
      if (curtailRate(m, mid) <= rate) lo = mid; else hi = mid;
    }
    return lo;
  }

  /* Full description of what a flat load of L MW would have experienced in one year. */
  function simulate(m, L, year, price) {
    const N = m.length;
    const start = Date.UTC(year, 0, 1);
    const heat = Array.from({ length: 12 }, () => new Float64Array(24));
    const events = [];
    const curt = new Float64Array(N);
    let cur = null, n = 0, mwh = 0, hours = 0, cost = 0, costAvoided = 0;
    for (let i = 0; i < N; i++) {
      const x = m[i];
      if (x !== x) { if (cur) { events.push(cur); cur = null; } continue; }
      n++;
      const p = price ? price[i] : NaN;
      if (p === p) cost += p * L;
      let c = L - x;
      c = c <= 0 ? 0 : c >= L ? L : c;
      curt[i] = c;
      if (c > 0) {
        const d = new Date(start + i * 3600e3);
        heat[d.getUTCMonth()][d.getUTCHours()] += c;
        mwh += c; hours++;
        if (p === p) costAvoided += p * c;
        if (!cur) cur = { start: i, hours: 0, mwh: 0, peak: 0 };
        cur.hours++; cur.mwh += c; if (c > cur.peak) cur.peak = c;
      } else if (cur) { events.push(cur); cur = null; }
    }
    if (cur) events.push(cur);
    const dur = events.map(e => e.hours).sort((a, b) => a - b);
    const q = f => dur.length ? quantile(dur, f) : 0;
    return {
      hoursWithData: n, rate: n && L > 0 ? mwh / (n * L) : 0, curtailedMWh: mwh, curtailedHours: hours,
      events, heat, curt,
      medianH: q(0.5), p90H: q(0.9), maxH: dur.length ? dur[dur.length - 1] : 0,
      biggestEventFullLoadHours: events.length && L > 0 ? Math.max(...events.map(e => e.mwh)) / L : 0,
      costAvoidedShare: cost > 0 ? costAvoided / cost : 0,
      priceWhenCurtailed: mwh > 0 ? costAvoided / mwh : NaN,
    };
  }

  function quantile(sorted, f) {
    const pos = (sorted.length - 1) * f, lo = Math.floor(pos), hi = Math.ceil(pos);
    return sorted[lo] + (sorted[hi] - sorted[lo]) * (pos - lo);
  }

  /* Behind-the-meter battery covering the load's curtailment (see battery_coverage in model.py). */
  function battery(m, L, energyH, powerFrac, rte) {
    powerFrac = powerFrac == null ? 1 : powerFrac;
    rte = rte == null ? 0.85 : rte;
    const cap = energyH * L, p = powerFrac * L, eta = Math.sqrt(rte);
    let soc = cap, unserved = 0, unservedHours = 0, total = 0, hours = 0, known = 0;
    for (let i = 0; i < m.length; i++) {
      if (m[i] !== m[i]) continue;   // no data: neither curtails nor recharges
      known++;
      const x = m[i];
      let need = L - x; need = need <= 0 ? 0 : need >= L ? L : need;
      if (need > 0) {
        total += need; hours++;
        const d = Math.min(need, p, soc * eta);
        soc -= d / eta;
        if (need - d > 1e-9) { unserved += need - d; unservedHours++; }
      } else if (soc < cap) {
        const spare = x - L > 0 ? x - L : 0;
        soc += Math.min(p, spare, (cap - soc) / eta) * eta;
      }
    }
    return {
      energyCovered: total === 0 ? 1 : 1 - unserved / total,
      hoursCovered: hours === 0 ? 1 : 1 - unservedHours / hours,
      residualRate: L > 0 && known ? unserved / (L * known) : 0,
      residualHours: unservedHours,
    };
  }

  const api = { decode, margin, curtailRate, headroom, simulate, battery, quantile };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.HR = api;
})(typeof window !== "undefined" ? window : globalThis);
