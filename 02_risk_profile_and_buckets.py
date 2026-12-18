"""
02 - Risk profile of every halal ETF, and which goal bucket it belongs to
=========================================================================

Study: Halal ETF Study (spec section 7, step 3). Reads the files from step 01.

Version 2 - the changes vs version 1 (data fixes only, no rule changed)
----------------------------------------------------------------------
1. Bad-print filter. Version 1 found AMEM closing at $53.00 on 2026-08-06
   (one 1,400-share trade) while the fund traded at ~$24.60 the day before and
   after. Fixed rule, applied to every ticker: a day whose move is larger than
   20% AND is undone the next day (the two days together move less than 5%) is
   a bad print: that price is removed. Removed prices are listed in sheet 8.
2. Weekly volatility check. Version 1 found WSHR's Yahoo close unchanged on
   days with real volume and big market moves (e.g. 37.06 from Dec 7 to Dec 10).
   Stale daily quotes push daily volatility and correlations DOWN. Weekly
   returns are much less affected, so each table now also shows volatility
   from weekly (Friday) prices. The bucket rule still uses the daily figure,
   as written in the spec; the weekly one is a check.
3. Flag column in the bucket table for cases the spec's rules do not settle.
Version 1's output is kept as *_v1.

Version 3 - two rule amendments decided after seeing version 2 (logged in the spec)
----------------------------------------------------------------------------------
Version 2 showed two cases the spec's rules did not settle. Decided on 2026-12-11:
  A. The G5 test (correlation with SPUS < 0.30) applies only when volatility is
     8% or more. G5 is for volatile hedges such as gold; a low-volatility,
     low-correlation fund (SPSK) is a G1 Preserve asset.
  B. Equity funds with 8-14% volatility and a yield under 3% (WSHR, AMEI) go to
     G3 Core growth, shown as "G3 (lower-risk)". Before, no rule covered them.
Version 2's output is kept as *_v2.

Question
--------
How risky is each fund really (volatility, worst fall, worst 12 months, how long
it took to recover), which funds are "the same bet", and which goal bucket does
each fund fall into under the rules written in the spec BEFORE seeing the data?

Decisions fixed before running (from the spec)
----------------------------------------------
Currency    Main tables in CAD: the study is about a Canadian investor, and a
            Canadian's real experience of a US fund includes the USD/CAD move.
            A USD version of the common-window table is saved too.
            Correlations and betas are measured in each fund's own currency
            (USD; WSHR converted to USD), because they answer "do these funds
            hold the same thing?", and adding the same FX move to both sides
            would blur that.
End date    2026-12-10, the last COMPLETE trading day. Step 01 ran during the
            session of Dec 11, so that day's price is intraday: dropped.
Windows     COMMON = 2023-12-20 -> end (first day of SPWO, the youngest fund
            with ~3 years). Every fund that existed then is compared on exactly
            the same days. FULL = each fund's own whole history (best estimate
            of worst-case falls). YOUNG = MNZL and the 3 Amana ETFs (< 3 years),
            reported on their own window and flagged.
Young funds Their volatility for the bucket rule = (their vol / reference vol on
            the days both traded) x reference vol on the COMMON window.
            References: MNZL, AMGR, AMEI -> SPUS (US large cap); AMEM -> SPWO
            (ex-US / emerging). This is an estimate, labelled as such.
Bucket rule (spec section 2 + amendments A and B), applied in this order:
            1. correlation with SPUS < 0.30 and vol >= 8%  -> G5 Diversifier
            2. CAD volatility < 8%                         -> G1 Preserve
            3. 8-14% and 12-month yield >= 3%              -> G2 Income
               8-14% and yield < 3%                        -> G3 (lower-risk)
            4. 14-20%                                      -> G3 Core growth
            5. > 20%                                       -> G4 Aggressive
            (The "top-10 weight > 50% -> G4" part needs holdings data from
            step 1; it is applied later, when the fact sheets are done.)
            Then each fund's FULL-history worst fall is checked against its
            bucket's limit: G1 <= 10%, G2 <= 25%, G3 <= 40%.
Returns     Annualized return and Sharpe (risk-free 0%) are shown for
            information only. They are NOT used to rank funds (spec section 4:
            a 3-year Sharpe has a standard error of about +/-0.66).
Benchmarks  SPY, ACWI, BND appear in the tables as measuring sticks only.
            They are not halal and never get a bucket.

How to run (on your computer, from this folder)
-----------------------------------------------
    python3 02_risk_profile_and_buckets.py

Output: printed tables and 02_risk_profile_and_buckets_results.xlsx
"""

