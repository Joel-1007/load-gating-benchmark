"""The three figures of followup_analysis/PLAN.md, from followup_analysis/results."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

R, F = Path("followup_analysis/results"), Path("followup_analysis/figures")
F.mkdir(exist_ok=True)
BLUE, ORANGE, AQUA, YELLOW, INK, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#f2a600", "#191919", "#666666", "#e6e6e6"
LABEL = {"FR": "France", "IT": "Italy", "GEFCOM": "US (GEFCom2014)"}
plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.edgecolor": GRID, "axes.grid": True, "grid.color": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True})


def out(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(F / f"{name}.{ext}", dpi=200, bbox_inches="tight")
    plt.close(fig)


# 1. z by group
z = pd.read_csv(R / "5a_z_by_group.csv")
fig, axes = plt.subplots(1, 3, figsize=(9, 2.7), sharey=True)
groups = [("cold", "Cold stress", BLUE), ("hot", "Hot stress", ORANGE), ("stress", "All stress", AQUA),
          ("other", "Other days", MUTED)]
for ax, name in zip(axes, ("FR", "IT", "GEFCOM")):
    d = z[z.dataset == name].set_index("group")
    for i, (g, lab, c) in enumerate(groups):
        r = d.loc[g]
        ax.plot([i, i], [r.lo90, r.hi90], color=c, lw=2, solid_capstyle="round")
        ax.plot(i, r.mean_z, "o", ms=8, color=c, mec="white", mew=2)
    ax.axhline(0, color=MUTED, ls="--", lw=1)
    ax.set_xticks(range(4), [f"{g[1].replace(' ', chr(10))}{chr(10)}n={int(d.loc[g[0]].n)}" for g in groups])
    ax.set_xlim(-.6, 3.6)
    ax.set_title(LABEL[name], fontsize=9, loc="left")
    ax.grid(axis="x", visible=False)
axes[0].set_ylabel("Mean signal z (90% interval)")
axes[0].set_ylim(-1.2, 1.7)
fig.text(0.01, -0.12, "z is standardised on training days: 0 is the training mean (dashed).", fontsize=7, color=MUTED)
out(fig, "z_by_group")

# 2. z over the test period, holidays and stress days
fig, axes = plt.subplots(3, 1, figsize=(8, 6.2))
for ax, name in zip(axes, ("FR", "IT", "GEFCOM")):
    d = pd.read_csv(R / "by_dataset" / f"daily_{name}.csv", index_col=0, parse_dates=True)
    for day in d.index[d.holiday]:
        ax.axvspan(day + pd.Timedelta(days=1), day + pd.Timedelta(days=9), color=YELLOW, alpha=.25, lw=0)
    ax.plot(d.index, d.z, color=INK, lw=1)
    lo = min(d.z.min(), -2) - .6
    ax.plot(d.index[d.cold], [lo] * d.cold.sum(), "|", color=BLUE, ms=8, mew=1.5)
    ax.plot(d.index[d.hot], [lo] * d.hot.sum(), "|", color=ORANGE, ms=8, mew=1.5)
    ax.axhline(0, color=MUTED, ls="--", lw=1)
    ax.set_title(LABEL[name], fontsize=9, loc="left")
    ax.set_ylabel("Signal z")
    if name == "GEFCOM":
        ax.set_ylim(lo - .6, 8)
        big = d.z.idxmax()
        ax.annotate(f"peak z = {d.z.max():.1f} ({big:%d %b %Y}), off scale", (big, 7.7), xytext=(-6, -2),
                    textcoords="offset points", fontsize=7, color=MUTED, va="top", ha="right")
    else:
        ax.set_ylim(lo - .6, max(d.z.max(), 3) + .4)
h = [plt.Rectangle((0, 0), 1, 1, color=YELLOW, alpha=.35, lw=0),
     plt.Line2D([], [], color=BLUE, marker="|", ls="", ms=8, mew=1.5),
     plt.Line2D([], [], color=ORANGE, marker="|", ls="", ms=8, mew=1.5), plt.Line2D([], [], color=INK, lw=1)]
fig.legend(h, ["Holiday in the signal window (the 8 days after a holiday)", "Cold stress day", "Hot stress day",
               "Signal z"], loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(.5, 1.02), fontsize=8)
fig.tight_layout(rect=(0, 0, 1, .97))
out(fig, "z_timeline")

# 3. power
rule, per = pd.read_csv(R / "6_power_rule.csv"), pd.read_csv(R / "6_power_by_comparison.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(8, 3), sharey=True)
for g, c, lab in (("FR and IT (primary)", BLUE, "France and Italy: all 12 must pass"),
                  ("US (secondary)", ORANGE, "US: all 6 must pass")):
    r = rule[rule.group == g]
    a.plot(r.delta_pct, r.power_all_pass, color=c, lw=2, label=lab)
a.set_title("The full success rule", fontsize=9, loc="left")
a.set_ylabel("Share of resamples that pass")
cols = {"ungated": BLUE, "shuffled": ORANGE, "signal_input": AQUA}
names = {"ungated": "no gate", "shuffled": "shuffled", "signal_input": "signal as input"}
for (ds, c), g in per[(per.days == "stress") & per.dataset.isin(["FR", "IT"])].groupby(["dataset", "control"]):
    b.plot(g.delta_pct, g.power, color=cols[c], lw=2, ls="-" if ds == "FR" else ":",
           label=f"{'France' if ds == 'FR' else 'Italy'}, vs {names[c]}")
b.set_title("Single stress-day comparisons", fontsize=9, loc="left")
for ax in (a, b):
    ax.axhline(.8, color=MUTED, ls="--", lw=1)
    ax.set_xlabel("True improvement, % of the control's MAE")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.02)
a.legend(frameon=False, fontsize=7, loc="upper left")
b.legend(frameon=False, fontsize=7, loc="lower right")
fig.tight_layout()
out(fig, "power")
