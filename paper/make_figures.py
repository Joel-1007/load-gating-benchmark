"""Figures of the confirmatory results and the gate response. Run from the repository root; reads only saved results."""
import glob
import re

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TITLE = {"FR": "France", "IT": "Italy", "GEFCOM": "US (GEFCom2014)"}
UNIT = {"FR": "MW", "IT": "MW", "GEFCOM": "dataset units"}
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, GREY, GRID = "#191919", "#666666", "#e6e6e6"
DASH = (0, (6, 4))
plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY,
                     "ytick.color": GREY, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": .8, "axes.axisbelow": True, "axes.titlesize": 10,
                     "axes.titlelocation": "left", "xtick.major.size": 0, "ytick.major.size": 0, "pdf.fonttype": 42})


def rd(n, f, **k):
    return pd.read_csv(f"results/{n}/{f}.csv", **k)


def save(fig, name):
    fig.savefig(f"paper/figures/{name}.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(f"paper/figures/{name}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


# 1. The pre-specified comparisons, in percent of the control's MAE. The 90% intervals are read from the results document.
text = open("revision1results.md").read()
text = text[text.index("## 3."):text.index("## 4.")]
ctrl = {"No gate": "ungated", "Shuffled gate": "shuffled", "Signal as input": "signal_input"}
fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.2), sharey=True, layout="constrained")
for ax, n, part in zip(axes, TITLE, re.split(r"\n### ", text)[1:]):
    assert part.startswith(TITLE[n])
    comp = rd(n, "comparison").set_index(["days", "control"])
    ys, labels = [], []
    for i, (days, name) in enumerate((d, c) for d in ("Stress", "All") for c in ctrl):
        r = comp.loc[(days.lower(), ctrl[name])]
        lo, hi = map(float, re.search(rf"\| {days} \| {name} \|.*\| (\S+) to (\S+) \|", part).groups())
        y, col, k = i + (i > 2) * .7, (BLUE if days == "Stress" else ORANGE), 100 / r.mae_control
        ax.hlines(y, lo * k, hi * k, color=col, lw=2)
        ax.plot(r.mean_d * k, y, "o", color=col, ms=5.5, label={0: "Stress days", 3: "All days"}.get(i))
        ys.append(y); labels.append(name)
    ax.axvline(0, color=GREY, lw=1.2, ls=DASH, zorder=0)
    ax.set(title=TITLE[n], xlabel="Change in MAE (%)", yticks=ys, yticklabels=labels, ylim=(6.2, -.5), xlim=(-5, 13))
    ax.grid(axis="y", visible=False)
fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, frameon=False)
save(fig, "comparisons")

# 2. MAE of every model
names = {"real": "Real gate", "ungated": "No gate", "shuffled": "Shuffled gate", "signal_input": "Signal as input", "constant": "Constant gate",
         "lightgbm": "LightGBM, untuned", "regression_baseline": "Regression baseline", "operator_forecast": "System operator"}
fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.6), sharey=True, layout="constrained")
for ax, n in zip(axes, TITLE):
    a = rd(n, "accuracy").pivot(index="model", columns="days", values="mae")
    for d, col, off, lab in (("all", ORANGE, .19, "All days"), ("stress", BLUE, -.19, "Stress days")):
        ax.barh(np.arange(len(names)) + off, a[d].reindex(list(names)), height=.34, color=col, label=lab)
    ax.set(title=TITLE[n], xlabel=f"MAE ({UNIT[n]})", yticks=range(len(names)), yticklabels=names.values(), ylim=(len(names) - .4, -.6))
    ax.grid(axis="y", visible=False)
axes[2].text(.2, 7, "not available", va="center", color=GREY, fontsize=8)
h, lab = axes[0].get_legend_handles_labels()
fig.legend(h[::-1], lab[::-1], loc="outside lower center", ncols=2, frameon=False)
save(fig, "accuracy")

# 3. Single seeds and the ensemble on stress days
conf = dict(list(names.items())[:5])
fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.0), sharey=True, layout="constrained")
for ax, n in zip(axes, TITLE):
    s = rd(n, "stress_mae_by_seed", index_col=0)
    e = rd(n, "accuracy").query("days == 'stress'").set_index("model").mae
    for i, c in enumerate(conf):
        ax.plot(s[c], [i] * len(s), "o", color=BLUE, ms=5, alpha=.45, mec="none", label="Single seed" if i == 0 else None)
        ax.plot(e[c], i, "D", color=ORANGE, ms=6.5, label="Mean forecast of ten seeds" if i == 0 else None)
    ax.set(title=TITLE[n], xlabel=f"Stress-day MAE ({UNIT[n]})", yticks=range(5), yticklabels=conf.values(), ylim=(4.5, -.5))
fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, frameon=False)
save(fig, "seeds")

# 4. Error by hour
fig, axes = plt.subplots(2, 3, figsize=(7.4, 4.4), sharex=True, layout="constrained")
for row, d in zip(axes, ("all", "stress")):
    for ax, n in zip(row, TITLE):
        h = rd(n, f"mae_by_hour_{d}", index_col=0)
        for c, col in (("real", BLUE), ("ungated", ORANGE), ("shuffled", AQUA)):
            ax.plot(h.index, h[c], color=col, lw=1.8, label=names[c])
        ax.set(title=f"{TITLE[n]}, {d} days", ylabel=f"MAE ({UNIT[n]})" if n != "IT" else "", ylim=(0, None), xticks=range(0, 24, 6))
        if d == "stress":
            ax.set_xlabel("Local hour")
fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside lower center", ncols=3, frameon=False)
save(fig, "hours")

# 5. Where in the test period the difference arises
fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.9), layout="constrained")
for ax, n in zip(axes, TITLE):
    d = rd(n, "daily_mae", index_col=0, parse_dates=True)
    for c, col in (("ungated", ORANGE), ("shuffled", AQUA)):
        ax.plot(d.index, (d.real - d[c]).cumsum() / len(d), color=col, lw=1.8, label=f"Compared with {names[c].lower()}")
    ax.axhline(0, color=GREY, lw=1.2, ls=DASH, zorder=0)
    ax.set(title=TITLE[n], ylabel=f"Cumulative difference ({UNIT[n]})")
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator([1, 7])); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b\n%Y"))
fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, frameon=False)
save(fig, "cumulative")

# 6. Exploratory: response of the gated network to the signal
fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.7), layout="constrained")
for ax, n in zip(axes, TITLE):
    g = pd.concat(map(pd.read_csv, sorted(glob.glob(f"exploratory/results/C_gates_{n}_*.csv")))).groupby("local_day")[["z", "forecast_change"]].mean()
    ax.plot(g.z, g.forecast_change, "o", color=BLUE, ms=3.5, alpha=.35, mec="none")
    print(n, len(g), "z range", g.z.min().round(2), g.z.max().round(2))
    ax.set(title=TITLE[n], xlabel="Signal z", ylabel=f"Change in forecast ({UNIT[n]})", ylim=(0, None))
save(fig, "gate_response")