import math

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

END_DATE = "2026-12-10"
COMMON_START = "2023-12-20"
TRADING_DAYS = 252

FUNDS = ["WSHR", "MNZL", "SPUS", "HLAL", "SPWO", "UMMA", "SPTE",
         "AMGR", "AMEM", "AMEI", "SPRE", "SPSK", "GLDM", "IAU", "SGOL"]
BENCHMARKS = ["SPY", "ACWI", "BND"]
CAD_LISTED = ["WSHR"]                       # already priced in CAD
FX = "CAD=X"                                # CAD per 1 USD

YOUNG_REFERENCE = {"MNZL": "SPUS", "AMGR": "SPUS", "AMEI": "SPUS", "AMEM": "SPWO"}

DD_LIMIT = {"G1 Preserve": 10, "G2 Income": 25, "G3 Core growth": 40,
            "G3 (lower-risk)": 40}

OUT_XLSX = "02_risk_profile_and_buckets_results.xlsx"


BAD_PRINT_MOVE = 0.20          # a one-day move larger than this...
BAD_PRINT_UNDONE = 0.05        # ...that the next day undoes to within this


# ---------------------------------------------------------------------------
# Bad-print filter
# ---------------------------------------------------------------------------

def remove_bad_prints(px, ticker, log):
    px = px.copy()
    clean = px.dropna()
    r = clean.pct_change()
    for i in range(1, len(clean) - 1):
        today, nxt = r.iloc[i], r.iloc[i + 1]
        if abs(today) > BAD_PRINT_MOVE and abs((1 + today) * (1 + nxt) - 1) < BAD_PRINT_UNDONE:
            d = clean.index[i]
            log.append({"ticker": ticker, "date": d.date(),
                        "removed_price": round(clean.iloc[i], 4),
                        "day_before": round(clean.iloc[i - 1], 4),
                        "day_after": round(clean.iloc[i + 1], 4)})
            px.loc[d] = np.nan
    return px


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------

def load():
    tr = pd.read_csv("data/prices_total_return.csv", index_col=0, parse_dates=True)
    raw = pd.read_csv("data/prices_raw_close.csv", index_col=0, parse_dates=True)
    divs = pd.read_csv("data/dividends.csv", parse_dates=["date"])
    tr, raw = tr.loc[:END_DATE], raw.loc[:END_DATE]
    divs = divs[divs["date"] <= END_DATE]

    removed = []
    for t in FUNDS + BENCHMARKS:
        before = len(removed)
        tr[t] = remove_bad_prints(tr[t], t, removed)
        for row in removed[before:]:                 # same dates out of raw closes
            raw.loc[pd.Timestamp(row["date"]), t] = np.nan

    fx = tr[FX].ffill()                                   # FX trades every weekday
    tickers = FUNDS + BENCHMARKS

    usd, cad = {}, {}
    for t in tickers:
        px = tr[t].dropna()
        f = fx.reindex(px.index).ffill()
        if t in CAD_LISTED:
            cad[t], usd[t] = px, px / f
        else:
            usd[t], cad[t] = px, px * f
    return usd, cad, raw, divs, pd.DataFrame(removed, columns=["ticker", "date", "removed_price", "day_before", "day_after"])


# ---------------------------------------------------------------------------
# Metrics on one price series
# ---------------------------------------------------------------------------

