"""
01 - Download daily prices and distributions for every halal ETF in the study
=============================================================================

Study: Halal ETF Study - which halal ETF fits each Muslim investor goal
(spec: "Halal ETF Study - Research Spec", section 7, step 2).

What it does
------------
For every fund and benchmark below it downloads the FULL daily history from
Yahoo Finance and saves:

  data/raw/<TICKER>.csv            everything Yahoo gives for that ticker
  data/prices_total_return.csv     one column per ticker, dividend-adjusted close
                                   (= total return, what an investor really earned)
  data/prices_raw_close.csv        one column per ticker, unadjusted close
                                   (needed later to compute dividend yield)
  data/volume.csv                  daily shares traded
  data/dividends.csv               every distribution: date, ticker, amount per share
  01_download_etf_prices_check.csv one row per ticker: first/last date, years of
                                   history, gaps, trailing 12-month yield, currency

Nothing is calculated or ranked here: this step only gets clean data.
Step 3 (risk profile) reads these files.

Funds vs benchmarks
-------------------
  FUNDS       the halal ETFs we study (candidates for the goal buckets)
  BENCHMARKS  measuring sticks ONLY - not halal, never candidates:
              SPY (US stocks), ACWI (world stocks), BND (bonds),
              CAD=X (how many CAD for 1 USD)

How to run (on your computer, from this folder)
-----------------------------------------------
    pip install yfinance pandas          (only once)
    python3 01_download_etf_prices.py

Then send me the zip of the data folder + 01_download_etf_prices_check.csv.
"""

import os
import sys
import time

import pandas as pd

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

# ticker -> (first bucket guess from the spec, short description)
FUNDS = {
    "WSHR": ("G3", "Wealthsimple Shariah World Equity (Cboe Canada, CAD)"),
    "MNZL": ("G3", "Manzil Russell Halal USA Broad Market"),
    "SPUS": ("G3", "SP Funds S&P 500 Sharia Industry Exclusions"),
    "HLAL": ("G3", "Wahed FTSE USA Shariah"),
    "SPWO": ("G3", "SP Funds S&P World (ex-US + EM)"),
    "UMMA": ("G3-G4", "Wahed Dow Jones Islamic World"),
    "SPTE": ("G4", "SP Funds S&P Global Technology"),
    "AMGR": ("G4", "Amana Growth ETF (active)"),
    "AMEM": ("G4", "Amana Developing World ETF (active)"),
    "AMEI": ("G2", "Amana Equity Income ETF (active)"),
    "SPRE": ("G2", "SP Funds S&P Global REIT Sharia"),
    "SPSK": ("G1-G2", "SP Funds Dow Jones Global Sukuk"),
    "GLDM": ("G5", "SPDR Gold MiniShares (physical gold)"),
    "IAU":  ("G5", "iShares Gold Trust (physical gold)"),
    "SGOL": ("G5", "abrdn Physical Gold Shares"),
}

BENCHMARKS = {
    "SPY":   ("benchmark", "S&P 500 - US stock market"),
    "ACWI":  ("benchmark", "MSCI ACWI - world stock market"),
    "BND":   ("benchmark", "US total bond market (interest-based, comparison only)"),
    "CAD=X": ("fx", "USD/CAD exchange rate"),
}

# Some tickers are listed under a different symbol on Yahoo.
# The script tries each symbol in order and keeps the first one that returns data.
YAHOO_SYMBOLS = {
    "WSHR": ["WSHR.NE", "WSHR.TO"],   # Cboe Canada (ex-NEO) uses .NE on Yahoo
}

DATA_DIR = "data"
RAW_DIR = os.path.join(DATA_DIR, "raw")
CHECK_FILE = "01_download_etf_prices_check.csv"
PAUSE_SECONDS = 1.0                  # be gentle with Yahoo between tickers


# ---------------------------------------------------------------------------
# Download one ticker
# ---------------------------------------------------------------------------

def download_one(yf, ticker):
    """Return (history DataFrame indexed by date, Yahoo symbol used, currency)
    or (None, None, None) if nothing worked."""
    for symbol in YAHOO_SYMBOLS.get(ticker, [ticker]):
        try:
            t = yf.Ticker(symbol)
            hist = t.history(period="max", auto_adjust=False, actions=True)
        except Exception as e:                       # network error, bad symbol...
            print(f"    {symbol}: error {e}")
            continue
        if hist is None or hist.empty or "Close" not in hist.columns:
            print(f"    {symbol}: no data")
            continue

        # Older/newer yfinance versions do not always return "Adj Close"
        # with auto_adjust=False. If missing, get it with a second call.
        if "Adj Close" not in hist.columns:
            adj = t.history(period="max", auto_adjust=True, actions=False)
            hist["Adj Close"] = adj["Close"].reindex(hist.index)

        # Dates only (no time zone), so Canadian and US listings line up
        hist.index = pd.to_datetime(hist.index).tz_localize(None).normalize()
        hist = hist[~hist.index.duplicated(keep="last")].sort_index()

        try:
            currency = t.fast_info.get("currency", "")
        except Exception:
            currency = ""
        return hist, symbol, currency
    return None, None, None


