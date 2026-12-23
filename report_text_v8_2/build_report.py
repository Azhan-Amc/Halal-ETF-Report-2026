"""
Builds the Halal ETF Report (LaTeX) from the study's result files.

Every number on the fund pages and in the results part is read from:
  02_risk_profile_and_buckets_results.xlsx, 03_all_in_canadian_cost_results.xlsx,
  04_quality_scorecard_results.xlsx (v2), 05_goal_portfolios_results.xlsx,
  etf_facts.csv, tracking_difference_from_fact_sheets.csv, 01_download_etf_prices_check.csv
The written text per fund is in fund_text.py; the primer is in primer.tex.
"""

import math
import os
import sys

import pandas as pd

from fund_text import FUNDS, ORDER

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = "halal_etf_report.tex"


def rd(name, sheet=None):
    return pd.read_excel(os.path.join(SRC, name), sheet_name=sheet)


risk_full = rd("02_risk_profile_and_buckets_results.xlsx", "2_full_history_CAD").set_index("ticker")
risk_common = rd("02_risk_profile_and_buckets_results.xlsx", "1_common_window_CAD").set_index("ticker")
buckets = rd("02_risk_profile_and_buckets_results.xlsx", "6_bucket_assignment").set_index("ticker")
young = rd("02_risk_profile_and_buckets_results.xlsx", "3_young_funds").set_index("ticker")
corr = rd("02_risk_profile_and_buckets_results.xlsx", "4_correlations_USD").set_index("Unnamed: 0")
cost = rd("03_all_in_canadian_cost_results.xlsx", "1_all_in_cost").set_index("ticker")
score = rd("04_quality_scorecard_results.xlsx", "1_scorecard").set_index("ticker")
rank_main = rd("04_quality_scorecard_results.xlsx", "2_ranking_MAIN").set_index("ticker")
rank_alt = rd("04_quality_scorecard_results.xlsx", "3_ranking_ALT").set_index("ticker")
port = rd("05_goal_portfolios_results.xlsx", "1_portfolios")
facts = pd.read_csv(os.path.join(SRC, "etf_facts.csv")).set_index("ticker")
td = pd.read_csv(os.path.join(SRC, "tracking_difference_from_fact_sheets.csv")).set_index("ticker")


def f1(x, sign=False, pct=True):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "--"
    s = f"{x:+.1f}" if sign else f"{x:.1f}"
    s = s.replace("-", "$-$") if s.startswith("-") else s
    return s + ("\\%" if pct else "")


