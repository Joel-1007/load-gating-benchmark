"""Days dropped by the protocol's load rule alone (weather and the 144-hour rule are separate).

Inputs for day D: all hours of D-2 and D-7, and 00:00-08:00 local on D-1. A missing target hour drops D. An
input gap longer than two consecutive hours drops D; the whole gap is counted, even outside the input window.
Also lists input gaps of 1-2 hours that touch the 08:00 cut-off, where interpolation would need a later value.

  python list_load_days.py   -> reports/load_audit/dropped_days.csv
"""
import datetime as dt

import pandas as pd

import pilot
from audit_entsoe_full import OUT, runs, series

PERIODS = (("baseline first fit", "2015-01-16", "2015-12-31"), ("January 2016", "2016-01-01", "2016-01-31"),
           ("training", "2016-02-01", "2022-12-31"), ("validation", "2023-01-01", "2023-12-31"),
           ("test", "2024-01-01", "2025-12-31"))


def main():
    rows, counts, cut = [], [], []
    for c in ("FR", "IT"):
        h = series(c, "actual")["hourly"]
        length = pd.Series(0, index=h.index)
        for a, b, n in runs(h.isna()):
            length[a:b] = n
        hours = lambda d: pd.DatetimeIndex(pilot.local_day_hours(d, pilot.TZ[c]))
        for name, a, b in PERIODS:
            days = [d.date() for d in pd.date_range(a, b)]
            n_t = n_i = n_any = n_int = 0
            for D in days:
                g = lambda k: hours(D - dt.timedelta(days=k))
                y1 = g(1)
                y1 = y1[y1.tz_convert(pilot.TZ[c]).hour < 8]
                inp = {"D-1 to 08:00": length[y1], "D-2": length[g(2)], "D-7": length[g(7)]}
                target = int((length[hours(D)] > 0).sum())
                # Only the baseline uses the first-fit period and January 2016, so lagged inputs do not apply.
                net = name in ("training", "validation", "test")
                long = [k for k, v in inp.items() if v.max() > 2] if net else []
                short = net and not target and not long and any(v.max() > 0 for v in inp.values())
                n_t += target > 0; n_i += bool(long); n_any += bool(target or long); n_int += bool(short)
                if target or long:
                    rows.append((c, name, D, target, "; ".join(long)))
                if net and length[y1].iloc[-1] in (1, 2) and not target and not long:
                    cut.append((c, name, D))
            counts.append((c, name, len(days), n_t, n_i, n_any, len(days) - n_any, n_int))
    pd.DataFrame(rows, columns=["country", "period", "day", "missing_target_hours", "long_input_gap"]).to_csv(
        OUT / "dropped_days.csv", index=False)
    print(pd.DataFrame(counts, columns=["country", "period", "days", "missing_target", "long_input_gap",
                                        "dropped", "kept", "kept_with_interpolated_input"]).to_string(index=False))
    print("\nKept days whose short gap touches the 08:00 cut-off:", cut)
    st = pd.read_csv("reports/stress_days.csv")
    print(st.columns.tolist())
    dc = next(x for x in st.columns if x in ("day", "date", "local_day"))
    d = {(r[0], str(r[2])) for r in rows}
    cc = next(x for x in st.columns if x.startswith("country"))
    print("Stress days lost to the load rule:", [k for k in zip(st[cc], st[dc].astype(str)) if k in d])


if __name__ == "__main__":
    main()
