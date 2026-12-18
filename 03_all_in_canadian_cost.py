"""
03 - True all-in yearly cost of each halal ETF for a Canadian investor
=====================================================================

Study: Halal ETF Study (spec section 5C and section 7, step 5).
Reads: etf_facts.csv, data/raw/*.csv (daily high/low/close),
       01_download_etf_prices_check.csv, 02_risk_profile_and_buckets_results.xlsx

Question
--------
The MER is only part of what a Canadian pays. How much does each fund REALLY
cost per year once purification, withholding tax, currency conversion and the
bid-ask spread are added, and does that change which fund is cheapest?

Cost pieces (all in % of the investment per year), rules fixed before running
-----------------------------------------------------------------------------
  MER                 from etf_facts.csv
  Purification        12-month yield x the fund's purification % of dividends
                      (published rate where found; 5% assumed where not found,
                      flagged in etf_facts.csv)
  US withholding      15% x yield for a US-listed fund held in a TFSA (not
  (TFSA, investor)    recoverable). 0% in an RRSP (treaty). WSHR: 0 here.
  Foreign withholding paid inside the fund, never recoverable:
  (fund level)        10% x yield x share of non-US holdings (estimate), and
                      for WSHR also 15% x yield x its US share (a Canadian fund
                      holding US stocks directly).
  Currency conversion only for US-listed funds. Two cases:
                      - standard: 1.5% to buy + 1.5% to sell (Wealthsimple's fee
                        for US trades from a CAD account) = 3.0% per round trip
                      - low-cost: Norbert's gambit, about 0.2% per round trip
                        (journal fee + two spreads on a ~$10k conversion)
                      spread over the holding period of the fund's goal.
  Bid-ask spread      one full spread per round trip (half to buy, half to sell),
                      spread over the holding period. Estimated from daily high,
                      low and close over the last 12 months with the
                      Abdi-Ranaldo (2017) estimator, and checked against the
                      median spreads SP Funds publishes for its own ETFs.
  Holding period      by goal bucket from step 3: G1 3 years, G2 5 years,
                      G3/G4/G5 10 years.

Version 2 - the changes vs version 1
------------------------------------
1. The spread estimator FAILED its pre-set check: SPUS estimated 0.47% vs 0.02%
   published by SP Funds; correlation with the 5 published spreads only 0.35.
   So it is no longer used for costs (kept in the table, information only).
   Spread used = published median 30-day spread where available (SP Funds),
   otherwise a conservative size-based assumption fixed here: AUM < US$50M ->
   0.30%; Canadian-listed WSHR -> 0.15%; other funds -> 0.10%; gold trusts
   (among the most traded ETFs) -> 0.03%.
2. SPSK fund-level foreign withholding set to 0: sukuk profit is paid by
   offshore SPVs without withholding. The 15% US withholding in a TFSA is kept
   (foreign-source sukuk income likely does not qualify for the US
   "interest-related dividend" exemption) and flagged as uncertain.
Version 1's output is kept as *_v1.

How to run:  python3 03_all_in_canadian_cost.py
Output: printed tables and 03_all_in_canadian_cost_results.xlsx
"""

import math

import numpy as np
import pandas as pd

END_DATE = "2026-12-10"
SPREAD_WINDOW_DAYS = 252

FX_ROUND_TRIP_STANDARD = 3.0       # % (1.5% each way)
FX_ROUND_TRIP_LOW = 0.2            # % (Norbert's gambit, approx.)
TFSA_US_WITHHOLDING = 0.15
FUND_FOREIGN_WITHHOLDING = 0.10
WSHR_US_WITHHOLDING = 0.15

HORIZON_YEARS = {"G1": 3, "G2": 5, "G3": 10, "G4": 10, "G5": 10}

# Median 30-day bid-ask spreads published by SP Funds (Aug 2026), for checking
# the estimator only.
PUBLISHED_SPREAD = {"SPUS": 0.02, "SPSK": 0.05, "SPRE": 0.30, "SPWO": 0.14, "SPTE": 0.38}


def spread_used(t, aum_usd_m):
    """Spread (%) used for costs, and where it comes from (version 2 rule)."""
    if t in PUBLISHED_SPREAD:
        return PUBLISHED_SPREAD[t], "published (SP Funds, Aug 2026)"
    if t in ("GLDM", "IAU", "SGOL"):
        return 0.03, "assumed (very heavily traded gold trust)"
    if aum_usd_m < 50:
        return 0.30, "assumed (AUM < US$50M)"
    if t == "WSHR":
        return 0.15, "assumed (Canadian listing, ~20k units/day)"
    return 0.10, "assumed (AUM >= US$50M)"


NO_FUND_WITHHOLDING = {"SPSK"}     # sukuk SPVs pay profit without withholding


def abdi_ranaldo_spread(ohlc):
    """Abdi & Ranaldo (2017) close-high-low spread estimator, in % of price.
    Estimated month by month (negative months set to 0), then averaged."""
    d = ohlc[["High", "Low", "Close"]].dropna()
    d = d[(d["High"] > 0) & (d["Low"] > 0)]
    c = np.log(d["Close"])
    eta = (np.log(d["High"]) + np.log(d["Low"])) / 2
    prod = (c - eta) * (c - eta.shift(-1))
    monthly = prod.groupby(d.index.to_period("M")).mean() * 4
    s = np.sqrt(monthly.clip(lower=0))
    return 100 * s.mean()


