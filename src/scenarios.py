import numpy as np


def correlated_normals(rng, corr, n_scen, n_steps):
    chol = np.linalg.cholesky(np.asarray(corr))
    z = rng.standard_normal((n_scen, n_steps, len(corr)))
    return z @ chol.T


def vasicek_paths(z, r0, a, b, sigma, dt):
    # Exact transition of the Ornstein-Uhlenbeck process: no discretisation bias.
    decay = np.exp(-a * dt)
    std = sigma * np.sqrt((1 - decay**2) / (2 * a))
    n_scen, n_steps = z.shape
    r = np.empty((n_scen, n_steps + 1))
    r[:, 0] = r0
    for t in range(n_steps):
        r[:, t + 1] = r[:, t] * decay + b * (1 - decay) + std * z[:, t]
    return r


def vasicek_zcb(r, tau, a, b, sigma):
    """Price at time t of a zero-coupon bond maturing at t + tau, given r(t)."""
    B = (1 - np.exp(-a * tau)) / a
    log_A = (b - sigma**2 / (2 * a**2)) * (B - tau) - sigma**2 * B**2 / (4 * a)
    return np.exp(log_A - B * r)


def deflator(r, dt):
    # Left-point rule, consistent with the risk-neutral asset drifts below.
    integral = np.cumsum(r[:, :-1] * dt, axis=1)
    return np.hstack([np.ones((r.shape[0], 1)), np.exp(-integral)])


def gbm_log_returns(z, drift, sigma, dt):
    """drift is the annual expected return: a scalar (real world) or rate paths (risk neutral)."""
    return (drift - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z


def merton_log_returns(rng, z, drift, sigma, lam, jump_mean, jump_std, dt):
    # The -lam*kappa term compensates the jumps so that E[S_{t+dt}/S_t] = exp(drift*dt).
    kappa = np.exp(jump_mean + 0.5 * jump_std**2) - 1
    n_jumps = rng.poisson(lam * dt, size=z.shape)
    jumps = n_jumps * jump_mean + np.sqrt(n_jumps) * jump_std * rng.standard_normal(z.shape)
    return (drift - 0.5 * sigma**2 - lam * kappa) * dt + sigma * np.sqrt(dt) * z + jumps


def prices_from_log_returns(log_ret):
    return np.hstack([np.ones((log_ret.shape[0], 1)), np.exp(np.cumsum(log_ret, axis=1))])


def generate(params, risk_neutral, n_scen=None, seed=None):
    """Simulate rate, equity and BTC paths on a monthly grid, indices start at 1."""
    rng = np.random.default_rng(params.SEED if seed is None else seed)
    n_scen = n_scen or params.N_SCENARIOS
    dt = 1 / params.STEPS_PER_YEAR
    n_steps = params.HORIZON_YEARS * params.STEPS_PER_YEAR

    z = correlated_normals(rng, params.CORRELATION, n_scen, n_steps)
    r = vasicek_paths(z[:, :, 0], dt=dt, **params.VASICEK)

    eq, btc = params.EQUITY, params.BTC
    eq_drift = r[:, :-1] if risk_neutral else eq["mu"]
    btc_drift = r[:, :-1] if risk_neutral else btc["mu"]
    eq_ret = gbm_log_returns(z[:, :, 1], eq_drift, eq["sigma"], dt)
    btc_ret = merton_log_returns(
        rng, z[:, :, 2], btc_drift, btc["sigma"], btc["lam"], btc["jump_mean"], btc["jump_std"], dt
    )
    return {
        "rate": r,
        "deflator": deflator(r, dt),
        "equity": prices_from_log_returns(eq_ret),
        "btc": prices_from_log_returns(btc_ret),
    }


def annual(paths, steps_per_year):
    return {name: x[:, ::steps_per_year] for name, x in paths.items()}
