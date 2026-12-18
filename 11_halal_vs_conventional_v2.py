"""
11 - Does halal screening cost (or earn) anything? Halal funds vs their
     conventional markets, in calm times and in crashes
=========================================================================

Halal ETF Study, original research part 1.

Questions
---------
A. Over its whole life, did each halal fund do better or worse than the
   conventional market it comes from, and is the difference larger than luck?
B. Why? How much of the difference is explained by the halal tilt towards
   technology and away from banks?
C. What happened in each market crash?
D. Do gold and sukuk still protect a halal portfolio when stocks fall?
E. What does the all-in cost do to $10,000 over 20 years?

Rules fixed before running
--------------------------
Pairs (fund -> conventional market, the "measuring stick", NOT halal):
    SPUS, HLAL, MNZL, AMGR, AMEI -> SPY ;  WSHR, SPWO, UMMA, AMEM -> ACWI ;
    SPTE -> XLK (if downloaded by step 10, else ACWI) ;  SPSK -> BND ;
    SPRE -> ACWI (no REIT benchmark in the data: flagged)
Returns    WEEKLY (Friday close), in USD (WSHR converted from CAD). Weekly, not
           daily, because WSHR's daily quotes are sometimes stale and stale
           quotes bias daily statistics; one rule for all funds.
Window     each pair over the fund's whole life, to 2026-12-10.
Luck test  excess return = fund minus market each week. t-statistic of the mean
           weekly excess. A difference counts as "more than luck" only if
           |t| > 2 (about 95% confidence). Funds under 3 years: reported, never
           called significant.
Tilt (B)   for US funds, if XLK and XLF exist: regress the weekly excess return
           on (XLK - SPY) and (XLF - SPY). The coefficients say how much more
           technology and how much less finance the fund behaves like it holds;
           R-squared says how much of the difference those two tilts explain.
Crashes(C) every fall of SPY of more than 10% from a peak since 2019-07-16
           (HLAL's launch), found automatically from SPY's own prices: peak to
           low. Each fund's return over that exact window (USD, daily closes).
Gold/sukuk (D) 52-week rolling correlation of GLDM and SPSK with SPUS
           (weekly), and their returns inside the crash windows.
Cost (E)   $10,000 over 20 years at an assumed 7% a year before costs; ending
           value after the MER only vs after all costs (step 03's pieces, with
           conversion and spread spread over the 20 years), TFSA standard account
           vs RRSP with Norbert's gambit.

How to run:  python3 11_halal_vs_conventional.py
Output: printed tables and 11_halal_vs_conventional_results_v2.xlsx
"""

import math
import os

import numpy as np
import pandas as pd

END_DATE = "2026-12-10"
FX = "CAD=X"
PAIRS = {"SPUS": "SPY", "HLAL": "SPY", "MNZL": "SPY", "AMGR": "SPY", "AMEI": "SPY",
         "WSHR": "ACWI", "SPWO": "ACWI", "UMMA": "ACWI", "AMEM": "ACWI",
         "SPTE": "XLK", "SPSK": "BND", "SPRE": "ACWI"}
US_FUNDS = ["SPUS", "HLAL", "MNZL", "AMGR", "AMEI"]
CRASH_DEPTH = 0.10
CRASH_START = "2019-07-16"
GROSS_RETURN = 0.07
YEARS = 20
START_AMOUNT = 10000


def remove_bad_prints(px):
    """Same rule as step 02."""
    px = px.copy()
    clean = px.dropna()
    r = clean.pct_change()
    for i in range(1, len(clean) - 1):
        a, b = r.iloc[i], r.iloc[i + 1]
        if abs(a) > 0.20 and abs((1 + a) * (1 + b) - 1) < 0.05:
            px.loc[clean.index[i]] = np.nan
    return px


