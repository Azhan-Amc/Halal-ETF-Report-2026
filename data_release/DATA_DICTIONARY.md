# Data dictionary: The Halal ETF Report 2026 (release 2026-r3)

Data to 2026-12-10. Every value is copied from the study's result files; the step number says which script produced it.
Type: **observed** (read from a source), **estimated** (computed, with sampling error), **assumed** (a stated assumption, labelled in the report).
Missing values are left blank: a fund too young for a measure, or a fund that does not file N-PORT (WSHR, gold trusts) for holdings-based measures.

| Variable | File | Definition | Unit | Source | Type |
|---|---|---|---|---|---|
| `ticker` | all | Exchange ticker of the fund | text | Exchange listing | observed |
| `fund_name, issuer` | 01 | Fund's legal name and sponsor | text | Prospectus and fund page | observed |
| `listing_country, trading_currency` | 01 | Where the fund is listed and the currency it trades in | text | Exchange listing | observed |
| `launch_date, age_years` | 01 | First trading day; years from launch to the data date | date; years | Yahoo Finance price history | observed |
| `asset_type` | 01 | Equity, REIT equity, sukuk or gold trust | category | Prospectus | observed |
| `mer_pct` | 01 | Management expense ratio as published (e.g. 0.565 for WSHR) | % of assets per year | Fund documents, Dec. 2026 (etf_facts.csv) | observed |
| `aum_usd_m` | 01 | Assets under management | US$ million | Fund pages, Nov.-Dec. 2026 (step 13) | observed |
| `median_daily_dollar_volume_usd_m` | 01 | Median of daily price x volume over the last 252 trading days | US$ million per day | Yahoo Finance (step 13) | observed |
| `holdings` | 01 | Number of holdings in the latest holdings list | count | Fund pages / SEC N-PORT (etf_facts.csv) | observed |
| `top10_weight_pct` | 01 | Sum of the weights of the ten largest holdings | % of net assets | Latest holdings list (step 04) | observed |
| `effective_holdings` | 01, 03 | 1 / sum of squared weights: the number of equal holdings the fund behaves like | count | Latest SEC N-PORT filing (step 12) | estimated |
| `shariah_*_score_0_2` | 01 | Scorecard lines A1-A4: 0 none, 1 partial, 2 full (rules in Appendix A) | 0-2 | Prospectuses, Shariah certificates (step 04) | observed (scored) |
| `purification_status` | 01 | Whether the purification rate is published, assumed (5%), not yet needed, or not applicable | text | Fund documents (etf_facts.csv) | observed / assumed |
| `volatility_cad_pct` | 01, 02 | Annualized standard deviation of daily total returns in CAD, 20 Dec. 2023 to 10 Dec. 2026 (shorter for young funds) | % per year | Yahoo Finance (step 13) | estimated |
| `volatility_note` | 01 | Flag for funds with under three years of data | text | Step 13 | observed |
| `max_drawdown_cad_pct` | 02 | Largest fall from a previous peak, whole history, total return in CAD | % | Yahoo Finance (step 02) | observed |
| `cagr_3y_cad_pct, cagr_since_launch_cad_pct` | 02 | Compound annual growth rate of total return in CAD | % per year | Yahoo Finance (step 13) | observed |
| `sharpe_3y, sharpe_3y_95_low/high` | 02 | Annual return over volatility with a 0% risk-free rate, and its 95% range (Lo, 2002) | ratio | Step 13 | estimated |
| `corr_with_spus_daily, beta_vs_spy` | 02 | Daily return correlation with SPUS; beta against SPY | ratio | Step 02 | estimated |
| `yield_12m_pct` | 02 | Distributions of the last 12 months over the price | % | Yahoo Finance (step 02) | observed |
| `*_pct in 05_canadian_cost_model` | 05 | Components of the yearly all-in cost for a Canadian: MER, purification, withholding, conversion, spread | % of the investment per year | Step 03 | estimated (conversion 1.5% each way and some spreads assumed) |
| `all_in_cost_tfsa_standard_pct` | 01, 05 | Total yearly cost in a TFSA through a standard brokerage conversion | % per year | Step 03 | estimated |
| `quality_score, quality_score_before_shariah_gate` | 01 | Scorecard total (0-100) after and before the Shariah gate | points | Step 04 | observed (scored) |
| `goal_bucket, rank_in_goal` | 01 | Investor goal assigned by the pre-written rules, and rank within it | category; rank | Steps 02 and 04 | observed (rule-based) |
| `overlap (04)` | 04 | Share of the portfolio two funds hold in common: sum over stocks of the smaller weight | % of portfolio | Latest SEC N-PORT filings (step 12) | observed |
| `portfolio results (06)` | 06 | Total and annual return, volatility, drawdowns of the goal portfolios after each fund's ongoing costs, CAD (rebalancing trades not charged; the non-halal reference carries only its MERs) | % | Step 05 | estimated (simulation) |
| `accession, series, report_date (07)` | 07 | Identifier of each N-PORT report on EDGAR, the fund's series code and the portfolio date it reports | text; date | SEC EDGAR (steps 09, 20) | observed |
| `issuer_as_filed, holding_entries, max_pct_of_fund (08)` | 08 | SPSK issuers whose names in the filings do not identify a sukuk: number of holding entries and largest weight | text; count; % of fund | SEC EDGAR (step 29) | observed |

Research and education only; not investment advice. Licence: CC BY 4.0 (credit: Chowdhry, M. A., The Halal ETF Report 2026).
