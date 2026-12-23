"""
28 - Build the public data release of The Halal ETF Report 2026
================================================================

Reads the study's result files (steps 02-05, 11-13, 19-23) and the hand-collected
facts (etf_facts.csv), and writes a versioned data release:

    data_release/
        01_etf_master.csv            one row per fund: identity, fees, size, Shariah governance, risk, cost, score, goal
        02_risk_and_returns.csv      volatility, drawdown, growth, Sharpe, correlation, beta, yield
        03_holdings_concentration.csv  concentration (latest filing) and its history, filing by filing
        04_overlap_matrix.csv        share of the portfolio two funds hold in common
        05_canadian_cost_model.csv   every component of the all-in Canadian cost, with the assumptions
        06_portfolio_simulations.csv the goal portfolios: summary results
        07_nport_filings.csv         every SEC N-PORT report used: fund, series, report date, accession number
        08_sukuk_fund_check.csv      SPSK holdings by name (step 29): issuers the filings cannot identify as sukuk
        Halal_ETF_Report_2026_data.xlsx   all of the above in one workbook, with definitions
        DATA_DICTIONARY.md           every variable: definition, unit, source, date, observed/estimated/assumed
        SHA256SUMS.txt               checksums, so a reader can tell the release has not changed

Nothing here is new research: every value is copied from a result file, so the release and the
report cannot disagree. Run after the study scripts:  python3 28_build_data_release.py
"""
import hashlib
import os
import re
import sys

import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = os.path.join(SRC, "data_release")
RELEASE = "2026-r3"                # edition year - release number (independent of the report version)
                                   # r2 (20 Dec. 2026): Shariah scores corrected for MNZL and the SP Funds (report v8.1, change G)
DATA_TO = "2026-12-10"

_text = sorted((d for d in os.listdir(SRC) if re.fullmatch(r"report_text_v\d+(_\d+)?", d)),
               key=lambda d: tuple(int(x) for x in d[13:].split("_")))   # v8 < v8_1 < v9
if _text:                                   # the newest version's text folder holds fund names and issuers
    sys.path.insert(0, os.path.join(SRC, _text[-1]))
from fund_text import FUNDS, ORDER  # noqa: E402  (fund names, issuers, listing, launch)


def rd(f, s):
    return pd.read_excel(os.path.join(SRC, f), sheet_name=s)


def purif_public(v):
    """Public category for the purification status (the facts file keeps working notes)."""
    v = str(v)
    if v.startswith("published"):
        return "published"
    if v.startswith("ASSUMED"):
        return "assumed: 5% of dividends (no rate published)"
    if v.startswith("no distribution"):
        return "no distribution yet"
    if v.startswith("none required"):
        return "none required (asset-based sukuk)"
    if v.startswith("no income"):
        return "no income (gold)"
    return v


facts = pd.read_csv(os.path.join(SRC, "etf_facts.csv")).set_index("ticker")
buckets = rd("02_risk_profile_and_buckets_results.xlsx", "6_bucket_assignment").set_index("ticker")
cost = rd("03_all_in_canadian_cost_results.xlsx", "1_all_in_cost").set_index("ticker")
score = rd("04_quality_scorecard_results.xlsx", "1_scorecard").set_index("ticker")
rank_main = rd("04_quality_scorecard_results.xlsx", "2_ranking_MAIN").set_index("ticker")
ranks = rd("13_rankings_results.xlsx", "0_all_metrics").set_index("fund")
conc = rd("12_holdings_deep_dive_results.xlsx", "A_concentration").set_index("fund")
ovl = rd("12_holdings_deep_dive_results.xlsx", "B_overlap"); ovl = ovl.set_index(ovl.columns[0])
ctime = rd("12_holdings_deep_dive_results.xlsx", "F_concentration_over_time")
ports = rd("05_goal_portfolios_results.xlsx", "1_portfolios")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- 01 master
rows = []
for t in ORDER:
    f, sc, c, r = FUNDS[t], score.loc[t], cost.loc[t], ranks.loc[t]
    rows.append({
        "ticker": t,
        "fund_name": f["name"].replace("\\&", "&"),
        "issuer": f["issuer"].replace("\\&", "&"),
        "listing_country": "Canada" if facts.loc[t, "listing_currency"] == "CAD" else "United States",
        "trading_currency": facts.loc[t, "listing_currency"],
        "launch_date": r["launch"],
        "age_years": round(r["age_years"], 2),
        "asset_type": "gold trust" if t in ("GLDM", "IAU", "SGOL") else "sukuk" if t == "SPSK" else "REIT equity" if t == "SPRE" else "equity",
        "mer_pct": facts.loc[t, "mer_pct"],
        "aum_usd_m": round(r["aum_usd_m"], 1),
        "median_daily_dollar_volume_usd_m": round(r["median_daily_dollar_volume_usd_m"], 2),
        "holdings": facts.loc[t, "holdings"],
        "top10_weight_pct": round(sc["top10_%"], 2),
        "effective_holdings": round(conc.loc[t, "effective_holdings"], 1) if t in conc.index else None,
        "shariah_board_score_0_2": int(sc["A1_board"]),
        "shariah_audit_score_0_2": int(sc["A2_audit"]),
        "shariah_screen_score_0_2": int(sc["A3_screen"]),
        "purification_disclosure_score_0_2": int(sc["A4_purification"]),
        "purification_status": purif_public(facts.loc[t, "purification_status"]),
        "volatility_cad_pct": round(r["volatility_%"], 2),
        "volatility_note": "estimated: under three years of data" if pd.notna(r["volatility_note"]) else "",
        "all_in_cost_tfsa_standard_pct": round(c["ALL_IN_standard_%"], 3),
        "quality_score": int(sc["TOTAL"]),
        "quality_score_before_shariah_gate": int(sc["TOTAL_uncapped"]),
        "goal_bucket": rank_main.loc[t, "bucket_MAIN"],
        "rank_in_goal": int(rank_main.loc[t, "rank_in_bucket"]),
    })