def metrics(px):
    px = px.dropna()
    r = px.pct_change().dropna()
    years = (px.index[-1] - px.index[0]).days / 365.25
    total = px.iloc[-1] / px.iloc[0] - 1
    cagr = (1 + total) ** (1 / years) - 1 if years >= 1 else np.nan
    vol = r.std() * math.sqrt(TRADING_DAYS)
    weekly = px.resample("W-FRI").last().dropna().pct_change().dropna()
    weekly_vol = weekly.std() * math.sqrt(52) if len(weekly) >= 8 else np.nan

    running_peak = px.cummax()
    dd = px / running_peak - 1
    trough = dd.idxmin()
    peak = px.loc[:trough].idxmax()
    after = px.loc[trough:]
    recovered = after[after >= px.loc[peak]]
    rec_date = recovered.index[0] if len(recovered) else None

    worst_12m = (px / px.shift(TRADING_DAYS) - 1).min() if len(px) > TRADING_DAYS else np.nan

    return {
        "start": px.index[0].date(),
        "end": px.index[-1].date(),
        "years": round(years, 2),
        "total_return_%": round(100 * total, 1),
        "annual_return_%": round(100 * cagr, 1) if not np.isnan(cagr) else np.nan,
        "volatility_%": round(100 * vol, 1),
        "weekly_vol_% (check)": round(100 * weekly_vol, 1) if not np.isnan(weekly_vol) else np.nan,
        "max_drawdown_%": round(100 * dd.min(), 1),
        "dd_peak": peak.date(),
        "dd_trough": trough.date(),
        "recovered_on": rec_date.date() if rec_date is not None else "not yet",
        "days_to_recover": (rec_date - peak).days if rec_date is not None else np.nan,
        "worst_12m_%": round(100 * worst_12m, 1) if not np.isnan(worst_12m) else np.nan,
        "sharpe_rf0 (info only)": round(cagr / vol, 2) if not np.isnan(cagr) else np.nan,
    }


def table(series_by_ticker, tickers, start=None):
    rows = []
    for t in tickers:
        px = series_by_ticker[t]
        if start is not None:
            if px.index[0] > pd.Timestamp(start):
                continue                       # fund did not exist yet
            px = px.loc[start:]
        row = {"ticker": t, "type": "benchmark (not halal)" if t in BENCHMARKS else "fund"}
        row.update(metrics(px))
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Correlation / beta (USD daily returns)
# ---------------------------------------------------------------------------

def daily_returns(series_by_ticker, tickers, start=None):
    df = pd.DataFrame({t: series_by_ticker[t] for t in tickers})
    if start is not None:
        df = df.loc[start:]
    return df.pct_change(fill_method=None)     # NaN where a fund did not trade


def beta(r, x, y="SPY"):
    pair = r[[x, y]].dropna()
    return pair[x].cov(pair[y]) / pair[y].var()


# ---------------------------------------------------------------------------
# Trailing 12-month yield at END_DATE (local currency)
# ---------------------------------------------------------------------------

def yield_12m(t, raw, divs):
    end = pd.Timestamp(END_DATE)
    d = divs[(divs["ticker"] == t) & (divs["date"] > end - pd.Timedelta(days=365))]
    last_raw = raw[t].dropna().iloc[-1]
    return 100 * d["amount"].sum() / last_raw


# ---------------------------------------------------------------------------
# Data quality: unchanged prices on days the market clearly moved
# ---------------------------------------------------------------------------

