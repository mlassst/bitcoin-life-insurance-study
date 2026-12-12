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
