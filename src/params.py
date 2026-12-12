# All assumptions in one place. Values marked "placeholder" are replaced
# by calibration on public data in the notebook (step 4).

SEED = 2026
N_SCENARIOS = 2000
HORIZON_YEARS = 30
STEPS_PER_YEAR = 12  # fine grid for the rate integral; ALM reads annual points

# Vasicek short rate: dr = a (b - r) dt + sigma dW   (placeholder)
VASICEK = {"r0": 0.025, "a": 0.15, "b": 0.025, "sigma": 0.009}

# Equity index, geometric Brownian motion (placeholder)
EQUITY = {"mu": 0.06, "sigma": 0.18}

# BTC, Merton jump diffusion (placeholder)
# Jumps: Poisson(lam) per year, log-jump size ~ N(jump_mean, jump_std)
BTC = {"mu": 0.20, "sigma": 0.55, "lam": 1.0, "jump_mean": -0.20, "jump_std": 0.25}

# Correlation of Brownian shocks, order: rate, equity, btc (placeholder)
CORRELATION = [
    [1.00, 0.10, 0.05],
    [0.10, 1.00, 0.30],
    [0.05, 0.30, 1.00],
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
DYNAMIC_LAPSE = {"alpha": -0.05, "beta": -0.01, "gamma": 0.01, "delta": 0.03,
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
BTC_SHOCKS = {"type2": 0.49, "var995": 0.80, "full": 1.0}
