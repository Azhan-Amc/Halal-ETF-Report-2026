"""
Builds The Halal ETF Report 2026, version 8: the version 7 content in the staff-paper design (Source Serif 4 and Source Sans 3, ruled blocks instead of boxes, two rankings per page).
Originally: Builds The Halal ETF Report 2026, version 2 (the full research paper).

Adds to version 1: league tables (script 13), original research (scripts 11 and 12, with the
sector data from script 10), and a third page per fund (holdings, behaviour, ranks, uses).
Every number is read from the study's result files; the written text is in fund_text.py,
deck_text.py, primer.tex, results.tex and appendix.tex.
"""
import math, os, re, sys
import pandas as pd
import build_report as V1                      # version 1 builder: fund pages 1-2, results tables
from build_report import f1, f2, FUNDS, ORDER
from deck_text import WHY, USE_FOR, RANK_NOTES

S = V1.SRC
rd = lambda f, s: pd.read_excel(os.path.join(S, f), sheet_name=s)
rk = rd("13_rankings_results.xlsx", "0_all_metrics").set_index("fund")
vs = rd("11_halal_vs_conventional_results_v2.xlsx", "A_vs_market").set_index("fund")
tilt = rd("11_halal_vs_conventional_results_v2.xlsx", "B_tilts").set_index("fund")
crash = rd("11_halal_vs_conventional_results_v2.xlsx", "C_crashes")
gs = rd("11_halal_vs_conventional_results_v2.xlsx", "D_gold_sukuk").set_index("asset")
c20 = rd("11_halal_vs_conventional_results_v2.xlsx", "E_cost_20y").set_index("fund")
conc = rd("12_holdings_deep_dive_results.xlsx", "A_concentration").set_index("fund")
ovl = rd("12_holdings_deep_dive_results.xlsx", "B_overlap"); ovl = ovl.set_index(ovl.columns[0])
ctry = rd("12_holdings_deep_dive_results.xlsx", "C_countries").set_index("fund")
chg = rd("12_holdings_deep_dive_results.xlsx", "E_changes_summary").set_index("fund")
ctime = rd("12_holdings_deep_dive_results.xlsx", "F_concentration_over_time")
sect = pd.read_csv(os.path.join(S, "data", "sector_weights.csv")).pivot(index="ticker", columns="sector", values="weight") * 100


# ---- studies 8-10 (steps 19-22) and due diligence
# results of steps 19-23, read from the study folder like every other result file
_x = lambda f, sh: pd.read_excel(os.path.join(S, f), sheet_name=sh)
fx_a = _x("19_currency_decomposition_results.xlsx", "A_decomposition").rename(columns=str.strip)
fx_a["fund"] = fx_a["fund"].str.strip(); fx_a["period"] = fx_a["period"].str.replace(" ", "_")
fx_b = _x("19_currency_decomposition_results.xlsx", "B_cushion").rename(columns={"corr_fund_USD_with_USDCAD": "corr"})
fx_b["fund"] = fx_b["fund"].str.strip(); fx_b = fx_b.set_index("fund")
fx_c = _x("19_currency_decomposition_results.xlsx", "C_crashes")
fx_c = fx_c.rename(columns=lambda c: c.replace("_%", "").replace("currency_effect", "fx"))
fx_c["crash"] = fx_c["crash"].str.replace(" ", "")
fx_d = _x("19_currency_decomposition_results.xlsx", "D_calendar_years").rename(columns={"currency_effect_%": "fx"})
suk = _x("29_sukuk_fund_holdings_check_results.xlsx", "1_summary").iloc[0]   # step 29: SPSK holdings by name
nport = _x("20_shariah_compliance_in_filings_results.xlsx", "1_summary").rename(columns={
    "filings_with_loans": "loans", "filings_with_borrowing": "borrow", "filings_with_derivatives": "deriv",
    "filings_with_interest_bearing": "interest", "median_pct_cash": "medcash", "max_pct_cash": "maxcash"}).set_index("fund")
dist = _x("21_distribution_history_results.xlsx", "1_summary").rename(columns={
    "distributions_total": "total", "first_payment": "first", "usual_payments_per_year": "per_year",
    "yearly_payment_CV_%": "cv", "paid_last_12m": "paid_12m"}).set_index("fund")
turn = _x("22_screen_turnover_after_falls_results.xlsx", "1_summary").rename(columns={
    "avg_exits_weight_%": "exits_w", "slope_same_q": "slope_same", "t_same_q": "t_same", "slope_prev_q": "slope_prev",
    "t_prev_q": "t_prev", "avg_exits_weight_down_%": "exits_down", "avg_exits_weight_up_%": "exits_up"}).set_index("fund")
ff = _x("23_factor_attribution_results.xlsx", "1_regressions")
from due_diligence import DD, SPECIFIC

RANKS = pd.DataFrame(index=rk.index)
RANKS["size"] = rk["aum_usd_m"].rank(ascending=False, method="min")
RANKS["volume"] = rk["median_daily_dollar_volume_usd_m"].rank(ascending=False, method="min")
RANKS["calmness"] = rk["volatility_%"].where(rk["volatility_note"].isna()).rank(ascending=True, method="min")   # estimated (young) volatilities are not ranked
RANKS["cagr_3y"] = rk["cagr_3y_%"].rank(ascending=False, method="min")
RANKS["sharpe_3y"] = rk["sharpe_3y"].rank(ascending=False, method="min")
RANKS["age"] = rk["age_years"].rank(ascending=False, method="min")


def esc(s):
    s = s.replace("\\", "").replace("&", "\\&").replace("%", "\\%").replace("$", "\\$").replace("#", "\\#")
    return s.replace("+/-", "$\\pm$")


def n2(v, f):
    # same half-up rounding as the tables (0.815 -> 0.82)
    import re as _re
    m = _re.search(r"\.(\d+)f", f)
    if m and v == v:
        v = V1.half_up(float(v), int(m.group(1)))
    return neg(format(v, f))


def neg(s):
    return s.replace("-", "$-$") if s.startswith("-") else s


SECTOR_NAME = {"technology": "Technology", "healthcare": "Health care", "industrials": "Industrials",
               "consumer_cyclical": "Consumer cyclical", "consumer_defensive": "Consumer staples",
               "communication_services": "Communication", "basic_materials": "Materials", "energy": "Energy",
               "realestate": "Real estate", "financial_services": "Financials", "utilities": "Utilities"}

# ------------------------------------------------------------------ Part II: league tables
SPECS = [
    ("size", "aum_usd_m", False, "Size: assets under management",
     "US\\$ million", lambda v: f"{v:,.0f}".replace(",", "{,}") if v >= 100 else f"{v:.1f}"),
    ("volume", "median_daily_dollar_volume_usd_m", False, "Trading volume: dollars traded per day",
     "US\\$ million a day, median of the last 12 months", lambda v: f"{v:,.1f}" if v >= 1 else f"{v:.3f}"),
    ("calmness", "volatility_%", True, "Volatility: from calmest to most volatile",
     "\\% a year, CAD, 20 Dec.\\ 2023--10 Dec.\\ 2026", lambda v: f"{v:.1f}"),
    ("cagr_3y", "cagr_3y_%", False, "Growth: compound annual growth rate (CAGR)",
     "\\% a year, CAD, 20 Dec.\\ 2023--10 Dec.\\ 2026", lambda v: f"{v:.1f}"),
    ("sharpe_3y", "sharpe_3y", False, "Sharpe ratio: growth per unit of risk",
     "same three years, risk-free rate 0\\%", lambda v: f"{v:.2f}"),
    ("age", "age_years", False, "Age: from oldest to youngest", "years since launch", lambda v: f"{v:.1f}"),
]


