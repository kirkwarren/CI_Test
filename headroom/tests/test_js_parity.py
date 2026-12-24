"""The browser calculator (site/model.js) must give the same answers as the Python model."""
import base64
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from headroom import model as M

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "results" / "explorer.json"

pytestmark = pytest.mark.skipif(
    shutil.which("node") is None or not BUNDLE.exists(), reason="needs node and results/explorer.json"
)

CASES = [  # (year, method, floor, load MW, battery hours)
    (2025, "reserve", 3000, 8000, 2.0),
    (2025, "reserve", 6500, 4000, 1.0),
    (2023, "reserve", 3000, 6000, 4.0),
    (2021, "reserve", 3000, 2500, 8.0),
    (2024, "peak", 0, 5000, 2.0),
    (2025, "spare_all", 0, 3000, 2.0),
    (2024, "spare_thermal", 0, 1500, 3.0),
    (2026, "rebuilt", 6500, 6000, 3.0),
    (2026, "ready", 6500, 2000, 4.0),
]

JS = r"""
const [modelPath, bundlePath, casesJson] = process.argv.slice(-3);
const HR = require(modelPath);
const b = JSON.parse(require('fs').readFileSync(bundlePath));
const cases = JSON.parse(casesJson);
const out = cases.map(([year, method, floor, L, bh]) => {
  const y = b.years[year], d = {};
  for (const k of Object.keys(y)) d[k] = HR.decode(y[k], k === 'price' ? 1 : b.scale_mw);
  const m = HR.margin(d, method, floor);
  const s = HR.simulate(m, L, year, d.price);
  const bt = HR.battery(m, L, bh);
  return {rate: s.rate, hours: s.curtailedHours, events: s.events.length, medianH: s.medianH, p90H: s.p90H,
          maxH: s.maxH, big: s.biggestEventFullLoadHours, avoided: s.costAvoidedShare,
          heatJul19: s.heat[6][19], heatSum: s.heat.reduce((a, r) => a + r.reduce((x, v) => x + v, 0), 0),
          h05: HR.headroom(m, 0.005), batResidual: bt.residualRate, batCovered: bt.energyCovered};
});
console.log(JSON.stringify(out));
"""


def _decode(b64: str, scale: float) -> np.ndarray:
    v = np.frombuffer(base64.b64decode(b64), dtype="<i2").astype(float)
    v[v == -32768] = np.nan
    return v * scale


@pytest.fixture(scope="module")
def js_results():
    out = subprocess.run(
        ["node", "-e", JS, str(ROOT / "site" / "model.js"), str(BUNDLE), json.dumps(CASES)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


@pytest.mark.parametrize("i", range(len(CASES)))
def test_js_matches_python(js_results, i):
    year, method, floor, L, bh = CASES[i]
    b = json.loads(BUNDLE.read_text())
    y = b["years"][str(year)]
    raw = _decode(y[method], b["scale_mw"])
    price = _decode(y["price"], 1)
    idx = pd.date_range(f"{year}-01-01", periods=len(raw), freq="h")
    m = pd.Series(raw - floor if method in ("reserve", "rebuilt", "ready") else raw, index=idx)
    js = js_results[i]

    assert js["rate"] == pytest.approx(M.curtail_rate(m.values, L), rel=1e-9, abs=1e-12)
    assert js["h05"] == pytest.approx(M.headroom(m.values, 0.005), rel=1e-6, abs=1e-3)

    ev = M.events(m, L)
    assert js["events"] == len(ev)
    assert js["hours"] == ev.hours.sum()
    if len(ev):
        assert js["medianH"] == pytest.approx(ev.hours.median())
        assert js["p90H"] == pytest.approx(ev.hours.quantile(0.9))
        assert js["maxH"] == ev.hours.max()
        assert js["big"] == pytest.approx(ev.mwh.max() / L)

    c = pd.Series(M.curtailment(m.fillna(1e12).values, L), index=idx)
    assert js["heatSum"] == pytest.approx(c.sum(), rel=1e-9)
    assert js["heatJul19"] == pytest.approx(c[(idx.month == 7) & (idx.hour == 19)].sum(), rel=1e-9, abs=1e-6)
    valid = m.notna().values
    pr = pd.Series(price, index=idx)
    expect = (pr[valid] * c[valid]).sum() / (pr[valid] * L).sum()
    assert js["avoided"] == pytest.approx(expect, rel=1e-9, abs=1e-12)

    bat = M.battery_coverage(m.values, L, bh)
    assert js["batResidual"] == pytest.approx(bat["residual_rate"], rel=1e-9, abs=1e-12)
    assert js["batCovered"] == pytest.approx(bat["energy_covered"], rel=1e-9)
