"""Part C: retrain the real-gate networks exactly and record what the gates do.  python gates.py NAME K/N"""
import json
import sys

import numpy as np
import pandas as pd
import torch

from common import OUT, run, saved
from gating import network
from gating.dataset import training_rows

name, (k, n) = sys.argv[1], map(int, sys.argv[2].split("/"))
torch.set_num_threads(2)
data, te, daily, z, _ = saved(name)
z, epochs = z.reindex(data.days).to_numpy(), json.load(open(f"results/{name}/epochs.json"))["epochs"]
made, Net = [], network.Net


class Kept(Net):  # the frozen class; only keeps a handle on each network it builds
    def __init__(self, *a):
        super().__init__(*a)
        made.append(self)


network.Net, rows = Kept, []
for m in run.SETUP[name][3][k::n]:
    tr, new = training_rows(data.days, m.start_time), np.asarray(data.days.to_period("M") == m)
    old = np.load(f"results/{name}/months/{m}.npz")["real"]
    X, Y = data.X[tr], data.Y[tr]
    sd = np.where(X.std(0) < 1e-8, 1, X.std(0))
    x, s = (torch.as_tensor(a, dtype=torch.float32) for a in ((data.X[new] - X.mean(0)) / sd, z[new]))
    for seed in range(10):
        p = network.fit_predict(X, Y, z[tr], data.X[new], z[new], "real", seed, epochs)
        net, scale = made.pop(), np.nanstd(Y)
        with torch.no_grad():
            g = torch.sigmoid(s[:, None] * net.w + net.c).numpy()
            move = np.abs((net(x, s) - net(x, torch.zeros_like(s))).numpy()).mean(1) * scale
        for i, d in enumerate(data.days[new]):
            rows.append((str(d.date()), seed, z[new][i], g[i].mean(), g[i].min(), g[i].max(), move[i],
                         float(net.w.abs().mean()), float(np.abs(p - old[seed]).max())))
pd.DataFrame(rows, columns=["local_day", "seed", "z", "gate_mean", "gate_min", "gate_max", "forecast_change",
                            "mean_abs_w", "max_diff_from_saved"]).to_csv(OUT / f"C_gates_{name}_{k}.csv", index=False)
