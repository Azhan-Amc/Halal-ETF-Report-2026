"""
10 - Download each fund's sector weights and profile from Yahoo, plus two
     conventional sector ETFs used as measuring sticks
=========================================================================

Halal ETF Study, deep-dive data.

What it saves
-------------
  data/profiles/<TICKER>.json      everything Yahoo's fund profile gives:
                                   sector weights, asset classes, top holdings,
                                   equity statistics (P/E, P/B...), overview
  data/sector_weights.csv          one row per (fund, sector, weight)
  data/raw/XLK.csv, data/raw/XLF.csv  daily prices of the US technology and
                                   financials sector ETFs (NOT halal; used only
                                   to explain why halal funds differ from the
                                   market: more technology, no banks)
  data/sector_benchmarks_total_return.csv  their total-return prices

How to run (on your computer, from this folder):
    python3 10_download_fund_profiles_yahoo.py
"""

import json
import os
import time

import pandas as pd

FUNDS = ["WSHR.NE", "MNZL", "SPUS", "HLAL", "SPWO", "UMMA", "SPTE", "AMGR", "AMEM", "AMEI",
         "SPRE", "SPSK", "GLDM", "IAU", "SGOL", "SPY", "ACWI"]
SECTOR_BENCHMARKS = ["XLK", "XLF"]
OUT = os.path.join("data", "profiles")


def to_jsonable(x):
    if isinstance(x, pd.DataFrame):
        return x.reset_index().to_dict(orient="records")
    if isinstance(x, pd.Series):
        return x.to_dict()
    return x


def main():
    import yfinance as yf
    os.makedirs(OUT, exist_ok=True)
    sector_rows = []
    for sym in FUNDS:
        t = sym.split(".")[0]
        print(f"{t:5s}", end=" ")
        prof = {}
        try:
            fd = yf.Ticker(sym).funds_data
            for name in ["description", "fund_overview", "fund_operations", "asset_classes",
                         "top_holdings", "equity_holdings", "bond_holdings", "bond_ratings",
                         "sector_weightings"]:
                try:
                    prof[name] = to_jsonable(getattr(fd, name))
                except Exception as e:                 # a field may not exist for this fund
                    prof[name] = f"not available ({type(e).__name__})"
        except Exception as e:
            prof["error"] = str(e)
        with open(os.path.join(OUT, f"{t}.json"), "w") as f:
            json.dump(prof, f, indent=1, default=str)
        sw = prof.get("sector_weightings")
        if isinstance(sw, dict):
            for sector, w in sw.items():
                sector_rows.append({"ticker": t, "sector": sector, "weight": w})
            print(f"sectors: {len(sw)}")
        else:
            print("no sector weights")
        time.sleep(1)

    pd.DataFrame(sector_rows).to_csv(os.path.join("data", "sector_weights.csv"), index=False)

    closes = {}
    for t in SECTOR_BENCHMARKS:
        h = yf.Ticker(t).history(period="max", auto_adjust=False, actions=True)
        h.index = pd.to_datetime(h.index).tz_localize(None).normalize()
        h.to_csv(os.path.join("data", "raw", f"{t}.csv"), index_label="date")
        closes[t] = h["Adj Close"] if "Adj Close" in h else h["Close"]
        print(f"{t}: {h.index[0].date()} -> {h.index[-1].date()}")
    pd.DataFrame(closes).to_csv(os.path.join("data", "sector_benchmarks_total_return.csv"), index_label="date")
    print("Saved: data/profiles/, data/sector_weights.csv, data/sector_benchmarks_total_return.csv")


if __name__ == "__main__":
    main()
