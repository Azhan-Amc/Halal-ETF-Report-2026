"""
12 - Inside the funds: what they really hold, how much they overlap, how
     concentrated they are, and how often the screen changes them
=========================================================================

Halal ETF Study, original research part 2. Reads sec/data/holdings_<TICKER>.csv
from step 09 (SEC N-PORT filings, one snapshot per quarter or month).

Questions and rules fixed before running
----------------------------------------
A. Concentration (latest snapshot): number of holdings, top-ten weight, and the
   EFFECTIVE number of holdings = 1 / sum(weight^2). A fund with 200 stocks
   whose effective number is 25 behaves like an equal-weight fund of 25 stocks.
B. Overlap between funds (latest snapshots): for each pair, the share of the
   portfolio they hold in common = sum over shared securities of the smaller of
   the two weights. 100% = identical portfolios. Securities are matched by
   CUSIP, else ISIN, else name.
C. Countries: from the first two letters of each security's ISIN (country of
   issue). Securities without an ISIN are "unknown".
D. What else is in the fund: weight by N-PORT asset category (EC = common
   equity, DBT = debt/sukuk, STIV = short-term investment vehicle, etc.).
   Anything that is not stock (or sukuk for SPSK) is flagged for a Shariah
   reading of the fund's documents; this script does not judge it.
E. How often the screen changes the fund: between consecutive snapshots,
   securities added and removed, and one-way weight turnover
   = 0.5 x sum |weight change| (includes price moves, so it is an upper bound
   on trading). Corporate actions (spin-offs, mergers, ticker changes) count
   as changes here; the author's index-reconstitution study found them to be a
   minority of changes.
F. Concentration over time: top-ten weight and effective number at every
   snapshot (for charts).

How to run:  python3 12_holdings_deep_dive.py
Output: printed tables and 12_holdings_deep_dive_results.xlsx
"""

import glob
import os
import re

import numpy as np
import pandas as pd

SEC_DIR = os.path.join("sec", "data")
EQUITY_FUNDS = ["SPUS", "HLAL", "MNZL", "AMGR", "AMEI", "SPTE", "SPWO", "UMMA", "AMEM", "SPRE"]


def key(row):
    c = row.get("cusip")
    if isinstance(c, str) and c.strip() and set(c.strip()) != {"0"} and c.strip().upper() != "N/A":
        return "C:" + c.strip().upper()
    i = row.get("isin")
    if isinstance(i, str) and i.strip():
        return "I:" + i.strip().upper()
    return "N:" + re.sub(r"\W+", " ", str(row.get("name", ""))).strip().upper()


def load():
    funds = {}
    for path in sorted(glob.glob(os.path.join(SEC_DIR, "holdings_*.csv"))):
        t = os.path.basename(path)[len("holdings_"):-4]
        df = pd.read_csv(path, dtype={"cusip": str, "isin": str})
        df["report_date"] = pd.to_datetime(df["report_date"])
        df["w"] = df["pct"].astype(float) / 100.0
        df["key"] = df.apply(key, axis=1)
        funds[t] = df
    return funds


def snapshot_stats(s):
    w = s.groupby("key")["w"].sum()
    w_pos = w[w > 0]
    eq = s[s["asset_cat"].isin(["EC", "EP"])]
    return {
        "holdings": int((w > 0).sum()),
        "top10_%": round(100 * w_pos.nlargest(10).sum(), 1),
        "effective_holdings": round(1 / (w_pos ** 2).sum(), 1) if len(w_pos) else np.nan,
        "largest": s.loc[s["w"].idxmax(), "name"] if len(s) else "",
        "largest_%": round(100 * s["w"].max(), 2) if len(s) else np.nan,
        "stock_%": round(100 * eq["w"].sum(), 1),
    }


def part_a(funds):
    rows = []
    for t, df in funds.items():
        last = df[df["report_date"] == df["report_date"].max()]
        row = {"fund": t, "snapshot": last["report_date"].iloc[0].date(),
               "snapshots_total": df["report_date"].nunique()}
        row.update(snapshot_stats(last))
        rows.append(row)
    return pd.DataFrame(rows).sort_values("effective_holdings")


def part_b(funds):
    latest = {t: df[df["report_date"] == df["report_date"].max()].groupby("key")["w"].sum()
              for t, df in funds.items() if t in EQUITY_FUNDS}
    names = list(latest)
    m = pd.DataFrame(index=names, columns=names, dtype=float)
    for a in names:
        for b in names:
            common = latest[a].index.intersection(latest[b].index)
            m.loc[a, b] = round(100 * np.minimum(latest[a][common], latest[b][common]).sum(), 1)
    return m


def part_c(funds):
    rows = []
    for t, df in funds.items():
        last = df[df["report_date"] == df["report_date"].max()].copy()
        last["country"] = last["isin"].fillna("").str[:2].replace("", "unknown")
        c = last.groupby("country")["w"].sum().sort_values(ascending=False) * 100
        row = {"fund": t, "US_%": round(c.get("US", 0.0), 1)}
        top = c.drop("US", errors="ignore").head(5)
        row["other_top_countries"] = ", ".join(f"{k} {v:.1f}%" for k, v in top.items())
        rows.append(row)
    return pd.DataFrame(rows)


