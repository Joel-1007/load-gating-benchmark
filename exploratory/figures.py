"""Figures for the exploratory analyses. Reads only saved CSV files."""
import matplotlib
import pandas as pd

from common import OUT

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TITLE = {"FR": "France", "IT": "Italy", "GEFCOM": "US (GEFCom2014)"}
UNIT = {"FR": "MW", "IT": "MW", "GEFCOM": "dataset units"}
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, GREY, GRID = "#191919", "#666666", "#e6e6e6"
FIG = OUT.parent / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY,
                     "ytick.color": GREY, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": .8, "axes.axisbelow": True, "axes.titlesize": 10,
                     "axes.titlelocation": "left", "xtick.major.size": 0, "ytick.major.size": 0, "pdf.fonttype": 42})


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    plt.close(fig)


# 1. Error by quintile of the signal
q = pd.read_csv(OUT / "A_quintiles.csv")
fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.7), layout="constrained")
for ax, n in zip(axes, TITLE):
    g = q[(q.dataset == n) & (q.error_of == "ungated")]
    ax.vlines(g.quintile, g.lo90, g.hi90, color=BLUE, lw=2)
    ax.plot(g.quintile, g.mae, "o", color=BLUE, ms=5)
    ax.set(title=TITLE[n], xlabel="Fifth of days, low to high z", ylabel=f"MAE ({UNIT[n]})", xticks=range(1, 6), xlim=(.5, 5.5), ylim=(0, None))
    ax.grid(axis="x", visible=False)
save(fig, "quintiles")

# 2. Validation curves
labels = {"real": "Gate, real signal", "ungated": "No gate", "shuffled": "Gate, shuffled signal", "signal_input": "Signal as input"}
fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.0), layout="constrained")
for ax, n in zip(axes, TITLE):
    v = pd.read_csv(OUT.parents[1] / "results" / n / "validation_mae_by_epoch.csv", index_col=0)
    best = v[list(labels)].mean(axis=1).idxmin()
    for (c, lab), col in zip(labels.items(), (BLUE, ORANGE, AQUA, YELLOW)):
        ax.plot(v.index, v[c], color=col, lw=1.1, label=lab)
    ax.axvline(best, color=GREY, lw=1.2, ls=(0, (6, 4)))
    ax.set(title=TITLE[n], xlabel=f"Epochs (dashed: {best}, chosen)", ylabel=f"Validation MAE ({UNIT[n]})", ylim=(v.loc[200:, :].min().min() * .95, v.loc[20].max() * 1.15))
    print(n, best, v.loc[best].round(3).to_dict(), "at 200:", v.loc[200].round(3).to_dict())
fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=4, frameon=False)
save(fig, "validation_curves")

# 3. Positive control
F = pd.read_csv(OUT / "F_summary.csv", keep_default_na=False)
cond = {"null": "No regime", "noise_only": "Harder days only", "effect_025": "Response changes by 25%", "effect_05": "Response changes by 50%", "effect_05_noise": "50% and harder days"}
fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.2), sharey=True, layout="constrained")
panels = {"study signal": ("Gate driven by the study's signal", (-3, 3)), "true regime": ("Gate driven by the true regime", (-55, 5))}
for ax, (sig, (title, xlim)) in zip(axes, panels.items()):
    for k, col, off, lab in (("ungated", BLUE, -.15, "Compared with no gate"), ("shuffled", ORANGE, .15, "Compared with the shuffled gate")):
        g = F[(F.signal == sig) & (F.control == k) & (F.days == "mae")].set_index("condition").loc[list(cond)]
        y = [i + off for i in range(len(cond))]
        ax.hlines(y, g.lo95, g.hi95, color=col, lw=2)
        ax.plot(g.change_pct, y, "o", color=col, ms=5, label=lab)
    ax.axvline(0, color=GREY, lw=1.2, ls=(0, (6, 4)), zorder=0)
    ax.set(title=title, xlabel="Change in MAE (%)", yticks=range(len(cond)), yticklabels=cond.values(), ylim=(4.5, -.5), xlim=xlim)
    ax.grid(axis="y", visible=False)
fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, frameon=False)
save(fig, "positive_control")
