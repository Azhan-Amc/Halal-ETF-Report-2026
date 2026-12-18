"""
29 - What does the sukuk fund (SPSK) actually hold? A check of every holding in its SEC filings
================================================================================================

Step 20 tests the equity funds for interest-bearing holdings by looking for debt-type entries
(asset category DBT or STIV). That test cannot be used for SPSK: sukuk are reported in the same
DBT category as conventional bonds. This step checks SPSK's holdings by name instead.

Reads:   sec/data/raw/SPSK/*.xml  (every N-PORT filing downloaded by step 09)
Rules fixed before running:
  conventional marker  name or title contains Treasury, money market, T-bill or bill,
                       government obligations or cash management
  sukuk identified     name or title contains sukuk, a sukuk programme word (SBSN /
                       Perusahaan Penerbit, trust certificates, ijara, wakala, murabaha,
                       mudaraba, musharaka, istisna), Shari'a or Islamic, or IsDB / IDB
  not identified       neither: the filing alone cannot show whether the holding is a sukuk
                       (often a special-purpose issuer whose name does not say so)
The study does not decide the Shariah status of any holding; it reports what the filing shows.

Writes:  29_sukuk_fund_holdings_check_results.xlsx (summary, by filing, every unidentified issuer)
How to run:  python3 29_sukuk_fund_holdings_check.py
"""
import glob
import os
import re
import xml.etree.ElementTree as ET

import pandas as pd

RAW = os.path.join("sec", "data", "raw", "SPSK")
CONVENTIONAL = re.compile(r"treasury|money market|t-?bill|\bbill\b|government obligations|cash management", re.I)
SUKUK = re.compile(r"sukuk|\bsuk\b|sbsn|perusahaan penerbit|trust cert|ijar|wakala|murabaha|mudaraba|musharaka|istisna|"
                   r"shari|islamic|\bisdb\b|\bidb\b", re.I)


def strip_ns(root):
    for el in root.iter():
        if "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


rows, unidentified = [], []
for f in sorted(glob.glob(os.path.join(RAW, "*.xml"))):
    root = strip_ns(ET.parse(f).getroot())
    date = root.findtext(".//repPdDate") or root.findtext(".//repPdEnd") or ""
    counts = {"conventional_marker": 0, "sukuk_identified": 0, "not_identified": 0}
    pct = dict.fromkeys(counts, 0.0)
    for h in root.iter("invstOrSec"):
        text = f"{h.findtext('name') or ''} | {h.findtext('title') or ''}"
        w = float(h.findtext("pctVal") or 0)
        kind = ("conventional_marker" if CONVENTIONAL.search(text) else
                "sukuk_identified" if SUKUK.search(text) else "not_identified")
        counts[kind] += 1
        pct[kind] += w
        if kind == "not_identified":
            unidentified.append({"filing": os.path.basename(f), "date": date,
                                 "issuer": (h.findtext("name") or "").strip(), "pct_of_fund": w})
    rows.append({"filing": os.path.basename(f), "date": date, **{f"n_{k}": v for k, v in counts.items()},
                 **{f"pct_{k}": round(v, 3) for k, v in pct.items()}})

by_filing = pd.DataFrame(rows).sort_values("date")
un = pd.DataFrame(unidentified)
summary = pd.DataFrame([{
    "filings": len(by_filing),
    "first": by_filing["date"].min(), "last": by_filing["date"].max(),
    "holding_entries": int(by_filing[["n_conventional_marker", "n_sukuk_identified", "n_not_identified"]].sum().sum()),
    "entries_conventional_marker": int(by_filing["n_conventional_marker"].sum()),
    "entries_sukuk_identified": int(by_filing["n_sukuk_identified"].sum()),
    "entries_not_identified": int(by_filing["n_not_identified"].sum()),
    "issuer_spellings_not_identified": int(un["issuer"].str.upper().str.replace(r"\s+", " ", regex=True).nunique()) if len(un) else 0,
    # the same issuer is spelled several ways across filings (e.g. SUCI SECOND INVEST CO / INVESTMENT CO):
    # group by the first two words of the name
    "issuers_not_identified": int(un["issuer"].str.upper().str.split().str[:2].str.join(" ").nunique()) if len(un) else 0,
    "max_pct_not_identified_in_a_filing": round(by_filing["pct_not_identified"].max(), 2),
    "median_pct_not_identified": round(by_filing["pct_not_identified"].median(), 2),
}])
issuers = (un.assign(issuer_key=un["issuer"].str.upper().str.replace(r"\s+", " ", regex=True))
             .groupby("issuer_key").agg(entries=("filing", "size"), max_pct=("pct_of_fund", "max"))
             .sort_values("entries", ascending=False).reset_index()) if len(un) else pd.DataFrame()

with pd.ExcelWriter("29_sukuk_fund_holdings_check_results.xlsx") as xl:
    summary.to_excel(xl, sheet_name="1_summary", index=False)
    by_filing.to_excel(xl, sheet_name="2_by_filing", index=False)
    issuers.to_excel(xl, sheet_name="3_unidentified_issuers", index=False)
print(summary.T.to_string(header=False))
print("\nIssuers whose names do not identify a sukuk:")
print(issuers.to_string(index=False))
print("\nSaved: 29_sukuk_fund_holdings_check_results.xlsx")
