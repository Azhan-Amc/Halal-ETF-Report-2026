# The Halal ETF Report 2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25579388.svg)](https://doi.org/10.5281/zenodo.25579388)

> **Draft under issuer review.** Version 8.2 (21 December 2026) corrects factual errors in version 8, so please use it instead. The fund sponsors were sent their chapters and invited to correct facts by 4 January 2027. The final version follows after that date. What changed is listed in [`VERSIONS.md`](VERSIONS.md).

**The halal ETFs a Canadian can buy: how they work, what they really cost, and which goal they fit.**

Mohammad Azhan Chowdhry, independent researcher, Montréal
ORCID [0009-0002-6599-5574](https://orcid.org/0009-0002-6599-5574) · azhan.amc@gmail.com

📄 **Read the paper:** [`paper/Chowdhry_2026_The_Halal_ETF_Report_v8_2.pdf`](paper/Chowdhry_2026_The_Halal_ETF_Report_v8_2.pdf) (109 pages, version 8.2, market data to 10 December 2026)

📊 **Use the data:** [`data_release/`](data_release/) (release 2026-r3): CSV files and one Excel workbook, with a [data dictionary](data_release/DATA_DICTIONARY.md) and checksums

---

## What this study does

The study covers 15 funds: 12 halal ETFs (US-listed and Canadian-listed equity, sukuk and REIT funds) and 3 physical gold trusts. One more halal ETF, KWIN, is not covered yet. The study asks one practical question: **which fund best fits each goal of a Muslim investor in Canada**, from preserving capital to aggressive growth?

- **Goals by rules written before the data.** Each fund is placed in a goal (G1 preserve to G5 diversifier) by its measured risk, using rules fixed in advance. Every later change is listed in Appendix A of the paper.
- **The real all-in cost for a Canadian.** The cost of each fund combines the MER, US and foreign withholding tax, currency conversion and bid-ask spread for TFSA and RRSP accounts. Shariah purification is shown separately from fees.
- **A quality scorecard with a Shariah gate.** Each fund is scored on Shariah governance and investment quality. A fund with neither a Shariah board nor a Shariah audit cannot outscore a supervised fund.
- **Six league tables.** Funds are ranked on size, trading volume, volatility, growth (CAGR), Sharpe ratio and age.
- **Eleven original studies.** Among them:
  - halal vs conventional returns with Newey-West errors and a sector split;
  - what the US dollar did for a Canadian holder;
  - what 148 SEC N-PORT filings show about Shariah rules in practice;
  - whether screens force stocks out after market falls;
  - a Fama-French five-factor and momentum attribution.

## How the code is organised

Each numbered script does one step. It writes `<script>_results.xlsx`, and most also print a summary. Run them in order.

| Step | Script | What it does |
|---|---|---|
| 01 | `01_download_etf_prices.py` | Daily prices and distributions for every fund and benchmark (Yahoo Finance) → `data/` |
| 02 | `02_risk_profile_and_buckets.py` | Risk profile of each fund and its goal bucket, using the pre-written rules |
| 03 | `03_all_in_canadian_cost.py` | All-in yearly cost for a Canadian, by account type and conversion route |
| 04 | `04_quality_scorecard.py` | Shariah and investment quality scorecard, Shariah gate, best fund per goal |
| 05 | `05_goal_portfolios.py` | Simple goal portfolios built from the winning funds |
| 06 | `06_paper_figures.py` | Figure 1 (goal portfolios) → `paper/` |
| 07 | `07_fund_profile_charts.py` | One chart per fund → `paper/profiles/` |
| 09 | `09_download_holdings_from_sec.py` | Full holdings history from SEC N-PORT filings → `sec/` |
| 10 | `10_download_fund_profiles_yahoo.py` | Sector weights, plus two conventional sector ETFs as measuring sticks |
| 11 | `11_halal_vs_conventional_v2.py` | Halal funds vs their markets: Newey-West tests, sector split, crashes, gold and sukuk, 20-year cost |
| 12 | `12_holdings_deep_dive.py` | Concentration, overlap between funds, countries, and how often the screen changes holdings |
| 13 | `13_rankings.py` | The six league tables |
| 16 | `16_make_report_research_figures.py` | Figures 3 to 7 |
| 18 | `18_download_factor_data.py` | Fama-French factors from Kenneth French's data library → `data/factors/` |
| 19 | `19_currency_decomposition.py` | Study 8: how much of a Canadian's return came from the US dollar |
| 20 | `20_shariah_compliance_in_filings.py` | Study 9: loans, borrowing, interest-bearing holdings and derivatives in every N-PORT filing |
| 21 | `21_distribution_history.py` | Distribution history of every fund |
| 22 | `22_screen_turnover_after_falls.py` | Study 10: do screens force stocks out after market falls? |
| 23 | `23_factor_attribution.py` | Study 11: is halal screening a factor tilt? |
| 26 | `26_make_cost_figure.py` | Figure 2 (all-in cost, with purification shown apart) |
| 27 | `27_build_full_report_v8.py` | Builds the paper's LaTeX from the result files and the text in `report_text_v8_2/` |
| 28 | `28_build_data_release.py` | Writes the public data release: CSVs, Excel workbook, data dictionary, checksums |
| 29 | `29_sukuk_fund_holdings_check.py` | Checks every SPSK holding in its SEC filings by name (the debt-type test of step 20 cannot separate sukuk from bonds) |
| 30 | `30_check_report_numbers.py` | A check, not a result: traces the numbers written in the report to the result files. After `make_paper.sh`, copy `build/halal_etf_report_v8.tex` here, then run it |

The study itself has 23 scripts, numbered 01 to 29 by step; script 30 only checks the finished report. Numbers 08, 14, 15, 17, 24 and 25 belonged to earlier report builders and the slide decks; they stay in my working folder and are not reused.

`iir_style.py` gives every figure the same fonts, colours and axes. The fonts (Source Serif 4, Source Sans 3 and IBM Plex Mono, all under the SIL Open Font Licence) are bundled in `fonts/`, so the paper builds the same on any machine.

`etf_facts.csv` holds the hand-collected facts for each fund: MER, assets, Shariah board, audit, screen and purification. Each row names its sources. `tracking_difference_from_fact_sheets.csv` holds the tracking differences published in fund fact sheets.

## Reproduce the results

```bash
pip install -r requirements.txt

# 1. Download the data (not included, see below)
python3 01_download_etf_prices.py
python3 09_download_holdings_from_sec.py     # first set your own name and email in USER_AGENT (SEC rule)
python3 10_download_fund_profiles_yahoo.py
python3 18_download_factor_data.py

# 2. Run the study
for s in 02 03 04 05 11 12 13 19 20 21 22 23 29; do python3 ${s}_*.py; done

# 3. Rebuild the paper and the data release (needs XeLaTeX and latexmk, e.g. MacTeX)
bash make_paper.sh                           # writes paper/halal_etf_report_v8_2_rebuilt.pdf and data_release/
```

The result files used in the paper are included, so step 3 runs without rerunning the study. It still needs the `data/` folder from step 1, because the fund charts and a few tables read prices directly.

**Why raw data is not included.** Yahoo Finance's terms do not allow redistribution of its price data, so the download scripts are published instead. SEC filings and the Kenneth French factors are free to download with the scripts above. Yahoo revises past prices from time to time, so a fresh download can move some figures slightly.

## Versions

Each published version is a tagged GitHub release (`v8`, `v8.2`, ...). Data releases are numbered separately (`2026-r1`, `2026-r2`, ...), so any earlier edition can be rebuilt exactly. What changed in each version is in [`VERSIONS.md`](VERSIONS.md). A data release never changes after publication: a correction gets a new release number, and `SHA256SUMS.txt` lets you check that your copy matches.

## Main choices, in one place

- Returns are in Canadian dollars, total return (distributions reinvested). Benchmarks (SPY, ACWI, BND) are measuring sticks, never holdings.
- Regressions use Newey-West standard errors with lag ⌊4(n/100)^(2/9)⌋. Funds with less than a year of history are not tested.
- Rounding is half-up everywhere (0.815 → 0.82), so tables, charts and text agree.
- Every rule change after the first look at the data is listed with its reason in Appendix A of the paper (changes A to F). Corrections G and H, made during the fact check, are listed there too.

## Cite this work

> Chowdhry, M. A. (2026). *The Halal ETF Report 2026: The halal ETFs a Canadian can buy* (IIR Research Report 2026-07, Version 8.2, draft). Zenodo. https://doi.org/10.5281/zenodo.25579388

Code and data: https://github.com/Azhan-Amc/Halal-ETF-Report-2026. The DOI https://doi.org/10.5281/zenodo.25401124 always leads to the latest version. Version 8, now superseded, is archived at https://doi.org/10.5281/zenodo.25401125. A `CITATION.cff` file is included, so GitHub's "Cite this repository" button gives the reference in APA or BibTeX.

## Disclosures

I hold a personal position in HLAL, one of the funds studied. I am also on Manzil's waiting list for a chequing account; Manzil sponsors MNZL. No fund sponsor paid for this report.

**This is research and education, not financial, tax, legal or religious advice.** I am not registered with the Autorité des marchés financiers or any other securities regulator as an adviser or dealer. The goal rankings are general findings, not recommendations for any one person. Fund facts change, so check each fund's own documents, and ask a qualified scholar about Shariah questions.

## Use of AI

I used Claude (Anthropic) for help with code, data collection, fact-checking and drafting. I made the research decisions, and I am responsible for the content and any errors.

## Licence

- Code: MIT licence (`LICENSE`).
- Paper, text and data in `paper/`, `report_text_v8_2/` and `data_release/`: Creative Commons Attribution 4.0 (CC BY 4.0). You may share and adapt them with credit.
- Fonts in `fonts/`: SIL Open Font Licence 1.1.
