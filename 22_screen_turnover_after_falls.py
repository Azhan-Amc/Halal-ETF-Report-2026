"""
Step 22 - Do Shariah screens force stocks out after market falls? (Part III, study 10)

Most Shariah screens divide a company's debt by its MARKET value. When prices fall, the ratio
rises and companies can fail the screen even though their debt did not change (the
"denominator effect"). FTSE's screen (HLAL) divides by total ASSETS instead, so it should not
react to prices. S&P's and Dow Jones's screens (SPUS, SPWO, SPTE, SPRE, UMMA) use a
24- or 36-month AVERAGE market value, which should dampen the effect.

Test: for every pair of consecutive quarterly N-PORT filings, the share of the portfolio that
left the fund (sum of the earlier weights of holdings that are gone, by ISIN or name) is set
against the S&P 500's return over the same quarter (SPY, total return).
  - correlation and OLS slope of exits on the market return, per fund
  - average exits in quarters when the market fell vs rose

Hypothesis written before running: exits are larger after falls for market-value screens
(negative slope) and unrelated to the market for HLAL (slope near zero).

Reads:  sec/data/holdings_<TICKER>.csv (step 09), data/prices_total_return.csv
Writes: 22_screen_turnover_after_falls_results.xlsx, printed tables.
"""

import math

import numpy as np
import pandas as pd

FUNDS = {"SPUS": "market value, 36-month average (S&P)", "HLAL": "total assets (FTSE)",
         "UMMA": "market value, 24-month average (Dow Jones)", "SPRE": "market value, 36-month average (S&P)",
         "SPWO": "market value, 36-month average (S&P)", "SPTE": "market value, 36-month average (S&P)"}


def key(df):
    k = df["isin"].fillna("").astype(str)
    return np.where(k.str.len() == 12, k, df["name"].astype(str).str.upper().str.strip())


def main():
    px = pd.read_csv("data/prices_total_return.csv", index_col=0, parse_dates=True)["SPY"].dropna()
    rows, summ = [], []
    for f, screen in FUNDS.items():
        h = pd.read_csv(f"sec/data/holdings_{f}.csv")
        h = h[h["asset_cat"].isin(["EC", "EP"]) | (f == "SPRE")]
        h["k"] = key(h)
        dates = sorted(h["report_date"].unique())
        for a, b in zip(dates[:-1], dates[1:]):
            da, db = pd.Timestamp(a), pd.Timestamp(b)
            if (db - da).days > 100:          # only consecutive quarters
                continue
            wa = h[h["report_date"] == a].groupby("k")["pct"].sum()
            wb = h[h["report_date"] == b].groupby("k")["pct"].sum()
            gone = wa[~wa.index.isin(wb.index)]
            new = wb[~wb.index.isin(wa.index)]
            mkt = px.loc[:db].iloc[-1] / px.loc[:da].iloc[-1] - 1
            mkt_prev = px.loc[:da].iloc[-1] / px.loc[:da - pd.Timedelta(days=91)].iloc[-1] - 1
            rows.append({"fund": f, "from": a, "to": b, "exits_n": len(gone), "exits_weight_%": round(gone.sum(), 2),
                         "entries_n": len(new), "entries_weight_%": round(new.sum(), 2),
                         "SPY_same_quarter_%": round(100 * mkt, 1), "SPY_previous_quarter_%": round(100 * mkt_prev, 1)})
        d = pd.DataFrame([r for r in rows if r["fund"] == f])
        if len(d) < 6:
            continue
        out = {"fund": f, "screen_denominator": screen, "quarters": len(d),
               "avg_exits_n": round(d["exits_n"].mean(), 1), "avg_exits_weight_%": round(d["exits_weight_%"].mean(), 2)}
        for lag in ["SPY_same_quarter_%", "SPY_previous_quarter_%"]:
            x, y = d[lag].values, d["exits_weight_%"].values
            slope, icpt = np.polyfit(x, y, 1)
            resid = y - (icpt + slope * x)
            se = math.sqrt((resid @ resid) / (len(x) - 2) / ((x - x.mean()) @ (x - x.mean())))
            tag = "same_q" if "same" in lag else "prev_q"
            out[f"corr_{tag}"] = round(np.corrcoef(x, y)[0, 1], 2)
            out[f"slope_{tag}"] = round(slope, 3)
            out[f"t_{tag}"] = round(slope / se, 2)
        down = d[d["SPY_same_quarter_%"] < 0]["exits_weight_%"]
        up = d[d["SPY_same_quarter_%"] >= 0]["exits_weight_%"]
        out.update({"down_quarters": len(down), "avg_exits_weight_down_%": round(down.mean(), 2) if len(down) else np.nan,
                    "avg_exits_weight_up_%": round(up.mean(), 2)})
        summ.append(out)
    R, S = pd.DataFrame(rows), pd.DataFrame(summ)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print("\n=== Summary: exits (share of portfolio leaving per quarter) vs the S&P 500's return ===")
    print(S.to_string(index=False))
    print("\n=== Every quarter ===")
    print(R.to_string(index=False))
    with pd.ExcelWriter("22_screen_turnover_after_falls_results.xlsx") as xl:
        S.to_excel(xl, sheet_name="1_summary", index=False)
        R.to_excel(xl, sheet_name="2_by_quarter", index=False)
    print("\nSaved: 22_screen_turnover_after_falls_results.xlsx")


if __name__ == "__main__":
    main()