def part_d(funds):
    rows = []
    for t, df in funds.items():
        last = df[df["report_date"] == df["report_date"].max()]
        cats = last.groupby(last["asset_cat"].fillna("none"))["w"].sum() * 100
        expected = {"DBT"} if t == "SPSK" else {"EC", "EP"}
        other = cats.drop(list(expected & set(cats.index)), errors="ignore")
        other_names = last[~last["asset_cat"].isin(expected)].nlargest(5, "w")
        rows.append({
            "fund": t,
            "categories": ", ".join(f"{k} {v:.1f}%" for k, v in cats.sort_values(ascending=False).items()),
            "not_stock_or_sukuk_%": round(other.sum(), 2),
            "largest_other_items": "; ".join(f"{n} ({100*w:.2f}%)" for n, w in zip(other_names["name"], other_names["w"])),
        })
    return pd.DataFrame(rows)


def part_e(funds):
    rows, per_year = [], []
    for t, df in funds.items():
        dates = sorted(df["report_date"].unique())
        for a, b in zip(dates[:-1], dates[1:]):
            wa = df[df["report_date"] == a].groupby("key")["w"].sum()
            wb = df[df["report_date"] == b].groupby("key")["w"].sum()
            wa, wb = wa[wa > 0], wb[wb > 0]
            added = len(wb.index.difference(wa.index))
            removed = len(wa.index.difference(wb.index))
            allk = wa.index.union(wb.index)
            turnover = 0.5 * (wb.reindex(allk, fill_value=0) - wa.reindex(allk, fill_value=0)).abs().sum()
            rows.append({"fund": t, "from": pd.Timestamp(a).date(), "to": pd.Timestamp(b).date(),
                         "added": added, "removed": removed, "weight_turnover_%": round(100 * turnover, 1)})
    e = pd.DataFrame(rows)
    if len(e):
        e["year"] = pd.to_datetime(e["to"]).dt.year
        per_year = (e.groupby(["fund", "year"])
                     .agg(added=("added", "sum"), removed=("removed", "sum"),
                          weight_turnover_pct=("weight_turnover_%", "sum"), snapshot_pairs=("added", "size"))
                     .reset_index())
        summary = (e.groupby("fund")
                     .agg(years=("to", lambda x: (pd.to_datetime(x).max() - pd.to_datetime(e.loc[x.index, "from"]).min()).days / 365.25),
                          added=("added", "sum"), removed=("removed", "sum"),
                          weight_turnover_pct=("weight_turnover_%", "sum"))
                     .reset_index())
        summary["added_per_year"] = (summary["added"] / summary["years"]).round(1)
        summary["removed_per_year"] = (summary["removed"] / summary["years"]).round(1)
        summary["weight_turnover_per_year_%"] = (summary["weight_turnover_pct"] / summary["years"]).round(1)
        summary["years"] = summary["years"].round(1)
    else:
        per_year, summary = pd.DataFrame(), pd.DataFrame()
    return e, per_year, summary


def part_f(funds):
    rows = []
    for t, df in funds.items():
        for d, s in df.groupby("report_date"):
            st = snapshot_stats(s)
            rows.append({"fund": t, "date": d.date(), "top10_%": st["top10_%"],
                         "effective_holdings": st["effective_holdings"], "holdings": st["holdings"]})
    return pd.DataFrame(rows)


def main():
    funds = load()
    if not funds:
        raise SystemExit("No holdings files found in sec/data/. Run 09_download_holdings_from_sec.py first.")
    a = part_a(funds)
    b = part_b(funds)
    c = part_c(funds)
    d = part_d(funds)
    e, e_year, e_sum = part_e(funds)
    f = part_f(funds)

    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 40)
    pd.set_option("display.max_colwidth", 90)
    print("\n=== A. Concentration (latest snapshot) ===")
    print(a.to_string(index=False))
    print("\n=== B. Overlap between funds (% of portfolio held in common) ===")
    print(b.to_string())
    print("\n=== C. Countries (by ISIN) ===")
    print(c.to_string(index=False))
    print("\n=== D. What is in the fund besides stocks (sukuk for SPSK) ===")
    print(d.to_string(index=False))
    print("\n=== E. How often the fund changes (whole history) ===")
    print(e_sum.to_string(index=False))

    with pd.ExcelWriter("12_holdings_deep_dive_results.xlsx") as xl:
        a.to_excel(xl, sheet_name="A_concentration", index=False)
        b.to_excel(xl, sheet_name="B_overlap")
        c.to_excel(xl, sheet_name="C_countries", index=False)
        d.to_excel(xl, sheet_name="D_non_stock_items", index=False)
        e_sum.to_excel(xl, sheet_name="E_changes_summary", index=False)
        e_year.to_excel(xl, sheet_name="E_changes_by_year", index=False)
        e.to_excel(xl, sheet_name="E_changes_by_snapshot", index=False)
        f.to_excel(xl, sheet_name="F_concentration_over_time", index=False)
    print("\nSaved: 12_holdings_deep_dive_results.xlsx")


if __name__ == "__main__":
    main()