def main():
    facts = pd.read_csv("etf_facts.csv").set_index("ticker")
    check = pd.read_csv("01_download_etf_prices_check.csv").set_index("ticker")
    buckets = pd.read_excel("02_risk_profile_and_buckets_results.xlsx",
                            sheet_name="6_bucket_assignment").set_index("ticker")

    rows = []
    for t in facts.index:
        f = facts.loc[t]
        raw = pd.read_csv(f"data/raw/{t}.csv", index_col=0, parse_dates=True)
        raw.index = pd.to_datetime(raw.index)
        raw = raw.loc[:END_DATE].tail(SPREAD_WINDOW_DAYS)
        spread_estimate = abdi_ranaldo_spread(raw)          # information only (failed check)
        spread, spread_source = spread_used(t, f["aum_usd_m"])

        bucket = buckets.loc[t, "bucket_by_rule"]
        horizon = HORIZON_YEARS[bucket[:2]]
        y = buckets.loc[t, "yield_12m_%"]
        usd_listed = f["listing_currency"] == "USD"

        purification = y * f["purification_pct_of_dividends"] / 100
        tfsa_wht = TFSA_US_WITHHOLDING * y if usd_listed else 0.0
        fund_wht = 0.0 if t in NO_FUND_WITHHOLDING else FUND_FOREIGN_WITHHOLDING * y * f["non_us_share_est"]
        if t == "WSHR":
            fund_wht += WSHR_US_WITHHOLDING * y * (1 - f["non_us_share_est"])
        fx_std = FX_ROUND_TRIP_STANDARD / horizon if usd_listed else 0.0
        fx_low = FX_ROUND_TRIP_LOW / horizon if usd_listed else 0.0
        spread_cost = spread / horizon

        base = f["mer_pct"] + purification + tfsa_wht + fund_wht + spread_cost
        rows.append({
            "ticker": t,
            "bucket": bucket,
            "horizon_years": horizon,
            "yield_12m_%": y,
            "MER_%": f["mer_pct"],
            "purification_%": round(purification, 3),
            "TFSA_US_withholding_%": round(tfsa_wht, 3),
            "fund_foreign_withholding_%": round(fund_wht, 3),
            "spread_used_%": spread,
            "spread_source": spread_source,
            "est_spread_% (info only)": round(spread_estimate, 3),
            "published_spread_%": PUBLISHED_SPREAD.get(t, np.nan),
            "spread_cost_per_year_%": round(spread_cost, 3),
            "FX_standard_per_year_%": round(fx_std, 3),
            "FX_low_cost_per_year_%": round(fx_low, 3),
            "ALL_IN_standard_%": round(base + fx_std, 3),
            "ALL_IN_low_cost_FX_%": round(base + fx_low, 3),
            "ALL_IN_RRSP_low_cost_%": round(base - tfsa_wht + fx_low, 3),
            "all_in_vs_MER_x": round((base + fx_std) / f["mer_pct"], 2),
            "purification_rate_status": f["purification_status"],
        })

    df = pd.DataFrame(rows)
    df["rank_by_MER_in_bucket"] = df.groupby(df["bucket"].str[:2])["MER_%"].rank(method="min")
    df["rank_by_all_in_in_bucket"] = df.groupby(df["bucket"].str[:2])["ALL_IN_standard_%"].rank(method="min")

    check_df = df.dropna(subset=["published_spread_%"])[["ticker", "est_spread_% (info only)", "published_spread_%"]]
    corr = check_df["est_spread_% (info only)"].corr(check_df["published_spread_%"]) if len(check_df) > 2 else np.nan

    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 40)
    cols = ["ticker", "bucket", "horizon_years", "MER_%", "purification_%",
            "TFSA_US_withholding_%", "fund_foreign_withholding_%",
            "spread_cost_per_year_%", "FX_standard_per_year_%",
            "ALL_IN_standard_%", "ALL_IN_low_cost_FX_%", "ALL_IN_RRSP_low_cost_%",
            "all_in_vs_MER_x", "rank_by_MER_in_bucket", "rank_by_all_in_in_bucket"]
    print("\n=== 1. All-in yearly cost for a Canadian (TFSA unless stated) ===")
    print(df.sort_values(["bucket", "ALL_IN_standard_%"])[cols].to_string(index=False))
    print("\n=== 2. Spread estimator check vs SP Funds published medians (estimator NOT used) ===")
    print(check_df.to_string(index=False))
    print(f"correlation estimate vs published: {corr:.2f}")
    changed = df[df["rank_by_MER_in_bucket"] != df["rank_by_all_in_in_bucket"]]
    print("\n=== 3. Funds whose rank inside their bucket changes once all costs count ===")
    print(changed[["ticker", "bucket", "rank_by_MER_in_bucket", "rank_by_all_in_in_bucket"]].to_string(index=False)
          if len(changed) else "none")

    with pd.ExcelWriter("03_all_in_canadian_cost_results.xlsx") as xl:
        df.to_excel(xl, sheet_name="1_all_in_cost", index=False)
        check_df.to_excel(xl, sheet_name="2_spread_check", index=False)
    print("\nSaved: 03_all_in_canadian_cost_results.xlsx")


if __name__ == "__main__":
    main()
