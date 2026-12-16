# Bitcoin in the assets of a life insurer

## Question

What happens to a French-style life insurer if it moves 0 to 5% of its assets into
bitcoin? The study measures the effect on the financial return, the rate credited to
policyholders, the best estimate liability (BEL), the market SCR and the solvency ratio.

The insurer is fictional: EUR 1,100m of assets, EUR 1,000m of savings reserves with a
0.5% minimum guaranteed rate and profit sharing, 85% bonds and 15% equities before BTC.

The Solvency II standard formula has no explicit treatment for crypto-assets. The
capital charge for BTC is therefore a hypothesis, and three are compared.

## Data

All data are public. Details and retrieval date are in [data/README.md](data/README.md).

| Use | Series | Period | Source |
|---|---|---|---|
| BTC dynamics, BTC shock | Coinbase BTC/USD (CBBTCUSD) converted with USD/EUR (DEXUSEU), month end | 2014-12 to 2026-11 | FRED |
| Equity dynamics | EURO STOXX 50 price index, monthly average | 1998-12 to 2026-11 | ECB Data Portal |
| Rate dynamics | 3-month Euribor, monthly (IR3TIB01EZM156N) | 1999-01 to 2026-01 | FRED / OECD |
| Initial yield curve | EIOPA EUR risk-free spot curve, no volatility adjustment | 30/11/2026 | EIOPA |

## Method

**Economic scenarios.** Three risk drivers are simulated on a monthly grid over 30 years,
with Gaussian shocks correlated through a Cholesky factor.

- Short rate, Vasicek: $dr_t = a(b - r_t)\,dt + \sigma\,dW_t$, simulated with its exact
  transition. Zero-coupon prices are in closed form, $P(t,T) = A(\tau)e^{-B(\tau) r_t}$ with
  $B(\tau) = (1-e^{-a\tau})/a$.
- Equities: geometric Brownian motion.
- BTC: Merton jump diffusion,
  $d\ln S_t = (\mu - \tfrac12\sigma^2 - \lambda\kappa)\,dt + \sigma\,dW_t + dJ_t$, where $J$ is
  compound Poisson with intensity $\lambda$ and Gaussian log-jumps $N(m, s^2)$, and
  $\kappa = e^{m + s^2/2} - 1$ compensates the jumps.

Under the risk-neutral measure, all asset drifts equal $r_t$ and cash flows are discounted with
$D(t) = \exp(-\int_0^t r_s\,ds)$. Real-world scenarios use the drifts below and serve only for
returns and credited rates.

**Calibration** (notebook, section 2).

- $a$ and $\sigma$ come from an AR(1) regression on the Euribor series: $a = 0.056$,
  $\sigma = 0.52\%$. $r_0$ and $b$ are then fitted to the EIOPA curve: $r_0 = 3.07\%$,
  $b = 3.60\%$, maximum error 3.7 bp.
- Equity volatility is 19.6%. The raw estimate is multiplied by $\sqrt{3/2}$ because the
  ECB series is a monthly average, and differences of averages have variance
  $\tfrac23\sigma^2\Delta t$.
- BTC parameters come from maximum likelihood on monthly returns: $\sigma = 64\%$,
  $\lambda = 2.08$ jumps per year, $m = -6.6\%$, $s = 10.2\%$.
- Correlations are estimated on 2015-2026 (133 months): 0.15 between equity and BTC,
  close to 0 with rate changes.

Two real-world drifts are assumptions, not estimates. The equity drift is the historical
price drift plus an assumed 3% dividend yield, 7.3% in total. The BTC drift is set equal
to it. The historical BTC drift is 66% per year, with a standard error of 19%: it cannot
be extrapolated over 30 years.

**ALM projection.** Annual steps, 30 years, one savings model point.

- Assets are rebalanced each year to target weights. BTC is taken from the bond share.
  Bonds are a fund that buys an 8-year zero-coupon bond and sells it one year later.