def league_tables():
    L = ["\\part{League tables: every fund ranked six ways}", "\\label{part:rank}",
         "This part ranks the 15 funds on six measures investors look at first: size, trading volume, volatility, growth, "
         "Sharpe ratio and age. Each ranking comes with the reasons behind the order and what the ranking is, and is not, good for. "
         "None of the six picks the best fund on its own: the goal-by-goal choice in Part~\\ref{part:goals} uses the quality scorecard, "
         "which does not use past returns. Funds with under three years of data are not ranked on volatility, growth or Sharpe: their volatility is an estimate scaled from a reference fund and is shown for information only. "
         "Size and volume are in US dollars (WSHR converted from Canadian dollars); volatility, growth and Sharpe are in Canadian dollars, total return.", ""]
    for key, col, asc, title, unit, fmt in SPECS:
        d = rk.sort_values(col, ascending=asc, na_position="last")
        if key == "calmness":                      # estimated volatilities listed after the ranked funds
            d = pd.concat([d[d["volatility_note"].isna()], d[d["volatility_note"].notna()]])
        L.append(f"\\section{{{title}}}")
        # table on the left, the reasons on the right: two rankings fit on a page without gaps
        L.append("\\noindent\\begin{minipage}[t]{0.49\\linewidth}\\vspace{0pt}\\small\\setstretch{1.0}\\renewcommand{\\arraystretch}{1.08}\\begin{tabular}{rlrl}\\toprule")
        extra = "95\\% range" if key == "sharpe_3y" else ""
        L.append(f"Rank & Fund & {unit.split(',')[0]} & {extra} \\\\\\midrule")
        for t, r in d.iterrows():
            v = r[col]
            if pd.isna(v):
                L.append(f"-- & {t} & under 3 years & \\\\")
                continue
            note = ""
            if key == "sharpe_3y":
                note = f"{r['sharpe_95%_low']:.2f} to {r['sharpe_95%_high']:.2f}".replace("-", "$-$")
            if key == "calmness" and isinstance(r.get("volatility_note"), str) and r["volatility_note"]:
                L.append(f"-- & {t} & {neg(fmt(v))} & estimated, not ranked \\\\")
                continue
            L.append(f"{int(RANKS.loc[t, key])} & {t} & {neg(fmt(v))} & {note} \\\\")
        L.append("\\bottomrule\\end{tabular}\\par\\footnotesize " + unit[0].upper() + unit[1:] + ".\\end{minipage}\\hfill")
        head, bullets, means = RANK_NOTES[key]
        L.append("\\begin{minipage}[t]{0.48\\linewidth}\\vspace{0pt}\\setlength{\\parskip}{3pt}")
        L.append(f"\\paragraph{{{esc(head)}.}}")
        L.append("\\begin{itemize}[itemsep=1pt,leftmargin=1.2em]" + "".join(f"\\item {esc(b)}" for b in bullets) + "\\end{itemize}")
        L.append(f"\\paragraph{{What it means for an investor.}} {esc(means)}")
        L.append("\\end{minipage}\\par\\medskip")
        L.append("")
    # side by side
    L.append("\\section{All six rankings side by side}")
    L.append("\\begin{table}[ht]\\centering\\small")
    L.append("\\caption{Rank of every fund on each measure (1 = largest, most traded, calmest, fastest-growing, highest Sharpe, oldest)}\\label{tab:ranks}")
    L.append("\\begin{tabular}{lrrrrrr}\\toprule Fund & Size & Volume & Calm & Growth & Sharpe & Age \\\\\\midrule")
    for t in RANKS.mean(axis=1).sort_values().index:
        r = RANKS.loc[t]
        L.append(f"{t} & " + " & ".join("--" if pd.isna(r[k]) else str(int(r[k])) for k in ["size", "volume", "calmness", "cagr_3y", "sharpe_3y", "age"]) + " \\\\")
    L.append("\\bottomrule\\end{tabular}\\par\\footnotesize Sorted by average rank, for orientation only. -- = under three years of data.\\end{table}")
    L.append("The three gold trusts sit at the top because they are very large general-market funds with deep trading, "
             "not because they suit every goal. Among funds built for Muslim investors, SPUS ranks near the top on every measure "
             "except calmness, and the four funds launched in the last 13 months rank last on size, volume and age, the three measures "
             "that matter most for survival. Why each fund ranks where it does is explained on its own pages in Part~\\ref{part:funds}.")
    return "\n".join(L)


