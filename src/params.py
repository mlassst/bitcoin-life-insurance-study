# All assumptions in one place.

SEED = 2026
N_SCENARIOS = 2000
HORIZON_YEARS = 30
STEPS_PER_YEAR = 12  # fine grid for the rate integral; ALM reads annual points

# Calibrated in notebooks/analysis.ipynb (section 2), rounded. Data: see data/README.md.

# Vasicek short rate: dr = a (b - r) dt + sigma dW
# a, sigma: AR(1) on 3-month Euribor 1999-2026. r0, b: fit to the EIOPA EUR curve of 30/11/2026.
VASICEK = {"r0": 0.0307, "a": 0.056, "b": 0.0360, "sigma": 0.0052}

# Equity: GBM on the EURO STOXX 50 1999-2026.
# sigma corrected for monthly averaging; mu = price drift + assumed 3% dividend yield.
DIVIDEND_YIELD = 0.03
EQUITY = {"mu": 0.073, "sigma": 0.196}

# BTC in EUR: Merton jump diffusion, maximum likelihood on monthly returns 2015-2026.
# Jumps: Poisson(lam) per year, log-jump size ~ N(jump_mean, jump_std).
# mu is an assumption, not an estimate: the historical mean (about 66%/year) has a
# standard error near 20% and cannot be extrapolated over 30 years. Baseline: same
# expected return as equities.
BTC = {"mu": 0.073, "sigma": 0.64, "lam": 2.08, "jump_mean": -0.066, "jump_std": 0.102}

# Correlation of shocks (rate changes, equity, BTC), monthly 2015-2026
CORRELATION = [
    [1.00, 0.00, -0.05],
    [0.00, 1.00, 0.15],
    [-0.05, 0.15, 1.00],
]

# --- Fictional insurer, amounts in EUR millions ---
INITIAL_ASSETS = 1100.0   # market value
INITIAL_PM = 1000.0       # mathematical reserves (provisions mathematiques)
INITIAL_PPB = 0.0         # profit-sharing reserve
ALLOCATION = {"bonds": 0.85, "equity": 0.15}  # before BTC
BTC_SHARE = 0.0
BTC_FUNDED_FROM = "bonds"  # the BTC weight is taken from this asset class
BOND_MATURITY = 8          # rolling zero-coupon bond fund, constant maturity

# --- Liabilities: single savings model point ---
TMG = 0.005                # minimum guaranteed rate
PB_SHARE = 0.85            # share of positive financial income given to policyholders
PPB_MIN_RELEASE = 1 / 8    # PPB must be returned within 8 years
COMPETITOR_MATURITY = 10   # competitor rate = zero-coupon yield of this maturity
DEATH_RATE = 0.01
STRUCTURAL_LAPSE = 0.05
EXPENSE_RATE = 0.001       # of reserves, per year

# Dynamic lapse as a function of (served rate - competitor rate),
# mid-range of the ACPR 2013 corridor (QIS ONC, public)
DYNAMIC_LAPSE = {"alpha": -0.05, "beta": -0.01, "gamma": 0.0, "delta": 0.03,
                 "rc_max": 0.30, "rc_min": -0.05}

# --- Simplified SCR market, Delegated Regulation (EU) 2015/35 ---
# Rate shocks read at the 10-year point and applied as a parallel shift.
RATE_SHOCK_UP_REL = 0.42
RATE_SHOCK_UP_MIN = 0.01
RATE_SHOCK_DOWN_REL = 0.31
EQUITY_TYPE1_SHOCK = 0.39      # symmetric adjustment set to 0
EQUITY_TYPE_CORR = 0.75        # type 1 / type 2 within the equity module
RATE_EQUITY_CORR = {"up": 0.0, "down": 0.5}
# BTC shock hypotheses; "var995" is filled from historical data
# var995: 0.5% quantile of overlapping 12-month BTC/EUR returns, 2015-2026
BTC_SHOCKS = {"type2": 0.49, "var995": 0.69, "full": 1.0}
