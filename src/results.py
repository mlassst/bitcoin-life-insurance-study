import numpy as np
import pandas as pd

from src import alm, scenarios, scr


def real_world_metrics(p, btc_share, paths=None):
    paths = paths or scenarios.annual(scenarios.generate(p, risk_neutral=False), p.STEPS_PER_YEAR)
    res = alm.project(paths, p, btc_share)
    served_by_scen = res["served_rate"].mean(axis=1)
    return {
        "mean_return": res["fin_return"].mean(),
        "served_rate": served_by_scen.mean(),
        "served_rate_p5": np.percentile(served_by_scen, 5),
        "prob_tmg_year": (res["served_rate"] <= p.TMG + 1e-9).mean(),
    }


def risk_neutral_metrics(p, btc_share, paths=None):
    paths = paths or scenarios.annual(scenarios.generate(p, risk_neutral=True), p.STEPS_PER_YEAR)
    bel, se = alm.best_estimate(alm.project(paths, p, btc_share), paths["deflator"])
    return {"bel": bel, "bel_se": se}


def allocation_table(p, shares, btc_shocks=None):
    """One row per BTC share: real-world returns, BEL and market SCR under each BTC shock."""
    btc_shocks = btc_shocks or p.BTC_SHOCKS
    rw = scenarios.annual(scenarios.generate(p, risk_neutral=False), p.STEPS_PER_YEAR)
    rn = scenarios.annual(scenarios.generate(p, risk_neutral=True), p.STEPS_PER_YEAR)
    rows = []
    for share in shares:
        row = {"btc_share": share, **real_world_metrics(p, share, rw), **risk_neutral_metrics(p, share, rn)}
        for name, shock in btc_shocks.items():
            out = scr.scr_market(p, share, shock)
            row["own_funds"] = out["own_funds"]
            row[f"scr_{name}"] = out["scr_market"]
            row[f"ratio_{name}"] = out["ratio"]
        rows.append(row)
    return pd.DataFrame(rows).set_index("btc_share")