# ------------------------------------------------------------------ Part III: original research
def research():
    sp, hl = vs.loc["SPUS"], vs.loc["HLAL"]
    ts, th, tm = tilt.loc["SPUS"], tilt.loc["HLAL"], tilt.loc["MNZL"]
    g, sk = gs.loc["GLDM"], gs.loc["SPSK"]
    L = ["\\part{Original research}", "\\label{part:research}",
         "Fact sheets describe each fund one at a time. This part asks questions that cut across funds: does halal screening "
         "cost or earn returns, where any difference comes from, how the funds behaved in every crash, whether gold and sukuk protect, "
         "how much the funds overlap, how concentrated they are becoming, and what the costs outside the MER add up to. "
         "All tests use weekly total returns (distributions reinvested) in US dollars, for funds and benchmarks alike, over each fund's whole life to 10 December 2026. "
         "Standard errors are Newey-West (HAC), which allow for autocorrelation and changing volatility in weekly returns. "
         "Funds with under one year of data are described but not tested.", ""]

    # 1 vs market
    L.append("\\section{Does halal screening cost returns?}\\label{sec:vsmarket}")
    L.append("Each fund is compared with the conventional (not halal) market it is drawn from: SPY for US funds, ACWI for world funds, "
             "XLK for the technology fund and BND for the sukuk fund. The test is the average weekly gap, annualised (times 52), with a 95\\% range "
             "from its Newey-West standard error; a gap is called statistically significant only if its $t$-statistic is above 2 in absolute value.")
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{Each halal fund against its conventional market (weekly, USD, total return)}\\label{tab:vs}")
    L.append("\\begin{tabular}{llrrrrrrl}\\toprule Fund & Market & Weeks & Years & Gap/yr & 95\\% range & $t$ (HAC) & Beta & Verdict \\\\\\midrule")
    for t, r in vs.iterrows():
        if r["years"] < 1:
            continue
        L.append(f"{t} & {r['market (not halal)']} & {int(r['weeks'])} & {r['years']:.1f} & {f1(r['excess_per_year_%'], sign=True)} & "
                 f"{f1(r['95%_range_low_%'], sign=True, pct=False)} to {f1(r['95%_range_high_%'], sign=True, pct=False)} & "
                 f"{n2(r['t_stat_HAC'], '.2f')} & {r['beta']:.2f} & {r['verdict']} \\\\")
    young_ = ", ".join(vs.index[vs["years"] < 1])
    L.append("\\bottomrule\\end{tabular}\\par\\footnotesize SPRE is compared with world stocks because the data have no REIT benchmark. "
             f"Not tested (under one year of data): {young_}.\\end{{table}}")
    L.append(f"\\textbf{{Result.}} No fund's gap is statistically significant. That does not show that screening has no effect: it shows that "
             f"a few years of weekly data cannot measure an effect of this size. SPUS was {f1(sp['excess_per_year_%'], sign=True)} a year "
             f"ahead of SPY over {sp['years']:.0f} years, but its 95\\% range runs from {f1(sp['95%_range_low_%'], sign=True)} to {f1(sp['95%_range_high_%'], sign=True)}; "
             f"HLAL was {f1(hl['excess_per_year_%'], sign=True)} ahead. A real difference of one or two points a year, which would compound to a large sum over a "
             "20-year retirement horizon, could easily hide inside these ranges. Betas close to 1 show that the US halal funds carry the same market risk as the S\\&P~500. "
             "Section~\\ref{sec:tilt} asks where the gaps that were measured come from.")

    # 2 tilt
    L.append("\\section{Where the halal edge comes from: the sector tilt}\\label{sec:tilt}")
    L.append("Halal screening removes banks and insurers and favours companies with little debt, which today means large technology firms. "
             "To separate this sector bet from the screen itself, the weekly gap between each US halal fund and SPY is regressed on two sector "
             "gaps: technology (XLK minus SPY) and financials (XLF minus SPY). What the two sectors cannot explain is what the screen added on its own.")
    L.append("The regression is $g_t = \\alpha + \\beta_{\\text{tech}}(\\text{XLK}_t - \\text{SPY}_t) + \\beta_{\\text{fin}}(\\text{XLF}_t - \\text{SPY}_t) + \\varepsilon_t$, "
             "where $g_t$ is the fund's weekly return minus SPY's. Because a regression passes through the averages, the average gap splits exactly into three parts: "
             "$\\beta_{\\text{tech}}$ times the average technology gap, $\\beta_{\\text{fin}}$ times the average financials gap, and $\\alpha$, the part the two sectors do not explain. "
             "This split of the \\emph{average} gap is different from $R^2$, which measures how much of the gap's week-to-week \\emph{movement} the sectors explain; both are reported.")
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{Where each US halal fund's gap with SPY comes from (weekly, USD; $t$-statistics Newey-West)}\\label{tab:tilt}")
    L.append("\\setlength{\\tabcolsep}{4pt}\\begin{tabular}{lrrrrrrrrr}\\toprule Fund & Weeks & Gap/yr & $\\beta_{\\text{tech}}$ ($t$) & $\\beta_{\\text{fin}}$ ($t$) & From tech & From fin. & $\\alpha$/yr ($t$) & Share & $R^2$ \\\\\\midrule")
    for t, r in tilt.iterrows():
        L.append(f"{t} & {int(r['weeks'])} & {f2(r['gap_per_year_%'])} & {r['tech_beta']:+.2f} ({r['tech_t_HAC']:.1f}) & {n2(r['fin_beta'], '+.2f')} ({n2(r['fin_t_HAC'], '.1f')}) & "
                 f"{f2(r['from_tech_per_year_%'])} & {f2(r['from_financials_per_year_%'])} & {f2(r['alpha_per_year_%'])} ({r['alpha_t_HAC']:.2f}) & "
                 f"{r['share_of_mean_gap_from_sectors_%']:.0f}\\% & {r['R2_%']:.0f}\\% \\\\")
    L.append("\\bottomrule\\end{tabular}\\par\\footnotesize Share = part of the average yearly gap explained by the two sector terms. "
             "Gap, contributions and $\\alpha$ in \\% a year. MNZL has only 55 weeks of data and is shown for completeness.\\end{table}")
    L.append(f"\\textbf{{Result.}} Of SPUS's {f2(ts['gap_per_year_%'])} a year lead over SPY, {f2(ts['from_tech_per_year_%'])} comes from holding more technology "
             f"($\\beta$ = {ts['tech_beta']:+.2f}, $t$ = {ts['tech_t_HAC']:.1f}) and {f2(ts['from_financials_per_year_%'])} from holding no banks or insurers "
             f"($\\beta$ = {n2(ts['fin_beta'], '+.2f')}, $t$ = {n2(ts['fin_t_HAC'], '.1f')}): about three-quarters ({ts['share_of_mean_gap_from_sectors_%']:.0f}\\%) of the lead. "
             f"What is left, {f2(ts['alpha_per_year_%'])} a year ($t$ = {ts['alpha_t_HAC']:.2f}, 95\\% range {n2(ts['alpha_95%_low_%'], '.1f')} to {ts['alpha_95%_high_%']:+.1f}), "
             f"cannot be told apart from zero. The two sectors also explain {ts['R2_%']:.0f}\\% of the week-to-week movement of the gap. "
             f"HLAL's much smaller lead splits the same way ({th['share_of_mean_gap_from_sectors_%']:.0f}\\% from sectors), but the sectors explain only {th['R2_%']:.0f}\\% of its weekly movement, "
             f"and its technology tilt is not significant ($t$ = {th['tech_t_HAC']:.1f}); its gap comes mainly from excluding financials. "
             "Excluding financials is a structural rule of every Shariah screen, not an active choice; the technology overweight is its by-product, because the "
             "screens favour companies with little debt. In short, screening did not pick better stocks: it produced a sector mix that paid while technology led. "
             "The same mix will cost returns when technology lags. XLK and XLF are imperfect proxies, because the screens also remove some indebted technology and consumer companies, "
             "and both sector returns are themselves correlated with the market and with growth and value styles; the split is therefore a return-based decomposition, "
             "not a holdings-based (Brinson) attribution, which would need the funds' and the index's daily weights.")
    L.append("\\begin{figure}[!htb]\\centering\\includegraphics[width=0.92\\linewidth]{fig3_sectors.png}"
             "\\caption{Technology and financials in each fund and in the conventional markets}\\label{fig:sect}\\end{figure}")
    L.append(f"Figure~\\ref{{fig:sect}} shows the tilt directly. SPUS holds {sect.loc['SPUS','technology']:.0f}\\% technology against "
             f"{sect.loc['SPY','technology']:.0f}\\% for SPY, and {sect.loc['SPUS','financial_services']:.1f}\\% financials against "
             f"{sect.loc['SPY','financial_services']:.1f}\\%. The exception is WSHR, at {sect.loc['WSHR','technology']:.0f}\\% technology: its quality and "
             "low-volatility rules push it toward consumer staples, health care and industrials, which is why it was the calmest equity fund. "
             "These are Yahoo Finance sector classes, which count Alphabet and Meta as communication and Amazon as consumer, so the "
             "true weight of large technology companies is higher still.")

    # 3 crashes
    L.append("\\section{Behaviour in every crash since 2019}\\label{sec:crash}")
    L.append("Crash windows are found automatically: every period since 16 July 2019 in which SPY fell more than 10\\% from a peak, "
             "measured from that peak to the lowest close.")
    cols = ["SPY", "SPUS", "HLAL", "MNZL", "WSHR", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK", "GLDM", "BND"]
    L.append("\\begin{table}[!htb]\\centering\\footnotesize\\caption{Return in each crash window (USD, \\%)}\\label{tab:crash}")
    L.append("\\setlength{\\tabcolsep}{3.5pt}\\begin{tabular}{l" + "r" * len(cols) + "}\\toprule Window & " + " & ".join(cols) + " \\\\\\midrule")
    for _, r in crash.iterrows():
        a, b = r["crash"].split(" -> ")
        lab = f"{pd.Timestamp(a).strftime('%b %Y')}--{pd.Timestamp(b).strftime('%b %Y')}"
        L.append(lab + " & " + " & ".join("--" if pd.isna(r[c]) else neg(f"{r[c]:.1f}") for c in cols) + " \\\\")
    L.append("\\bottomrule\\end{tabular}\\par WSHR trades thinly on Cboe Canada (a median of about US\\$0.6 million a day), so its closing price is sometimes an old trade rather than a fresh price; "
             "its +4.4\\% in the late-2026 window, when its holdings fell, most likely reflects such stale prints, so its crash figures should be read with care.\\end{table}")
    L.append("\\textbf{Result.} Halal equity funds fell about as much as the market in every crash, and the more concentrated ones "
             "(SPTE, SPWO) often fell more. Sukuk protected in the two fast crashes (2020, 2025) but fell 10.2\\% in the 2022 rate shock, "
             "when bonds fell too. Gold protected in three crashes and then fell 15.5\\% in the October--November 2026 selloff. "
             "No halal holding protected in all four.")

    # 4 diversifiers
    L.append("\\section{Do gold and sukuk protect when it matters?}\\label{sec:div}")
    L.append(f"Over all weeks, gold's correlation with SPUS is {g['corr_all_weeks']:.2f} and sukuk's is {sk['corr_all_weeks']:.2f}. "
             f"But in the {int(g['crash_weeks'])} crash weeks, gold's correlation rises to {g['corr_crash_weeks']:.2f} (from {g['corr_calm_weeks']:.2f} in calm weeks) "
             f"and sukuk's to {sk['corr_crash_weeks']:.2f} (from {sk['corr_calm_weeks']:.2f}). Both still diversify, but least when protection is needed most. "
             f"The 52-week correlation of gold with SPUS ranged from {n2(g['rolling_corr_min'], '.2f')} to {g['rolling_corr_max']:.2f} (Figure~\\ref{{fig:roll}}): "
             "its diversifying power is real but unstable. A halal portfolio has no true equivalent of government bonds.")
    L.append("\\begin{figure}[!htb]\\centering\\includegraphics[width=0.88\\linewidth]{fig7_rolling_corr.png}"
             "\\caption{52-week correlation of gold and sukuk with SPUS}\\label{fig:roll}\\end{figure}")

    # 5 overlap
    L.append("\\section{How much the funds overlap}\\label{sec:overlap}")
    L.append("Holdings come from the funds' quarterly SEC filings (form N-PORT); WSHR and the gold trusts do not file them. "
             "Overlap between two funds is the share of the portfolio they hold in common: the sum, over every stock, of the smaller of the two weights.")
    L.append("\\begin{figure}[!htb]\\centering\\includegraphics[width=0.56\\linewidth]{fig4_overlap.png}"
             "\\caption{Portfolio overlap between funds, latest filing (31 July or 31 August 2026)}\\label{fig:ovl}\\end{figure}")
    L.append(f"\\textbf{{Result.}} SPUS and HLAL are {ovl.loc['SPUS','HLAL']:.0f}\\% the same portfolio, SPUS and MNZL {ovl.loc['SPUS','MNZL']:.0f}\\%, "
             f"HLAL and MNZL {ovl.loc['HLAL','MNZL']:.0f}\\%. Holding two US halal funds together adds fees, not diversification. "
             f"By contrast, a US fund and SPWO or UMMA share almost nothing (at most {max(ovl.loc[a, b] for a in ('SPUS', 'HLAL', 'MNZL') for b in ('SPWO', 'UMMA')):.1f}\\%): "
             "pairing a US fund with an international one is what actually spreads the risk.")

    # 6 concentration
    L.append("\\section{Concentration, and how it has grown}\\label{sec:conc}")
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{Concentration and country exposure, latest filing}\\label{tab:conc}")
    L.append("\\begin{tabular}{lrrrlrr}\\toprule Fund & Holdings & Top 10 & Effective & Largest holding & US & Turnover/yr \\\\\\midrule")
    for t, r in conc.sort_values("effective_holdings").iterrows():
        us = "n/a" if t == "MNZL" else f"{ctry.loc[t,'US_%']:.0f}\\%"
        to = f"{chg.loc[t,'weight_turnover_per_year_%']:.0f}\\%" if t in chg.index and chg.loc[t, "years"] >= 1 else "--"
        name = esc(str(r["largest"]).title().replace("Tsmc", "TSMC").replace("Ksa ", "KSA ").replace("Sp Adr", "ADR").replace(" /Krw/", ""))[:30]
        L.append(f"{t} & {int(r['holdings'])} & {r['top10_%']:.0f}\\% & {r['effective_holdings']:.0f} & {name} ({r['largest_%']:.1f}\\%) & {us} & {to} \\\\")
    L.append("\\bottomrule\\end{tabular}\\par\\footnotesize Effective holdings = 1 / sum of squared weights: the number of equal-weight holdings the fund behaves like. "
             "Turnover: share of the portfolio's weights that changed per year. MNZL's filing has no country codes; it holds US stocks.\\end{table}")
    s0 = ctime[ctime.fund == "SPUS"].iloc[0]; s1 = ctime[ctime.fund == "SPUS"].iloc[-1]
    h0 = ctime[ctime.fund == "HLAL"].iloc[0]; h1 = ctime[ctime.fund == "HLAL"].iloc[-1]
    L.append("\\begin{figure}[!htb]\\centering\\includegraphics[width=0.88\\linewidth]{fig5_concentration.png}"
             "\\caption{Share of the ten largest holdings, every quarterly filing}\\label{fig:conc}\\end{figure}")
    L.append(f"\\textbf{{Result.}} The US halal funds have become steadily more concentrated. SPUS's ten largest holdings rose from "
             f"{s0['top10_%']:.0f}\\% in {pd.Timestamp(s0['date']).strftime('%B %Y')} to {s1['top10_%']:.0f}\\% in {pd.Timestamp(s1['date']).strftime('%B %Y')}, "
             f"HLAL's from {h0['top10_%']:.0f}\\% to {h1['top10_%']:.0f}\\%. SPUS now behaves like a portfolio of about "
             f"{conc.loc['SPUS','effective_holdings']:.0f} equal stocks, although it holds {int(conc.loc['SPUS','holdings'])}. "
             "Part of this follows the market itself, where the largest technology companies have grown fastest, but the halal screen "
             "amplifies it by removing the banks, insurers and indebted companies that would otherwise dilute them. "
             "SPSK moved the other way, toward many small sukuk positions.")

    # 7 cost
    L.append("\\section{The cost outside the MER over 20 years}\\label{sec:cost20}")
    L.append("\\begin{figure}[!htb]\\centering\\includegraphics[width=0.88\\linewidth]{fig6_hidden_cost.png}"
             "\\caption{Dollars lost to costs other than the MER on \\$10{,}000 over 20 years}\\label{fig:cost20}\\end{figure}")
    a, b = c20.loc["SPRE"], c20.loc["SPSK"]
    L.append(f"Assuming 7\\% a year before costs, \\$10{{,}}000 grows to \\${a['value_after_MER_only']:,.0f} in SPRE after its MER alone, "
             f"but to \\${a['value_TFSA_standard']:,.0f} in a TFSA with a standard account: \\${a['hidden_cost_$']:,.0f} lost to withholding tax, "
             f"conversion and spreads. In an RRSP with Norbert's gambit the same fund ends at \\${a['value_RRSP_gambit']:,.0f}. SPSK loses "
             f"\\${b['hidden_cost_$']:,.0f} in the standard case. For the high-yield US funds, the choice of account and broker matters more than the "
             "choice of fund. WSHR gains nothing from an RRSP because it already pays foreign tax inside the fund.".replace(",", "{,}"))
    return "\n".join(L)



PR = pd.read_csv(os.path.join(S, "data", "prices_total_return.csv"), index_col=0, parse_dates=True).loc[:"2026-12-10"]
_sb = pd.read_csv(os.path.join(S, "data", "sector_benchmarks_total_return.csv"), index_col=0, parse_dates=True)
PR = PR.join(_sb[[c for c in _sb.columns if c not in PR.columns]], how="left")
CHART_REF = {"SPUS": "SPY", "HLAL": "SPY", "MNZL": "SPY", "AMGR": "SPY", "AMEI": "SPY", "SPSK": "BND", "SPTE": "XLK"}


def cad(t):
    px = PR[t].dropna()
    if t != "WSHR":
        px = px * PR["CAD=X"].ffill().reindex(px.index).ffill()
    r = px.pct_change()
    for i in range(1, len(px) - 1):          # same bad-print rule as the study
        a, b = r.iloc[i], r.iloc[i + 1]
        if abs(a) > 0.20 and abs((1 + a) * (1 + b) - 1) < 0.05:
            px.iloc[i] = float("nan")
    return px.dropna()


def calendar_table(t):
    f, ref = cad(t), CHART_REF.get(t, "ACWI")
    m = cad(ref)
    rows = []
    for y in sorted(set(f.index.year)):
        fy = f[f.index.year == y]
        prev = f[f.index.year < y]
        start = prev.iloc[-1] if len(prev) else fy.iloc[0]
        fr = fy.iloc[-1] / start - 1
        my = m[(m.index >= (prev.index[-1] if len(prev) else fy.index[0])) & (m.index <= fy.index[-1])]
        mr = my.iloc[-1] / my.iloc[0] - 1 if len(my) > 1 else float("nan")
        note = "from launch" if not len(prev) else ("to 10 Dec." if y == 2026 else "")
        rows.append((y, fr * 100, mr * 100, note))
    if len(rows) > 9:
        rows = rows[-9:]
    L = [f"\\subsection*{{Return by calendar year (CAD, total return)}}",
         "\\begin{center}\\small\\begin{tabular}{l" + "r" * len(rows) + "}\\toprule",
         "Year & " + " & ".join(str(y) + ("$^{a}$" if n == "from launch" else ("$^{b}$" if n else "")) for y, _, _, n in rows) + " \\\\\\midrule",
         f"{t} & " + " & ".join(neg(f"{a:+.1f}") for _, a, _, _ in rows) + " \\\\",
         f"{ref} (not halal) & " + " & ".join("--" if math.isnan(b) else neg(f"{b:+.1f}") for _, _, b, _ in rows) + " \\\\",
         f"Difference & " + " & ".join("--" if math.isnan(b) else neg(f"{a-b:+.1f}") for _, a, b, _ in rows) + " \\\\\\bottomrule\\end{tabular}",
         "\\par\\footnotesize In \\%. $^{a}$From launch. $^{b}$To 10 December 2026." + (" Last nine years shown." if len(set(f.index.year)) > 9 else "") + "\\end{center}"]
    return "\n".join(L)

# ------------------------------------------------------------------ fund page 3
RL = [("size", "Size"), ("volume", "Volume"), ("calmness", "Calmness"), ("cagr_3y", "3-yr growth"), ("sharpe_3y", "3-yr Sharpe"), ("age", "Age")]


def fund_page3(t):
    L = ["\\clearpage", f"\\noindent{{\\color{{iirblue}}\\bfseries\\large {t} \\textmd{{--- holdings, behaviour and rank}}}}\\par\\medskip"]
    # ranks
    L.append("\\subsection*{Where it ranks among the 15 funds}")
    L.append("\\begin{center}\\small\\begin{tabular}{" + "c" * 6 + "}\\toprule " + " & ".join(n for _, n in RL) + " \\\\\\midrule")
    L.append(" & ".join("--" if pd.isna(RANKS.loc[t, k]) else f"\\textbf{{{int(RANKS.loc[t, k])}}}" for k, _ in RL) + " \\\\")
    r = rk.loc[t]
    vals = [f"US\\${r['aum_usd_m']:,.0f}M".replace(",", "{,}"),
            f"US\\${r['median_daily_dollar_volume_usd_m']:.1f}M/day" if r['median_daily_dollar_volume_usd_m'] >= 0.1 else f"US\\${r['median_daily_dollar_volume_usd_m']*1000:.0f}K/day",
            f"{r['volatility_%']:.1f}\\%", "--" if pd.isna(r["cagr_3y_%"]) else neg(f"{r['cagr_3y_%']:.1f}") + "\\%",
            "--" if pd.isna(r["sharpe_3y"]) else f"{r['sharpe_3y']:.2f}", f"{r['age_years']:.1f} yrs"]
    L.append(" & ".join("{\\footnotesize " + v + "}" for v in vals) + " \\\\\\bottomrule\\end{tabular}\\end{center}")
    L.append(f"\\textbf{{Why.}} {esc(WHY[t])}")
    L.append("\\subsection*{What it could be used for}")
    L.append("\\begin{itemize}[itemsep=1pt]" + "".join(f"\\item {esc(u)}" for u in USE_FOR[t]) + "\\end{itemize}")

    L.append(calendar_table(t))
    # vs market + crashes
    if t in vs.index:
        v = vs.loc[t]
        L.append("\\subsection*{Against its conventional market}")
        if v["years"] < 1:
            L.append(f"Under one year of data ({int(v['weeks'])} weeks), so no test is made. So far it has returned {n2((v['fund_growth_x']-1)*100, '+.1f')}\\% against "
                     f"{n2((v['market_growth_x']-1)*100, '+.1f')}\\% for {v['market (not halal)']} (USD, total return); this says nothing yet about its long-run gap.")
        else:
          txt = (f"Against {v['market (not halal)']} over {v['years']:.1f} years: {f1(v['excess_per_year_%'], sign=True)} a year "
                 f"(95\\% range {f1(v['95%_range_low_%'], sign=True)} to {f1(v['95%_range_high_%'], sign=True)}, $t$ = {n2(v['t_stat_HAC'], '.2f')}, Newey-West), "
                 f"{v['verdict']}. Beta {v['beta']:.2f}; it captured {v['up_capture']*100:.0f}\\% of the market's rises and {v['down_capture']*100:.0f}\\% of its falls.")
          if t in tilt.index and tilt.loc[t, "years"] >= 3:
            tt = tilt.loc[t]
            txt += (f" Its sector mix (more technology, no financials) accounts for {tt['share_of_mean_gap_from_sectors_%']:.0f}\\% of the average gap; "
                    f"what is left, {f2(tt['alpha_per_year_%'])} a year, is not distinguishable from zero (Section~\\ref{{sec:tilt}}).")
          L.append(txt)
    cr = [(row["crash"], row[t]) for _, row in crash.iterrows() if t in crash.columns and not pd.isna(row[t])]
    if cr:
        L.append("\\subsection*{In crashes (S\\&P 500 falls of 10\\% or more)}")
        L.append("; ".join(f"{pd.Timestamp(c.split(' -> ')[0]).strftime('%b %Y')}: {n2(x, '+.1f')}\\% "
                           f"(SPY {n2(crash.set_index('crash').loc[c, 'SPY'], '+.1f')}\\%)" for c, x in cr) + ".")

    # holdings detail
    if t in conc.index or t in sect.index:
        L.append("\\subsection*{Inside the portfolio}")
        parts = []
        if t in conc.index:
            c = conc.loc[t]
            parts.append(f"{int(c['holdings'])} holdings in the {pd.Timestamp(c['snapshot']).strftime('%B %Y')} SEC filing; it behaves like "
                         f"{c['effective_holdings']:.0f} equal holdings")
            if t != "MNZL" and t in ctry.index:
                parts.append(f"{ctry.loc[t,'US_%']:.0f}\\% in US-issued securities" +
                             (f" (then {esc(str(ctry.loc[t,'other_top_countries']))})" if isinstance(ctry.loc[t, 'other_top_countries'], str) and ctry.loc[t, 'US_%'] < 95 else ""))
            if t in chg.index and chg.loc[t, "years"] >= 1:
                parts.append(f"about {chg.loc[t,'added_per_year']:.0f} holdings added and {chg.loc[t,'removed_per_year']:.0f} removed per year")
            if t in ovl.index:
                o = ovl.loc[t].drop(t).sort_values(ascending=False)
                parts.append(f"largest overlap with {o.index[0]} ({o.iloc[0]:.0f}\\% of the portfolio in common)")
        txt = "; ".join(parts) + "." if parts else ""
        if t in sect.index:
            s = sect.loc[t].sort_values(ascending=False).head(4)
            txt += " Largest sectors: " + ", ".join(f"{SECTOR_NAME.get(k, k)} {v:.0f}\\%" for k, v in s.items()) + "."
        L.append(txt.strip())
    elif t in ("GLDM", "IAU", "SGOL"):
        L.append("\\subsection*{Inside the portfolio}")
        L.append("One holding: allocated London Good Delivery gold bars held in a vault for the trust. Gold trusts do not file N-PORT "
                 "holdings and carry no sector or country exposure; their value is the gold price in US dollars, less the fee.")
    return "\n".join(L)




# ------------------------------------------------------------------ Part III, studies 8-10
def research_more():
    L = []
    w = fx_a[fx_a["period"] == "whole_life"].set_index("fund")
    c = fx_a[fx_a["period"] == "common_window"].set_index("fund")
    # 8 currency
    L.append("\\section{What the US dollar did for a Canadian}\\label{sec:fx}")
    L.append("Fourteen of the fifteen funds are priced in US dollars, so a Canadian's return is the fund's return in US dollars "
             "combined with the change in the exchange rate: $(1+r_{\\text{CAD}}) = (1+r_{\\text{USD}})(1+r_{\\text{FX}})$, where $r_{\\text{FX}}$ "
             "is the change in Canadian dollars per US dollar. Table~\\ref{tab:fx} splits each fund's return this way, over its whole life "
             "(total return, distributions reinvested).")
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{Return in US dollars, currency effect and return in Canadian dollars, whole life (annual, \\%)}\\label{tab:fx}")
    L.append("\\resizebox{\\linewidth}{!}{\\begin{tabular}{lrrrrrrr}\\toprule Fund & Years & USD return & Currency & CAD return & Vol.\\ USD & Vol.\\ CAD & Corr.\\ with USD/CAD \\\\\\midrule")
    for t in ["SPUS", "HLAL", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK", "GLDM", "IAU", "SGOL", "SPY", "ACWI"]:
        r, b = w.loc[t], fx_b.loc[t]
        L.append(f"{t} & {r['years']:.1f} & {f2(r['annual_USD_%'])} & {f2(r['annual_currency_effect_%'])} & {f2(r['annual_CAD_%'])} & "
                 f"{r['vol_USD_%']:.1f} & {r['vol_CAD_%']:.1f} & {n2(b['corr'], '.2f')} \\\\")
    L.append("\\bottomrule\\end{tabular}}\\par\\footnotesize Volatility from weekly returns. Correlation: weekly fund return in USD against the weekly change in CAD per USD. "
             "SPY and ACWI (not halal) are shown for comparison; MNZL and the Amana funds are too young.\\end{table}")
    s_ = c.loc["SPSK"]
    L.append(f"\\textbf{{Result.}} Three findings stand out. First, the Canadian dollar weakened over every fund's life, adding 0.7 to 2.4 points a year: "
             f"SPUS returned {f2(w.loc['SPUS','annual_USD_%'])} a year in US dollars but {f2(w.loc['SPUS','annual_CAD_%'])} in Canadian dollars. "
             "This is a past currency move, not a property of the funds, and it can reverse (Table~\\ref{tab:fxyears}). "
             "Second, the US dollar tends to rise when stocks fall (correlations from $-$0.15 for SPTE to $-$0.45 for HLAL, and $-$0.58 for world stocks), which \\emph{lowers} the volatility a Canadian "
             f"feels: SPUS's volatility is {w.loc['SPUS','vol_USD_%']:.1f}\\% in US dollars but {w.loc['SPUS','vol_CAD_%']:.1f}\\% in Canadian dollars. "
             f"Third, the opposite holds for sukuk. SPSK is so calm in US dollars ({s_['vol_USD_%']:.1f}\\% over the last three years) that the currency "
             f"becomes most of a Canadian's risk: {s_['vol_CAD_%']:.1f}\\% in Canadian dollars. A Canadian who buys SPSK to preserve capital is mostly "
             "holding US dollars.")
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{The currency in each crash (\\%): fund return in USD, and in CAD after the exchange-rate move}\\label{tab:fxcrash}")
    L.append("\\resizebox{\\linewidth}{!}{\\begin{tabular}{lrrrrrrrr}\\toprule Crash & USD/CAD & SPY USD & SPY CAD & SPUS USD & SPUS CAD & SPSK USD & SPSK CAD & GLDM CAD \\\\\\midrule")
    for _, r in fx_c.iterrows():
        a, b = r["crash"].split("->")
        lab = f"{pd.Timestamp(a).strftime('%b %Y')}--{pd.Timestamp(b).strftime('%b %Y')}"
        L.append(f"{lab} & {n2(r['fx'], '+.1f')} & {n2(r['SPY_USD'], '.1f')} & {n2(r['SPY_CAD'], '.1f')} & {n2(r['SPUS_USD'], '.1f')} & {n2(r['SPUS_CAD'], '.1f')} & "
                 f"{n2(r['SPSK_USD'], '.1f')} & {n2(r['SPSK_CAD'], '.1f')} & {n2(r['GLDM_CAD'], '.1f')} \\\\")
    L.append("\\bottomrule\\end{tabular}}\\end{table}")
    yrs = " ".join(f"& {int(r['year'])}{'$^{b}$' if r['year'] == 2026 else ''}" for _, r in fx_d.iterrows())
    vals = " ".join(f"& {n2(r['fx'] + 0.0 if abs(r['fx']) >= 0.05 else 0.0, '+.1f')}" for _, r in fx_d.iterrows())
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{Change in Canadian dollars per US dollar, by calendar year (\\%)}\\label{tab:fxyears}")
    L.append("\\resizebox{\\linewidth}{!}{\\begin{tabular}{l" + "r" * len(fx_d) + "}\\toprule Year " + yrs + " \\\\\\midrule Currency effect " + vals + " \\\\\\bottomrule\\end{tabular}}\\par\\footnotesize $^{b}$To 10 December 2026. A positive figure adds to every US-dollar fund's return for a Canadian.\\end{table}")
    L.append("In the two large crashes the cushion was large: in 2020 and 2022 the US dollar rose about 9\\%, so SPUS fell about 6 points less "
             "for a Canadian than for an American, and SPSK's loss over the 2022 crash window shrank from 10.2\\% to 2.1\\%. (Measured over its whole life, SPSK's worst fall in Canadian dollars is larger, 14.8\\% from May 2020 to June 2022, because it began while the Canadian dollar was rising; the three figures answer different questions.) In the 2025 and 2026 falls the currency barely moved "
             "and gave no protection. The cushion is real but not dependable; it is one reason a Canadian's halal portfolio has behaved better in "
             "crashes than its US-dollar figures suggest.")

    # 9 filings
    tot = int(nport["filings"].sum())
    L.append("\\section{Shariah rules in practice: what 182 SEC filings show}\\label{sec:nport}".replace("182", str(tot)))
    L.append("A Shariah policy forbids lending securities for interest, borrowing at interest, most derivatives and interest-bearing cash, "
             "but fact sheets never show whether a fund keeps to it. The quarterly N-PORT filings do: every holding carries a flag if it is on loan, "
             "every derivative is reported, and the fund reports its borrowings. Every public N-PORT report of the eleven US-listed funds was checked: "
             "one portfolio snapshot per fiscal quarter, so the evidence shows what each fund held on those dates, not what happened between them. "
             "The three Amana ETFs have one report each and MNZL three, so for them the evidence is thin.")
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{Four Shariah checks in every N-PORT filing}\\label{tab:nport}")
    L.append("\\resizebox{\\linewidth}{!}{\\begin{tabular}{lrlrrrrr}\\toprule Fund & Filings & Period & On loan & Borrowing & Derivatives & Interest-bearing & Cash (median) \\\\\\midrule")
    for t, r in nport.loc[["SPUS", "HLAL", "MNZL", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK", "AMGR", "AMEI", "AMEM"]].iterrows():
        per = f"{pd.Timestamp(r['first']).strftime('%b %Y')}--{pd.Timestamp(r['last']).strftime('%b %Y')}" if r["filings"] > 1 else pd.Timestamp(r["last"]).strftime("%b %Y")
        ib = "n/a$^{\\dagger}$" if t == "SPSK" else str(int(r['interest']))
        L.append(f"{t} & {int(r['filings'])} & {per} & {int(r['loans'])} & {int(r['borrow'])} & {int(r['deriv'])} & {ib} & {r['medcash']:.2f}\\% \\\\")
    L.append("\\bottomrule\\end{tabular}}\\par\\footnotesize Number of filings in which the check found something. Cash: cash outside the reported holdings, as \\% of net assets. $^{\\dagger}$The interest-bearing test looks for debt-type holdings, and sukuk are reported in the same category as bonds, so SPSK is checked by name instead (text below).\\end{table}")
    L.append(f"\\par\\textbf{{Result.}} In {tot} quarterly reports from May 2020 to August 2026, no fund reported a security on loan or any borrowing, "
             "and none of the ten equity funds held a Treasury bill, money-market fund or other debt-type security. The only derivatives were rights or "
             "warrants received through corporate actions, with values from zero to about \\$1{,}200 (HLAL in August 2020, UMMA from 2023, MNZL in 2026), "
             "never bought. Within the limits of quarterly snapshots, this is the strongest evidence in this report that the funds' Shariah policies hold in practice, "
             "and it is evidence no fact sheet gives.")
    L.append(f"\\par\\textbf{{The sukuk fund.}} SPSK's {int(suk['holding_entries']):,} holding entries in its {int(suk['filings'])} reports were checked by name (script 29). ".replace(",", "{,}")
             + f"None is a Treasury bill, money-market fund or similar instrument. {int(suk['entries_sukuk_identified']):,} entries ".replace(",", "{,}")
             + f"({100*suk['entries_sukuk_identified']/suk['holding_entries']:.0f}\\%) name a sukuk, a sukuk programme or a sukuk issuer outright. "
             + f"The other {int(suk['entries_not_identified'])} entries come from {int(suk['issuers_not_identified'])} issuers whose names do not say so, mostly special-purpose issuers such as "
             + f"DP World Crescent and Axiata SPV2; they were about {suk['median_pct_not_identified']:.1f}\\% of the fund in a typical report (at most "
             + f"{suk['max_pct_not_identified_in_a_filing']:.1f}\\%). The filings alone cannot confirm the structure of those holdings; the fund's index "
             + "admits only sukuk, which is the reason to expect that they are sukuk, but this report has not verified each one.")
    L.append("\\par\\textbf{Cash.} The new Amana ETFs held 4--6\\% of their assets in cash in their first filing, and UMMA once held 5.2\\%. N-PORT reports "
             "cash balances but not whether the custodian pays interest on them, so the filings cannot show whether that cash is interest-free; "
             "MNZL's prospectus says its uninvested cash is held in non-interest-bearing accounts. WSHR and the gold trusts do not file N-PORT, "
             "so they cannot be checked this way.")

    # 10 turnover
    L.append("\\section{Do Shariah screens force stocks out after market falls?}\\label{sec:turnover}")
    L.append("Most screens divide a company's debt and cash by its \\emph{market} value. When prices fall, the ratio rises and a company can fail "
             "the screen although its balance sheet has not changed. If this ``denominator effect'' were strong, the funds would sell after falls, "
             "at low prices. FTSE (HLAL) divides by total assets instead, and S\\&P and Dow Jones use 24- or 36-month averages, which should soften it. "
             "The hypothesis, written before the test, was that exits are larger after market falls for the market-value screens and unrelated "
             "to the market for HLAL. For every pair of consecutive quarterly filings, the share of the portfolio that left the fund is set against "
             "the S\\&P~500's return over the same quarter and the quarter before.")
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{Share of the portfolio leaving each quarter against the S\\&P 500's return}\\label{tab:turn}")
    L.append("\\resizebox{\\linewidth}{!}{\\begin{tabular}{llrrrrrr}\\toprule Fund & Screen divides by & Quarters & Exits/qtr & Slope ($t$), same qtr & Slope ($t$), qtr before & Exits, down qtrs & Exits, up qtrs \\\\\\midrule")
    names = {"SPUS": "36-month avg.\\ market value", "HLAL": "total assets", "UMMA": "24-month avg.\\ market value", "SPRE": "36-month avg.\\ market value",
             "SPWO": "36-month avg.\\ market value", "SPTE": "36-month avg.\\ market value"}
    for t, r in turn.iterrows():
        L.append(f"{t} & {names[t]} & {int(r['quarters'])} & {r['exits_w']:.2f}\\% & {n2(r['slope_same'], '+.3f')} ({n2(r['t_same'], '.2f')}) & "
                 f"{n2(r['slope_prev'], '+.3f')} ({n2(r['t_prev'], '.2f')}) & {r['exits_down']:.2f}\\% & {r['exits_up']:.2f}\\% \\\\")
    L.append("\\bottomrule\\end{tabular}}\\par\\footnotesize Slope: change in exits (points of portfolio) per 1-point S\\&P~500 return. A denominator effect would show as a negative slope. "
             "SPWO and SPTE have only 10 quarters, with one down quarter each.\\end{table}")
    L.append("\\textbf{Result.} For the four funds with 18 to 25 quarters the hypothesis is rejected: none sells more after falls, SPUS sold \\emph{less} "
             "in the six quarters when the market fell (0.77\\% of the portfolio a quarter) than in rising quarters (2.07\\%), and no slope is "
             "significant. Only SPTE points the other way ($t = -2.00$), but on 10 quarters with a single down quarter that is one observation, not evidence. The multi-year averaging in the S\\&P and Dow Jones screens appears to do what it is designed to do. "
             "What the filings do show is that turnover comes in bursts, and a single burst can be large. Between May and August 2025, SPUS "
             "dropped Amazon (6.2\\% of the fund), Meta Platforms (4.6\\%) and Alphabet's class C shares (2.6\\%): 13.8\\% of the portfolio "
             "left in one quarter, in a rising market. Amazon had entered only in the second quarter of 2024, at 5.7\\%. The filings show the exits, not the "
             "reasons, which lie in the index's quarterly screen of each company's ratios. For an investor, such moves are a source of "
             "tracking difference against the S\\&P~500 that no fee table shows: a halal index can hold or drop a giant company that the "
             "market keeps.")

    # 11 factors
    g = ff[ff["regression"] != "fund minus rf"].set_index("fund")
    spy = ff[(ff["fund"] == "SPY")].iloc[0]
    acwi = ff[(ff["fund"] == "ACWI")].iloc[0]
    L.append("\\section{Is halal screening a factor tilt?}\\label{sec:factors}")
    L.append("Section~\\ref{sec:tilt} explained SPUS's lead by sectors. Academic finance explains returns instead by \\emph{factors}: the market, "
             "size (SMB, small minus big), value (HML, cheap minus expensive), profitability or ``quality'' (RMW, robust minus weak), investment "
             "(CMA, conservative minus aggressive) and momentum (MOM). Each fund's weekly gap with its conventional market (SPY for US funds, ACWI for "
             "world funds; USD, total return) is regressed on the Fama--French five factors plus momentum, US factors for US funds and developed-market "
             "factors for world funds, with Newey-West standard errors. The hypothesis, written before the test, was that screening out indebted "
             "companies and financials creates a quality tilt (positive RMW) and a growth tilt (negative HML), with no reliable $\\alpha$.")
    L.append("\\begin{table}[!htb]\\centering\\small\\caption{Factor loadings of each fund's gap with its conventional market (weekly, USD; $t$-statistics in parentheses)}\\label{tab:ff}")
    L.append("\\resizebox{\\linewidth}{!}{\\begin{tabular}{llrrrrrrrrr}\\toprule Fund & Gap vs & Weeks & $\\alpha$/yr & Market & SMB & HML & RMW & CMA & MOM & $R^2$ \\\\\\midrule")
    for t in ["SPUS", "HLAL", "SPTE", "SPRE", "WSHR", "SPWO", "UMMA"]:
        r = g.loc[t]
        cell = lambda c: f"{n2(r['b_' + c], '+.2f')} ({n2(r['t_' + c], '.1f')})"
        L.append(f"{t} & {r['regression'].split()[-1]} & {int(r['weeks'])} & {n2(r['alpha_per_year_%'], '+.1f')}\\% ({n2(r['alpha_t'], '.1f')}) & "
                 + " & ".join(cell(c) for c in ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "MOM"]) + f" & {r['R2_%']:.0f}\\% \\\\")
    L.append("\\midrule")
    for r, lab in [(spy, "SPY (check)"), (acwi, "ACWI (check)")]:
        L.append(f"{lab} & rf & {int(r['weeks'])} & {n2(r['alpha_per_year_%'], '+.1f')}\\% ({n2(r['alpha_t'], '.1f')}) & {r['b_Mkt-RF']:.2f} & \\multicolumn{{5}}{{l}}{{market loading of the benchmark itself}} & {r['R2_%']:.0f}\\% \\\\")
    L.append("\\bottomrule\\end{tabular}}\\par\\footnotesize Factor data from Kenneth French's data library, to 30 October 2026, so the last six weeks are not covered. "
             "The check rows regress SPY and ACWI on their own factors: a market loading near 1 and an $R^2$ near 100\\% show the data are aligned. "
             "MNZL and the Amana funds are too young.\\end{table}")
    sp_ = g.loc["SPUS"]; hl_ = g.loc["HLAL"]; ws_ = g.loc["WSHR"]; te_ = g.loc["SPTE"]
    L.append(f"\\textbf{{Result.}} The quality half of the hypothesis is rejected for the US funds. SPUS's gap with SPY loads strongly on value "
             f"(HML {n2(sp_['b_HML'], '+.2f')}, $t$ = {n2(sp_['t_HML'], '.1f')}), that is, against cheap stocks, but not on profitability "
             f"(RMW {n2(sp_['b_RMW'], '+.2f')}, $t$ = {sp_['t_RMW']:.1f}); HLAL shows the same growth tilt, more weakly (HML {n2(hl_['b_HML'], '+.2f')}, $t$ = {n2(hl_['t_HML'], '.1f')}). "
             f"US halal funds are \\emph{{growth}} funds, not quality funds. The technology fund even loads \\emph{{against}} profitability "
             f"(RMW {n2(te_['b_RMW'], '+.2f')}, $t$ = {n2(te_['t_RMW'], '.1f')}). The quality tilt appears only where an index is designed for it: WSHR, "
             f"whose index selects quality and low-volatility stocks, loads on profitability (RMW {n2(ws_['b_RMW'], '+.2f')}, $t$ = {ws_['t_RMW']:.1f}) "
             f"and smaller companies (SMB {n2(ws_['b_SMB'], '+.2f')}, $t$ = {ws_['t_SMB']:.1f}), with a market loading below 1. "
             f"One result needs care. Against the factors, SPUS keeps an $\\alpha$ of {n2(sp_['alpha_per_year_%'], '+.1f')}\\% a year ($t$ = {sp_['alpha_t']:.1f}), "
             "the only one in the table above 2; against the two sector returns of Section~\\ref{sec:tilt} it had none ($t$ = 0.54). "
             "Both tests use the same benchmark (SPY), so why does one find an $\\alpha$ and the other not? Three reasons: the factor test ends on 30 October 2026 "
             "(358 weeks against 364); without controls, Table~\\ref{tab:vs} lets the growth tilt and the gap move together, while here the negative value loading "
             "absorbs part of the gap's variation and narrows the error band; and the style factors cannot see industry membership. "
             "The two together say that SPUS's lead came from its industries, technology above all, which the style factors do not capture, "
             "not from stock-picking skill. With seven funds tested, there is also about a one-in-four chance that at least one $\\alpha$ would pass 2 by luck alone.")
    return "\n".join(L)



# ------------------------------------------------------------------ fund page 4
AUM_TIER = lambda a: ("high (under US\\$50 million)" if a < 50 else "moderate (US\\$50--500 million)" if a < 500 else "low (over US\\$500 million)")


def fund_page4(t):
    d = DD[t]
    buckets = V1.buckets
    L = ["\\clearpage", f"\\noindent{{\\color{{iirblue}}\\bfseries\\large {t} \\textmd{{--- due diligence and Canadian notes}}}}\\par\\medskip"]
    L.append("\\subsection*{Structure}")
    L.append("\\begin{tabularx}{\\linewidth}{@{}>{\\bfseries}p{3.4cm}X@{}}")
    L.append(f"Legal vehicle & {d['trust']} \\\\")
    L.append(f"Who runs it & {d['manager']} \\\\")
    L.append(f"Domicile & {d['domicile']} \\\\")
    aum_ = rk.loc[t, "aum_usd_m"]
    L.append(f"Closure risk & {AUM_TIER(aum_)}; about US\\$" + f"{aum_:,.0f}".replace(",", "{,}") + " million in assets \\\\")
    L.append("\\end{tabularx}")
    if t in SPECIFIC:
        L.append(SPECIFIC[t])

    L.append("\\subsection*{Shariah rules in practice}")
    if t in nport.index:
        r = nport.loc[t]
        per = f"{pd.Timestamp(r['first']).strftime('%B %Y')} to {pd.Timestamp(r['last']).strftime('%B %Y')}" if r["filings"] > 1 else pd.Timestamp(r["last"]).strftime("%B %Y")
        der = "no derivatives" if r["deriv"] == 0 else f"derivatives in {int(r['deriv'])} filing{'s' if r['deriv'] > 1 else ''}, all rights or warrants received through corporate actions and worth almost nothing"
        L.append(f"In its {int(r['filings'])} quarterly SEC report{'s' if r['filings'] > 1 else ''} ({per}): no security on loan, no borrowing, {der}, and "
                 + ("no debt-type holding" if t != "SPSK" else f"no Treasury, bill or money-market holding; {100*suk['entries_sukuk_identified']/suk['holding_entries']:.0f}\\% of its holding entries name a sukuk, and the filings alone cannot confirm the rest")
                 + f". Cash outside the holdings: median {r['medcash']:.2f}\\%, highest {r['maxcash']:.2f}\\% of assets (Section~\\ref{{sec:nport}}).")
    elif t == "WSHR":
        L.append("As a Canadian fund, WSHR files no N-PORT, so its holdings cannot be checked filing by filing; its semi-annual Shariah audit fatwa is the available evidence.")
    else:
        L.append("A grantor trust holding only gold files no N-PORT. Its annual reports and bar lists are the evidence: the trust holds allocated bars and, according to its sponsor, does not lend its gold.")

    L.append("\\subsection*{Distributions}")
    r = dist.loc[t]
    if r["total"] == 0:
        L.append("None. " + ("Gold earns no income, so the trust pays nothing and there is nothing to purify; the trust sells small amounts of gold to pay its fee."
                             if t in ("GLDM", "IAU", "SGOL") else "The fund had paid no distribution by 10 December 2026."))
    else:
        freq = {12: "monthly", 4: "quarterly", 1: "annual"}.get(int(r["per_year"]), f"{int(r['per_year'])} a year")
        cv = "" if pd.isna(r["cv"]) else f" The yearly total varied by {r['cv']:.0f}\\% (coefficient of variation) over its {int(r['full_years'])} full years" + (", among the most stable in the study." if r["cv"] <= 10 else ", which makes it a less predictable source of income." if r["cv"] >= 25 else ".")
        L.append(f"{int(r['total'])} distributions since {pd.Timestamp(r['first']).strftime('%B %Y')}, usually {freq}; {'CA' if t == 'WSHR' else 'US'}\\${r['paid_12m']:.3f} per share in the last 12 months"
                 f" ({f2(buckets.loc[t, 'yield_12m_%'])} yield).{cv}")
        if t == "SPSK":
            L.append(" In 2024 and 2025 a single December payment made up 44--47\\% of the year's total, so its monthly payments alone understate its income.")

    L.append("\\subsection*{For a Canadian investor}")
    if t == "WSHR":
        L.append("A Canadian-listed fund trades in Canadian dollars, so there is no conversion cost and no currency risk on the purchase itself "
                 "(the fund's foreign holdings still move with currencies). It is not US property for US estate tax and not ``specified foreign "
                 "property'' for Form T1135. In a non-registered account its distributions are reported on a T3 slip.")
    else:
        cur = ""
        if t in fx_b.index:
            wl = fx_a[(fx_a["fund"] == t) & (fx_a["period"] == "whole_life")].iloc[0]
            cur = (f"Over its life the currency added {f2(wl['annual_currency_effect_%'])} a year for a Canadian, and its volatility was "
                   f"{wl['vol_USD_%']:.1f}\\% in US dollars against {wl['vol_CAD_%']:.1f}\\% in Canadian dollars (Section~\\ref{{sec:fx}}). ")
        L.append(cur + "As a US-listed fund it carries the general points for US listings set out in Section~\\ref{sec:cdn}: US estate tax, Form T1135 "
                 "and the tax on distributions outside registered accounts. "
                 + ("Because it pays almost no income, the 15\\% US withholding in a TFSA costs very little here." if buckets.loc[t, "yield_12m_%"] < 1 else
                    "Because it pays a high yield, the 15\\% US withholding lost in a TFSA is a large part of its cost; an RRSP avoids it." if buckets.loc[t, "yield_12m_%"] >= 3 else
                    "The 15\\% US withholding lost in a TFSA is a modest part of its cost.")
                 + (" A grantor trust holds the gold for its shareholders; how a Canadian reports gains on it is a question for a tax adviser." if t in ("GLDM", "IAU", "SGOL") else ""))
    L.append(summary_assessment(t))
    return "\n".join(L)



def summary_assessment(t):
    """Strengths, weaknesses and role, chosen by fixed rules from numbers already shown in the chapter
    (no new claims). The same rules apply to every fund; at most four of each are listed."""
    sc, c, f = V1.score.loc[t], V1.cost.loc[t], V1.facts.loc[t]
    b = V1.buckets.loc[t]
    allin = V1.cost["ALL_IN_standard_%"]
    cost_rank = int(allin.rank(method="min").loc[t])
    aum_rank = int(rk["aum_usd_m"].rank(ascending=False, method="min").loc[t])
    young = sc["history_years"] < 1
    gold = t in ("GLDM", "IAU", "SGOL")
    S_, W_ = [], []
    if sc["A_shariah_%"] >= 100:
        S_.append("Full marks on documented Shariah governance: board, audit, screen and purification disclosure.")
    if cost_rank <= 4:
        S_.append(f"Among the four cheapest funds to hold for a Canadian: {f2(c['ALL_IN_standard_%'])} a year all-in (TFSA, standard account), rank {cost_rank} of 15.")
    if f["listing_currency"] == "CAD":
        S_.append("Priced in Canadian dollars: no currency conversion to buy or sell.")
    if aum_rank <= 4:
        S_.append(f"One of the four largest funds in the study (rank {aum_rank} of 15 by assets).")
    if not young and rk.loc[t, "volatility_%"] < 12:
        S_.append(f"Among the calmest funds: {rk.loc[t, 'volatility_%']:.1f}\\% volatility a year, against about 16\\% for world stocks (ACWI).")
    if t in conc.index and conc.loc[t, "effective_holdings"] >= 100:
        S_.append(f"Broadly diversified: behaves like about {conc.loc[t, 'effective_holdings']:.0f} equal holdings.")
    if b["corr_with_SPUS"] <= 0.30 and t != "SPUS":
        S_.append(f"Moves largely independently of US halal stocks (daily correlation with SPUS {b['corr_with_SPUS']:.2f}).")

    if sc["A1_board"] == 0 and sc["A2_audit"] == 0:
        W_.append("No Shariah board and no Shariah audit: screened, not supervised, so the Shariah gate caps its score.")
    if sc["history_years"] < 2:
        W_.append(f"Short history ({sc['history_years']:.1f} years): risk and return estimates are uncertain.")
    if rk.loc[t, "aum_usd_m"] < 50:
        W_.append(f"Small (about US\\${rk.loc[t, 'aum_usd_m']:.0f} million in assets): small funds close more often.")
    if not gold and sc["top10_%"] > 50:
        W_.append(f"Concentrated: its ten largest holdings are {sc['top10_%']:.0f}\\% of the fund.")
    if t in ovl.index:
        o = ovl.loc[t].drop(t, errors="ignore").astype(float)
        if o.max() >= 60:
            W_.append(f"{o.max():.0f}\\% the same portfolio as {o.idxmax()}: holding both adds fees, not diversification.")
    if cost_rank >= 12:
        W_.append(f"Among the most expensive to hold for a Canadian: {f2(c['ALL_IN_standard_%'])} a year all-in, rank {cost_rank} of 15.")
    if t in V1.td.index and pd.notna(V1.td.loc[t, "td_3y"]) and V1.td.loc[t, "td_3y"] <= -1.0:
        W_.append(f"Trailed its own index by {abs(V1.td.loc[t, 'td_3y']):.2f} points a year over three years.")
    if not young and rk.loc[t, "volatility_%"] >= 20:
        W_.append(f"More volatile than world stocks: {rk.loc[t, 'volatility_%']:.1f}\\% a year, against about 16\\% for ACWI.")
    if str(f["purification_status"]).startswith("ASSUMED"):
        W_.append("No published purification rate; this report assumes 5\\% of dividends.")
    if not S_:
        S_.append("None of the report's strength thresholds is met; its ranks are on the previous page.")

    rm = V1.rank_main.loc[t]
    L = ["\\subsection*{Summary assessment \\textmd{\\footnotesize\\color{iirmuted}(fixed rules, same for every fund; Section~\\ref{sec:readfund})}}",

         "\\begin{tcolorbox}[enhanced,sidebyside,lefthand ratio=0.5,frame hidden,interior hidden,borderline north={0.35pt}{0pt}{iirrule},arc=0pt,sidebyside gap=18pt,"
         "left=0pt,right=0pt,top=4pt,bottom=2pt,fontupper=\\small,fontlower=\\small,segmentation hidden]",
         "{\\sffamily\\bfseries Strengths}\\begin{itemize}[leftmargin=*,itemsep=1pt,topsep=2pt]"]
    L += [f"\\item {x}" for x in S_[:4]]
    L += ["\\end{itemize}\\tcblower", "{\\sffamily\\bfseries Weaknesses}\\begin{itemize}[leftmargin=*,itemsep=1pt,topsep=2pt]"]
    L += [f"\\item {x}" for x in (W_[:4] if W_ else ["None of the report's weakness thresholds is met."])]
    L += ["\\end{itemize}\\end{tcolorbox}"]
    L.append(f"\\textbf{{Role in this report's goals.}} {esc(str(rm['bucket_MAIN']))}, rank {int(rm['rank_in_bucket'])} within the goal" + ("; " if t != "SPUS" else ". ")
             + ("" if t == "SPUS" else f"daily correlation with SPUS {b['corr_with_SPUS']:.2f}. ") + f"See Section~\\ref{{sec:best}} for the goal ranking and Section~\\ref{{sec:portfolios}} for how funds combine.")
    return "\n".join(L)

def sources_tables():
    """Appendix B tables, read from the study's files: EDGAR series of every filing fund (step 20)
    and, per fund, the sources recorded for its facts (etf_facts.csv), with the secondary ones marked."""
    byf = _x("20_shariah_compliance_in_filings_results.xlsx", "2_by_filing")
    ser = byf.groupby("fund").agg(series=("series", "first"), n=("file", "size"),
                                  first=("report_date", "min"), last=("report_date", "max"))
    L = ["\\begin{table}[!htb]\\centering\\footnotesize\\caption{SEC Form N-PORT reports used in this study (EDGAR series)}\\label{tab:edgar}",
         "\\begin{tabular}{llrl}\\toprule Fund & EDGAR series & Reports & Report dates \\\\\\midrule"]
    for t, r in ser.loc[["SPUS", "HLAL", "MNZL", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK", "AMGR", "AMEI", "AMEM"]].iterrows():
        d = (f"{pd.Timestamp(r['first']):%b %Y} -- {pd.Timestamp(r['last']):%b %Y}" if r["n"] > 1 else f"{pd.Timestamp(r['last']):%b %Y}")
        L.append(f"{t} & {r['series']} & {int(r['n'])} & {d} \\\\")
    L.append("\\bottomrule\\end{tabular}\\par\\smallskip\\begin{minipage}{0.9\\linewidth}\\raggedright "
             "Each series' filings are listed at \\url{https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&type=NPORT-P&CIK=} followed by the series code. "
             "The accession number and report date of every one of the 148 reports are in the data release (file 07).\\end{minipage}\\end{table}")
    PRIMARY = ("sp-funds.com", "wahed", "ssga.com", "wealthsimple audit", "fatwa", "saturna", "ishares.com", "abrdn.com")
    SECONDARY = ("stockanalysis", "halalwallet", "pionline", "247wallst", "investing.com", "aaii", "morningstar", "etfdb", "lifemoney", "musaffa")
    L.append("\\begin{table}[!htb]\\centering\\footnotesize\\caption{Where each fund's facts came from, as recorded in \\texttt{etf\\_facts.csv}}\\label{tab:factsrc}")
    L.append("\\begin{tabularx}{\\linewidth}{@{}l>{\\raggedright\\arraybackslash}Xc@{}}\\toprule Fund & Sources recorded (with dates where recorded) & Secondary only? \\\\\\midrule")
    for t in ORDER:
        src = str(V1.facts.loc[t, "sources"])
        parts = [x.strip() for x in src.split(";") if x.strip()]
        # an issuer document counts only when the recorded part names the issuer's own page or notice and is not a to-do
        sec_only = not any(any(k in x.lower() for k in PRIMARY) and "verify" not in x.lower() for x in parts)
        L.append(f"{t} & {esc(src)} & {'yes' if sec_only else 'no'} \\\\")
    L.append("\\bottomrule\\end{tabularx}\\par\\smallskip\\begin{minipage}{0.95\\linewidth}\\raggedright "
             "``Secondary only'' marks funds whose recorded facts rest entirely on aggregators (Stock Analysis, Halal Wallet, Pensions \\& Investments, "
             "24/7 Wall St., Investing.com, AAII, Morningstar, ETFdb, LifeMoney, Musaffa) rather than on the issuer's own documents; their figures "
             "should be checked against the issuer before being relied on.\\end{minipage}\\end{table}")
    return "\n".join(L)

# ------------------------------------------------------------------ assemble
def main():
    pre = open("preamble.tex").read()
    primer = open("primer.tex").read()
    results = open("results.tex").read()
    appendix = open("appendix.tex").read().replace("%%SOURCES_TABLES%%", sources_tables())
    results = (results.replace("%%BUCKET_TABLE%%", V1.results_tables()).replace("%%WINNERS_TABLE%%", V1.winners_table())
                      .replace("%%COST_TABLE%%", V1.cost_table()).replace("%%PORT_TABLE%%", V1.portfolio_table()))
    pages = "{\\setstretch{1.08}\n" + "\n\n".join(V1.fund_page(t) + "\n" + fund_page3(t) + "\n" + fund_page4(t) for t in ORDER) + "\n\\clearpage}"
    body = (pre + primer + "\n\\clearpage\n" + league_tables() + "\n\\clearpage\n" + research() + "\n" + research_more() +
            "\n\\clearpage\n\\part{The funds, one by one}\\label{part:funds}\n\\newgeometry{margin=0.95in,top=0.95in,bottom=0.9in,headheight=14pt,headsep=14pt}{\\fontsize{10.5}{13.2}\\selectfont\\setstretch{1.12}\\setlength{\\parskip}{2.5pt}\n" + pages + "\n\\clearpage}\\restoregeometry\n" + results + appendix + "\n\\end{document}\n")
    open("halal_etf_report_v8.tex", "w").write(body)
    print("wrote halal_etf_report_v8.tex")


if __name__ == "__main__":
    main()
