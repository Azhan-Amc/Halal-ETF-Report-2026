"""
13 - League tables: every halal ETF ranked on size, trading volume,
     volatility, growth (CAGR), Sharpe ratio and age
=====================================================================

Halal ETF Study. Reads the files from steps 01-04 and etf_facts.csv.

Rules fixed before running
--------------------------
Size        assets under management (US$ millions) from etf_facts.csv.
            WSHR converted from CAD. Rank 1 = largest.
Volume      median daily DOLLAR volume over the last 252 trading days to
            2026-12-10 = shares traded x unadjusted close (US$; WSHR converted).
            Dollar volume, not share count, so a $25 share and a $90 share
            compare fairly. Rank 1 = most traded.
Volatility  annual volatility in CAD over the common window 20 Dec 2023 -
            10 Dec 2026 (step 02); young funds use their estimate (flagged).
            Rank 1 = calmest.
CAGR        compound annual growth in CAD over the SAME common window, so every
            fund is measured over the same three years. Since-launch CAGR shown
            for information. Funds under 3 years: not ranked.
            Rank 1 = highest.
Sharpe      CAGR / volatility (risk-free 0%: a halal investor's cash earns
            nothing), common window. With its 95% range from Lo (2002):
            SE = sqrt((1 + SR^2/2) / T). Funds whose ranges overlap the leader's
            cannot be told apart from it; the table says how many.
            Rank 1 = highest.
Age         years since the first trading day. Rank 1 = oldest.
Gold        GLDM, IAU and SGOL are ranked like the others; they hold the same gold.

How to run:  python3 13_rankings.py
Output: printed tables and 13_rankings_results.xlsx
"""

import math

import numpy as np
import pandas as pd

END_DATE = "2026-12-10"
FUNDS = ["SPUS", "HLAL", "MNZL", "WSHR", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK",
         "AMGR", "AMEI", "AMEM", "GLDM", "IAU", "SGOL"]


def main():
    facts = pd.read_csv("etf_facts.csv").set_index("ticker")
    full = pd.read_excel("02_risk_profile_and_buckets_results.xlsx", sheet_name="2_full_history_CAD").set_index("ticker")
    common = pd.read_excel("02_risk_profile_and_buckets_results.xlsx", sheet_name="1_common_window_CAD").set_index("ticker")
    young = pd.read_excel("02_risk_profile_and_buckets_results.xlsx", sheet_name="3_young_funds").set_index("ticker")
    raw = pd.read_csv("data/prices_raw_close.csv", index_col=0, parse_dates=True).loc[:END_DATE]
    vol = pd.read_csv("data/volume.csv", index_col=0, parse_dates=True).loc[:END_DATE]
    fx = raw["CAD=X"].ffill()

    rows = []
    for t in FUNDS:
        dollar = (raw[t] * vol[t]).dropna()
        if t == "WSHR":
            dollar = dollar / fx.reindex(dollar.index).ffill()
        dollar = dollar[dollar > 0].tail(252)
        in_common = t in common.index
        v = common.loc[t, "volatility_%"] if in_common else young.loc[t, "estimated_vol_%"]
        cagr = common.loc[t, "annual_return_%"] if in_common else np.nan
        sr = cagr / v if in_common else np.nan
        T = common.loc[t, "years"] if in_common else np.nan
        se = math.sqrt((1 + sr ** 2 / 2) / T) if in_common else np.nan
        rows.append({
            "fund": t,
            "aum_usd_m": facts.loc[t, "aum_usd_m"],
            "median_daily_dollar_volume_usd_m": round(dollar.median() / 1e6, 2),
            "volatility_%": v,
            "volatility_note": "" if in_common else "estimated (young fund)",
            "cagr_3y_%": cagr,
            "cagr_since_launch_%": full.loc[t, "annual_return_%"],
            "sharpe_3y": round(sr, 2) if in_common else np.nan,
            "sharpe_95%_low": round(sr - 1.96 * se, 2) if in_common else np.nan,
            "sharpe_95%_high": round(sr + 1.96 * se, 2) if in_common else np.nan,
            "launch": pd.Timestamp(full.loc[t, "start"]).date(),
            "age_years": full.loc[t, "years"],
        })
    df = pd.DataFrame(rows).set_index("fund")

    ranks = pd.DataFrame(index=df.index)
    ranks["size"] = df["aum_usd_m"].rank(ascending=False, method="min")
    ranks["volume"] = df["median_daily_dollar_volume_usd_m"].rank(ascending=False, method="min")
    ranks["calmness"] = df["volatility_%"].rank(ascending=True, method="min")
    ranks["cagr_3y"] = df["cagr_3y_%"].rank(ascending=False, method="min")
    ranks["sharpe_3y"] = df["sharpe_3y"].rank(ascending=False, method="min")
    ranks["age"] = df["age_years"].rank(ascending=False, method="min")

    leader = df["sharpe_3y"].idxmax()
    indist = df[(df["sharpe_95%_high"] >= df.loc[leader, "sharpe_3y"]) & df["sharpe_3y"].notna()].index.tolist()

    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 40)
    tables = {}
    specs = [
        ("size", "aum_usd_m", False, "1. Size: assets under management (US$ millions)"),
        ("volume", "median_daily_dollar_volume_usd_m", False, "2. Trading volume: median daily dollar volume, last 12 months (US$ millions)"),
        ("calmness", "volatility_%", True, "3. Volatility (CAD, 3 years; lowest = calmest)"),
        ("cagr_3y", "cagr_3y_%", False, "4. Growth: CAGR in CAD, 20 Dec 2023 - 10 Dec 2026"),
        ("sharpe_3y", "sharpe_3y", False, "5. Sharpe ratio (risk-free 0%), CAD, same 3 years, with 95% range"),
        ("age", "age_years", False, "6. Age (years since launch)"),
    ]
    extra = {
        "volatility_%": ["volatility_note"],
        "cagr_3y_%": ["cagr_since_launch_%"],
        "sharpe_3y": ["sharpe_95%_low", "sharpe_95%_high", "cagr_3y_%", "volatility_%"],
        "age_years": ["launch"],
    }
    for name, col, asc, title in specs:
        t = df[[col] + extra.get(col, [])].copy()
        t.insert(0, "rank", ranks[name])
        t = t.sort_values(["rank"], na_position="last")
        tables[name] = t
        print(f"\n=== {title} ===")
        print(t.to_string())
    print(f"\nSharpe leader: {leader}. Funds whose 95% range reaches the leader's Sharpe "
          f"(cannot be told apart from it): {', '.join(indist)} ({len(indist)} of {df['sharpe_3y'].notna().sum()})")

    summary = ranks.copy()
    summary["average_rank"] = ranks.mean(axis=1, skipna=True).round(1)
    summary = summary.sort_values("average_rank")
    print("\n=== 7. All six ranks side by side (average for information only; not a recommendation) ===")
    print(summary.to_string())

    with pd.ExcelWriter("13_rankings_results.xlsx") as xl:
        df.to_excel(xl, sheet_name="0_all_metrics")
        for name, t in tables.items():
            t.to_excel(xl, sheet_name=f"rank_{name}")
        summary.to_excel(xl, sheet_name="7_side_by_side")
        pd.DataFrame({"sharpe_leader": [leader], "indistinguishable_from_leader": [", ".join(indist)]}).to_excel(
            xl, sheet_name="sharpe_test", index=False)
    print("\nSaved: 13_rankings_results.xlsx")


if __name__ == "__main__":
    main()