- Credited amount: $\max\big(\text{TMG}\cdot PM,\ \min(c_t\cdot PM,\ PPB + 0.85\,F_t^+),\ PPB/8\big)$,
  where $c_t$ is the 10-year zero-coupon yield (the competitor rate) and $F_t$ is the
  financial income on reserves. The unused part goes to the profit-sharing reserve (PPB).
  A shortfall below the guarantee is paid by the shareholder.
- Negative financial income is carried forward against future income. An instantaneous
  shock at $t = 0$ enters the same way. This is what lets future profit sharing absorb
  part of a shock.
- Lapses: 5% structural, plus the dynamic lapse function of the ACPR (2013) applied to
  the gap between the credited rate and $c_t$, with mid-corridor parameters. Mortality is
  1% per year. Expenses are 0.1% of reserves.
- Remaining reserves and PPB are paid out at year 30.

**BEL and own funds.** $\text{BEL} = E^Q\big[\sum_t D(t)\,CF_t\big]$ on 2,000 scenarios.
Own funds are assets minus BEL. There is no risk margin, no tax and no deferred tax.
A leakage test checks that $E^Q[\sum_t D(t)CF_t + D(T)A_T]$ returns the initial assets.

**Market SCR.** Each sub-module is the loss of own funds after an instantaneous shock.
The BEL is recomputed with the same random numbers, so the loss is net of profit-sharing
absorption.

- Interest rate: relative shocks of the Delegated Regulation (EU) 2015/35 at the 10-year
  point (+42% with a 1% minimum, and −31%), applied as a parallel shift. In Vasicek,
  shifting $r_0$ and $b$ by the same amount moves every zero-coupon yield by exactly that
  amount.
- Equity: 39% on type 1. BTC is treated as type 2 and aggregated with type 1 at a 0.75
  correlation. Three BTC shocks are tested:
  - 49%, the type 2 equity charge;
  - 69%, the historical 99.5% VaR, i.e. the 0.5% quantile of overlapping 12-month
    BTC/EUR returns;
  - 100%, a total loss.
- Aggregation:
  $\text{SCR}_{mkt} = \sqrt{\text{IR}^2 + 2\rho\,\text{IR}\cdot\text{EQ} + \text{EQ}^2}$, with
  $\rho = 0$ when the rate-up scenario binds and $\rho = 0.5$ when the rate-down scenario
  binds.

Spread, property, currency and concentration risks are left out, as are life
underwriting and operational risk. The ratio below is own funds over market SCR, not a
full Solvency II ratio.

## Results

2,000 scenarios, seed 2026. Amounts in EUR millions.

| BTC share | Mean financial return | Mean credited rate | Credited rate, 5th percentile | BEL | Own funds | Ratio, 49% shock | Ratio, 69% shock | Ratio, 100% shock |
|---|---|---|---|---|---|---|---|---|
| 0% | 4.02% | 3.10% | 2.30% | 963.9 | 136.1 | 252% | 252% | 252% |
| 1% | 4.06% | 3.11% | 2.30% | 964.6 | 135.4 | 248% | 245% | 240% |
| 2% | 4.10% | 3.11% | 2.23% | 965.6 | 134.4 | 242% | 236% | 227% |
| 3% | 4.15% | 3.10% | 2.12% | 966.6 | 133.4 | 235% | 226% | 212% |
| 4% | 4.19% | 3.07% | 1.88% | 968.0 | 132.0 | 228% | 215% | 197% |
| 5% | 4.24% | 3.04% | 1.59% | 969.5 | 130.5 | 219% | 203% | 181% |

The credited rate is averaged over 30 years in each scenario. The 5th percentile is taken
across scenarios.

![Solvency ratio and returns by BTC share](docs/figures/ratio_and_returns.png)

**What the numbers show.**

- With 5% of BTC, the mean financial return rises by 0.22 points. The mean credited rate
  does not rise: it falls slightly, from 3.10% to 3.04%. The profit-sharing rule is
  asymmetric. Good years are capped by the competitor rate and stored in the PPB; bad
  years fall back on the guarantee.
