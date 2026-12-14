"""Recover local day 2022-12-02, whose GFS file f036 the NCAR server refuses to serve.

NCAR's own file (run 2022-12-01 00 UTC, f036) is cut off inside its last message, but the 2 m
temperature message is complete (reports/failure_audit/FAILURE_AUDIT.md). This reads that one message
from the file, checks its checksum and metadata, and passes the grid through the same steps as
pilot.py. The day's other nine files are read from NCAR as usual. No other archive is used.

Needs data/gfs_audit/gfs.0p25.2022120100.f036.grib2, and eccodes on top of requirements.txt:
  pip install -r requirements.txt eccodes==2.50.1
  python recover_gfs_day.py
"""
import datetime as dt
import hashlib
import sys
from pathlib import Path

import eccodes
import numpy as np
import xarray as xr

import pilot

DAY = dt.date(2022, 12, 2)
INIT, LEAD = dt.date(2022, 12, 1), 36
FILE = Path("data/gfs_audit/gfs.0p25.2022120100.f036.grib2")
FILE_SHA256 = "9aeb3df3aa5acdcb9ba3e5865be8988e714c4fbfb554a9ae875c3589920160d0"
OFFSET, LENGTH = 427521729, 872609
EXPECTED = {"shortName": "2t", "typeOfLevel": "heightAboveGround", "level": 2, "units": "K",
            "dataDate": 20221201, "dataTime": 0, "step": 36, "Ni": 1440, "Nj": 721,
            "latitudeOfFirstGridPointInDegrees": 90.0, "longitudeOfFirstGridPointInDegrees": 0.0,
            "jScansPositively": 0, "iScansNegatively": 0}
DEST = pilot.OUT / "gfs_days" / f"{DAY}.csv"


def recovered_field():
    with open(FILE, "rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != FILE_SHA256:
            sys.exit(f"{FILE} has checksum {digest}, not the audited file.")
        f.seek(OFFSET)
        msg = f.read(LENGTH)
    if msg[:4] != b"GRIB" or msg[-4:] != b"7777":
        sys.exit("The message is not complete.")
    h = eccodes.codes_new_from_message(msg)
    found = {k: eccodes.codes_get(h, k) for k in EXPECTED}
    if found != EXPECTED:
        sys.exit(f"Unexpected field: {found}")
    grid = eccodes.codes_get_values(h).reshape(721, 1440).astype("float32")
    return xr.DataArray(grid, dims=("lat", "lon"),
                        coords={"lat": 90 - 0.25 * np.arange(721), "lon": 0.25 * np.arange(1440)})


def main():
    if DEST.exists():
        sys.exit(f"{DEST} exists; nothing overwritten.")
    field = recovered_field()
    from_server = pilot.point_temps

    def point_temps(init_day, lead, points):
        if (init_day, lead) != (INIT, LEAD):
            return from_server(init_day, lead, points)
        box = field.sel(lat=slice(52, 37), lon=slice(0, 16))  # same box and interpolation as pilot.py
        return {n: float(box.interp(lat=a, lon=o)) - 273.15 for n, (a, o) in points.items()}

    pilot.point_temps = point_temps
    pilot.day_temps(DAY).to_csv(DEST, index=False)
    print(f"recovered {DAY} -> {DEST}")


if __name__ == "__main__":
    main()
