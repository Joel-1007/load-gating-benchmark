"""Overview figure of the study design and findings: paper/figures/overview.png and .pdf. Numbers are from the results files."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, MUTED, GRID, FILL = "#191919", "#666666", "#e6e6e6", "#f6f7f9"
plt.rcParams.update({"font.size": 8, "text.color": INK})

fig = plt.figure(figsize=(9, 4.6))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 90)
ax.set_ylim(0, 46)
ax.axis("off")


def box(x, y, w, h, edge=GRID, fill=FILL, lw=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fill, ec=edge, lw=lw))


def arrow(a, b):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, color=MUTED, lw=1))


def head(x, y, t):
    ax.text(x, y, t, fontsize=9, fontweight="bold", va="top")


# column 1: the signal
head(1.5, 45, "1  The signal")
steps = [("Regression baseline", "refitted monthly on data\nknown at the time"),
         ("Stored hourly errors", "written once, never revised"),
         ("Signal $z_D$", "spread of the errors over the\n168 h before 08:00 on D$-$1,\nstandardised on training")]
for i, (t, s) in enumerate(steps):
    y = 34 - i * 12.5
    box(1.5, y, 22, 9.5)
    ax.text(3, y + 8, t, fontweight="bold", va="top")
    ax.text(3, y + 5.3, s, va="top", color=MUTED, fontsize=7.5)
    if i:
        arrow((12.5, y + 12.5), (12.5, y + 9.7))

# column 2: network and configurations
head(27.5, 45, "2  Network and controls")
box(27.5, 32.5, 27, 11)
ax.text(29, 41.8, "Same network for all", fontweight="bold", va="top")
ax.text(29, 38.8, "90 inputs → 64 → 32 units\n× gate $g=\\mathrm{sigmoid}(w\\,s_D+c)$\n→ 24 hourly forecasts of day D\nTen seeds, averaged; refitted monthly",
        va="top", color=MUTED, fontsize=7.5)
configs = [("Real gate", "$s_D=z_D$", BLUE), ("No gate", "$g=1$", MUTED),
           ("Shuffled gate (placebo)", "$z$ of a random training day", ORANGE), ("Signal as input", "$g=1$, $z_D$ added to inputs", AQUA),
           ("Constant gate", "$s_D=0$: cost of the structure", YELLOW)]
box(27.5, 4.5, 27, 27)
for i, (t, s, c) in enumerate(configs):
    y = 28.5 - i * 5
    ax.plot(29.6, y - .9, "s", ms=5, color=MUTED, mec="white", mew=1)
    ax.text(31.3, y, t, fontweight="bold", va="top")
    ax.text(31.3, y - 2.2, s, va="top", color=MUTED, fontsize=7.5)
arrow((23.7, 13.5), (27.3, 18))

# column 3: studies
head(58.5, 45, "3  Two studies")
box(58.5, 33, 30.5, 10.5, edge=MUTED)
ax.text(60, 41.8, "Study 1: confirmatory test", fontweight="bold", va="top")
ax.text(60, 38.8, "Frozen before the run · France and Italy 2024–25\n12 comparisons on stress days and all days",
        va="top", color=MUTED, fontsize=7.5)
ax.text(60, 35.6, "Hypothesis not supported (1 of 12 passed)", va="top", fontsize=8)
box(58.5, 1.5, 30.5, 30, edge=MUTED)
ax.text(60, 29.8, "Study 2: exploratory diagnosis", fontweight="bold", va="top")
found = [("$z$ predicts hard days", "rank correlation up to 0.42; AUC 0.58–0.71"),
         ("The gate can use a true regime", "simulation: errors 32–45% lower, no false gain"),
         ("The gates respond to $z$", "forecasts change by 7.5–14.3% of MAE")]
limits = [("Gate structure costs about 1%", "constant gate vs no gate"),
          ("$z$ echoes past failures", "and holidays; in France, the season"),
          ("Low power for small gains", "80% only for gains of about 10%")]
y = 26.4
for items, c in ((found, AQUA), (limits, ORANGE)):
    for t, s in items:
        ax.plot(60.8, y - .9, "o", ms=6, color=c, mec="white", mew=1.5)
        ax.text(62.3, y, t, va="top", fontsize=7.8)
        ax.text(62.3, y - 2.1, s, va="top", color=MUTED, fontsize=7)
        y -= 4.1
arrow((54.7, 38), (58.3, 38))
arrow((54.7, 18), (58.3, 18))
h = [plt.Line2D([], [], marker="o", ls="", color=AQUA, ms=6), plt.Line2D([], [], marker="o", ls="", color=ORANGE, ms=6)]
ax.legend(h, ["What works", "Why the gate did not help"], loc="lower left", bbox_to_anchor=(0.012, 0.03),
          frameon=False, fontsize=7.5, ncol=2, handletextpad=.3)
for ext in ("png", "pdf"):
    fig.savefig(f"paper/figures/overview.{ext}", dpi=220)