master = pd.DataFrame(rows)

# ---------------------------------------------------------------- 02 risk and returns
rr = pd.DataFrame({
    "ticker": ORDER,
    "volatility_cad_pct": [ranks.loc[t, "volatility_%"] for t in ORDER],
    "max_drawdown_cad_pct": [buckets.loc[t, "full_history_max_dd_%"] for t in ORDER],
    "cagr_3y_cad_pct": [ranks.loc[t, "cagr_3y_%"] for t in ORDER],
    "cagr_since_launch_cad_pct": [ranks.loc[t, "cagr_since_launch_%"] for t in ORDER],
    "sharpe_3y": [ranks.loc[t, "sharpe_3y"] for t in ORDER],
    "sharpe_3y_95_low": [ranks.loc[t, "sharpe_95%_low"] for t in ORDER],
    "sharpe_3y_95_high": [ranks.loc[t, "sharpe_95%_high"] for t in ORDER],
    "corr_with_spus_daily": [buckets.loc[t, "corr_with_SPUS"] for t in ORDER],
    "beta_vs_spy": [buckets.loc[t, "beta_vs_SPY"] for t in ORDER],
    "yield_12m_pct": [buckets.loc[t, "yield_12m_%"] for t in ORDER],
    "history_years": [buckets.loc[t, "history_years"] for t in ORDER],
})

# ---------------------------------------------------------------- 03-06
conc_out = conc.reset_index().rename(columns={"fund": "ticker"})
ctime_out = ctime.copy()
ctime_out.insert(0, "series", "history")
ovl_out = ovl.copy(); ovl_out.index.name = "ticker"
cost_out = cost.reset_index()
cost_out["purification_rate_status"] = cost_out["purification_rate_status"].map(purif_public)
port_out = ports.copy()
byf = rd("20_shariah_compliance_in_filings_results.xlsx", "2_by_filing")
nport_list = (byf.assign(accession=byf["file"].str.replace(".xml", "", regex=False))
                 [["fund", "series", "report_date", "accession", "net_assets_usd"]].sort_values(["fund", "report_date"]))
suk_summary = rd("29_sukuk_fund_holdings_check_results.xlsx", "1_summary")
suk_issuers = rd("29_sukuk_fund_holdings_check_results.xlsx", "3_unidentified_issuers").rename(
    columns={"issuer_key": "issuer_as_filed", "entries": "holding_entries", "max_pct": "max_pct_of_fund"})

files = {
    "01_etf_master.csv": master,
    "02_risk_and_returns.csv": rr,
    "03_holdings_concentration.csv": conc_out,
    "03b_concentration_history.csv": ctime_out,
    "04_overlap_matrix.csv": ovl_out.reset_index(),
    "05_canadian_cost_model.csv": cost_out,
    "06_portfolio_simulations.csv": port_out,
    "07_nport_filings.csv": nport_list,
    "08_sukuk_fund_check.csv": suk_issuers,
}
for name, df in files.items():
    df.to_csv(os.path.join(OUT, name), index=False)

