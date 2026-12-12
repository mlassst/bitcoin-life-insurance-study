import numpy as np
import pytest

from src import params, scenarios, scr

N = 1000


def test_var_shock_on_lognormal_prices():
    rng = np.random.default_rng(0)
    log_prices = np.cumsum(rng.normal(0.0, 0.1, 200000))
    expected = 1 - np.exp(0.0 - 2.5758 * 0.1 * np.sqrt(12))
    assert scr.btc_var_shock(np.exp(log_prices)) == pytest.approx(expected, rel=0.03)


def test_rate_shock_is_a_parallel_shift():
    sp = scr.rate_shocked_params(params, "up")
    d = scr.rate_shift(params, "up")
    v, vs = params.VASICEK, sp.VASICEK
    for tau in (1, 5, 20):
        y = -np.log(scenarios.vasicek_zcb(v["r0"], tau, v["a"], v["b"], v["sigma"])) / tau
        ys = -np.log(scenarios.vasicek_zcb(vs["r0"], tau, vs["a"], vs["b"], vs["sigma"])) / tau
        assert ys - y == pytest.approx(d)


def test_without_btc_the_btc_shock_has_no_effect():
    a = scr.scr_market(params, 0.0, 0.49, n_scen=N)
    b = scr.scr_market(params, 0.0, 1.00, n_scen=N)
    assert a["scr_market"] == b["scr_market"]


def test_harsher_btc_shock_raises_scr():
    soft = scr.scr_market(params, 0.05, 0.49, n_scen=N)
    hard = scr.scr_market(params, 0.05, 1.00, n_scen=N)
    assert hard["btc"] > soft["btc"]
    assert hard["ratio"] < soft["ratio"]


def test_profit_sharing_absorbs_part_of_equity_shock():
    out = scr.scr_market(params, 0.0, 0.49, n_scen=N)
    gross = params.INITIAL_ASSETS * params.ALLOCATION["equity"] * params.EQUITY_TYPE1_SHOCK
    assert 0 < out["equity_type1"] < gross
