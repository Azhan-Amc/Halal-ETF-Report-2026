"""
Step 19 - How much of a Canadian's return came from the US dollar? (Part III, study 8)

For every US-dollar fund, a Canadian's return is the fund's USD return combined with the
change in the USD/CAD rate:  (1 + r_CAD) = (1 + r_USD) x (1 + r_FX),  r_FX = change in CAD per USD.

A. Whole life and the common window (20 Dec. 2023 - 10 Dec. 2026): annual return in USD,
   annual currency effect, annual return in CAD, volatility in USD and in CAD.
B. Does the US dollar cushion falls? Weekly correlation of each fund's USD return with r_FX
   (negative = the US dollar tends to rise when the fund falls, which cushions a Canadian),
   and the volatility ratio CAD / USD.
C. Every crash window from step 11: fund return in USD, currency effect, return in CAD.
D. Calendar years: currency effect per year (the same for every USD fund).

Reads:  data/prices_total_return.csv (CAD=X column), 11_halal_vs_conventional_results_v2.xlsx (crash windows)
Writes: 19_currency_decomposition_results.xlsx, printed tables
Same bad-print rule as step 02 (a >20% one-day move undone the next day within 5% is removed).
"""

import math

import numpy as np
import pandas as pd

END = "2026-12-10"
COMMON_START = "2023-12-20"
FUNDS = ["SPUS", "HLAL", "MNZL", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK", "AMGR", "AMEI", "AMEM",
         "GLDM", "IAU", "SGOL", "SPY", "ACWI"]


def clean(px):
    px = px.dropna().copy()
    r = px.pct_change()
    for i in range(1, len(px) - 1):
        a, b = r.iloc[i], r.iloc[i + 1]
        if abs(a) > 0.20 and abs((1 + a) * (1 + b) - 1) < 0.05:
            px.iloc[i] = np.nan
    return px.dropna()


def annual(growth, years):
    return growth ** (1 / years) - 1 if years > 0 else np.nan


def main():
    p = pd.read_csv("data/prices_total_return.csv", index_col=0, parse_dates=True).loc[:END]
    fx_d = p["CAD=X"].dropna()

    rows_a, rows_b = [], []
    for f in FUNDS:
        usd = clean(p[f])
        for label, start in [("whole life", usd.index[0]), ("common window", pd.Timestamp(COMMON_START))]:
            u = usd.loc[start:]
            if len(u) < 120 or (label == "common window" and usd.index[0] > pd.Timestamp(COMMON_START)):
                continue
            fx = fx_d.reindex(u.index).ffill().bfill()
            cad = u * fx
            years = (u.index[-1] - u.index[0]).days / 365.25
            g_usd, g_fx = u.iloc[-1] / u.iloc[0], fx.iloc[-1] / fx.iloc[0]
            w = pd.DataFrame({"usd": u, "fx": fx, "cad": cad}).resample("W-FRI").last().dropna().pct_change().dropna()
            rows_a.append({
                "fund": f, "period": label, "start": u.index[0].date(), "years": round(years, 2),
                "annual_USD_%": round(100 * annual(g_usd, years), 2),
                "annual_currency_effect_%": round(100 * annual(g_fx, years), 2),
                "annual_CAD_%": round(100 * annual(g_usd * g_fx, years), 2),
                "vol_USD_%": round(100 * w["usd"].std() * math.sqrt(52), 1),
                "vol_CAD_%": round(100 * w["cad"].std() * math.sqrt(52), 1),
            })
            if label == "whole life":
                rows_b.append({
                    "fund": f, "weeks": len(w),
                    "corr_fund_USD_with_USDCAD": round(w["usd"].corr(w["fx"]), 2),
                    "vol_ratio_CAD_over_USD": round(w["cad"].std() / w["usd"].std(), 2),
                    "corr_in_down_weeks": round(w.loc[w["usd"] < 0, "usd"].corr(w.loc[w["usd"] < 0, "fx"]), 2),
                    "avg_FX_move_in_fund_down_weeks_%": round(100 * w.loc[w["usd"] < 0, "fx"].mean(), 3),
                    "avg_FX_move_in_fund_up_weeks_%": round(100 * w.loc[w["usd"] > 0, "fx"].mean(), 3),
                })

    # C. crash windows
    crash = pd.read_excel("11_halal_vs_conventional_results_v2.xlsx", sheet_name="C_crashes")
    rows_c = []
    for _, c in crash.iterrows():
        a, b = [pd.Timestamp(x) for x in c["crash"].split(" -> ")]
        fx = fx_d.loc[:b]
        fx_ret = fx.iloc[-1] / fx.loc[:a].iloc[-1] - 1
        row = {"crash": c["crash"], "currency_effect_%": round(100 * fx_ret, 1)}
        for f in ["SPY", "SPUS", "HLAL", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK", "GLDM"]:
            u = clean(p[f])
            if u.index[0] > a:
                continue
            r_usd = u.loc[:b].iloc[-1] / u.loc[:a].iloc[-1] - 1
            row[f"{f}_USD_%"] = round(100 * r_usd, 1)
            row[f"{f}_CAD_%"] = round(100 * ((1 + r_usd) * (1 + fx_ret) - 1), 1)
        rows_c.append(row)

    # D. calendar years
    rows_d = []
    for y in range(2019, 2027):
        fy = fx_d[fx_d.index.year == y]
        prev = fx_d[fx_d.index.year < y]
        start = prev.iloc[-1] if len(prev) else fy.iloc[0]
        rows_d.append({"year": y, "USDCAD_start": round(start, 4), "USDCAD_end": round(fy.iloc[-1], 4),
                       "currency_effect_%": round(100 * (fy.iloc[-1] / start - 1), 1),
                       "note": "to 10 Dec." if y == 2026 else ""})

    A, B, C, D = pd.DataFrame(rows_a), pd.DataFrame(rows_b), pd.DataFrame(rows_c), pd.DataFrame(rows_d)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    print("\n=== A. USD return + currency effect = CAD return (annual, total return) ===")
    print(A.to_string(index=False))
    print("\n=== B. Does the US dollar cushion falls? (weekly, whole life) ===")
    print(B.to_string(index=False))
    print("\n=== C. Crash windows: USD return, currency effect, CAD return (%) ===")
    print(C.to_string(index=False))
    print("\n=== D. Currency effect by calendar year (CAD per USD) ===")
    print(D.to_string(index=False))
    with pd.ExcelWriter("19_currency_decomposition_results.xlsx") as xl:
        A.to_excel(xl, sheet_name="A_decomposition", index=False)
        B.to_excel(xl, sheet_name="B_cushion", index=False)
        C.to_excel(xl, sheet_name="C_crashes", index=False)
        D.to_excel(xl, sheet_name="D_calendar_years", index=False)
    print("\nSaved: 19_currency_decomposition_results.xlsx")


if __name__ == "__main__":
    main()