- The downside of the credited rate widens. Its 5th percentile falls from 2.30% to 1.59%.
  The share of years credited at the guaranteed rate rises from 6.1% to 12.7%.
- Own funds fall by 5.6. This is the increase of the time value of options and
  guarantees, from 15.3 to 20.9. The certainty-equivalent BEL is unchanged, at 948.6.
- At 5% with the 49% shock, the gross BTC loss is 27.0 and the net loss is 15.0. Profit
  sharing absorbs about 44% of it. The net loss is 21.3 with the 69% shock and 31.2 with
  the 100% shock.
- The market SCR rises from 53.9 to between 59.7 and 72.1. Because own funds also fall,
  the ratio loses 34 to 71 points.

**Sensitivities at 5% BTC, 69% shock.**

| Case | Mean credited rate | Credited rate, 5th pct | Own funds | Market SCR | Ratio |
|---|---|---|---|---|---|
| Baseline | 3.04% | 1.59% | 130.5 | 64.3 | 203% |
| BTC drift 15% | 3.29% | 2.10% | 130.5 | 64.3 | 203% |
| BTC volatility 80% | 2.96% | 0.90% | 128.1 | 64.1 | 200% |
| Equity-BTC correlation 0.5 | 2.96% | 0.98% | 128.7 | 64.0 | 201% |
| BTC taken from equities | 2.98% | 1.78% | 132.2 | 57.1 | 231% |
| Initial PPB 3% of reserves | 3.16% | 1.74% | 111.6 | 61.2 | 182% |
| Guaranteed rate 1.5% | 3.25% | 2.30% | 114.8 | 71.3 | 161% |
| No BTC (reference) | 3.10% | 2.30% | 136.1 | 53.9 | 252% |

The BTC drift changes real-world results only: BEL and SCR are risk-neutral quantities.
Over five other seeds, the 5% ratio has a standard deviation of 0.7 points.

## Limits and next steps

- **Vasicek is fitted to the curve through $r_0$ and $b$ only.** Its volatility is
  historical, not implied, because public swaption data are scarce. A Hull-White model
  calibrated to swaption volatilities would make the BEL market-consistent.
- **The BTC shock rests on about 11 independent years.** A 0.5% quantile estimated on so
  few years is very uncertain. This is why three shocks are shown rather than one.
- **Jumps are independent of equities.** In March 2020, BTC and equities fell together.
  A Student copula or common jumps would capture this.
- **Bonds are marked to market and sold each year.** There is no amortised cost, no
  capitalisation reserve and no provision for unrealised losses. All gains and losses go
  through profit sharing.
- **BTC is priced in USD.** An unhedged position would also carry a 25% currency charge,
  which is not included here.
- **The SCR is partial.** A full SCR would add the life underwriting module (where lapse
  risk would interact with BTC volatility), the risk margin and deferred taxes. Interest
  rate shocks follow the 2015 text; the Solvency II review changes this sub-module.
- **Qualitative constraints are not modelled.** The prudent person principle (Article 132
  of Directive 2009/138/EC) requires that an insurer can identify, measure and manage the
  risks of its investments. This is a constraint in its own right, outside the formula.

## How to reproduce

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/streamlit run app/streamlit_app.py
```

The notebook needs Jupyter (`pip install jupyter`). It is run from the `notebooks/` folder.
All assumptions are in `src/params.py`. The seed is fixed, so the tables above are
reproduced exactly. `src.data.download()` refreshes the FRED and ECB files. The EIOPA
curve is extracted by hand from the monthly publication (see `data/README.md`).

```
src/params.py        assumptions
src/data.py          loading of public data
src/calibration.py   Vasicek, GBM and Merton calibration
src/scenarios.py     economic scenario generator
src/alm.py           ALM projection, profit sharing, lapses, BEL
src/scr.py           simplified market SCR
src/results.py       result tables
notebooks/           analysis
app/                 Streamlit app
tests/               pytest
```

## License

MIT
