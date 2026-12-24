from headroom.sites_reference import substation_of


def test_substation_is_the_longest_known_prefix():
    subs = {"ALAMO", "ALAMO_ST", "BASTEN"}
    assert substation_of("ALAMO_ST_ESR2", subs) == "ALAMO_ST"
    assert substation_of("ALAMO_UNIT1", subs) == "ALAMO"
    assert substation_of("BASTEN_CC1", subs) == "BASTEN"
    assert substation_of("NOWHERE_1", subs) is None


import numpy as np
import pandas as pd

from headroom import sites as S


def _prices(basis_tight: dict, n=1000, n_tight=100):
    ts = pd.date_range("2026-01-01", periods=n, freq="h")
    hub = pd.Series(30.0, index=ts)
    tight = ts[:n_tight]
    P = pd.DataFrame({k: 30.0 for k in basis_tight}, index=ts)
    for k, v in basis_tight.items():
        P.loc[tight, k] = 30.0 + np.asarray(v)
    return P, hub, tight


def test_node_year_counts_sides_only_in_tight_hours():
    P, hub, tight = _prices({"in": 20.0, "out": -20.0, "flat": 1.0})
    P.loc[P.index[500], "flat"] = -5.0          # a surplus hour outside the tight set
    d = S.node_year(P, hub, tight)
    assert d.loc["in", ["tight_dearer", "tight_cheaper"]].tolist() == [100, 0]
    assert d.loc["out", ["tight_dearer", "tight_cheaper"]].tolist() == [0, 100]
    assert d.loc["flat", "tight_dearer"] == 0 and d.loc["flat", "free_hours"] == 1
    assert d.loc["in", "cut_off_hours"] == 0    # 20 above the hub is dear, not cut off
    assert S.side(d).to_dict() == {"in": 1, "out": -1, "flat": 0}


def test_an_even_split_is_not_a_lean():
    half = np.r_[np.full(55, 10.0), np.full(45, -10.0)]
    P, hub, tight = _prices({"mix": half, "lean": np.r_[np.full(65, 10.0), np.full(35, -10.0)]})
    assert S.side(S.node_year(P, hub, tight)).to_dict() == {"mix": 0, "lean": 1}


def test_nodes_with_little_history_are_dropped():
    P, hub, tight = _prices({"old": 0.0, "young": 0.0})
    P.loc[P.index[:300], "young"] = np.nan
    assert list(S.node_year(P, hub, tight).index) == ["old"]


def test_persistence_counts_who_stayed_and_who_switched():
    P1, hub, tight = _prices({"a": 20.0, "b": 20.0, "c": -20.0, "d": 0.0})
    P2, _, _ = _prices({"a": 20.0, "b": -20.0, "c": -20.0, "d": 20.0})
    p = S.persistence(S.node_year(P1, hub, tight), S.node_year(P2, hub, tight))
    assert p["squeezed_first_year"] == {"n": 2, "same": 1, "opposite": 1}
    assert p["relieved_first_year"] == {"n": 1, "same": 1, "opposite": 0}


def test_a_plant_with_many_units_is_one_site():
    ts = pd.date_range("2026-01-01", periods=2, freq="h")
    P = pd.DataFrame({"BIG_G1": [10.0, 20], "BIG_G2": [30.0, 40], "SOLO_RN": [5.0, 5]}, index=ts)
    ref = pd.DataFrame({"unit_sub": ["BIG", "BIG", None], "zone": ["West", "West", "South"], "county": ["Pecos", None, None], "kv": [138.0, 345, 69]},
                       index=["BIG_G1", "BIG_G2", "SOLO_RN"])
    out, info = S.collapse_plants(P, ref)
    assert sorted(out.columns) == ["BIG", "SOLO_RN"]
    assert out["BIG"].tolist() == [20.0, 30.0]
    assert info.loc["BIG", "county"] == "Pecos" and info.loc["BIG", "nodes"] == ["BIG_G1", "BIG_G2"]


def test_persistence_is_split_by_zone():
    P1, hub, tight = _prices({"a": 20.0, "b": -20.0, "c": -20.0})
    P2, _, _ = _prices({"a": 20.0, "b": -20.0, "c": 0.0})
    zone = pd.Series({"a": "West", "b": "South", "c": "West"})
    z = S.persistence_by_zone(S.node_year(P1, hub, tight), S.node_year(P2, hub, tight), zone)
    assert z["South"]["relieved_first_year"] == {"n": 1, "same": 1, "opposite": 0}
    assert z["West"]["relieved_first_year"] == {"n": 1, "same": 0, "opposite": 0}


def test_copies_of_one_site_count_as_one_pattern():
    rng = np.random.default_rng(0)
    ts = pd.date_range("2026-01-01", periods=400, freq="h")
    one, two = rng.normal(size=(2, 400))
    P = pd.DataFrame({f"a{i}": one for i in range(10)} | {f"b{i}": two for i in range(10)}, index=ts)
    r = S.independent_patterns(P, pd.Series(0.0, index=ts), ts)
    assert r["sites"] == 20 and 1.8 < r["effective"] < 2.1 and r["for_90pct"] == 2