def load_usd():
    tr = pd.read_csv("data/prices_total_return.csv", index_col=0, parse_dates=True)
    sb = "data/sector_benchmarks_total_return.csv"
    if os.path.exists(sb):
        tr = tr.join(pd.read_csv(sb, index_col=0, parse_dates=True), how="outer")
    tr = tr.loc[:END_DATE]
    fx = tr[FX].ffill()
    usd = {}
    for t in tr.columns:
        if t == FX:
            continue
        px = remove_bad_prints(tr[t]).dropna()
        usd[t] = px / fx.reindex(px.index).ffill() if t == "WSHR" else px
    return usd


def weekly(px):
    return px.resample("W-FRI").last().dropna()


def nw_lag(n):
    """Newey-West lag length (rule of thumb: floor(4 * (n/100)^(2/9)))."""
    return int(math.floor(4 * (n / 100) ** (2 / 9)))


def ols(y, X):
    """OLS with plain and Newey-West (HAC) standard errors."""
    X = np.column_stack([np.ones(len(X)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    r2 = 1 - (resid @ resid) / ((y - y.mean()) @ (y - y.mean()))
    adj_r2 = 1 - (1 - r2) * (n - 1) / (n - k)
    xtx_inv = np.linalg.inv(X.T @ X)
    s2 = (resid @ resid) / (n - k)
    se = np.sqrt(np.diag(s2 * xtx_inv))
    L = nw_lag(n)
    u = X * resid[:, None]
    S = u.T @ u
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        G = u[l:].T @ u[:-l]
        S += w * (G + G.T)
    se_hac = np.sqrt(np.diag(xtx_inv @ S @ xtx_inv) * n / (n - k))
    return beta, se, se_hac, r2, adj_r2, n


def part_a(usd):
    rows = []
    for f, m in PAIRS.items():
        if m not in usd:
            m = "ACWI"
        w = pd.DataFrame({"f": weekly(usd[f]), "m": weekly(usd[m])}).dropna().pct_change().dropna()
        if len(w) < 20:
            continue
        ex = w["f"] - w["m"]
        years = len(w) / 52
        ann_ex = ex.mean() * 52
        te = ex.std() * math.sqrt(52)
        b_, se_, se_hac_, *_ = ols(ex.values, np.zeros((len(ex), 0)))
        t = b_[0] / se_hac_[0]
        se_ann = se_hac_[0] * 52
        beta = np.cov(w["f"], w["m"])[0, 1] / w["m"].var()
        up, down = w["m"] > 0, w["m"] < 0
        up_cap = w.loc[up, "f"].mean() / w.loc[up, "m"].mean()
        down_cap = w.loc[down, "f"].mean() / w.loc[down, "m"].mean()
        growth_f = (1 + w["f"]).prod()
        growth_m = (1 + w["m"]).prod()
        verdict = ("under 1 year: not tested" if years < 1 else "too short to judge" if years < 3 else
                   "significant (|t| > 2)" if abs(t) > 2 else "not significant")
        rows.append({
            "fund": f, "market (not halal)": m, "years": round(years, 1),
            "fund_growth_x": round(growth_f, 2), "market_growth_x": round(growth_m, 2),
            "excess_per_year_%": round(100 * ann_ex, 2),
            "weeks": len(ex),
            "95%_range_low_%": round(100 * (ann_ex - 1.96 * se_ann), 1) if years >= 1 else np.nan,
            "95%_range_high_%": round(100 * (ann_ex + 1.96 * se_ann), 1) if years >= 1 else np.nan,
            "tracking_error_%": round(100 * te, 1), "t_stat_HAC": round(t, 2) if years >= 1 else np.nan,
            "beta": round(beta, 2), "up_capture": round(up_cap, 2), "down_capture": round(down_cap, 2),
            "correlation": round(w["f"].corr(w["m"]), 2), "verdict": verdict,
            "note": "no REIT benchmark: compared with world stocks" if f == "SPRE" else "",
        })
    return pd.DataFrame(rows)


def part_b(usd):
    if "XLK" not in usd or "XLF" not in usd:
        return pd.DataFrame([{"note": "XLK/XLF not downloaded yet (run step 10): tilt analysis skipped"}])
    rows = []
    for f in US_FUNDS:
        w = pd.DataFrame({"f": weekly(usd[f]), "spy": weekly(usd["SPY"]),
                          "xlk": weekly(usd["XLK"]), "xlf": weekly(usd["XLF"])}).dropna().pct_change().dropna()
        if len(w) < 52:
            continue
        y = (w["f"] - w["spy"]).values
        X = np.column_stack([(w["xlk"] - w["spy"]).values, (w["xlf"] - w["spy"]).values])
        b, se, se_hac, r2, adj_r2, n = ols(y, X)
        gap = y.mean() * 52
        tech_part = b[1] * X[:, 0].mean() * 52
        fin_part = b[2] * X[:, 1].mean() * 52
        alpha = b[0] * 52
        rows.append({
            "fund": f, "weeks": n, "years": round(n / 52, 1), "NW_lag": nw_lag(n),
            "gap_per_year_%": round(100 * gap, 2),
            "tech_beta": round(b[1], 3), "tech_t_HAC": round(b[1] / se_hac[1], 1), "tech_t_plain": round(b[1] / se[1], 1),
            "fin_beta": round(b[2], 3), "fin_t_HAC": round(b[2] / se_hac[2], 1), "fin_t_plain": round(b[2] / se[2], 1),
            "from_tech_per_year_%": round(100 * tech_part, 2), "from_financials_per_year_%": round(100 * fin_part, 2),
            "alpha_per_year_%": round(100 * alpha, 2), "alpha_t_HAC": round(b[0] / se_hac[0], 2),
            "alpha_95%_low_%": round(100 * (alpha - 1.96 * se_hac[0] * 52), 1),
            "alpha_95%_high_%": round(100 * (alpha + 1.96 * se_hac[0] * 52), 1),
            "share_of_mean_gap_from_sectors_%": round(100 * (tech_part + fin_part) / gap, 0) if abs(gap) > 1e-9 else np.nan,
            "R2_%": round(100 * r2, 1), "adj_R2_%": round(100 * adj_r2, 1),
        })
    return pd.DataFrame(rows)


def crash_windows(spy):
    spy = spy.loc[CRASH_START:]
    windows, peak_date, peak = [], spy.index[0], spy.iloc[0]
    trough_date, trough = None, None
    in_dd = False
    for d, p in spy.items():
        if p >= peak:
            if in_dd and trough / peak - 1 <= -CRASH_DEPTH:
                windows.append((peak_date, trough_date, trough / peak - 1))
            peak, peak_date, in_dd, trough, trough_date = p, d, False, None, None
        else:
            in_dd = True
            if trough is None or p < trough:
                trough, trough_date = p, d
    if in_dd and trough is not None and trough / peak - 1 <= -CRASH_DEPTH:
        windows.append((peak_date, trough_date, trough / peak - 1))
    return windows


def part_c(usd):
    wins = crash_windows(usd["SPY"])
    cols = ["SPY", "ACWI", "SPUS", "HLAL", "MNZL", "WSHR", "SPWO", "UMMA", "SPTE", "SPRE",
            "SPSK", "GLDM", "BND"]
    rows = []
    for a, b, depth in wins:
        row = {"crash": f"{a.date()} -> {b.date()}", "SPY_fall_%": round(100 * depth, 1)}
        for t in cols:
            px = usd.get(t)
            if px is None or px.index[0] > a:
                row[t] = np.nan
                continue
            s = px.loc[:b]
            start = px.loc[:a].iloc[-1]
            row[t] = round(100 * (s.iloc[-1] / start - 1), 1)
        rows.append(row)
    return pd.DataFrame(rows), wins


def part_d(usd, wins):
    w = pd.DataFrame({t: weekly(usd[t]) for t in ["SPUS", "GLDM", "SPSK"]}).dropna().pct_change().dropna()
    roll = pd.DataFrame({
        "GLDM_vs_SPUS": w["GLDM"].rolling(52).corr(w["SPUS"]),
        "SPSK_vs_SPUS": w["SPSK"].rolling(52).corr(w["SPUS"]),
    }).dropna()
    in_crash = pd.Series(False, index=w.index)
    for a, b, _ in wins:
        in_crash |= (w.index >= a) & (w.index <= b + pd.Timedelta(days=6))
    summary = []
    for t in ["GLDM", "SPSK"]:
        summary.append({
            "asset": t,
            "corr_all_weeks": round(w[t].corr(w["SPUS"]), 2),
            "corr_crash_weeks": round(w.loc[in_crash, t].corr(w.loc[in_crash, "SPUS"]), 2),
            "corr_calm_weeks": round(w.loc[~in_crash, t].corr(w.loc[~in_crash, "SPUS"]), 2),
            "crash_weeks": int(in_crash.sum()),
            "rolling_corr_min": round(roll[f"{t}_vs_SPUS"].min(), 2),
            "rolling_corr_max": round(roll[f"{t}_vs_SPUS"].max(), 2),
        })
    return pd.DataFrame(summary), roll


def part_e():
    """Same cost pieces as step 03, but currency conversion and the spread are
    spread over the full 20 years of this example (not over the goal's horizon)."""
    c = pd.read_excel("03_all_in_canadian_cost_results.xlsx", sheet_name="1_all_in_cost")
    rows = []
    for _, r in c.iterrows():
        usd_listed = r["FX_standard_per_year_%"] > 0
        yearly = r["MER_%"] + r["purification_%"] + r["fund_foreign_withholding_%"]
        tfsa = yearly + r["TFSA_US_withholding_%"] + ((3.0 if usd_listed else 0) + r["spread_used_%"]) / YEARS
        rrsp = yearly + ((0.2 if usd_listed else 0) + r["spread_used_%"]) / YEARS
        v_mer = START_AMOUNT * (1 + GROSS_RETURN - r["MER_%"] / 100) ** YEARS
        v_tfsa = START_AMOUNT * (1 + GROSS_RETURN - tfsa / 100) ** YEARS
        v_rrsp = START_AMOUNT * (1 + GROSS_RETURN - rrsp / 100) ** YEARS
        rows.append({"fund": r["ticker"], "MER_%": r["MER_%"],
                     "all_in_20y_TFSA_std_%": round(tfsa, 3), "all_in_20y_RRSP_gambit_%": round(rrsp, 3),
                     "value_after_MER_only": round(v_mer), "value_TFSA_standard": round(v_tfsa),
                     "value_RRSP_gambit": round(v_rrsp),
                     "hidden_cost_$": round(v_mer - v_tfsa), "saved_by_RRSP_gambit_$": round(v_rrsp - v_tfsa)})
    return pd.DataFrame(rows).sort_values("hidden_cost_$")


def main():
    usd = load_usd()
    a = part_a(usd)
    b = part_b(usd)
    c, wins = part_c(usd)
    d, roll = part_d(usd, wins)
    e = part_e()

    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 40)
    print("\n=== A. Halal fund vs its conventional market (weekly, USD, whole life) ===")
    print(a.to_string(index=False))
    print("\n=== B. How much of the difference is the tech / no-banks tilt (US funds) ===")
    print(b.to_string(index=False))
    print(f"\n=== C. Every SPY fall deeper than {int(CRASH_DEPTH*100)}% since {CRASH_START}: return in each window (USD, %) ===")
    print(c.to_string(index=False))
    print("\n=== D. Do gold and sukuk protect in crashes? (weekly correlation with SPUS) ===")
    print(d.to_string(index=False))
    print(f"\n=== E. ${START_AMOUNT:,} over {YEARS} years at {GROSS_RETURN:.0%} before costs ===")
    print(e.to_string(index=False))

    with pd.ExcelWriter("11_halal_vs_conventional_results_v2.xlsx") as xl:
        a.to_excel(xl, sheet_name="A_vs_market", index=False)
        b.to_excel(xl, sheet_name="B_tilts", index=False)
        c.to_excel(xl, sheet_name="C_crashes", index=False)
        d.to_excel(xl, sheet_name="D_gold_sukuk", index=False)
        roll.to_excel(xl, sheet_name="D_rolling_corr")
        e.to_excel(xl, sheet_name="E_cost_20y", index=False)
    print("\nSaved: 11_halal_vs_conventional_results_v2.xlsx")


if __name__ == "__main__":
    main()
