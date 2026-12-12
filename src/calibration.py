import numpy as np
from scipy import optimize, stats


def calibrate_vasicek(rates, dt):
    """Fit (a, b, sigma) on a short-rate series observed every dt years.

    The exact discretisation is an AR(1): r_{t+1} = c + phi r_t + eps,
    with phi = exp(-a dt), c = b (1 - phi), Var(eps) = sigma^2 (1 - phi^2) / (2a).
    """
    rates = np.asarray(rates)
    x, y = rates[:-1], rates[1:]
    phi, c = np.polyfit(x, y, 1)
    if not 0 < phi < 1:
        raise ValueError(f"AR(1) coefficient {phi:.4f} gives no mean reversion")
    resid = y - (c + phi * x)
    a = -np.log(phi) / dt
    b = c / (1 - phi)
    sigma = np.std(resid, ddof=2) * np.sqrt(2 * a / (1 - phi**2))
    return {"a": a, "b": b, "sigma": sigma}


def calibrate_gbm(log_returns, dt):
    sigma = np.std(log_returns, ddof=1) / np.sqrt(dt)
    mu = np.mean(log_returns) / dt + 0.5 * sigma**2
    return {"mu": mu, "sigma": sigma}


def merton_neg_loglik(theta, x, dt, max_jumps=10):
    # Density of one period: Poisson mixture of Gaussians, truncated at max_jumps.
    mu, sigma, lam, jump_mean, jump_std = theta
    kappa = np.exp(jump_mean + 0.5 * jump_std**2) - 1
    drift = (mu - 0.5 * sigma**2 - lam * kappa) * dt
    density = np.zeros_like(x)
    for k in range(max_jumps + 1):
        weight = stats.poisson.pmf(k, lam * dt)
        std = np.sqrt(sigma**2 * dt + k * jump_std**2)
        density += weight * stats.norm.pdf(x, drift + k * jump_mean, std)
    return -np.sum(np.log(density + 1e-300))


def calibrate_merton(log_returns, dt):
    x = np.asarray(log_returns)
    start = [np.mean(x) / dt, 0.5 * np.std(x) / np.sqrt(dt), 1.0, -0.1, 0.2]
    bounds = [(-1, 2), (0.05, 2), (0.01, 10), (-1, 1), (0.01, 1)]
    res = optimize.minimize(merton_neg_loglik, start, args=(x, dt), bounds=bounds, method="L-BFGS-B")
    names = ["mu", "sigma", "lam", "jump_mean", "jump_std"]
    return dict(zip(names, res.x))


def correlation_matrix(*series):
    """Pearson correlation of aligned shock series, e.g. rate residuals and log returns."""
    return np.corrcoef(np.vstack(series))


def fit_vasicek_to_curve(curve, a, sigma, maturities=range(1, 31)):
    """Choose (r0, b) so that Vasicek zero-coupon yields match a spot curve (annual compounding)."""
    from src.scenarios import vasicek_zcb

    tau = np.array(list(maturities), dtype=float)
    target = np.log1p(curve.loc[list(maturities)].values)  # continuous rates

    def error(x):
        model = -np.log(vasicek_zcb(x[0], tau, a, x[1], sigma)) / tau
        return model - target

    res = optimize.least_squares(error, x0=[target[0], target[-1]])
    return {"r0": res.x[0], "b": res.x[1], "max_error": np.max(np.abs(error(res.x)))}


def sigma_from_averaged_prices(sigma_avg):
    # For a Brownian motion, differences of consecutive period averages have
    # variance (2/3) sigma^2 dt, so a volatility estimated on averages is too low.
    return sigma_avg * np.sqrt(1.5)
