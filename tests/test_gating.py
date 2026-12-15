"""Checks on made-up data only. The last test assembles the real inputs but fits nothing."""
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))
from gating import baseline, dataset, evaluate, experiment, network, references

TZ = ZoneInfo("Europe/Paris")


def made_up(a="2015-01-01", b="2016-12-31", seed=0):
    idx = pd.date_range(pd.Timestamp(a, tz=TZ).tz_convert("UTC"),
                        pd.Timestamp(b, tz=TZ).tz_convert("UTC") + pd.Timedelta(hours=23), freq="h")
    r, loc = np.random.default_rng(seed), idx.tz_convert(TZ)
    temp = pd.Series(12 - 9 * np.cos(2 * np.pi * loc.day_of_year / 365) + 3 * np.sin(2 * np.pi * loc.hour / 24)
                     + r.normal(0, 1, len(idx)), index=idx)
    load = 50000 + 300 * np.abs(temp - 16) * 3 + 5000 * np.sin(2 * np.pi * (loc.hour - 6) / 24) \
        - 4000 * (loc.day_of_week >= 5) + r.normal(0, 300, len(idx))
    return pd.Series(load, index=idx), temp


DAYS = pd.date_range("2015-02-01", "2016-12-31")


def test_clock_changes():
    load, temp = made_up()
    D = dataset.assemble(load, temp, DAYS, TZ, set())
    n = lambda d: int((~np.isnan(D.Y[D.days.get_loc(pd.Timestamp(d))])).sum())
    assert (n("2016-03-26"), n("2016-03-27"), n("2016-10-30")) == (24, 23, 25)
    assert np.isnan(D.Y[D.days.get_loc(pd.Timestamp("2016-03-27")), 0, 2])
    Y = D.Y[D.days.get_loc(pd.Timestamp("2016-10-30"))]
    later = D.X[D.days.get_loc(pd.Timestamp("2016-11-01"))]  # its D-2 is the 25 h day
    assert later[2] == pytest.approx(Y[:, 2].mean())
    after = D.X[D.days.get_loc(pd.Timestamp("2016-03-29"))]  # its D-2 is the 23 h day
    assert after[2] == pytest.approx((after[1] + after[3]) / 2)


def test_gaps():
    load, temp = made_up()
    at = lambda s: pd.Timestamp(s, tz=TZ).tz_convert("UTC")
    short = load.copy(); short[at("2016-05-10 12:00"):at("2016-05-10 13:00")] = np.nan
    D = dataset.assemble(short, temp, ["2016-05-12"], TZ, set())
    a, b = load[at("2016-05-10 11:00")], load[at("2016-05-10 14:00")]
    assert D.X[0, 12] == pytest.approx(a + (b - a) / 3)
    long = load.copy(); long[at("2016-05-10 12:00"):at("2016-05-10 14:00")] = np.nan
    with pytest.raises(ValueError, match="missing inputs"):
        dataset.assemble(long, temp, ["2016-05-12"], TZ, set())
    cut = load.copy(); cut[at("2016-05-11 07:00")] = np.nan
    with pytest.raises(ValueError, match="cut-off"):
        dataset.assemble(cut, temp, ["2016-05-12"], TZ, set())


def test_inputs_and_signal_ignore_later_load():
    load, temp = made_up()
    day = pd.Timestamp("2016-06-15")
    cut = dataset.known_before(day, TZ)
    changed = load.copy(); changed[changed.index >= cut] += 1e5
    a, b = (dataset.assemble(x, temp, [day], TZ, set()).X for x in (load, changed))
    assert np.array_equal(a, b)
    v = [baseline.variability(baseline.stored_errors(x, temp, TZ, "2016-06", "2016-06"), [day], TZ, need=1)
         for x in (load, changed)]
    assert v[0].iloc[0] == v[1].iloc[0]
    changed[changed.index == cut - pd.Timedelta(hours=1)] += 1e5  # the last known hour must matter
    assert not np.array_equal(a, dataset.assemble(changed, temp, [day], TZ, set()).X)