# ---------------------------------------------------------------- dictionary
D = [
    # (variable, file, definition, unit, source, type)
    ("ticker", "all", "Exchange ticker of the fund", "text", "Exchange listing", "observed"),
    ("fund_name, issuer", "01", "Fund's legal name and sponsor", "text", "Prospectus and fund page", "observed"),
    ("listing_country, trading_currency", "01", "Where the fund is listed and the currency it trades in", "text", "Exchange listing", "observed"),
    ("launch_date, age_years", "01", "First trading day; years from launch to the data date", "date; years", "Yahoo Finance price history", "observed"),
    ("asset_type", "01", "Equity, REIT equity, sukuk or gold trust", "category", "Prospectus", "observed"),
    ("mer_pct", "01", "Management expense ratio as published (e.g. 0.565 for WSHR)", "% of assets per year", "Fund documents, Dec. 2026 (etf_facts.csv)", "observed"),
    ("aum_usd_m", "01", "Assets under management", "US$ million", "Fund pages, Nov.-Dec. 2026 (step 13)", "observed"),
    ("median_daily_dollar_volume_usd_m", "01", "Median of daily price x volume over the last 252 trading days", "US$ million per day", "Yahoo Finance (step 13)", "observed"),
    ("holdings", "01", "Number of holdings in the latest holdings list", "count", "Fund pages / SEC N-PORT (etf_facts.csv)", "observed"),
    ("top10_weight_pct", "01", "Sum of the weights of the ten largest holdings", "% of net assets", "Latest holdings list (step 04)", "observed"),
    ("effective_holdings", "01, 03", "1 / sum of squared weights: the number of equal holdings the fund behaves like", "count", "Latest SEC N-PORT filing (step 12)", "estimated"),
    ("shariah_*_score_0_2", "01", "Scorecard lines A1-A4: 0 none, 1 partial, 2 full (rules in Appendix A)", "0-2", "Prospectuses, Shariah certificates (step 04)", "observed (scored)"),
    ("purification_status", "01", "Whether the purification rate is published, assumed (5%), not yet needed, or not applicable", "text", "Fund documents (etf_facts.csv)", "observed / assumed"),
    ("volatility_cad_pct", "01, 02", "Annualized standard deviation of daily total returns in CAD, 20 Dec. 2023 to 10 Dec. 2026 (shorter for young funds)", "% per year", "Yahoo Finance (step 13)", "estimated"),
    ("volatility_note", "01", "Flag for funds with under three years of data", "text", "Step 13", "observed"),
    ("max_drawdown_cad_pct", "02", "Largest fall from a previous peak, whole history, total return in CAD", "%", "Yahoo Finance (step 02)", "observed"),
    ("cagr_3y_cad_pct, cagr_since_launch_cad_pct", "02", "Compound annual growth rate of total return in CAD", "% per year", "Yahoo Finance (step 13)", "observed"),
    ("sharpe_3y, sharpe_3y_95_low/high", "02", "Annual return over volatility with a 0% risk-free rate, and its 95% range (Lo, 2002)", "ratio", "Step 13", "estimated"),
    ("corr_with_spus_daily, beta_vs_spy", "02", "Daily return correlation with SPUS; beta against SPY", "ratio", "Step 02", "estimated"),
    ("yield_12m_pct", "02", "Distributions of the last 12 months over the price", "%", "Yahoo Finance (step 02)", "observed"),
    ("*_pct in 05_canadian_cost_model", "05", "Components of the yearly all-in cost for a Canadian: MER, purification, withholding, conversion, spread", "% of the investment per year", "Step 03", "estimated (conversion 1.5% each way and some spreads assumed)"),
    ("all_in_cost_tfsa_standard_pct", "01, 05", "Total yearly cost in a TFSA through a standard brokerage conversion", "% per year", "Step 03", "estimated"),
    ("quality_score, quality_score_before_shariah_gate", "01", "Scorecard total (0-100) after and before the Shariah gate", "points", "Step 04", "observed (scored)"),
    ("goal_bucket, rank_in_goal", "01", "Investor goal assigned by the pre-written rules, and rank within it", "category; rank", "Steps 02 and 04", "observed (rule-based)"),
    ("overlap (04)", "04", "Share of the portfolio two funds hold in common: sum over stocks of the smaller weight", "% of portfolio", "Latest SEC N-PORT filings (step 12)", "observed"),
    ("portfolio results (06)", "06", "Total and annual return, volatility, drawdowns of the goal portfolios after each fund's ongoing costs, CAD (rebalancing trades not charged; the non-halal reference carries only its MERs)", "%", "Step 05", "estimated (simulation)"),
    ("accession, series, report_date (07)", "07", "Identifier of each N-PORT report on EDGAR, the fund's series code and the portfolio date it reports", "text; date", "SEC EDGAR (steps 09, 20)", "observed"),
    ("issuer_as_filed, holding_entries, max_pct_of_fund (08)", "08", "SPSK issuers whose names in the filings do not identify a sukuk: number of holding entries and largest weight", "text; count; % of fund", "SEC EDGAR (step 29)", "observed")
]
md = [f"# Data dictionary: The Halal ETF Report 2026 (release {RELEASE})", "",
      f"Data to {DATA_TO}. Every value is copied from the study's result files; the step number says which script produced it.",
      "Type: **observed** (read from a source), **estimated** (computed, with sampling error), **assumed** (a stated assumption, labelled in the report).",
      "Missing values are left blank: a fund too young for a measure, or a fund that does not file N-PORT (WSHR, gold trusts) for holdings-based measures.", "",
      "| Variable | File | Definition | Unit | Source | Type |", "|---|---|---|---|---|---|"]
