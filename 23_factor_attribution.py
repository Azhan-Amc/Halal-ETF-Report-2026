"""
Step 23 - Is halal screening a factor tilt? (Part III, study 11)

Weekly excess returns (USD, total return, minus the risk-free rate) of each seasoned fund are
regressed on the Fama-French five factors plus momentum:
    r - rf = a + b_MKT (Mkt-RF) + b_SMB SMB + b_HML HML + b_RMW RMW + b_CMA CMA + b_MOM MOM + e
US funds use US factors; world funds (WSHR, SPWO, UMMA) use developed-market factors.
Also run on the GAP between each halal fund and its conventional market (fund minus SPY or
ACWI), which shows directly how screening shifts the factor mix.

Hypothesis written before running: halal screens remove high-debt companies and financials, so
funds should load positively on profitability (RMW, "quality") and negatively on value (HML),
with no reliable alpha.

Checks: SPY must give a market loading near 1 and alpha near 0 against US factors.
Standard errors: Newey-West (HAC). Factors are compounded from daily to weekly (Friday).

Reads:  data/prices_total_return.csv, data/factors/us_ff5_mom_daily.csv,
        data/factors/developed_ff5_mom_daily.csv (step 18)
Writes: 23_factor_attribution_results.xlsx, printed tables
"""

import math

import numpy as np
import pandas as pd

END = "2026-12-10"
FACTORS = ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "MOM"]
US = ["SPY", "SPUS", "HLAL", "MNZL", "SPTE", "SPRE"]
WORLD = ["ACWI", "WSHR", "SPWO", "UMMA"]
GAP_REF = {"SPUS": "SPY", "HLAL": "SPY", "SPTE": "SPY", "SPRE": "SPY", "WSHR": "ACWI", "SPWO": "ACWI", "UMMA": "ACWI"}


def nw_ols(y, X):
    # Apple's Accelerate library can raise false "divide by zero / overflow in matmul" warnings
    # (a known numpy issue on Apple Silicon). They are silenced here, and every result is checked
    # below: the script stops if any estimate is not a finite number.
    ok = np.isfinite(y) & np.isfinite(X).all(axis=1)
    y, X = y[ok], X[ok]
    X = np.column_stack([np.ones(len(X)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    n, k = X.shape
    L = int(math.floor(4 * (n / 100) ** (2 / 9)))
    XtXi = np.linalg.inv(X.T @ X)
    u = X * e[:, None]
    S = u.T @ u
    for l in range(1, L + 1):
        G = u[l:].T @ u[:-l]
        S += (1 - l / (L + 1)) * (G + G.T)
    se = np.sqrt(np.diag(XtXi @ S @ XtXi) * n / (n - k))
    r2 = 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))
    if not (np.isfinite(b).all() and np.isfinite(se).all() and np.isfinite(r2)):
        raise SystemExit("ERROR: a regression gave a non-finite result - send this output to Claude")
    return b, se, r2, n


def weekly_factors(path):
    f = pd.read_csv(path, index_col=0, parse_dates=True) / 100.0
    return (1 + f).resample("W-FRI").prod() - 1


def clean(px):
    px = px.dropna().copy()
    r = px.pct_change()
    for i in range(1, len(px) - 1):
        a, b = r.iloc[i], r.iloc[i + 1]
        if abs(a) > 0.20 and abs((1 + a) * (1 + b) - 1) < 0.05:
            px.iloc[i] = np.nan
    return px.dropna()


def main():
    np.seterr(all="ignore")
    p = pd.read_csv("data/prices_total_return.csv", index_col=0, parse_dates=True).loc[:END]
    fac = {"US": weekly_factors("data/factors/us_ff5_mom_daily.csv"),
           "Developed": weekly_factors("data/factors/developed_ff5_mom_daily.csv")}
    usd = {}
    for t in US + WORLD:
        px = clean(p[t])
        if t == "WSHR":                      # CAD-listed: convert to USD
            px = px / p["CAD=X"].reindex(px.index).ffill()
        usd[t] = px.resample("W-FRI").last().pct_change().dropna()

    rows = []
    for t in US + WORLD:
        region = "US" if t in US else "Developed"
        F = fac[region]
        d = pd.concat([usd[t].rename("r"), F], axis=1, join="inner").dropna()
        if len(d) < 52:
            continue
        for kind in ["fund", "gap"]:
            if kind == "gap":
                if t not in GAP_REF:
                    continue
                ref = usd[GAP_REF[t]].reindex(d.index)
                y = (d["r"] - ref).values
                X = d[[c for c in FACTORS if c != "Mkt-RF"] + ["Mkt-RF"]].values
                names = [c for c in FACTORS if c != "Mkt-RF"] + ["Mkt-RF"]
            else:
                y = (d["r"] - d["RF"]).values
                X = d[FACTORS].values
                names = FACTORS
            b, se, r2, n = nw_ols(y, X)
            row = {"fund": t, "regression": "fund minus rf" if kind == "fund" else f"fund minus {GAP_REF[t]}",
                   "factors": region, "weeks": n, "first_week": d.index[0].date(), "last_week": d.index[-1].date(),
                   "alpha_per_year_%": round(100 * b[0] * 52, 2), "alpha_t": round(b[0] / se[0], 2), "R2_%": round(100 * r2, 1)}
            for i, c in enumerate(names, start=1):
                row[f"b_{c}"] = round(b[i], 3)
                row[f"t_{c}"] = round(b[i] / se[i], 2)
            rows.append(row)
    R = pd.DataFrame(rows)
    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 40)
    print("\n=== Factor regressions (weekly, USD, Newey-West t) ===")
    print(R.to_string(index=False))
    spy = R[(R["fund"] == "SPY") & (R["regression"] == "fund minus rf")]
    if len(spy):
        print(f"\nCheck: SPY market loading {spy['b_Mkt-RF'].iloc[0]} (should be near 1), "
              f"alpha {spy['alpha_per_year_%'].iloc[0]}%/yr (should be near 0), R2 {spy['R2_%'].iloc[0]}%")
    with pd.ExcelWriter("23_factor_attribution_results.xlsx") as xl:
        R.to_excel(xl, sheet_name="1_regressions", index=False)
    print("\nSaved: 23_factor_attribution_results.xlsx")


if __name__ == "__main__":
    main()
