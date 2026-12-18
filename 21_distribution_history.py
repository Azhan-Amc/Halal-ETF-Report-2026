"""
Step 21 - Distribution history of every fund (fund chapters, Part IV)

From data/dividends.csv (step 01) and data/prices_raw_close.csv:
  per fund and calendar year: number of distributions, total paid per share, yield on the
  year-end price, and the largest single payment as a share of the year's total (lumpiness).
  Summary: usual frequency, first and last payment, years with no payment, and how much the
  yearly payment changed from year to year (coefficient of variation).

Writes: 21_distribution_history_results.xlsx, printed tables.
"""

import numpy as np
import pandas as pd

END = "2026-12-10"
FUNDS = ["SPUS", "HLAL", "MNZL", "WSHR", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK", "AMGR", "AMEI", "AMEM",
         "GLDM", "IAU", "SGOL"]


def main():
    d = pd.read_csv("data/dividends.csv", parse_dates=["date"])
    d = d[d["date"] <= END]
    px = pd.read_csv("data/prices_raw_close.csv", index_col=0, parse_dates=True).loc[:END]
    rows, summ = [], []
    for f in FUNDS:
        dd = d[d["ticker"] == f].sort_values("date")
        launch = px[f].dropna().index[0]
        years = range(launch.year, 2027)
        per_year = []
        for y in years:
            dy = dd[dd["date"].dt.year == y]
            p_end = px[f].dropna()
            p_end = p_end[p_end.index.year == y]
            price = p_end.iloc[-1] if len(p_end) else np.nan
            total = dy["amount"].sum()
            per_year.append(total)
            rows.append({"fund": f, "year": y, "payments": len(dy), "paid_per_share": round(total, 4),
                         "yield_on_year_end_price_%": round(100 * total / price, 2) if price == price and total > 0 else 0.0,
                         "largest_payment_share_%": round(100 * dy["amount"].max() / total, 0) if total > 0 else np.nan,
                         "partial_year": "launch year" if y == launch.year else ("to 10 Dec." if y == 2026 else "")})
        full = [v for y, v in zip(years, per_year) if launch.year < y < 2026]
        full_counts = [len(dd[dd["date"].dt.year == y]) for y in years if launch.year < y < 2026]
        summ.append({
            "fund": f, "launch": launch.date(), "distributions_total": len(dd),
            "first_payment": dd["date"].min().date() if len(dd) else None,
            "last_payment": dd["date"].max().date() if len(dd) else None,
            "usual_payments_per_year": int(pd.Series(full_counts).mode().iloc[0]) if full_counts else (len(dd) if len(dd) else 0),
            "full_years": len(full), "full_years_with_no_payment": sum(1 for v in full if v == 0),
            "yearly_payment_CV_%": round(100 * np.std(full) / np.mean(full), 0) if len(full) >= 2 and np.mean(full) > 0 else np.nan,
            "paid_last_12m": round(dd[dd["date"] > pd.Timestamp(END) - pd.Timedelta(days=365)]["amount"].sum(), 4),
        })
    R, S = pd.DataFrame(rows), pd.DataFrame(summ)
    pd.set_option("display.width", 220)
    print("\n=== Summary ===")
    print(S.to_string(index=False))
    print("\n=== By calendar year ===")
    print(R.to_string(index=False))
    with pd.ExcelWriter("21_distribution_history_results.xlsx") as xl:
        S.to_excel(xl, sheet_name="1_summary", index=False)
        R.to_excel(xl, sheet_name="2_by_year", index=False)
    print("\nSaved: 21_distribution_history_results.xlsx")


if __name__ == "__main__":
    main()
