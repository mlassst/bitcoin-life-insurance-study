# Data

All series are public. Files are stored as downloaded; `src/data.py` reads them.
`src.data.download()` refreshes the first four.

| File | Series | Source |
|---|---|---|
| `fred_btc_usd_daily.csv` | Coinbase Bitcoin price in USD (CBBTCUSD), daily | FRED, Federal Reserve Bank of St. Louis |
| `fred_eurusd_daily.csv` | USD per EUR (DEXUSEU), daily | FRED, Board of Governors of the Federal Reserve System |
| `fred_euribor3m_monthly.csv` | 3-month interbank rate, euro area (IR3TIB01EZM156N), monthly | FRED, OECD Main Economic Indicators |
| `ecb_eurostoxx50_monthly.csv` | EURO STOXX 50 price index, monthly average of daily closes (FM.M.U2.EUR.DS.EI.DJES50I.HSTA) | ECB Data Portal |
| `eiopa_rfr_eur_20261130.csv` | EUR risk-free spot curve without volatility adjustment, 30/11/2026 | EIOPA, monthly RFR publication |

The EIOPA curve was extracted from sheet `RFR_spot_no_VA`, column `Euro`, of
`EIOPA_RFR_20261130_Term_Structures.xlsx` (zip from the EIOPA "Risk-free interest
rate term structures" page). Data retrieved on 12 December 2026.