def stale_days(usd, cad, tickers, start):
    spus = usd["SPUS"].pct_change()
    rows = []
    for t in tickers:
        # Test each fund in its OWN listing currency: converting WSHR to USD
        # would add the FX move and hide a stale quote.
        px = cad[t] if t in CAD_LISTED else usd[t]
        px = px.loc[start:].dropna()
        r = px.pct_change().dropna()
        flat = r[r == 0].index
        market_moved = spus.reindex(flat).abs() > 0.01
        rows.append({"ticker": t, "days_in_window": len(r),
                     "flat_days": len(flat),
                     "flat_while_SPUS_moved_over_1%": int(market_moved.sum())})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    usd, cad, raw, divs, removed = load()
    everyone = FUNDS + BENCHMARKS
    young = list(YOUNG_REFERENCE)

    # ---- 1. Common window (CAD, and USD copy) ----
    common_cad = table(cad, everyone, COMMON_START)
    common_usd = table(usd, everyone, COMMON_START)

    # ---- 2. Full history (CAD) ----
    full_cad = table(cad, everyone)

    # ---- 3. Correlations (USD) on the common window ----
    r_common = daily_returns(usd, everyone, COMMON_START)
    in_common = [t for t in everyone if usd[t].index[0] <= pd.Timestamp(COMMON_START)]
    corr = r_common[in_common].corr().round(2)

    same_bet = []
    funds_in_common = [t for t in in_common if t in FUNDS]
    for i, a in enumerate(funds_in_common):
        for b in funds_in_common[i + 1:]:
            if corr.loc[a, b] > 0.95:
                same_bet.append({"fund_a": a, "fund_b": b, "daily_correlation": corr.loc[a, b]})
    same_bet = pd.DataFrame(same_bet, columns=["fund_a", "fund_b", "daily_correlation"])

    # ---- 4. Young funds ----
    common_vol = common_cad.set_index("ticker")["volatility_%"]
    common_wvol = common_cad.set_index("ticker")["weekly_vol_% (check)"]
    young_rows = []
    for t, ref in YOUNG_REFERENCE.items():
        own = metrics(cad[t])
        both = pd.DataFrame({"f": usd[t], "r": usd[ref]}).dropna().pct_change().dropna()
        ratio = both["f"].std() / both["r"].std()
        young_rows.append({
            "ticker": t, "reference": ref,
            "own_start": own["start"], "own_years": own["years"],
            "own_total_return_%": own["total_return_%"],
            "own_volatility_%": own["volatility_%"],
            "own_max_drawdown_%": own["max_drawdown_%"],
            "corr_with_reference": round(both["f"].corr(both["r"]), 2),
            "vol_ratio_vs_reference": round(ratio, 2),
            "reference_common_vol_%": common_vol[ref],
            "estimated_vol_%": round(ratio * common_vol[ref], 1),
        })
    young_df = pd.DataFrame(young_rows)

    # ---- 5. Bucket assignment ----
    full_dd = full_cad.set_index("ticker")["max_drawdown_%"]
    est_vol = young_df.set_index("ticker")["estimated_vol_%"]
    r_full = daily_returns(usd, everyone)          # for young funds' correlations
    bucket_rows = []
    for t in FUNDS:
        if t in young:
            vol, vol_source = est_vol[t], "estimate (young fund)"
            wvol = full_cad.set_index("ticker").loc[t, "weekly_vol_% (check)"]
            c_spus = r_full[[t, "SPUS"]].dropna().corr().iloc[0, 1]
            b_spy = beta(r_full, t)
        else:
            vol, vol_source = common_vol[t], "common window"
            wvol = common_wvol[t]
            c_spus = corr.loc[t, "SPUS"]
            b_spy = beta(r_common, t)
        y = yield_12m(t, raw, divs)

        if t != "SPUS" and c_spus < 0.30 and vol >= 8:          # amendment A
            bucket = "G5 Diversifier"
        elif vol < 8:
            bucket = "G1 Preserve"
        elif vol < 14:
            bucket = "G2 Income" if y >= 3 else "G3 (lower-risk)"  # amendment B
        elif vol <= 20:
            bucket = "G3 Core growth"
        else:
            bucket = "G4 Aggressive"

        limit = DD_LIMIT.get(bucket)
        dd = full_dd[t]
        if limit is None:
            dd_check = "no limit for this bucket"
        else:
            dd_check = "passes" if abs(dd) <= limit else f"FAILS (limit {limit}%)"

        flags = []
        if bucket == "G1 Preserve" and c_spus < 0.30:
            flags.append("low correlation too: G1 by amendment A")
        if bucket == "G3 (lower-risk)":
            flags.append("8-14% vol, yield < 3%: G3 by amendment B")
        if not np.isnan(wvol) and abs(wvol - vol) > 3:
            flags.append(f"daily vs weekly vol differ by {abs(wvol - vol):.1f} pts: check for stale quotes")
        if t in young:
            flags.append("young fund: estimate only")
        if bucket == "G3 (lower-risk)" and y == 0 and t in young:
            flags.append("no distribution paid yet: yield test not meaningful, could be G2 later")

        bucket_rows.append({
            "ticker": t,
            "volatility_CAD_%": vol,
            "weekly_vol_CAD_% (check)": wvol,
            "vol_source": vol_source,
            "yield_12m_%": round(y, 2),
            "corr_with_SPUS": round(c_spus, 2),
            "beta_vs_SPY": round(b_spy, 2),
            "full_history_max_dd_%": dd,
            "bucket_by_rule": bucket,
            "drawdown_check": dd_check,
            "history_years": full_cad.set_index("ticker").loc[t, "years"],
            "flags": "; ".join(flags),
        })
    buckets = pd.DataFrame(bucket_rows)

    # ---- 6. Data quality ----
    quality = stale_days(usd, cad, FUNDS, COMMON_START)

    # ---- Print everything ----
    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 40)
    pd.set_option("display.max_rows", 100)
    show = ["ticker", "type", "years", "total_return_%", "annual_return_%",
            "volatility_%", "weekly_vol_% (check)", "max_drawdown_%", "dd_trough", "recovered_on",
            "worst_12m_%", "sharpe_rf0 (info only)"]

    print(f"\n=== 1. Common window {COMMON_START} -> {END_DATE}, in CAD ===")
    print(common_cad[show].to_string(index=False))
    print(f"\n=== 1b. Same window, in USD ===")
    print(common_usd[show].to_string(index=False))
    print(f"\n=== 2. Full history of each fund, in CAD ===")
    print(full_cad[["ticker", "type", "start"] + show[2:]].to_string(index=False))
    print("\n=== 3. Young funds (< 3 years), in CAD ===")
    print(young_df.to_string(index=False))
    print(f"\n=== 4. Daily correlations, USD, common window ===")
    print(corr.to_string())
    print("\n=== 5. 'Same bet' pairs (correlation > 0.95) ===")
    print(same_bet.to_string(index=False) if len(same_bet) else "none")
    print("\n=== 6. Bucket assignment (spec rules + amendments A and B) ===")
    print(buckets.to_string(index=False))
    print("\n=== 7. Data quality: unchanged price on days SPUS moved > 1% ===")
    print(quality.to_string(index=False))
    print("\n=== 8. Bad prints removed ===")
    print(removed.to_string(index=False) if len(removed) else "none")

    with pd.ExcelWriter(OUT_XLSX) as xl:
        common_cad.to_excel(xl, sheet_name="1_common_window_CAD", index=False)
        common_usd.to_excel(xl, sheet_name="1b_common_window_USD", index=False)
        full_cad.to_excel(xl, sheet_name="2_full_history_CAD", index=False)
        young_df.to_excel(xl, sheet_name="3_young_funds", index=False)
        corr.to_excel(xl, sheet_name="4_correlations_USD")
        same_bet.to_excel(xl, sheet_name="5_same_bet_pairs", index=False)
        buckets.to_excel(xl, sheet_name="6_bucket_assignment", index=False)
        quality.to_excel(xl, sheet_name="7_data_quality", index=False)
        removed.to_excel(xl, sheet_name="8_bad_prints_removed", index=False)
    print(f"\nSaved: {OUT_XLSX}")


if __name__ == "__main__":
    main()
