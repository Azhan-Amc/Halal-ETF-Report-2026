"""
05 - Simple halal goal portfolios built from the winning funds
==============================================================

Study: Halal ETF Study (spec section 7, step 7).
Reads: data/prices_total_return.csv, 03_all_in_canadian_cost_results.xlsx

Question
--------
What would a Canadian Muslim investor have actually lived through holding the
best fund(s) for each goal, after ALL costs, in CAD?

Rules fixed before running
--------------------------
Funds       The winners from step 6 (MAIN rules): G1 SPSK, G3 WSHR, G4 SPUS,
            G5 GLDM. The ALTERNATIVE winners (G3 SPUS, G4 SPWO) are run too.
Portfolios  PRESERVE-a  100% cash at 0% (the honest halal baseline: no T-bills)
            PRESERVE-b  100% SPSK
            PRESERVE-c  50% SPSK / 50% cash
            CORE        100% WSHR                     (ALT: 100% SPUS)
            BALANCED    60% WSHR / 20% SPSK / 20% GLDM (ALT: 60% SPUS / 20 / 20)
            AGGRESSIVE  100% SPUS                     (ALT: 100% SPWO)
            Reference   60% ACWI / 40% BND - NOT halal, measuring stick only
Rebalancing back to target weights on the last trading day of each month
            (the CEM paper's rhythm; no optimisation).
Window      2023-12-20 -> 2026-12-10 (common window from step 3), CAD.
Costs       Prices already include each fund's MER. The other costs from
            step 5 (purification, withholding, FX standard case, spread) are
            taken off every day, pro rata. Cash costs nothing and earns 0%.
Metrics     As in step 3. Returns are reported, NOT used to rank (3 years only).

How to run:  python3 05_goal_portfolios.py
Output: printed table and 05_goal_portfolios_results.xlsx
"""

import math

import numpy as np
import pandas as pd

END_DATE = "2026-12-10"
START = "2023-12-20"
FX = "CAD=X"
CAD_LISTED = {"WSHR"}

PORTFOLIOS = {
    "PRESERVE-a cash 0%":            {"CASH": 1.0},
    "PRESERVE-b SPSK":               {"SPSK": 1.0},
    "PRESERVE-c 50 SPSK / 50 cash":  {"SPSK": 0.5, "CASH": 0.5},
    "CORE WSHR":                     {"WSHR": 1.0},
    "CORE (ALT) SPUS":               {"SPUS": 1.0},
    "BALANCED 60 WSHR/20 SPSK/20 GLDM":       {"WSHR": 0.6, "SPSK": 0.2, "GLDM": 0.2},
    "BALANCED (ALT) 60 SPUS/20 SPSK/20 GLDM": {"SPUS": 0.6, "SPSK": 0.2, "GLDM": 0.2},
    "AGGRESSIVE SPUS":               {"SPUS": 1.0},
    "AGGRESSIVE (ALT) SPWO":         {"SPWO": 1.0},
    "REFERENCE 60 ACWI/40 BND (not halal)": {"ACWI": 0.6, "BND": 0.4},
}


def load_cad_prices():
    tr = pd.read_csv("data/prices_total_return.csv", index_col=0, parse_dates=True).loc[START:END_DATE]
    fx = tr[FX].ffill()
    cad = {}
    for t in tr.columns:
        if t == FX:
            continue
        cad[t] = tr[t] if t in CAD_LISTED else tr[t] * fx
    df = pd.DataFrame(cad)
    # Business days on which the US market traded (SPUS has a price)
    df = df[df["SPUS"].notna()].ffill()
    df["CASH"] = 1.0
    return df


def extra_cost_per_year():
    c = pd.read_excel("03_all_in_canadian_cost_results.xlsx", sheet_name="1_all_in_cost").set_index("ticker")
    extra = (c["ALL_IN_standard_%"] - c["MER_%"]) / 100
    return extra.to_dict()


def run(prices, weights, extra):
    rets = prices[list(weights)].pct_change().fillna(0.0)
    daily_cost = {t: extra.get(t, 0.0) / 252 for t in weights}
    value, holdings = 1.0, {t: w for t, w in weights.items()}
    path = []
    month = rets.index[0].month
    for i, d in enumerate(rets.index):
        if i > 0:
            for t in holdings:
                holdings[t] *= (1 + rets.loc[d, t] - daily_cost[t])
            value = sum(holdings.values())
        path.append(value)
        # rebalance at the last trading day of the month
        is_month_end = i == len(rets.index) - 1 or rets.index[i + 1].month != d.month
        if is_month_end:
            holdings = {t: value * w for t, w in weights.items()}
    return pd.Series(path, index=rets.index)


def metrics(px):
    r = px.pct_change().dropna()
    years = (px.index[-1] - px.index[0]).days / 365.25
    total = px.iloc[-1] / px.iloc[0] - 1
    cagr = (1 + total) ** (1 / years) - 1
    vol = r.std() * math.sqrt(252)
    dd = px / px.cummax() - 1
    monthly = px.groupby(px.index.to_period("M")).last().pct_change().dropna()
    worst12 = (px / px.shift(252) - 1).min()
    return {
        "total_return_%": round(100 * total, 1),
        "annual_return_%": round(100 * cagr, 1),
        "volatility_%": round(100 * vol, 1),
        "max_drawdown_%": round(100 * dd.min(), 1),
        "worst_month_%": round(100 * monthly.min(), 1),
        "worst_12m_%": round(100 * worst12, 1),
        "positive_months_%": round(100 * (monthly > 0).mean(), 0),
        "return_per_unit_risk (info only)": round(cagr / vol, 2) if vol > 0 else np.nan,
    }


def main():
    prices = load_cad_prices()
    extra = extra_cost_per_year()
    rows, paths = [], {}
    for name, w in PORTFOLIOS.items():
        p = run(prices, w, extra)
        paths[name] = p
        row = {"portfolio": name}
        row.update(metrics(p))
        rows.append(row)
    df = pd.DataFrame(rows)

    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 30)
    print(f"\n=== Goal portfolios, {START} -> {END_DATE}, CAD, after all costs (standard FX) ===")
    print(df.to_string(index=False))

    with pd.ExcelWriter("05_goal_portfolios_results.xlsx") as xl:
        df.to_excel(xl, sheet_name="1_portfolios", index=False)
        pd.DataFrame(paths).to_excel(xl, sheet_name="2_growth_of_1_CAD")
    print("\nSaved: 05_goal_portfolios_results.xlsx")


if __name__ == "__main__":
    main()
