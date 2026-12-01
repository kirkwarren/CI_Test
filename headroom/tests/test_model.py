import numpy as np
import pandas as pd
import pytest

from headroom import model as M


def hours(n, start="2024-01-01"):
    return pd.date_range(start, periods=n, freq="h")


def test_curtailment_is_clipped_between_zero_and_load():
    m = np.array([-500.0, 0.0, 300.0, 1000.0, 5000.0])
    c = M.curtailment(m, 1000.0)
    assert c.tolist() == [1000.0, 1000.0, 700.0, 0.0, 0.0]


def test_curtail_rate_matches_hand_calculation():
    # 100 hours, margin 400 MW in 10 of them, ample otherwise.
    m = np.full(100, 1e6)
    m[:10] = 400.0
    # a 1000 MW load sheds 600 MW for 10 of 100 hours = 6% of its energy
    assert M.curtail_rate(m, 1000.0) == pytest.approx(0.06)
    assert M.curtail_rate(m, 400.0) == 0.0


def test_headroom_inverts_curtail_rate():
    rng = np.random.default_rng(0)
    m = rng.gamma(4.0, 3000.0, size=8760)
    for rate in (0.001, 0.005, 0.02):
        L = M.headroom(m, rate)
        assert M.curtail_rate(m, L) == pytest.approx(rate, rel=1e-3)
        assert M.curtail_rate(m, L * 1.05) > rate


def test_headroom_is_monotone_in_rate_and_zero_when_floor_already_breached():
    rng = np.random.default_rng(1)
    m = rng.normal(8000, 3000, size=8760)
    hs = [M.headroom(m, r) for r in M.RATES]
    assert hs == sorted(hs)
    # 5% of hours already below the floor: nothing fits at a 1% budget
    m2 = np.full(1000, 5000.0)
    m2[:50] = -1.0
    assert M.headroom(m2, 0.01) == 0.0
    assert M.headroom(m2, 0.06) > 0.0


def test_headroom_closed_form_uniform_margin():
    # margin uniform on [0, A]: rate(L) = L / (2A) for L <= A, so L = 2*A*rate
    A = 10_000.0
    m = np.linspace(0, A, 200_001)
    assert M.headroom(m, 0.01) == pytest.approx(2 * A * 0.01, rel=1e-3)


def test_events_split_merge_and_measure():
    idx = hours(24)
    m = pd.Series(1e6, index=idx)
    m.iloc[2:5] = 0.0      # 3 h, full curtailment
    m.iloc[7:8] = 500.0    # 1 h, half curtailment, 2 clear hours after the first
    ev = M.events(m, 1000.0)
    assert len(ev) == 2
    assert ev.hours.tolist() == [3.0, 1.0]
    assert ev.mwh.tolist() == [3000.0, 500.0]
    assert ev.depth.tolist() == [1.0, 0.5]
    merged = M.events(m, 1000.0, merge_gap_h=2)
    assert len(merged) == 1 and merged.hours.iloc[0] == 6.0
    assert merged.mwh.iloc[0] == 3500.0


def test_events_break_on_missing_hours():
    idx = hours(10).delete([4, 5])
    m = pd.Series(0.0, index=idx)
    assert len(M.events(m, 100.0)) == 2


def test_event_stats_energy_share_equals_curtail_rate():
    rng = np.random.default_rng(2)
    m = pd.Series(rng.gamma(3.0, 2500.0, size=8760), index=hours(8760))
    L = 4000.0
    st = M.event_stats(m, L)
    assert st.energy_share == pytest.approx(M.curtail_rate(m.values, L))


def test_seasonal_margin_is_zero_at_the_seasonal_peak():
    idx = hours(8760, "2023-01-01")
    load = 40_000 + 20_000 * np.sin(np.arange(8760) / 8760 * 2 * np.pi) ** 2
    h = pd.DataFrame({"load": load, "gen_wind": 0.0, "gen_solar": 0.0}, index=idx)
    m = M.margin_seasonal(h, by="season")
    assert m.min() == 0.0
    assert (m >= 0).all()
    # each season has its own peak hour with zero margin (Jan-Feb and Dec belong to different winters)
    assert (m == 0).sum() >= 4