# ---------------------------------------------------------------------------
# Data check for one ticker
# ---------------------------------------------------------------------------

def check_row(ticker, role, description, hist, symbol, currency):
    if hist is None:
        return {"ticker": ticker, "role": role, "description": description,
                "status": "FAILED - no data"}

    px = hist["Adj Close"].dropna()
    first, last = px.index[0], px.index[-1]
    years = (last - first).days / 365.25

    # Gaps: business days (Mon-Fri) with no price inside the fund's own history.
    # Exchange holidays explain ~9-10 per year; many more = a data problem.
    bdays = pd.bdate_range(first, last)
    gaps = len(bdays.difference(px.index))

    # Days where the price did not move at all (sign of a stale/illiquid quote)
    flat_days = int((px.pct_change().dropna() == 0).sum())

    # Trailing 12-month distribution yield = dividends paid in the last
    # 365 days / latest unadjusted close
    divs = hist.get("Dividends", pd.Series(dtype=float))
    divs_12m = divs[divs.index > last - pd.Timedelta(days=365)].sum()
    raw_last = hist["Close"].dropna().iloc[-1]
    yield_12m = divs_12m / raw_last if raw_last else float("nan")

    return {
        "ticker": ticker,
        "role": role,
        "description": description,
        "status": "ok",
        "yahoo_symbol": symbol,
        "currency": currency,
        "first_date": first.date(),
        "last_date": last.date(),
        "years_of_history": round(years, 2),
        "trading_days": len(px),
        "missing_weekdays": gaps,
        "missing_per_year": round(gaps / years, 1) if years > 0 else None,
        "flat_days": flat_days,
        "last_close": round(raw_last, 4),
        "dividends_12m": round(divs_12m, 4),
        "yield_12m_pct": round(100 * yield_12m, 2),
        "under_3_years": years < 3,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    try:
        import yfinance as yf
    except ImportError:
        sys.exit("yfinance is not installed. Run:  pip install yfinance pandas")

    os.makedirs(RAW_DIR, exist_ok=True)

    everything = {**FUNDS, **BENCHMARKS}
    histories, checks = {}, []

    for i, (ticker, (role, description)) in enumerate(everything.items(), 1):
        print(f"[{i}/{len(everything)}] {ticker:6s} {description}")
        hist, symbol, currency = download_one(yf, ticker)
        if hist is not None:
            safe_name = ticker.replace("=", "_")        # CAD=X -> CAD_X.csv
            hist.to_csv(os.path.join(RAW_DIR, f"{safe_name}.csv"),
                        index_label="date")
            histories[ticker] = hist
            print(f"    ok: {symbol}  {hist.index[0].date()} -> "
                  f"{hist.index[-1].date()}  ({len(hist)} rows)")
        checks.append(check_row(ticker, role, description, hist, symbol, currency))
        time.sleep(PAUSE_SECONDS)

    if not histories:
        sys.exit("Nothing downloaded. Check your internet connection and rerun.")

    # Wide tables: one column per ticker, one row per date (union of all dates).
    # Empty cells = that ticker did not trade/exist that day. Nothing is filled in:
    # later steps decide how to align (e.g. common window only).
    def wide(column):
        return pd.DataFrame({t: h[column] for t, h in histories.items()
                             if column in h.columns}).sort_index()

    wide("Adj Close").to_csv(os.path.join(DATA_DIR, "prices_total_return.csv"),
                             index_label="date")
    wide("Close").to_csv(os.path.join(DATA_DIR, "prices_raw_close.csv"),
                         index_label="date")
    wide("Volume").to_csv(os.path.join(DATA_DIR, "volume.csv"), index_label="date")

    div_rows = []
    for t, h in histories.items():
        if "Dividends" in h.columns:
            d = h["Dividends"]
            for date, amount in d[d > 0].items():
                div_rows.append({"date": date.date(), "ticker": t, "amount": amount})
    pd.DataFrame(div_rows, columns=["date", "ticker", "amount"]).to_csv(
        os.path.join(DATA_DIR, "dividends.csv"), index=False)

    check = pd.DataFrame(checks)
    check.to_csv(CHECK_FILE, index=False)

    # ---- Print the check table in full ----
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    cols = ["ticker", "status", "yahoo_symbol", "currency", "first_date",
            "last_date", "years_of_history", "missing_per_year", "flat_days",
            "yield_12m_pct", "under_3_years"]
    print("\n=== Data check ===")
    print(check[[c for c in cols if c in check.columns]].to_string(index=False))

    failed = check.loc[check["status"] != "ok", "ticker"].tolist()
    print(f"\nDownloaded {len(histories)}/{len(everything)} tickers.")
    if failed:
        print("FAILED:", ", ".join(failed), "-> rerun later, or tell me the error.")
    print(f"Saved: {DATA_DIR}/ and {CHECK_FILE}")


if __name__ == "__main__":
    main()
