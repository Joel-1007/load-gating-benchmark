"""The one-hidden-trunk network and its five configurations."""
import numpy as np
import torch
from torch import nn

CONFIGS = ("real", "ungated", "shuffled", "signal_input", "constant")
PRIMARY = ("ungated", "shuffled", "signal_input")


class Net(nn.Module):
    """With the same seed, all configurations start from the same trunk and output weights."""

    def __init__(self, p, config, seed):
        super().__init__()
        self.config = config
        g = torch.Generator().manual_seed(seed)

        def layer(a, b):
            m = nn.Linear(a, b)
            with torch.no_grad():
                for q in (m.weight, m.bias):
                    q.copy_(torch.rand(q.shape, generator=g) * 2 / a ** .5 - 1 / a ** .5)  # PyTorch's default range
            return m
        self.l1, self.l2, self.out = layer(p, 64), layer(64, 32), layer(32, 24)
        if config == "signal_input":  # one extra input column, drawn last so the others are unchanged
            self.extra = nn.Parameter(torch.rand(64, generator=g) * 2 / p ** .5 - 1 / p ** .5)
        if config in ("real", "shuffled", "constant"):
            self.w, self.c = nn.Parameter(torch.zeros(32)), nn.Parameter(torch.zeros(32))

    def forward(self, x, s):
        a = self.l1(x)
        if self.config == "signal_input":
            a = a + s[:, None] * self.extra
        h = torch.relu(self.l2(torch.relu(a)))
        if self.config in ("real", "shuffled", "constant"):
            h = h * torch.sigmoid(s[:, None] * self.w + self.c)
        return self.out(h)


def signal(config, z_train, z_new, seed):
    """The s value each configuration sees. Shuffled values come only from the training window."""
    if config == "shuffled":
        r = np.random.default_rng([seed, 7])
        return r.permutation(z_train), r.choice(z_train, len(z_new))
    if config == "constant":
        return np.zeros_like(z_train), np.zeros_like(z_new)
    return z_train, z_new


def masked_mae(pred, Y):
    """Mean absolute error over the hours that exist; a repeated hour counts twice."""
    ok = ~torch.isnan(Y)
    return ((pred[:, None, :] - torch.nan_to_num(Y)).abs() * ok).sum() / ok.sum()


def fit_predict(X, Y, z, X_new, z_new, config, seed, epochs, lr=1e-3, batch=32, each_epoch=False):
    """Train on one window and forecast new days. Scaling uses the training window only. Returns load units."""
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd < 1e-8, 1.0, sd)
    my, sy = np.nanmean(Y), np.nanstd(Y)
    s, s_new = signal(config, z, z_new, seed)
    t = lambda a: torch.as_tensor(np.asarray(a), dtype=torch.float32)
    A, B, S = t((X - mu) / sd), t((Y - my) / sy), t(s)
    A2, S2 = t((X_new - mu) / sd), t(s_new)
    net = Net(X.shape[1], config, seed)
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    order, path = np.random.default_rng([seed, 11]), []  # same batches for every configuration
    for _ in range(epochs):
        perm = torch.as_tensor(order.permutation(len(A)))
        for i in range(0, len(A), batch):
            j = perm[i:i + batch]
            opt.zero_grad()
            masked_mae(net(A[j], S[j]), B[j]).backward()
            opt.step()
        if each_epoch:
            with torch.no_grad():
                path.append(net(A2, S2).numpy() * sy + my)
    with torch.no_grad():
        final = net(A2, S2).numpy() * sy + my
    return np.array(path) if each_epoch else final