def test_recommit_margin_never_below_as_operated():
    rng = np.random.default_rng(3)
    idx = hours(2000)
    h = pd.DataFrame({
        "load": 50_000 + rng.normal(0, 5000, 2000),
        "gen_wind": rng.uniform(0, 20_000, 2000),
        "gen_solar": rng.uniform(0, 10_000, 2000),
        "rtolcap_min": rng.uniform(3000, 15_000, 2000),
        "rtoffcap_min": rng.uniform(0, 5000, 2000),
    }, index=idx)
    h["rtotcap_min"] = h.rtolcap_min + h.rtoffcap_min
    a = M.margin_as_operated(h, 3000.0)
    r = M.margin_recommit(h, 3000.0)
    assert (r >= a - 1e-9).all()
    # at the hour of maximum online capability the two agree
    cap = M.net_load(h) + h.rtolcap_min
    t = cap.idxmax()
    assert r[t] == pytest.approx(a[t])


def test_battery_covers_short_events_and_respects_energy():
    m = np.full(200, 5000.0)
    m[50:53] = 0.0  # one 3-hour full curtailment of a 1000 MW load
    L = 1000.0
    assert M.battery_coverage(m, L, energy_h=4.0, rte=1.0)["energy_covered"] == pytest.approx(1.0)
    half = M.battery_coverage(m, L, energy_h=1.5, rte=1.0)
    assert half["energy_covered"] == pytest.approx(0.5)
    assert M.battery_hours_needed(m, L, rte=1.0) == pytest.approx(3.0, abs=1e-3)


def test_battery_cannot_recharge_without_spare_margin():
    m = np.full(100, 1000.0)   # grid can serve the 1000 MW load but has nothing spare
    m[10:12] = 0.0
    m[20:22] = 0.0
    L = 1000.0
    r = M.battery_coverage(m, L, energy_h=2.0, rte=1.0)
    assert r["energy_covered"] == pytest.approx(0.5)   # second event finds it empty
    m[12:20] = 3000.0          # spare margin between the events: it refills
    r = M.battery_coverage(m, L, energy_h=2.0, rte=1.0)
    assert r["energy_covered"] == pytest.approx(1.0)


def test_battery_round_trip_losses_raise_required_energy():
    m = np.full(100, 5000.0)
    m[10:14] = 0.0
    lossless = M.battery_hours_needed(m, 1000.0, rte=1.0)
    lossy = M.battery_hours_needed(m, 1000.0, rte=0.81)
    assert lossless == pytest.approx(4.0, abs=1e-3)
    assert lossy == pytest.approx(4.0 / 0.9, abs=1e-2)


def test_recommit_uses_the_minimum_of_the_sum_not_the_sum_of_minimums():
    idx = hours(48)
    h = pd.DataFrame({"load": 50_000.0, "gen_wind": 0.0, "gen_solar": 0.0,
                      "rtolcap_min": 6000.0, "rtoffcap_min": 1000.0,
                      "rtotcap_min": 8500.0}, index=idx)   # on and off bottomed at different moments
    r = M.margin_recommit(h, 3000.0)
    assert (r >= M.margin_as_operated(h, 3000.0)).all()


def test_pooled_peak_margin_has_two_thresholds():
    idx = pd.date_range("2016-01-01", "2017-12-31 23:00", freq="h")
    load = pd.Series(40_000.0, index=idx)
    load["2017-08-10 16:00"] = 70_000.0     # summer peak
    load["2016-01-15 07:00"] = 60_000.0     # winter peak
    h = pd.DataFrame({"load": load})
    m = M.margin_pooled_peak(h, 2016, 2017)
    assert m["2016-08-01 12:00"] == 30_000.0   # measured against the 2017 summer peak
    assert m["2017-02-01 12:00"] == 20_000.0   # measured against the 2016 winter peak
    assert m.min() == 0.0
    # thresholds from the window are applied to hours outside it too
    later = pd.DataFrame({"load": pd.Series(45_000.0, index=pd.date_range("2018-07-01", periods=3, freq="h"))})
    both = pd.concat([h, later])
    assert M.margin_pooled_peak(both, 2016, 2017)["2018-07-01 01:00"] == 25_000.0


def test_events_survive_the_spring_forward_hole():
    idx = pd.date_range("2024-03-10 00:00", periods=6, freq="h").delete(2)   # 02:00 does not exist
    m = pd.Series(0.0, index=idx)
    assert len(M.events(m, 100.0)) == 1


def test_battery_ignores_hours_without_data():
    m = np.full(100, 1000.0)       # no spare margin anywhere
    m[10:12] = 0.0
    m[20:22] = 0.0
    m[12:20] = np.nan              # unknown hours must not count as a chance to recharge
    r = M.battery_coverage(m, 1000.0, energy_h=2.0, rte=1.0)
    assert r["energy_covered"] == pytest.approx(0.5)
    assert r["residual_rate"] == pytest.approx(2000.0 / (1000.0 * 92))


