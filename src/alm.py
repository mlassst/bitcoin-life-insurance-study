import numpy as np

from src import scenarios


def target_weights(p, btc_share):
    w = dict(p.ALLOCATION)
    w[p.BTC_FUNDED_FROM] -= btc_share
    w["btc"] = btc_share
    return w


def bond_fund_return(r_prev, r_next, p):
    # Buy a zero-coupon of maturity M, sell it one year later as an (M-1) bond.
    v = p.VASICEK
    buy = scenarios.vasicek_zcb(r_prev, p.BOND_MATURITY, v["a"], v["b"], v["sigma"])
    sell = scenarios.vasicek_zcb(r_next, p.BOND_MATURITY - 1, v["a"], v["b"], v["sigma"])
    return sell / buy - 1


def competitor_rate(r, p):
    v, m = p.VASICEK, p.COMPETITOR_MATURITY
    return -np.log(scenarios.vasicek_zcb(r, m, v["a"], v["b"], v["sigma"])) / m


def dynamic_lapse(spread, dl):
    # ACPR piecewise-linear function; np.interp is flat outside [alpha, delta].
    x = [dl["alpha"], dl["beta"], dl["gamma"], dl["delta"]]
    y = [dl["rc_max"], 0.0, 0.0, dl["rc_min"]]
    return np.interp(spread, x, y)


def credit_rate(pm, ppb, fin_income, target_rate, p):
    """Profit-sharing rule; returns (amount credited, new PPB)."""
    pool = ppb + p.PB_SHARE * np.maximum(fin_income, 0)
    wanted = np.minimum(target_rate * pm, pool)
    credited = np.maximum.reduce([p.TMG * pm, wanted, p.PPB_MIN_RELEASE * ppb])
    # When the guarantee exceeds the pool, the shareholder pays the difference.
    return credited, np.maximum(pool - credited, 0)


def project(paths, p, btc_share, initial_assets=None):
    """Project the balance sheet on annual paths (output of scenarios.annual)."""
    r, eq, btc = paths["rate"], paths["equity"], paths["btc"]
    n_scen, n_years = r.shape[0], r.shape[1] - 1
    w = target_weights(p, btc_share)

    assets = np.full(n_scen, p.INITIAL_ASSETS if initial_assets is None else initial_assets)
    pm = np.full(n_scen, p.INITIAL_PM)
    ppb = np.full(n_scen, p.INITIAL_PPB)
    # Losses on the policyholders' share are carried forward against future income
    # (debit balance of the profit-sharing account). An instantaneous shock at t=0
    # enters this way, which is what lets future PB absorb part of it.
    carry = -(assets - p.INITIAL_ASSETS) * p.INITIAL_PM / p.INITIAL_ASSETS
    out = {k: np.zeros((n_scen, n_years)) for k in
           ["cashflow", "fin_return", "served_rate", "lapse_rate", "pm", "assets"]}

    for t in range(1, n_years + 1):
        # Annual rebalancing to target weights, so the portfolio return is a weighted sum.
        ret = (w["bonds"] * bond_fund_return(r[:, t - 1], r[:, t], p)
               + w["equity"] * (eq[:, t] / eq[:, t - 1] - 1)
               + w["btc"] * (btc[:, t] / btc[:, t - 1] - 1))
        assets = assets * (1 + ret)

        # Financial income attributable to policyholders: return earned on the reserves.
        target = competitor_rate(r[:, t], p)
        net_income = ret * pm - carry
        carry = np.maximum(-net_income, 0)
        credited, ppb = credit_rate(pm, ppb, net_income, target, p)
        served = credited / pm
        pm = pm + credited

        lapse = np.clip(p.STRUCTURAL_LAPSE + dynamic_lapse(served - target, p.DYNAMIC_LAPSE), 0, 1)
        exits = pm * (p.DEATH_RATE + lapse)
        cashflow = exits + p.EXPENSE_RATE * pm
        pm = pm - exits
        if t == n_years:
            # Run-off: remaining reserves and PPB are paid out at the horizon.
            cashflow = cashflow + pm + ppb
            pm, ppb = 0 * pm, 0 * ppb
        assets = assets - cashflow

        for key, value in [("cashflow", cashflow), ("fin_return", ret), ("served_rate", served),
                           ("lapse_rate", lapse), ("pm", pm), ("assets", assets)]:
            out[key][:, t - 1] = value
    return out


def best_estimate(result, deflator):
    """BEL = E^Q[sum_t D(t) CF(t)], deflator on the annual grid with D(0) = 1."""
    pv = np.sum(deflator[:, 1:] * result["cashflow"], axis=1)
    return pv.mean(), pv.std() / np.sqrt(len(pv))
