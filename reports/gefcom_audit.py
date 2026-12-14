"""Audit GEFCom2014-L load timestamps: parse separator-free M/D/YYYY H:MM stamps
by choosing the reading consistent with the hourly sequence; report gaps/dups."""
import sys, glob, os
import pandas as pd
root = sys.argv[1]; out = sys.argv[2]
files = sorted(glob.glob(os.path.join(root, "Task */L*-train.csv")),
               key=lambda p: int(p.split("Task ")[1].split("/")[0]))
files.append(os.path.join(root, "Solution to Task 15", "solution15_L.csv"))
def candidates(s):
    d, hm = s.split(" ")
    h = int(hm.split(":")[0]); y = int(d[-4:]); md = d[:-4]
    out = []
    for k in range(1, len(md)):
        try: out.append(pd.Timestamp(y, int(md[:k]), int(md[k:]), h))
        except ValueError: pass
    return out
rows, prev, ambiguous_unresolved = [], None, 0
for f in files:
    df = pd.read_csv(f, dtype={"TIMESTAMP": str})
    df = df[df["LOAD"].notna()]
    for s, load in zip(df["TIMESTAMP"], df["LOAD"]):
        c = candidates(s)
        if prev is not None and len(c) > 1:
            near = [t for t in c if abs((t - prev).total_seconds()) <= 48 * 3600]
            c = near or c
        if len(c) != 1: ambiguous_unresolved += 1
        t = c[0]; rows.append((os.path.basename(f), s, t, load)); prev = t
d = pd.DataFrame(rows, columns=["file", "raw", "ts_hour_ending", "load"])
dups = d[d.ts_hour_ending.duplicated(keep=False)]
full = pd.date_range(d.ts_hour_ending.min(), d.ts_hour_ending.max(), freq="h")
missing = full.difference(pd.DatetimeIndex(d.ts_hour_ending))
step = d.ts_hour_ending.diff().dropna()
print("rows with load:", len(d), "| unresolved ambiguous stamps:", ambiguous_unresolved)
print("first (hour ending):", d.ts_hour_ending.min(), "raw", d.raw.iloc[0], d.file.iloc[0])
print("last  (hour ending):", d.ts_hour_ending.max(), "raw", d.raw.iloc[-1], d.file.iloc[-1])
print("expected hours in span:", len(full), "| missing:", len(missing), "| duplicated stamps:", len(dups))
print("non-1h steps:", int((step != pd.Timedelta("1h")).sum()))
dec = d[(d.ts_hour_ending > "2011-12-01") & (d.ts_hour_ending <= "2012-01-01")]
print("Dec 2011 hours:", len(dec), "files:", sorted(dec.file.unique()))
print("load<=0 or NaN:", int((d.load <= 0).sum()))
summ = (d.assign(year=(d.ts_hour_ending - pd.Timedelta("1h")).dt.year)
          .groupby("year").agg(hours=("load", "size"), files=("file", lambda x: ",".join(sorted(set(x))))))
print(summ.to_string())
summ.to_csv(out)
if len(missing): print("missing sample:", list(missing[:10]))
if len(dups): print(dups.head(10).to_string())