def test_fleet_battery_with_ample_energy_equals_power_only_margin():
    rng = np.random.default_rng(5)
    th = rng.uniform(0, 4000, 500)
    pb = rng.uniform(0, 3000, 500)
    L = 3000.0
    c = M.fleet_battery_curtailment(th, pb, np.full(500, 1e12), L)
    assert np.allclose(c, M.curtailment(th + pb, L))


def test_fleet_battery_with_no_energy_equals_thermal_only():
    rng = np.random.default_rng(6)
    th = rng.uniform(0, 4000, 500)
    pb = rng.uniform(0, 3000, 500)
    c = M.fleet_battery_curtailment(th, pb, np.zeros(500), 3000.0)
    assert np.allclose(c, M.curtailment(th, 3000.0))


def test_fleet_battery_runs_out_of_energy_mid_event_and_refills():
    th = np.array([5000.0, 0, 0, 0, 0, 5000, 5000, 0])     # four tight hours, a break, one more
    pb = np.full(8, 1000.0)
    st = np.full(8, 2500.0)                                  # 2.5 hours of a 1,000 MW load
    c = M.fleet_battery_curtailment(th, pb, st, 1000.0, rte=1.0)
    assert c.tolist() == [0, 0, 0, 500, 1000, 0, 0, 0]       # covers 2.5 h, then the debt is repaid
    lossy = M.fleet_battery_curtailment(th, pb, st, 1000.0, rte=0.5)
    # two spare hours at 4,000 MW put back more than the 2,500 MWh owed even at 50%
    assert lossy[7] == 0
    scarce = np.array([1000.0, 0, 0, 0, 0, 1200, 1200, 0])  # only 200 MW spare to refill for two hours
    c2 = M.fleet_battery_curtailment(scarce, pb, st, 1000.0, rte=1.0)
    assert c2[7] == pytest.approx(600.0)                     # 400 MWh repaid of 2,500 owed


def test_fleet_battery_power_limit_binds_before_energy():
    th = np.zeros(3)
    c = M.fleet_battery_curtailment(th, np.full(3, 300.0), np.full(3, 1e9), 1000.0)
    assert c.tolist() == [700.0, 700.0, 700.0]


def test_energy_limited_headroom_sits_between_the_two_bounds():
    rng = np.random.default_rng(7)
    n = 8760
    th = rng.gamma(2.0, 1500.0, n)
    pb = rng.uniform(1000, 6000, n)
    st = rng.uniform(500, 8000, n)
    lo = M.headroom(th, 0.005)
    hi = M.headroom(th + pb, 0.005)
    mid = M.headroom_energy_limited(th, pb, st, 0.005)
    assert lo - 1 <= mid <= hi + 1
    assert lo < mid < hi


def test_fleet_battery_never_takes_energy_the_fleet_used_later():
    # The fleet holds 3,000 MWh now but only 500 MWh three hours on, because it
    # discharged in between.  A load may not spend more than those 500 MWh now.
    th = np.zeros(6)
    pb = np.full(6, 2000.0)
    st = np.array([3000.0, 3000, 2000, 500, 500, 500])
    c = M.fleet_battery_curtailment(th, pb, st, 1000.0, rte=1.0)
    assert c.tolist() == [500.0, 1000, 1000, 1000, 1000, 1000]
    # with no later dip the same load is carried for three hours
    c2 = M.fleet_battery_curtailment(th, pb, np.full(6, 3000.0), 1000.0, rte=1.0)
    assert c2.tolist() == [0, 0, 0, 1000, 1000, 1000]


def test_fleet_battery_debt_stays_within_what_was_stored():
    rng = np.random.default_rng(11)
    n, L = 2000, 1500.0
    th = rng.gamma(2.0, 900.0, n)
    pb = rng.uniform(0, 4000, n)
    st = np.abs(np.cumsum(rng.normal(0, 800, n))) % 9000
    c = M.fleet_battery_curtailment(th, pb, st, L, rte=1.0)
    debt, worst = 0.0, 0.0
    for i in range(n):                     # replay the debt and compare with stored energy every hour
        need = min(L, max(0.0, L - th[i]))
        if need > 0:
            debt += need - c[i]
        elif debt > 0:
            debt -= min(th[i] - L, debt)
        worst = max(worst, debt - st[i])
    assert worst <= 1e-6
