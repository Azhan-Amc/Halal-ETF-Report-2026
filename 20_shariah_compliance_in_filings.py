"""
Step 20 - Shariah rules in practice: what the SEC filings show (Part III, study 9)

Reads every cached N-PORT filing (sec/data/raw/<TICKER>/*.xml, downloaded by step 09) and checks,
filing by filing, the things a Shariah policy forbids or limits and that a fact sheet never shows:

  1. Securities lending   - holdings flagged as on loan (isLoanByFund = Y) or with lending collateral
  2. Borrowing            - amounts payable to banks or others (amtPayOneYr*/amtPayAftOneYr*)
  3. Derivatives          - holdings in derivative categories (asset category DE, DCO, DFE, DIR, DO ...)
  4. Interest-bearing     - money-market funds, Treasury bills or other debt in an EQUITY fund
                            (asset category STIV, DBT, or names with 'Treasury', 'Money Market',
                             'Government Obligations', 'Bill')
  5. Cash                 - cash not reported in a category (cshNotRptdInCorD) as % of net assets

Writes: 20_shariah_compliance_in_filings_results.xlsx (one row per fund per filing, a summary per fund,
        and the list of every flagged holding), printed summary.
"""

import glob
import os
import re
import xml.etree.ElementTree as ET

import pandas as pd

RAW = os.path.join("sec", "data", "raw")
EQUITY_FUNDS = ["SPUS", "HLAL", "MNZL", "SPWO", "UMMA", "SPTE", "SPRE", "AMGR", "AMEI", "AMEM"]
DERIV_CATS = {"DCO", "DCR", "DE", "DFE", "DIR", "DO", "SN"}
INTEREST_WORDS = re.compile(r"treasury|money market|government obligations|\bt-?bill|\bbill\b|govt|cash management", re.I)


def strip_ns(root):
    for el in root.iter():
        if "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def num(el, tag):
    x = el.find(f".//{tag}")
    try:
        return float(x.text)
    except (AttributeError, TypeError, ValueError):
        return 0.0


def txt(el, tag):
    x = el.find(f".//{tag}")
    return x.text.strip() if x is not None and x.text else ""


def main():
    rows, flags = [], []
    for fund in sorted(os.listdir(RAW)):
        series_seen = {}
        for path in sorted(glob.glob(os.path.join(RAW, fund, "*.xml"))):
            root = strip_ns(ET.parse(path).getroot())
            gen, info = root.find(".//genInfo"), root.find(".//fundInfo")
            series, date = txt(gen, "seriesId"), txt(gen, "repPdDate")
            series_seen.setdefault(series, 0)
            series_seen[series] += 1
            na = num(info, "netAssets") or float("nan")
            borrow = sum(num(info, t) for t in ["amtPayOneYrBanksBorr", "amtPayOneYrCtrldComp", "amtPayOneYrOthAffil",
                                                 "amtPayOneYrOther", "amtPayAftOneYrBanksBorr", "amtPayAftOneYrCtrldComp",
                                                 "amtPayAftOneYrOthAffil", "amtPayAftOneYrOther"])
            on_loan = coll = deriv = interest = 0.0
            n_loan = n_deriv = n_int = 0
            for s in root.iter("invstOrSec"):
                name, cat, pct = txt(s, "name"), txt(s, "assetCat"), num(s, "pctVal")
                if txt(s, "isLoanByFund").upper() == "Y":
                    on_loan += pct; n_loan += 1
                    flags.append({"fund": fund, "date": date, "check": "on loan", "holding": name, "asset_cat": cat, "pct": pct})
                if txt(s, "isCashCollateral").upper() == "Y" or txt(s, "isNonCashCollateral").upper() == "Y":
                    coll += pct
                    flags.append({"fund": fund, "date": date, "check": "lending collateral", "holding": name, "asset_cat": cat, "pct": pct})
                if cat in DERIV_CATS or s.find(".//derivativeInfo") is not None:
                    deriv += pct; n_deriv += 1
                    flags.append({"fund": fund, "date": date, "check": "derivative", "holding": name, "asset_cat": cat, "pct": pct})
                if fund in EQUITY_FUNDS and (cat in {"STIV", "DBT"} or (cat != "EC" and INTEREST_WORDS.search(name))):
                    interest += pct; n_int += 1
                    flags.append({"fund": fund, "date": date, "check": "interest-bearing?", "holding": name, "asset_cat": cat, "pct": pct})
            rows.append({"fund": fund, "series": series, "report_date": date, "net_assets_usd": na,
                         "pct_on_loan": round(on_loan, 4), "pct_lending_collateral": round(coll, 4),
                         "borrowings_usd": borrow, "pct_derivatives": round(deriv, 4), "n_derivatives": n_deriv,
                         "pct_interest_bearing": round(interest, 4), "n_interest_bearing": n_int,
                         "pct_cash_not_in_holdings": round(100 * num(info, "cshNotRptdInCorD") / na, 3) if na == na else None,
                         "file": os.path.basename(path)})
    df = pd.DataFrame(rows)
    # keep the fund's own series only (some trust filings list another series)
    main_series = df.groupby("fund")["series"].agg(lambda s: s.value_counts().index[0])
    df = df[df["series"] == df["fund"].map(main_series)]
    df = df.sort_values(["fund", "report_date"]).drop_duplicates(["fund", "report_date"], keep="last")
    fl = pd.DataFrame(flags)
    if len(fl):
        fl = fl[fl.apply(lambda r: (r["fund"], r["date"]) in set(zip(df["fund"], df["report_date"])), axis=1)]

    summ = df.groupby("fund").agg(
        filings=("report_date", "count"), first=("report_date", "min"), last=("report_date", "max"),
        filings_with_loans=("pct_on_loan", lambda s: int((s > 0).sum())),
        max_pct_on_loan=("pct_on_loan", "max"),
        filings_with_borrowing=("borrowings_usd", lambda s: int((s > 0).sum())),
        filings_with_derivatives=("n_derivatives", lambda s: int((s > 0).sum())),
        max_pct_derivatives=("pct_derivatives", "max"),
        filings_with_interest_bearing=("n_interest_bearing", lambda s: int((s > 0).sum())),
        max_pct_interest_bearing=("pct_interest_bearing", "max"),
        median_pct_cash=("pct_cash_not_in_holdings", "median"),
        max_pct_cash=("pct_cash_not_in_holdings", "max"),
    ).reset_index()

    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print("\n=== Summary per fund (all N-PORT filings) ===")
    print(summ.to_string(index=False))
    if len(fl):
        print("\n=== Flagged holdings (latest 40) ===")
        print(fl.sort_values("date").tail(40).to_string(index=False))
        print("\nFlag counts:")
        print(fl.groupby(["fund", "check"]).size().to_string())
    with pd.ExcelWriter("20_shariah_compliance_in_filings_results.xlsx") as xl:
        summ.to_excel(xl, sheet_name="1_summary", index=False)
        df.to_excel(xl, sheet_name="2_by_filing", index=False)
        (fl if len(fl) else pd.DataFrame({"note": ["nothing flagged"]})).to_excel(xl, sheet_name="3_flagged_holdings", index=False)
    print("\nSaved: 20_shariah_compliance_in_filings_results.xlsx")


if __name__ == "__main__":
    main()
