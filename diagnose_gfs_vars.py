"""Read-only diagnostic: which GFS files lack 'Temperature_height_above_ground', and what do they hold?

For each run, opens every 3-hourly file that `pilot.py` needs (leads 21..48) over OPeNDAP, one at a
time, and records whether the expected variable exists, the temperature-like variables present,
their dimensions, units and GRIB attributes. Nothing is downloaded beyond metadata.

  python diagnose_gfs_vars.py 2016-02-19 2016-02-20 2016-02-22   (run dates = target day - 1)
"""
import datetime as dt
import sys
import time

import pandas as pd
import xarray as xr

DODS = "https://tds.gdex.ucar.edu/thredds/dodsC/files/g/d084001/{d:%Y}/{d:%Y%m%d}/gfs.0p25.{d:%Y%m%d}00.f{lead:03d}.grib2"
EXPECTED = "Temperature_height_above_ground"


def inspect(init, lead):
    url = DODS.format(d=init, lead=lead)
    row = {"init": init.isoformat(), "lead": lead, "file": url.rsplit("/", 1)[1]}
    try:
        with xr.open_dataset(url, decode_times=False) as ds:
            names = list(ds.data_vars)
            temp = [n for n in names if n.lower().startswith("temperature")]
            row.update(n_vars=len(names), has_expected=EXPECTED in names,
                       temperature_vars=";".join(temp),
                       t2m_like=";".join(n for n in names if "height_above_ground" in n.lower()))
            if EXPECTED in names:
                v = ds[EXPECTED]
                row.update(dims=str(dict(v.sizes)), units=v.attrs.get("units"),
                           grib=v.attrs.get("Grib_Variable_Id") or v.attrs.get("Grib2_Parameter"))
    except Exception as e:
        row["error"] = repr(e)[:300]
    return row


def main(dates):
    rows = []
    for d in dates:
        init = dt.date.fromisoformat(d)
        for lead in range(21, 49, 3):
            r = inspect(init, lead)
            print(r)
            rows.append(r)
            time.sleep(1)
    out = pd.DataFrame(rows)
    out.to_csv("reports/gfs_variable_diagnostic.csv", index=False)
    print(out.reindex(columns=["init", "lead", "has_expected", "n_vars", "error"]).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1:])