def test_training_stops_before_the_issue_time():
    d = pd.date_range("2016-01-01", "2016-06-30")
    assert d[dataset.training_rows(d, pd.Timestamp("2016-06-01"))][-1] == pd.Timestamp("2016-05-30")
    assert str(dataset.known_before("2016-06-01", TZ)) == "2016-05-31 06:00:00+00:00"


def test_baseline_learns_and_errors_are_never_revised():
    load, temp = made_up()
    e = baseline.stored_errors(load, temp, TZ, "2016-01", "2016-12")
    assert 250 < e.std() < 600  # the made-up noise is 300; the V shape in temperature is only approximated
    early = load[:pd.Timestamp("2016-07-01", tz=TZ)].iloc[:-1]
    e2 = baseline.stored_errors(early, temp, TZ, "2016-01", "2016-06")
    pd.testing.assert_series_equal(e.reindex(e2.index), e2)


def test_144_rule_and_scaling():
    load, temp = made_up()
    e = pd.Series(np.random.default_rng(1).normal(size=len(load)), index=load.index)
    day = pd.Timestamp("2016-06-15"); end = dataset.known_before(day, TZ)
    for missing, good in ((24, True), (25, False)):
        x = e.copy(); x[end - pd.Timedelta(hours=missing):end - pd.Timedelta(hours=1)] = np.nan
        assert baseline.variability(x, [day], TZ).notna().iloc[0] == good
    v = pd.Series([1., 2, 3, 100], index=pd.date_range("2020-01-01", periods=4))
    z, mu, sd = baseline.standardise(v, [True, True, True, False])
    assert (mu, sd) == (2, 1) and z.iloc[3] == 98


def test_configurations_share_their_start_and_constant_gate_is_absorbed():
    nets = {c: network.Net(90, c, 3) for c in network.CONFIGS}
    for c in network.CONFIGS:
        for part in ("l1", "l2", "out"):
            assert torch.equal(getattr(nets[c], part).weight, getattr(nets["ungated"], part).weight)
    x, s = torch.randn(5, 90), torch.randn(5)
    k, u = nets["constant"], nets["ungated"]
    with torch.no_grad():
        k.c.copy_(torch.randn(32))
        u.out.weight.copy_(k.out.weight * torch.sigmoid(k.c))
    assert torch.allclose(k(x, torch.zeros(5)), u(x, s), atol=1e-5)


def test_shuffled_signal():
    z, new = np.arange(200.), np.full(40, 1e6)
    a, b = network.signal("shuffled", z, new, 5)
    assert sorted(a) == sorted(z) and not np.array_equal(a, z) and set(b) <= set(z)
    assert np.array_equal(a, network.signal("shuffled", z, new, 5)[0])
    assert not np.array_equal(a, network.signal("shuffled", z, new, 6)[0])


def test_masked_loss_matches_daily_mae():
    Y = np.random.default_rng(0).normal(size=(6, 2, 24)); Y[:, 1] = np.nan; Y[2, 0, 2] = np.nan; Y[3, 1, 2] = 1.
    p = np.zeros((6, 24))
    m = evaluate.daily_mae(Y, p)
    assert m[3] == pytest.approx((np.abs(Y[3, 0]).sum() + 1) / 25)
    n = np.array([24, 24, 23, 25, 24, 24])
    assert float(network.masked_mae(torch.tensor(p), torch.tensor(Y))) == pytest.approx((m * n).sum() / n.sum())


def test_bootstrap_uses_whole_weeks():
    r = np.random.default_rng(0)
    days = pd.date_range("2024-01-01", "2025-12-28"); w = evaluate.weeks(days)
    d = r.normal(size=len(set(w)))[np.unique(w, return_inverse=True)[1]]  # identical within each week
    b = evaluate.week_bootstrap(d, w, np.ones(len(d), bool), 4000)
    assert b.std() == pytest.approx(d.std() / len(set(w)) ** .5, rel=.1)  # not / sqrt(days)


