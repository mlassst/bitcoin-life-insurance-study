import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from src import alm, params, results, scenarios, scr

st.set_page_config(page_title="BTC in a life insurer's assets", layout="wide")
st.title("Bitcoin in the assets of a life insurer")
st.write("Amounts in EUR millions. Deltas compare with the same insurer without BTC.")
st.caption("Fictional French-style savings insurer. Simplified market SCR (interest rate and equity "
           "modules only). The standard formula has no explicit treatment for crypto-assets: "
           "the BTC shock below is a hypothesis.")

with st.sidebar:
    st.header("Assumptions")
    share = st.slider("BTC share of assets (%)", 0.0, 5.0, 2.0, 0.5) / 100
    shock_name = st.radio("BTC shock in the SCR", list(params.BTC_SHOCKS),
                          format_func=lambda k: {"type2": "Type 2 equity (49%)",
                                                 "var995": f"Historical VaR 99.5% ({params.BTC_SHOCKS['var995']:.0%})",
                                                 "full": "Total loss (100%)"}[k])
    funded_from = st.radio("BTC funded from", ["bonds", "equity"])
    btc_mu = st.slider("BTC expected return, real world (%)", 0.0, 30.0, 100 * params.BTC["mu"], 0.5) / 100
    btc_sigma = st.slider("BTC volatility (%)", 30.0, 100.0, 100 * params.BTC["sigma"], 1.0) / 100
    n_scen = st.select_slider("Scenarios", [500, 1000, 2000, 5000], value=params.N_SCENARIOS)

p = scr.with_changes(params, BTC_FUNDED_FROM=funded_from, N_SCENARIOS=n_scen,
                     BTC=dict(params.BTC, mu=btc_mu, sigma=btc_sigma))
shock = params.BTC_SHOCKS[shock_name]
key = (funded_from, btc_mu, btc_sigma, n_scen)


@st.cache_data(show_spinner="Projecting scenarios...")
def run(key, share, shock):
    rw = scenarios.annual(scenarios.generate(p, risk_neutral=False), p.STEPS_PER_YEAR)
    res = alm.project(rw, p, share)
    return results.real_world_metrics(p, share, rw), scr.scr_market(p, share, shock), res["served_rate"]


@st.cache_data(show_spinner="Computing the curve for all shares...")
def curve(key, shock):
    shares = np.arange(0, 5.5, 0.5) / 100
    return pd.Series([scr.scr_market(p, s, shock)["ratio"] for s in shares], index=100 * shares)


rw, out, served = run(key, share, shock)
rw_ref, ref, _ = run(key, 0.0, shock)

c = st.columns(5)
c[0].metric("Financial return", f"{rw['mean_return']:.2%}", f"{rw['mean_return'] - rw_ref['mean_return']:+.2%}")
c[1].metric("Served rate", f"{rw['served_rate']:.2%}")
c[2].metric("Own funds", f"{out['own_funds']:.1f}", f"{out['own_funds'] - ref['own_funds']:+.1f}")
c[3].metric("Market SCR", f"{out['scr_market']:.1f}", f"{out['scr_market'] - ref['scr_market']:+.1f}",
            delta_color="inverse")
c[4].metric("Ratio", f"{out['ratio']:.0%}", f"{out['ratio'] - ref['ratio']:+.0%}")

left, right = st.columns(2)
with left:
    st.subheader("Solvency ratio by BTC share")
    ratios = curve(key, shock)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(ratios.index, 100 * ratios.values, marker="o")
    ax.axvline(100 * share, color="grey", ls="--")
    ax.set(xlabel="BTC share of assets (%)", ylabel="own funds / market SCR (%)")
    st.pyplot(fig)
with right:
    st.subheader("Served rate, average over 30 years per scenario")
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.hist(100 * served.mean(axis=1), bins=50)
    ax.axvline(100 * params.TMG, color="red", ls="--", label="guaranteed rate")
    ax.set(xlabel="% per year", ylabel="scenarios")
    ax.legend()
    st.pyplot(fig)

st.subheader("SCR decomposition (EUR m, net of profit-sharing absorption)")
w = alm.target_weights(p, share)
st.dataframe(pd.DataFrame({
    "with BTC": [out["rate_up"], out["rate_down"], out["interest"], out["equity_type1"], out["btc"],
                 out["equity"], out["scr_market"]],
    "without BTC": [ref["rate_up"], ref["rate_down"], ref["interest"], ref["equity_type1"], ref["btc"],
                    ref["equity"], ref["scr_market"]],
}, index=["rate up", "rate down", "interest rate module", "equity type 1", "BTC (as type 2)",
          "equity module", "market SCR"]).round(1))
st.caption(f"Gross BTC loss before absorption: {w['btc'] * params.INITIAL_ASSETS * shock:.1f}. "
           "The BTC expected return only changes real-world results: BEL and SCR are computed under the "
           "risk-neutral measure.")