def half_up(x, d):
    """Round half away from zero on the decimal value (0.815 -> 0.82), the convention used in every table and figure."""
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(1).scaleb(-d)
    return float(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def f2(x, pct=True):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "--"
    return f"{half_up(x, 2):.2f}" + ("\\%" if pct else "")


def mer_s(x, pct=True):
    """A fee as published: 0.565 stays 0.565, 0.5 shows as 0.50."""
    s_ = f"{x:.3f}".rstrip("0")
    s_ = s_ if len(s_.split(".")[1]) >= 2 else f"{x:.2f}"
    return s_ + ("\\%" if pct else "")


PURIF = {"published": "published", "ASSUMED": "assumed 5\\%", "no distribution": "no distribution yet",
         "none required": "none (sukuk)", "no income": "no income"}


def purif_kind(t):
    st = str(facts.loc[t, "purification_status"])
    for k, v in PURIF.items():
        if st.startswith(k):
            return v
    return "see text"


def date(x):
    if isinstance(x, str):
        return x
    return pd.Timestamp(x).strftime("%b.\\ %Y").replace("May.\\", "May")


BUCKET_NAME = {"G1": "G1 Preserve", "G2": "G2 Income", "G3": "G3 Core growth",
               "G4": "G4 Aggressive", "G5": "G5 Diversifier"}


def pts(x):
    if isinstance(x, float) and math.isnan(x):
        return "n/a"
    return f"{int(x)}"


def gate_note(sc):
    if "TOTAL_uncapped" in sc and sc["TOTAL_uncapped"] != sc["TOTAL"]:
        return f"$^{{\\dagger}}$ \\newline {{\\scriptsize $^{{\\dagger}}${sc['TOTAL_uncapped']:.0f} before the Shariah gate}}"
    return ""


def fund_page(t):
    d = FUNDS[t]
    fa = facts.loc[t]
    rf = risk_full.loc[t]
    bk = buckets.loc[t]
    co = cost.loc[t]
    sc = score.loc[t]
    rm = rank_main.loc[t]
    ra = rank_alt.loc[t]
    in_common = t in risk_common.index
    is_young = t in young.index

    mer = mer_s(fa["mer_pct"])
    aum = fa["aum_usd_m"]
    aum_s = "large (over US\\$5 billion)" if t in ("GLDM", "IAU", "SGOL") else (
        f"about US\\${aum:,.0f} million".replace(",", "{,}") if aum >= 10 else f"about US\\${aum:.1f} million")
    if t == "WSHR":
        aum_s = "about CA\\$494 million"
    holdings_s = "--" if t in ("GLDM", "IAU", "SGOL") else f"{int(fa['holdings'])}; top ten {fa['top10_pct']:.1f}\\%"

    L = []
    L.append("\\clearpage")
    L.append(f"\\section{{{t} \\textmd{{--- {d['name']}}}}}")
    L.append(f"\\label{{fund:{t}}}")
    L.append(f"{{\\large\\itshape {d['tag']}\\par}}\\medskip")
    L.append("\\begin{factbox}")
    L.append("\\begin{tabularx}{\\linewidth}{@{}>{\\bfseries}p{3.1cm}>{\\raggedright\\arraybackslash}X>{\\bfseries}p{2.9cm}>{\\raggedright\\arraybackslash}X@{}}")
    L.append(f"Issuer & {d['issuer']} & Inception & {d['launch']} \\\\")
    L.append(f"Listing & {d['listing']} & MER & {mer} \\\\")
    L.append(f"Assets & {aum_s} & Holdings & {holdings_s} \\\\")
    L.append(f"Strategy & \\multicolumn{{3}}{{l}}{{\\parbox[t]{{12.2cm}}{{{d['strategy']}}}}} \\\\")
    L.append(f"Rebalancing & {d['rebalance']} & Distributions & {d['distribution']} \\\\")
    L.append(f"Shariah & \\multicolumn{{3}}{{l}}{{\\parbox[t]{{12.2cm}}{{{d['shariah']}}}}} \\\\")
    L.append(f"Purification & \\multicolumn{{3}}{{l}}{{\\parbox[t]{{12.2cm}}{{{d['purification']}}}}} \\\\")
    goal = BUCKET_NAME[rm["group"]]
    L.append(f"Goal (this report) & {goal}, rank {int(rm['rank_in_bucket'])} & Quality score & {sc['TOTAL']:.0f} / 100{gate_note(sc)} \\\\")
    L.append("\\end{tabularx}")
    L.append("\\end{factbox}")

    L.append("\\begin{verdict}")
    L.append(f"\\textbf{{Best for.}} {d['best_for']}\\par\\smallskip")
    L.append(f"\\textbf{{Not for.}} {d['not_for']}\\par\\smallskip")
    L.append(f"\\textbf{{Watch.}} {d['watch']}")
    L.append("\\end{verdict}")
    L.append("\\subsection*{What it is}")
    L.append(d["what"])
    L.append("\\subsection*{How it is built}")
    L.append(d["how"])
    L.append("\\subsection*{Shariah structure}")
    L.append(d["shariah_text"])

    # chart: second page of the fund's two-page spread
    L.append("\\clearpage")
    L.append(f"\\noindent{{\\color{{iirblue}}\\bfseries\\large {t} \\textmd{{--- the numbers}}}}\\par\\vspace{{-2pt}}")
    L.append("\\begin{center}")
    L.append(f"\\includegraphics[width=0.80\\linewidth]{{profiles/{t}.png}}\\\\[-2pt]")
    ref = {"SPUS": "SPY", "HLAL": "SPY", "MNZL": "SPY", "AMGR": "SPY", "AMEI": "SPY", "SPSK": "BND"}.get(t, "ACWI")
    start_note = " (chart starts in March 2008, when ACWI begins)" if t == "IAU" else ""
    L.append(f"{{\\footnotesize Growth of 1 CAD since launch{start_note} and fall from previous peak, total return in CAD. "
             f"Dashed line: {ref}, a conventional (not halal) market shown only as a measuring stick.}}")
    L.append("\\end{center}")

    # risk + cost side by side
    L.append("\\noindent\\begin{minipage}[t]{0.49\\linewidth}")
    L.append("\\subsection*{Risk (CAD)}")
    L.append("\\footnotesize\\begin{tabularx}{\\linewidth}{@{}Xr@{}}\\toprule")
    L.append(f"History & {rf['years']:.1f} years \\\\")
    L.append(f"Annual return since launch & {f1(rf['annual_return_%']) if rf['years'] >= 1 else 'under 1 year'} \\\\")
    L.append(f"Volatility since launch & {f1(rf['volatility_%'])} \\\\")
    if in_common:
        L.append(f"Volatility, Dec.\\ 2023--Dec.\\ 2026 & {f1(risk_common.loc[t, 'volatility_%'])} \\\\")
    elif is_young:
        L.append(f"Volatility, estimated$^{{*}}$ & {f1(young.loc[t, 'estimated_vol_%'])} \\\\")
    L.append(f"Worst fall & {f1(rf['max_drawdown_%'])} \\\\")
    L.append(f"\\quad from peak to low & {date(rf['dd_peak'])} -- {date(rf['dd_trough'])} \\\\")
    rec = rf["recovered_on"]
    L.append(f"\\quad recovered & {'not yet' if rec == 'not yet' else date(rec)} \\\\")
    L.append(f"Worst 12 months & {f1(rf['worst_12m_%'])} \\\\")
    L.append(f"Correlation with SPUS (daily) & {bk['corr_with_SPUS']:.2f} \\\\")
    L.append(f"12-month yield & {f2(bk['yield_12m_%'])} \\\\")
    L.append("\\bottomrule\\end{tabularx}")
    if is_young:
        L.append("\\par{\\scriptsize $^{*}$Young fund: volatility relative to "
                 f"{young.loc[t, 'reference']} on shared days, times {young.loc[t, 'reference']}'s three-year volatility.\\par}}")
    L.append("\\end{minipage}\\hfill")
    L.append("\\begin{minipage}[t]{0.49\\linewidth}")
    L.append("\\subsection*{What a Canadian pays per year}")
    L.append("\\footnotesize\\begin{tabularx}{\\linewidth}{@{}Xr@{}}\\toprule")
    L.append(f"MER & {mer_s(co['MER_%'])} \\\\")
    L.append(f"US withholding in a TFSA & {f2(co['TFSA_US_withholding_%'])} \\\\")
    L.append(f"Foreign tax inside the fund & {f2(co['fund_foreign_withholding_%'])} \\\\")
    L.append(f"Bid-ask spread ({int(co['horizon_years'])}-year hold) & {f2(co['spread_cost_per_year_%'])} \\\\")
    L.append(f"Currency conversion, 1.5\\% each way & {f2(co['FX_standard_per_year_%'])} \\\\")
    fees_ = co['ALL_IN_standard_%'] - co['purification_%']
    L.append(f"\\textit{{Fees, tax and friction}} & \\textit{{{f2(fees_)}}} \\\\")
    L.append(f"Shariah purification ({purif_kind(t)}) & {f2(co['purification_%'])} \\\\")
    L.append("\\midrule")
    L.append(f"\\textbf{{All-in, TFSA, standard account}} & \\textbf{{{f2(co['ALL_IN_standard_%'])}}} \\\\")
    L.append(f"All-in, TFSA, Norbert's gambit & {f2(co['ALL_IN_low_cost_FX_%'])} \\\\")
    L.append(f"All-in, RRSP, Norbert's gambit & {f2(co['ALL_IN_RRSP_low_cost_%'])} \\\\")
    L.append("\\bottomrule\\end{tabularx}")
    L.append(f"\\par{{\\scriptsize All-in cost is {co['all_in_vs_MER_x'] + 1e-9:.1f} times the MER in the standard case.\\par}}")
    L.append("\\end{minipage}")

    # holdings + scorecard
    L.append("\\par\\medskip\\noindent\\begin{minipage}[t]{0.49\\linewidth}")
    if d["holdings"]:
        L.append(f"\\subsection*{{Top ten holdings ({d['holdings_date']})}}")
        L.append("\\footnotesize\\begin{tabular}{@{}rlr@{}}\\toprule")
        for i, (n, w) in enumerate(d["holdings"], 1):
            L.append(f"{i} & {n} & {w:.2f}\\% \\\\")
        L.append("\\bottomrule\\end{tabular}")
    else:
        L.append("\\subsection*{What it holds}")
        L.append("\\small Allocated physical gold bars only: no companies, no debt, no income.")
    L.append("\\end{minipage}\\hfill")
    L.append("\\begin{minipage}[t]{0.49\\linewidth}")
    L.append("\\subsection*{Quality scorecard}")
    L.append("\\footnotesize\\begin{tabularx}{\\linewidth}{@{}Xr@{}}\\toprule")
    L.append(f"Board / audit / screen / purification & {pts(sc['A1_board'])} / {pts(sc['A2_audit'])} / {pts(sc['A3_screen'])} / {pts(sc['A4_purification'])} \\\\")
    L.append(f"MER / liquidity / diversif.\\ / survival & {pts(sc['B1_MER'])} / {pts(sc['B2_liquidity'])} / {pts(sc['B3_diversification'])} / {pts(sc['B4_survival'])} \\\\")
    L.append(f"All-in cost / listing & {pts(sc['C1_all_in_cost'])} / {pts(sc['C2_listing'])} \\\\")
    L.append("\\midrule")
    L.append(f"Shariah quality (40\\%) & {sc['A_shariah_%']:g} \\\\")
    L.append(f"Investment quality (40\\%) & {sc['B_investment_%']:g} \\\\")
    L.append(f"Fit for a Canadian (20\\%) & {sc['C_canada_%']:g} \\\\")
    L.append(f"\\textbf{{Total}} & \\textbf{{{sc['TOTAL']:g} / 100}}" + (f" ({sc['TOTAL_uncapped']:g} before gate)" if sc['TOTAL_uncapped'] != sc['TOTAL'] else "") + " \\\\")
    L.append(f"Goal and rank (main rules) & {rm['group']} \\#{int(rm['rank_in_bucket'])} \\\\")
    L.append(f"Without the concentration rule & {ra['group']} \\#{int(ra['rank_in_bucket'])} \\\\")
    L.append("\\bottomrule\\end{tabularx}")
    if t in td.index and not pd.isna(td.loc[t, "td_since_inception"]):
        r = td.loc[t]
        L.append(f"\\par{{\\scriptsize Tracking: fund minus index, {f1(r['td_since_inception'], sign=True, pct=False)} points a year since inception "
                 f"(SP Funds, to 30 Nov.\\ 2026); median spread {r['median_30d_spread_pct']:.2f}\\%.\\par}}")
    L.append("\\end{minipage}")

    return "\n".join(L)


def results_tables():
    L = []
    # bucket table
    L.append("\\begin{table}[ht]\\centering\\small")
    L.append("\\caption{Risk and goal of every fund (CAD; volatility over 20 Dec.\\ 2023--10 Dec.\\ 2026 or estimated for young funds)}\\label{tab:buckets}")
    L.append("\\begin{tabular}{lrrrrll}\\toprule")
    L.append("Fund & Volatility & Worst fall & Yield & Corr.\\ SPUS & Goal (main rules) & Goal (no conc.\\ rule) \\\\\\midrule")
    for t in ORDER:
        b = buckets.loc[t]
        L.append(f"{t} & {f1(b['volatility_CAD_%'])} & {f1(b['full_history_max_dd_%'])} & {f2(b['yield_12m_%'])} & "
                 f"{b['corr_with_SPUS']:.2f} & {BUCKET_NAME[rank_main.loc[t, 'group']]} & {BUCKET_NAME[rank_alt.loc[t, 'group']]} \\\\")
    L.append("\\bottomrule\\end{tabular}\\end{table}")
    return "\n".join(L)


def winners_table():
    L = ["\\begin{table}[ht]\\centering\\small",
         "\\caption{Ranking inside each goal (main rules), with quality score and all-in cost}\\label{tab:win}",
         "\\begin{tabular}{llrrrrr}\\toprule",
         "Goal & Fund & Rank & Score & Shariah & Investment & All-in cost \\\\\\midrule"]
    r = rank_main.reset_index().sort_values(["group", "rank_in_bucket"])
    last = None
    for _, row in r.iterrows():
        g = BUCKET_NAME[row["group"]] if row["group"] != last else ""
        last = row["group"]
        L.append(f"{g} & {row['ticker']} & {int(row['rank_in_bucket'])} & {half_up(row['TOTAL'], 0):.0f} & {half_up(row['A_shariah_%'], 0):.0f} & "
                 f"{half_up(row['B_investment_%'], 0):.0f} & {f2(row['all_in_cost_%'])} \\\\")
    L.append("\\bottomrule\\end{tabular}")
    L.append("\\par\\footnotesize Block scores are shown rounded; the total uses the unrounded blocks (40/40/20). "
             "SPSK ranks first in G1 but fails the goal's 10\\% loss limit (it lost 14.8\\% in CAD from May 2020 to June 2022): no fund fully qualifies, and cash at 0\\% remains the preservation choice. "
             "The gold trusts' scores are capped by the Shariah gate (Appendix~A, change D): 70 before the cap.")
    L.append("\\end{table}")
    return "\n".join(L)


def portfolio_table():
    names = {
        "PRESERVE-a cash 0%": "Cash at 0\\%",
        "PRESERVE-b SPSK": "100\\% SPSK",
        "PRESERVE-c 50 SPSK / 50 cash": "50\\% SPSK / 50\\% cash",
        "CORE WSHR": "100\\% WSHR",
        "CORE (ALT) SPUS": "100\\% SPUS",
        "BALANCED 60 WSHR/20 SPSK/20 GLDM": "60 WSHR / 20 SPSK / 20 GLDM",
        "BALANCED (ALT) 60 SPUS/20 SPSK/20 GLDM": "60 SPUS / 20 SPSK / 20 GLDM",
        "AGGRESSIVE SPUS": None,
        "AGGRESSIVE (ALT) SPWO": "100\\% SPWO",
        "REFERENCE 60 ACWI/40 BND (not halal)": "60 ACWI / 40 BND (not halal)",
    }
    L = ["\\begin{table}[ht]\\centering\\small",
         "\\caption{Goal portfolios, CAD, after each fund's ongoing costs (standard case), rebalanced monthly, 20 Dec.\\ 2023 -- 10 Dec.\\ 2026}\\label{tab:port}",
         "\\begin{tabular}{lrrrrr}\\toprule",
         "Portfolio & Return/year & Volatility & Worst fall & Worst month & Worst 12m \\\\\\midrule"]
    for _, row in port.iterrows():
        n = names.get(row["portfolio"])
        if n is None:
            continue
        L.append(f"{n} & {f1(row['annual_return_%'])} & {f1(row['volatility_%'])} & {f1(row['max_drawdown_%'])} & "
                 f"{f1(row['worst_month_%'])} & {f1(row['worst_12m_%'], sign=row['worst_12m_%'] > 0)} \\\\")
    L.append("\\bottomrule\\end{tabular}\\par\\smallskip\\begin{minipage}{0.92\\linewidth}\\footnotesize\\raggedright "
             "\\textbf{What is charged.} Each fund's MER (already inside its price) and, deducted daily, its other yearly costs from Table~\\ref{tab:cost}: "
             "purification, withholding tax, and one round trip of currency conversion and bid-ask spread spread over the fund's own goal horizon "
             "(3 years for SPSK, 10 for the others). \\textbf{Not charged:} the trades at each monthly rebalancing (their spread and any conversion), "
             "so turnover costs are left out. The non-halal reference is charged only its funds' MERs, not withholding, conversion or spreads, "
             "so the comparison favours it. \\textbf{Worst 12m:} the worst return over any 12 months; a positive value means no 12-month span lost money."
             "\\end{minipage}\\end{table}")
    return "\n".join(L)


def cost_table():
    """Two readable tables: what the yearly cost is made of, then what it adds up to by account and route."""
    c = cost.copy()
    c["wh"] = c["TFSA_US_withholding_%"] + c["fund_foreign_withholding_%"]
    c["fees"] = c["ALL_IN_standard_%"] - c["purification_%"]
    c = c.sort_values("ALL_IN_standard_%")
    L = ["\\begin{table}[!htb]\\centering\\footnotesize",
         "\\caption{What the yearly cost is made of (TFSA, standard conversion, sorted by total)}\\label{tab:cost}",
         "\\begin{tabular}{lrrrrrrl}\\toprule",
         "Fund & MER & Withholding & Conversion & Spread & Fees, tax \\& friction & Purification & Purification basis \\\\\\midrule"]
    for t, r in c.iterrows():
        L.append(f"{t} & {mer_s(r['MER_%'], False)} & {f2(r['wh'], False)} & {f2(r['FX_standard_per_year_%'], False)} & "
                 f"{f2(r['spread_cost_per_year_%'], False)} & {f2(r['fees'], False)} & {f2(r['purification_%'], False)} & {purif_kind(t)} \\\\")
    L.append("\\bottomrule\\end{tabular}\\par\\smallskip\\begin{minipage}{0.95\\linewidth}\\raggedright "
             "In \\% of the investment per year; rounded half up, so parts may not add to the total by 0.01. Conversion and spread are spread over the goal's holding "
             "period (3 years for G1, 10 years otherwise). Fees, tax and friction are economic costs; purification is the share of dividends a halal investor gives "
             "away because it was never permissible income, and it is counted because it leaves the investor's pocket. ``Assumed'': no published rate was found "
             "and 5\\% of dividends is used.\\end{minipage}\\end{table}")
    L += ["\\begin{table}[!htb]\\centering\\footnotesize",
          "\\caption{Total yearly cost by account and conversion route (sorted by the standard case)}\\label{tab:cost2}",
          "\\begin{tabular}{lrrrr}\\toprule",
          "Fund & \\begin{tabular}[b]{@{}r@{}}TFSA,\\\\standard conversion\\end{tabular} & \\begin{tabular}[b]{@{}r@{}}TFSA,\\\\Norbert's gambit\\end{tabular} & \\begin{tabular}[b]{@{}r@{}}RRSP,\\\\Norbert's gambit\\end{tabular} & \\begin{tabular}[b]{@{}r@{}}Standard total\\\\as multiple of MER\\end{tabular} \\\\\\midrule"]
    for t, r in c.iterrows():
        L.append(f"{t} & \\textbf{{{f2(r['ALL_IN_standard_%'], False)}}} & {f2(r['ALL_IN_low_cost_FX_%'], False)} & {f2(r['ALL_IN_RRSP_low_cost_%'], False)} & "
                 f"{half_up(r['all_in_vs_MER_x'], 1):.1f}$\\times$ \\\\")
    L.append("\\bottomrule\\end{tabular}\\par\\smallskip\\begin{minipage}{0.95\\linewidth}\\raggedright "
             "Standard conversion: 1.5\\% each way; Norbert's gambit: 0.2\\%. US-listed (US-domiciled) funds held directly in an RRSP are exempt from the 15\\% US withholding under the Canada--US tax treaty; this does not remove foreign tax paid inside the fund, and a TFSA has no such exemption.\\end{minipage}\\end{table}")
    return "\n".join(L)

def main():
    with open("preamble.tex") as f:
        pre = f.read()
    with open("primer.tex") as f:
        primer = f.read()
    with open("results.tex") as f:
        results = f.read()
    with open("appendix.tex") as f:
        appendix = f.read()

    results = (results.replace("%%BUCKET_TABLE%%", results_tables())
                      .replace("%%WINNERS_TABLE%%", winners_table())
                      .replace("%%COST_TABLE%%", cost_table())
                      .replace("%%PORT_TABLE%%", portfolio_table()))

    pages = "{\\setstretch{1.08}\n" + "\n\n".join(fund_page(t) for t in ORDER) + "\n\\clearpage}"
    body = pre + primer + "\n\\part{The funds, one by one}\n" + pages + "\n" + results + appendix + "\n\\end{document}\n"
    with open(OUT, "w") as f:
        f.write(body)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
