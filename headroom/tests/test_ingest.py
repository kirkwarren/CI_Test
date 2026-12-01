import datetime as dt

import pandas as pd

from headroom import ingest as I


def test_hour_ending_labels_become_hour_beginning():
    col = pd.Series(["01/01/2024 01:00", "01/01/2024 24:00", "11/03/2024 02:00 DST"])
    ts = I.parse_hour_ending(col)
    assert ts.tolist() == [
        pd.Timestamp("2024-01-01 00:00"),
        pd.Timestamp("2024-01-01 23:00"),   # hour 24 stays on its own day
        pd.Timestamp("2024-11-03 01:00"),   # repeated hour keeps its clock label
    ]


def test_hour_ending_datetimes_with_jitter_round_to_the_hour():
    col = pd.Series(pd.to_datetime(["2016-01-01 01:00:00.003", "2016-01-01 01:59:59.997"]))
    ts = I.parse_hour_ending(col)
    assert ts.tolist() == [pd.Timestamp("2016-01-01 00:00"), pd.Timestamp("2016-01-01 01:00")]


def test_hour_ending_handles_mixed_cells():
    col = pd.Series(["11/30/2022 24:00", pd.Timestamp("2022-12-01 01:00"), "12/01/2022 02:00"], dtype=object)
    ts = I.parse_hour_ending(col)
    assert ts.tolist() == [
        pd.Timestamp("2022-11-30 23:00"),
        pd.Timestamp("2022-12-01 00:00"),
        pd.Timestamp("2022-12-01 01:00"),
    ]


def test_interval_labels_map_to_the_hour_they_end_in():
    assert I._interval_hour("0:15") == (0, False)
    assert I._interval_hour("1:00") == (0, False)
    assert I._interval_hour("1:15") == (1, False)
    assert I._interval_hour("0:00") == (23, False)          # midnight closes hour 23
    assert I._interval_hour(dt.time(23, 45)) == (23, False)
    assert I._interval_hour(dt.datetime(1900, 1, 1, 0, 0)) == (23, False)
    assert I._interval_hour("01:15 (DST)") == (1, True)
    assert I._interval_hour("02:00 (DST)") == (1, True)
    assert I._interval_hour("DST3") == (1, True)
    assert I._interval_hour("Total") is None


def test_fuel_sheet_converts_quarter_hour_mwh_to_average_mw():
    cols = ["0:15", "0:30", "0:45", "1:00", "1:15", "1:30", "1:45", "2:00"]
    df = pd.DataFrame(
        [[pd.Timestamp("2024-06-01"), "Wind", "FINAL", 0, 100, 100, 100, 100, 50, 50, 50, 50],
         [pd.Timestamp("2024-06-01"), "Solar", "FINAL", 0, 0, 0, 0, 0, 25, 25, 25, 25]],
        columns=["Date", "Fuel", "Settlement Type", "Total"] + cols,
    )
    out = I._read_fuel_sheet(df).set_index(["ts", "fuel"]).mw
    assert out[(pd.Timestamp("2024-06-01 00:00"), "Wind")] == 400   # 4 x 100 MWh in the hour
    assert out[(pd.Timestamp("2024-06-01 01:00"), "Wind")] == 200
    assert out[(pd.Timestamp("2024-06-01 01:00"), "Solar")] == 100


def test_fuel_sheet_averages_the_repeated_fall_back_hour():
    cols = ["1:15", "1:30", "1:45", "2:00", "01:15 (DST)", "01:30 (DST)", "01:45 (DST)", "02:00 (DST)"]
    df = pd.DataFrame(
        [[pd.Timestamp("2024-11-03"), "Coal", "FINAL", 0, 100, 100, 100, 100, 200, 200, 200, 200],
         [pd.Timestamp("2024-11-04"), "Coal", "FINAL", 0, 100, 100, 100, 100, None, None, None, None]],
        columns=["Date", "Fuel", "Settlement Type", "Total"] + cols,
    )
    out = I._read_fuel_sheet(df).set_index("ts").mw
    assert out[pd.Timestamp("2024-11-03 01:00")] == 600   # mean of 400 and 800 MW
    assert out[pd.Timestamp("2024-11-04 01:00")] == 400   # ordinary day unaffected


def test_hourly_reserves_keeps_the_worst_interval():
    sced = pd.DataFrame({
        "sced_ts": pd.to_datetime(["2023-09-06 19:00:10", "2023-09-06 19:05:10", "2023-09-06 20:00:10"]),
        "lambda": [100.0, 5000.0, 50.0],
        "prc": [3000.0, 1800.0, 4000.0],
        "rtolcap": [4000.0, 2500.0, 6000.0],
        "rtoffcap": [500.0, 100.0, 900.0],
    })
    h = I.hourly_reserves(sced).set_index("ts")
    row = h.loc[pd.Timestamp("2023-09-06 19:00")]
    assert row.prc_min == 1800 and row.prc == 2400
    assert row.rtotcap_min == 2600        # min of (on + off), not min(on) + min(off)
    assert row.lambda_max == 5000 and row.n_sced == 2


def test_clean_sced_removes_spikes_but_keeps_real_scarcity():
    import numpy as np
    n = 60
    ts = pd.date_range("2025-06-30 14:00", periods=n, freq="5min")
    on = np.full(n, 15_000.0)
    on[20] = 1_700.0                      # one-interval telemetry collapse
    on[40:52] = np.linspace(6000, 1500, 12)   # a real, sustained decline
    sced = pd.DataFrame({"sced_ts": ts, "lambda": 30.0, "prc": np.full(n, 9000.0),
                         "rtolcap": on, "rtoffcap": np.full(n, 3000.0)})
    sced.loc[5, "prc"] = 0.0
    sced.loc[6, "prc"] = -675037184.0
    out = I.clean_sced(sced)
    assert np.isnan(out.rtolcap[20]) and np.isnan(out.rtoffcap[20])
    assert out.rtolcap[40:52].notna().all()          # the real event survives
    assert out.rtolcap[40:52].min() == 1500.0
    assert np.isnan(out.prc[5]) and np.isnan(out.prc[6])
    assert out.prc.notna().sum() == n - 2


def test_clean_sced_drops_a_snapshot_whose_online_capability_collapses():
    import numpy as np
    n = 30
    ts = pd.date_range("2016-07-07 11:00", periods=n, freq="5min")
    sced = pd.DataFrame({"sced_ts": ts, "lambda": 25.0, "prc": np.full(n, 3400.0),
                         "rtolcap": np.full(n, 6000.0), "rtoffcap": np.full(n, 2000.0),
                         "rtolhsl": np.full(n, 59_000.0)})
    sced.loc[8, ["prc", "rtolhsl", "rtoffcap"]] = [811.0, 43_800.0, 0.0]
    out = I.clean_sced(sced)
    assert np.isnan(out.prc[8]) and np.isnan(out.rtolcap[8]) and np.isnan(out.rtoffcap[8])
    assert out.prc.notna().sum() == n - 1
