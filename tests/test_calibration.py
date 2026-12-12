import numpy as np
import pytest

from src import calibration, scenarios


def test_gbm_calibration_recovers_parameters():
    rng = np.random.default_rng(0)
    x = scenarios.gbm_log_returns(rng.standard_normal(200000), 0.07, 0.2, 1 / 12)
    fit = calibration.calibrate_gbm(x, 1 / 12)
    assert fit["sigma"] == pytest.approx(0.2, rel=0.01)


def test_merton_calibration_recovers_parameters():
    rng = np.random.default_rng(1)
    true = {"mu": 0.3, "sigma": 0.5, "lam": 2.0, "jump_mean": -0.25, "jump_std": 0.2}
    z = rng.standard_normal(20000)
    x = scenarios.merton_log_returns(rng, z, true["mu"], true["sigma"], true["lam"],
                                     true["jump_mean"], true["jump_std"], 1 / 12)
    fit = calibration.calibrate_merton(x, 1 / 12)
    assert fit["sigma"] == pytest.approx(true["sigma"], rel=0.1)
    assert fit["jump_mean"] == pytest.approx(true["jump_mean"], abs=0.08)


def test_vasicek_calibration_recovers_parameters():
    rng = np.random.default_rng(2)
    r = scenarios.vasicek_paths(rng.standard_normal((1, 12000)), 0.02, 0.3, 0.03, 0.01, 1 / 12)[0]
    fit = calibration.calibrate_vasicek(r, 1 / 12)
    assert fit["a"] == pytest.approx(0.3, rel=0.25)
    assert fit["b"] == pytest.approx(0.03, abs=0.005)
    assert fit["sigma"] == pytest.approx(0.01, rel=0.05)
