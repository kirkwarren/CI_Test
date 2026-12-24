import numpy as np

from headroom import batteries as B


def test_forward_min_looks_ahead_only():
    a = np.array([[5.0], [3.0], [9.0], [1.0]])
    assert B.forward_min(a, 1)[:, 0].tolist() == [3, 3, 1, 1]
    assert B.forward_min(a, 2)[:, 0].tolist() == [3, 1, 1, 1]


def test_energy_the_unit_later_used_itself_is_not_counted():
    # 100 MWh now, 20 MWh an hour later because the unit discharged: only 20 MW can be held for an hour
    stored = np.linspace(100, 20, 5)[:, None]
    head = np.full((5, 1), 100.0)
    assert B.sustained_extra(head, stored, 1.0)[0, 0] == 20.0


def test_units_do_not_share_energy():
    head = np.full((5, 2), 100.0)
    stored = np.column_stack([np.full(5, 400.0), np.zeros(5)])       # one full, one empty
    per_unit = B.sustained_extra(head, stored, 1.0).sum(axis=1)[0]
    assert per_unit == 100.0                                          # pooled counting would say 200


def test_longer_durations_never_offer_more():
    rng = np.random.default_rng(0)
    head, stored = rng.uniform(0, 50, (200, 8)), rng.uniform(0, 120, (200, 8))
    s = [B.sustained_extra(head, stored, h).sum(axis=1) for h in B.HOURS]
    for a, b in zip(s, s[1:]):
        assert (b <= a + 1e-9).all()


def test_missing_data_stays_missing():
    head = np.array([[10.0], [np.nan], [10.0]])
    out = B.sustained_extra(head, np.full((3, 1), 100.0), 0.25)
    assert np.isnan(out[0, 0]) and out[2, 0] == 10.0


def test_a_reserve_may_use_energy_planned_for_later_but_a_load_may_not():
    stored = np.linspace(100, 20, 5)[:, None]
    head, idle = np.full((5, 1), 100.0), np.zeros((5, 1))
    assert B.ready(head, idle, stored, 1.0)[0, 0] == 100.0
    assert B.sustained_extra(head, stored, 1.0)[0, 0] == 20.0


def test_a_discharging_unit_must_keep_up_its_output():
    # limit 100 MW, delivering 50, 50 MWh left: all of it goes to the next hour of present output
    f = lambda h: B.ready(np.array([[50.0]]), np.array([[50.0]]), np.array([[50.0]]), h)[0, 0]
    assert f(1.0) == 0.0
    assert f(0.5) == 50.0
    assert f(2.0) == 0.0          # never negative


def test_fleet_reserve_never_needs_more_energy_than_is_stored():
    rng = np.random.default_rng(3)
    head, out, stored = rng.uniform(0, 50, (50, 40)), rng.uniform(0, 50, (50, 40)), rng.uniform(0, 200, (50, 40))
    for h in B.READY_HOURS:
        r = B.ready(head, out, stored, h)
        holding = r > 0
        assert ((r + out)[holding] * h <= stored[holding] + 1e-9).all()