def test_success_rule():
    days = pd.date_range("2024-01-01", "2025-12-31"); r = np.random.default_rng(2)
    Y = np.full((len(days), 2, 24), np.nan); Y[:, 0] = r.normal(0, 1, (len(days), 24))
    stress = r.random(len(days)) < .1
    flat = lambda off: Y[:, 0] + off[:, None]
    base = 1 + r.normal(0, .05, len(days))
    worse = {k: flat(base) for k in evaluate.PRIMARY}
    good = evaluate.compare(Y, {"real": flat(base - .3 * stress), **worse}, days, stress, 2000)
    same = evaluate.compare(Y, {"real": flat(base), **worse}, days, stress, 2000)
    harm = evaluate.compare(Y, {"real": flat(base - .3 * stress + .1 * ~stress), **worse}, days, stress, 2000)
    assert good.passed.all() and evaluate.supported({"FR": good, "IT": good})
    assert not same[same.days == "stress"].passed.any() and same[same.days == "all"].passed.all()
    assert not harm[harm.days == "all"].passed.any()
    assert not evaluate.supported({"FR": good, "IT": same})


def test_small_run_on_made_up_data():
    load, temp = made_up()
    e = baseline.stored_errors(load, temp, TZ, "2016-01", "2016-12")
    days = pd.date_range("2016-02-01", "2016-12-31")
    z, *_ = baseline.standardise(baseline.variability(e, days, TZ), days < "2016-11-01")
    D = dataset.assemble(load, temp, days, TZ, set())
    got, p = experiment.run(D, z, ["2016-11", "2016-12"], epochs=40, seeds=[0, 1], synthetic=True)
    again = experiment.run(D, z, ["2016-11", "2016-12"], epochs=40, seeds=[0, 1], synthetic=True)[1]
    Y = D.Y[days >= "2016-11-01"]
    naive = evaluate.daily_mae(Y, D.X[days >= "2016-11-01"][:, 24:48]).mean()
    assert len(got) == 61
    for c in network.CONFIGS:
        assert p[c].shape == (2, 61, 24) and np.array_equal(p[c], again[c])
        assert evaluate.daily_mae(Y, p[c].mean(0)).mean() < naive


def test_real_data_is_refused_without_authorisation():
    if experiment.AUTHORISATION.exists():
        pytest.skip("training has been authorised")
    with pytest.raises(PermissionError):
        experiment.run(None, None, [], 1)


@pytest.mark.parametrize("country,counts", [("FR", (2462, 362, 727)), ("IT", (2517, 365, 730))])
def test_real_inputs_assemble(country, counts):
    """Assembly only: every eligible day has complete inputs and targets. Nothing is fitted."""
    from gating.real import load_country
    D, info = load_country(country)
    assert tuple((info.period == p).sum() for p in ("training", "validation", "test")) == counts
    n = (~np.isnan(D.Y)).sum((1, 2))
    tz = ZoneInfo({"FR": "Europe/Paris", "IT": "Europe/Rome"}[country])
    true = [(b.tz_localize(tz) - a.tz_localize(tz)) // pd.Timedelta(hours=1)
            for a, b in zip(D.days, D.days + pd.Timedelta(days=1))]
    assert np.array_equal(n, true) and np.isfinite(D.X).all()


def test_epoch_choice():
    load, temp = made_up()
    days = pd.date_range("2015-06-01", "2016-06-30")
    D = dataset.assemble(load, temp, days, TZ, set())
    z = np.random.default_rng(0).normal(size=len(days))
    n, t = experiment.choose_epochs(D, z, year=2016, most=12, seeds=[0, 1], synthetic=True)
    assert list(t.columns) == ["real", *network.PRIMARY] and len(t) == 12
    assert n == t.mean(axis=1).idxmin()
    # the path after k epochs is the model trained for k epochs
    tr, va = dataset.training_rows(days, "2016-01-01"), days.year == 2016
    a = [network.fit_predict(D.X[tr], D.Y[tr], z[tr], D.X[va], z[va], "shuffled", s, 5) for s in (0, 1)]
    assert t.shuffled[5] == pytest.approx(evaluate.daily_mae(D.Y[va], np.mean(a, axis=0)).mean())


