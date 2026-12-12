from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

SOURCES = {
    "fred_btc_usd_daily.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CBBTCUSD",
    "fred_eurusd_daily.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXUSEU",
    "fred_euribor3m_monthly.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=IR3TIB01EZM156N",
    "ecb_eurostoxx50_monthly.csv": "https://data-api.ecb.europa.eu/service/data/"
                                   "FM/M.U2.EUR.DS.EI.DJES50I.HSTA?format=csvdata",
}


def download():
    """Refresh the CSV files. The EIOPA curve is extracted by hand (see data/README.md)."""
    for name, url in SOURCES.items():
        urlretrieve(url, DATA_DIR / name)


def _fred(name):
    df = pd.read_csv(DATA_DIR / name, parse_dates=["observation_date"], index_col="observation_date")
    return pd.to_numeric(df.iloc[:, 0], errors="coerce").dropna()


def btc_eur_monthly():
    # Month-end prices: an average would smooth out exactly the tail we want to measure.
    btc_usd = _fred("fred_btc_usd_daily.csv")
    usd_per_eur = _fred("fred_eurusd_daily.csv")
    btc_eur = (btc_usd / usd_per_eur.reindex(btc_usd.index).ffill()).dropna()
    return btc_eur.resample("ME").last().iloc[:-1]  # drop the incomplete current month


def eurostoxx_monthly():
    """Monthly average of daily closes (price index, dividends excluded)."""
    df = pd.read_csv(DATA_DIR / "ecb_eurostoxx50_monthly.csv")
    s = pd.Series(df["OBS_VALUE"].values, index=pd.PeriodIndex(df["TIME_PERIOD"], freq="M").to_timestamp("M"))
    return s.sort_index()


def euribor3m_monthly():
    return _fred("fred_euribor3m_monthly.csv") / 100


def eiopa_curve():
    return pd.read_csv(DATA_DIR / "eiopa_rfr_eur_20261130.csv", index_col="maturity")["spot"]


def log_returns(prices):
    return np.log(prices).diff().dropna()