md += [f"| `{a}` | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in D]
md += ["", "Research and education only; not investment advice. Licence: CC BY 4.0 (credit: Chowdhry, M. A., The Halal ETF Report 2026)."]
open(os.path.join(OUT, "DATA_DICTIONARY.md"), "w").write("\n".join(md) + "\n")

# ---------------------------------------------------------------- workbook
readme = pd.DataFrame({"The Halal ETF Report 2026 - data release": [
    f"Data release {RELEASE} (edition 2026, release {RELEASE.split('-r')[1]}), data to {DATA_TO}. Releases are numbered independently of the report's versions and never change once published.",
    "Author: Mohammad Azhan Chowdhry, Islamic Investment Research (ORCID 0009-0002-6599-5574).",
    "Every value is copied from the study's result files; see the Definitions sheet for units, sources and types.",
    "Research and education only; not investment advice. Check each fund's own documents before investing.",
    "Licence: CC BY 4.0. Cite: Chowdhry, M. A. (2026). The Halal ETF Report 2026."]})
defs = pd.DataFrame(D, columns=["variable", "file", "definition", "unit", "source", "type"])
with pd.ExcelWriter(os.path.join(OUT, "Halal_ETF_Report_2026_data.xlsx"), engine="openpyxl") as xl:
    readme.to_excel(xl, "Read me", index=False)
    master.to_excel(xl, "ETF master", index=False)
    rr.to_excel(xl, "Risk and returns", index=False)
    master[["ticker", "shariah_board_score_0_2", "shariah_audit_score_0_2", "shariah_screen_score_0_2",
            "purification_disclosure_score_0_2", "purification_status", "quality_score",
            "quality_score_before_shariah_gate"]].to_excel(xl, "Shariah governance", index=False)
    cost_out.to_excel(xl, "Canadian costs", index=False)
    conc_out.to_excel(xl, "Concentration", index=False)
    ovl_out.to_excel(xl, "Overlap")
    port_out.to_excel(xl, "Portfolios", index=False)
    nport_list.to_excel(xl, "SEC filings", index=False)
    suk_issuers.to_excel(xl, "Sukuk fund check", index=False)
    defs.to_excel(xl, "Definitions", index=False)
    for ws in xl.book.worksheets:                       # readable: frozen header, filters, widths
        ws.freeze_panes = "B2" if ws.title not in ("Read me", "Definitions") else "A2"
        if ws.title not in ("Read me",):
            ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(10, width + 2), 60)

# Excel files carry the time they were written; fix every timestamp so the same data gives the same bytes
import zipfile
wb_path = os.path.join(OUT, "Halal_ETF_Report_2026_data.xlsx")
with zipfile.ZipFile(wb_path) as zin:
    items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
fixed = f"{DATA_TO}T00:00:00Z"
with zipfile.ZipFile(wb_path, "w", zipfile.ZIP_DEFLATED) as zout:
    for name, data in items:
        if name == "docProps/core.xml":
            import re
            data = re.sub(rb"<dcterms:(created|modified)([^>]*)>[^<]*</dcterms:", lambda m: b"<dcterms:" + m.group(1) + m.group(2) + b">" + fixed.encode() + b"</dcterms:", data)
        zi = zipfile.ZipInfo(name, date_time=(2026, 12, 10, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zout.writestr(zi, data)

# ---------------------------------------------------------------- checksums
lines = []
for f in sorted(os.listdir(OUT)):
    if f == "SHA256SUMS.txt":
        continue
    h = hashlib.sha256(open(os.path.join(OUT, f), "rb").read()).hexdigest()
    lines.append(f"{h}  {f}")
open(os.path.join(OUT, "SHA256SUMS.txt"), "w").write("\n".join(lines) + "\n")
print(f"Saved data release {RELEASE} to {OUT}/ ({len(lines)} files)")