def test_references_and_tables():
    try:
        import lightgbm  # noqa: F401
    except OSError:
        pytest.skip("LightGBM cannot load here (no OpenMP library); this test runs on lidcns")
    load, temp = made_up()
    days = pd.date_range("2015-02-01", "2016-11-30")
    D = dataset.assemble(load, temp, days, TZ, set())
    new = np.asarray(days >= "2016-10-01")
    Y = D.Y[new]
    np.testing.assert_array_equal(references.to_days(load, days, TZ), D.Y)
    z, months = np.random.default_rng(0).normal(size=len(days)), ["2016-10", "2016-11"]
    got, trees, record = references.lightgbm(D, z, months)
    e = {"naive": references.seasonal_naive(D, new), "lightgbm": trees}
    # same test days as the networks, and the same result when run again
    net_days, _ = experiment.run(D, z, months, epochs=1, seeds=[0], configs=["real"], synthetic=True)
    assert got.equals(net_days)
    np.testing.assert_array_equal(trees, references.lightgbm(D, z, months)[1])
    # targets from the last day of September onwards are unknown at the first October forecast
    later = dataset.Data(D.days, D.X, np.where((days >= "2016-09-30")[:, None, None], D.Y + 1e5, D.Y), D.names)
    np.testing.assert_allclose(references.lightgbm(later, z, months[:1])[1] - 1e5, trees[:31], atol=1e-6)
    # what was approved is what ran, on the pinned version
    ran = record["effective_parameters"]
    assert (ran["objective"], ran["num_iterations"], ran["learning_rate"], ran["num_leaves"], ran["seed"]) == \
        ("regression_l1", "100", "0.1", "31", "0")
    pinned = [x for x in open(Path(__file__).parent.parent / "requirements-model.txt") if x.startswith("lightgbm==")]
    assert pinned == [f"lightgbm=={record['lightgbm_version']}\n"]
    assert record["inputs"][:-1] == D.names and record["inputs"][-1] == "gate_signal_z"
    i = list(days[new]).index(pd.Timestamp("2016-11-10"))
    at = lambda s: load[pd.Timestamp(s, tz=TZ).tz_convert("UTC")]
    assert e["naive"][i, 0, 5] == pytest.approx(at("2016-11-10 05:00") - at("2016-11-03 05:00"))
    a = evaluate.accuracy(e, {"all": np.ones(new.sum(), bool)}).set_index("model")
    assert a.mae["lightgbm"] < a.mae["naive"] and (a.rmse >= a.mae).all()
    assert evaluate.by_hour(e, np.ones(new.sum(), bool)).shape == (24, 2)
    p = {"real": np.stack([np.nan_to_num(Y[:, 0])] * 3), **{k: np.zeros((3, len(Y), 24)) for k in network.PRIMARY}}
    assert evaluate.seed_wins(Y, p, np.ones(len(Y)))[1] == dict.fromkeys(network.PRIMARY, 1.0)


def test_epoch_choice_refuses_real_data():
    if experiment.AUTHORISATION.exists():
        pytest.skip("training has been authorised")
    with pytest.raises(PermissionError):
        experiment.choose_epochs(None, None)


def test_gefcom_inputs_assemble():
    """Assembly only; nothing is fitted."""
    from gating.gefcom import load_gefcom
    D, period = load_gefcom()
    assert period.value_counts().to_dict() == {"training": 1065, "validation": 365, "test": 730}
    assert np.isfinite(D.X).all() and ((~np.isnan(D.Y)).sum((1, 2)) == 24).all()
