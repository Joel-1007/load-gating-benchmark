"""Load the audited real data and assemble the inputs. Fits nothing."""
import holidays
import pandas as pd

import pilot
from audit_entsoe_full import series

from .dataset import assemble


def temperature(country):
    files = sorted((pilot.OUT / "gfs_days").glob("*.csv")) + sorted((pilot.OUT / "gfs_days_remaining").glob("*.csv"))
    h, _ = pilot.country_day_temps(pd.concat(map(pd.read_csv, files)), pd.read_csv("data_manifest.csv"))
    h = h.loc[country].droplevel("local_day")
    h.index = pd.to_datetime(h.index, utc=True)
    return h.sort_index()


def load_country(country):
    """Returns (Data for the eligible network days, the matching rows of the eligibility list)."""
    d = pd.read_csv("reports/final_eligibility/all_days.csv")
    d = d[(d.country == country) & d.eligible & d.period.isin(["training", "validation", "test"])].reset_index(drop=True)
    off = holidays.country_holidays(country, years=range(2016, 2026))
    load = series(country, "actual")["hourly"]
    return assemble(load, temperature(country), pd.to_datetime(d.local_day), pilot.TZ[country], set(off)), d
