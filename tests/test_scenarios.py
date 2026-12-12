import numpy as np
import pytest

from src import params, scenarios

N = 20000


@pytest.fixture(scope="module")
def rn_paths():
    return scenarios.generate(params, risk_neutral=True, n_scen=N)


def test_correlation_is_reproduced():
    rng = np.random.default_rng(0)
    z = scenarios.correlated_normals(rng, params.CORRELATION, 50000, 1)[:, 0, :]
    assert np.allclose(np.corrcoef(z.T), params.CORRELATION, atol=0.02)


def test_vasicek_mean_reverts_to_b():
    rng = np.random.default_rng(1)
    v = {"r0": 0.08, "a": 0.3, "b": 0.025, "sigma": 0.01}
    r = scenarios.vasicek_paths(rng.standard_normal((N, 600)), dt=1 / 12, **v)
    assert abs(r[:, -1].mean() - v["b"]) < 0.002


def test_zcb_price_at_zero_maturity_is_one():
    assert scenarios.vasicek_zcb(0.03, 0.0, 0.15, 0.025, 0.01) == pytest.approx(1.0)


def test_deflator_matches_closed_form_zcb(rn_paths):
    # Market consistency: E[D(T)] must equal the Vasicek price P(0, T).
    v = params.VASICEK
    for years in (5, 10, 30):
        mc = rn_paths["deflator"][:, years * params.STEPS_PER_YEAR].mean()
        closed = scenarios.vasicek_zcb(v["r0"], years, v["a"], v["b"], v["sigma"])
        assert mc == pytest.approx(closed, rel=0.01)


@pytest.mark.parametrize("asset", ["equity", "btc"])
def test_discounted_prices_are_martingales(rn_paths, asset):
    discounted = rn_paths["deflator"] * rn_paths[asset]
    for years in (1, 10):
        x = discounted[:, years * params.STEPS_PER_YEAR]
        se = x.std() / np.sqrt(len(x))
        assert abs(x.mean() - 1.0) < 4 * se


def test_merton_compensator_gives_expected_drift():
    rng = np.random.default_rng(2)
    b = params.BTC
    z = rng.standard_normal((200000, 1))
    ret = scenarios.merton_log_returns(rng, z, 0.05, b["sigma"], b["lam"], b["jump_mean"], b["jump_std"], 1.0)
    assert np.exp(ret).mean() == pytest.approx(np.exp(0.05), rel=0.02)


def test_seed_makes_runs_reproducible():
    a = scenarios.generate(params, risk_neutral=False, n_scen=10)
    b = scenarios.generate(params, risk_neutral=False, n_scen=10)
    assert np.array_equal(a["btc"], b["btc"])
