"""Freeze the data, protocol and code by checksum, or check them against the freeze.

  python freeze.py          write FREEZE_MANIFEST.csv (refuses to overwrite)
  python freeze.py --check  compare every frozen file with the manifest
"""
import csv
import hashlib
import sys
from pathlib import Path

MANIFEST = Path("FREEZE_MANIFEST.csv")
GROUPS = {
    "load": ["data/entsoe/*.xml"],
    "weather": ["pilot_out/gfs_days/*.csv", "pilot_out/gfs_days_remaining/*.csv", "data_manifest.csv"],
    "gefcom": ["data/gefcom/Load/**/*.csv"],
    "samples": ["reports/final_eligibility/*_dates.csv", "reports/final_eligibility/all_days.csv",
                "reports/final_eligibility/exclusion_register.csv", "reports/final_eligibility/stress_days.csv",
                "reports/excluded_days.csv", "reports/eligible_days.csv", "reports/gefcom_stress_days.csv"],
    "protocol": ["gating_protocol_v3.tex"],
    "code": ["gating/*.py", "tests/*.py", "pilot.py", "audit_entsoe_full.py", "requirements-model.txt",
             "Dockerfile.model", "freeze.py"],
}


def current():
    return {str(f): (g, hashlib.sha256(f.read_bytes()).hexdigest())
            for g, pats in GROUPS.items() for p in pats for f in sorted(Path(".").glob(p))}


def check():
    """Names of frozen files that changed or are missing, and of new files in frozen places."""
    frozen = {r["file"]: r["sha256"] for r in csv.DictReader(open(MANIFEST))}
    now = {f: h for f, (_, h) in current().items()}
    return sorted(f for f in frozen.keys() | now.keys() if frozen.get(f) != now.get(f)), len(frozen)


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        bad, n = check()
        print(f"{n} frozen files; different, missing or new: {bad if bad else 'none'}")
        sys.exit(bool(bad))
    if MANIFEST.exists():
        sys.exit(f"{MANIFEST} exists: already frozen. Nothing overwritten.")
    with open(MANIFEST, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["group", "file", "sha256"])
        w.writerows((g, f, h) for f, (g, h) in current().items())
    groups = [g for g, _ in current().values()]
    print({g: groups.count(g) for g in GROUPS}, "total", len(groups))
