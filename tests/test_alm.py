import numpy as np
import pytest

from src import alm, params, scenarios


@pytest.fixture(scope="module")
def rn():
    paths = scenarios.annual(scenarios.generate(params, risk_neutral=True, n_scen=4000), params.STEPS_PER_YEAR)
    return paths, alm.project(paths, params, btc_share=0.03)


def test_weights_sum_to_one_and_btc_taken_from_bonds():
    w = alm.target_weights(params, 0.05)
    assert sum(w.values()) == pytest.approx(1.0)
    assert w["bonds"] == pytest.approx(params.ALLOCATION["bonds"] - 0.05)


def test_dynamic_lapse_shape():
    dl = params.DYNAMIC_LAPSE
    assert alm.dynamic_lapse(-0.20, dl) == pytest.approx(dl["rc_max"])
    assert alm.dynamic_lapse(0.0, dl) == 0.0
    assert alm.dynamic_lapse(0.20, dl) == pytest.approx(dl["rc_min"])


def test_credit_rate_pays_at_least_the_guarantee():
    pm, ppb = np.array([100.0]), np.array([0.0])
    credited, new_ppb = alm.credit_rate(pm, ppb, np.array([-10.0]), np.array([0.03]), params)
    assert credited[0] == pytest.approx(params.TMG * 100)
    assert new_ppb[0] == 0.0


def test_credit_rate_stores_surplus_in_ppb():
    pm, ppb = np.array([100.0]), np.array([0.0])
    credited, new_ppb = alm.credit_rate(pm, ppb, np.array([10.0]), np.array([0.02]), params)
    assert credited[0] == pytest.approx(2.0)
    assert new_ppb[0] == pytest.approx(params.PB_SHARE * 10 - 2.0)


def test_served_rate_never_below_guarantee(rn):
    _, res = rn
    assert res["served_rate"].min() >= params.TMG - 1e-12


def test_no_leakage(rn):
    # Under Q, deflated assets plus deflated cash flows paid out form a martingale:
    # E[sum D(t) CF(t) + D(T) A(T)] must give back the initial assets.
    paths, res = rn
    d = paths["deflator"]
    total = np.sum(d[:, 1:] * res["cashflow"], axis=1) + d[:, -1] * res["assets"][:, -1]
    assert total.mean() == pytest.approx(params.INITIAL_ASSETS, rel=0.005)


def test_reserves_are_run_off_at_horizon(rn):
    _, res = rn
    assert np.allclose(res["pm"][:, -1], 0.0)


def test_bel_below_assets_and_precise(rn):
    paths, res = rn
    bel, se = alm.best_estimate(res, paths["deflator"])
    assert 0 < bel < params.INITIAL_ASSETS
    assert se / bel < 0.005
