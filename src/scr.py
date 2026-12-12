from types import SimpleNamespace

import numpy as np

from src import alm, scenarios


def with_changes(p, **changes):
    values = {k: v for k, v in vars(p).items() if k.isupper()}
    values.update(changes)
    return SimpleNamespace(**values)


def btc_var_shock(monthly_prices, level=0.995, horizon_months=12):
    """Historical shock: loss quantile of overlapping 12-month returns."""
    prices = np.asarray(monthly_prices, dtype=float)
    returns = prices[horizon_months:] / prices[:-horizon_months] - 1
    return -np.quantile(returns, 1 - level)


def rate_shift(p, direction):
    v, m = p.VASICEK, p.COMPETITOR_MATURITY
    y = -np.log(scenarios.vasicek_zcb(v["r0"], m, v["a"], v["b"], v["sigma"])) / m
    if direction == "up":
        return max(p.RATE_SHOCK_UP_REL * abs(y), p.RATE_SHOCK_UP_MIN)
    return -p.RATE_SHOCK_DOWN_REL * max(y, 0)


def rate_shocked_params(p, direction):
    # Shifting both r0 and b by d moves every Vasicek zero-coupon yield by exactly d.
    d = rate_shift(p, direction)
    v = dict(p.VASICEK, r0=p.VASICEK["r0"] + d, b=p.VASICEK["b"] + d)
    return with_changes(p, VASICEK=v)


def own_funds(p, btc_share, initial_assets, n_scen=None):
    # Same seed in every call: shocked and base runs share their random numbers,
    # so the difference of own funds is not drowned in Monte Carlo noise.
    paths = scenarios.annual(scenarios.generate(p, risk_neutral=True, n_scen=n_scen), p.STEPS_PER_YEAR)
    bel, _ = alm.best_estimate(alm.project(paths, p, btc_share, initial_assets), paths["deflator"])
    return initial_assets - bel


def scr_market(p, btc_share, btc_shock, n_scen=None):
    """Simplified SCR market: interest rate and equity modules, BTC treated as type 2 equity."""
    a0 = p.INITIAL_ASSETS
    w = alm.target_weights(p, btc_share)
    base = own_funds(p, btc_share, a0, n_scen)

    def loss(shocked_p, assets):
        return max(base - own_funds(shocked_p, btc_share, assets, n_scen), 0.0)

    eq1 = loss(p, a0 * (1 - w["equity"] * p.EQUITY_TYPE1_SHOCK))
    eq2 = loss(p, a0 * (1 - w["btc"] * btc_shock)) if btc_share > 0 else 0.0
    equity = np.sqrt(eq1**2 + 2 * p.EQUITY_TYPE_CORR * eq1 * eq2 + eq2**2)

    rate = {}
    for direction in ("up", "down"):
        sp = rate_shocked_params(p, direction)
        bond_factor = (scenarios.vasicek_zcb(sp.VASICEK["r0"], p.BOND_MATURITY, **_curve_shape(sp))
                       / scenarios.vasicek_zcb(p.VASICEK["r0"], p.BOND_MATURITY, **_curve_shape(p)))
        rate[direction] = loss(sp, a0 * (1 + w["bonds"] * (bond_factor - 1)))
    direction = max(rate, key=rate.get)
    interest = rate[direction]

    rho = p.RATE_EQUITY_CORR[direction]
    market = np.sqrt(interest**2 + 2 * rho * interest * equity + equity**2)
    return {"own_funds": base, "rate_up": rate["up"], "rate_down": rate["down"],
            "interest": interest, "equity_type1": eq1, "btc": eq2, "equity": equity,
            "scr_market": market, "ratio": base / market}


def _curve_shape(p):
    v = p.VASICEK
    return {"a": v["a"], "b": v["b"], "sigma": v["sigma"]}
