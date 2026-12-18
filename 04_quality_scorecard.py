"""
04 - Quality scorecard and the best halal ETF for each goal
===========================================================

Study: Halal ETF Study (spec section 5 and section 7, step 6).
Reads: etf_facts.csv, 02_risk_profile_and_buckets_results.xlsx,
       03_all_in_canadian_cost_results.xlsx

Question
--------
Inside each goal bucket, which fund is best on Shariah quality, investment
quality and fit for a Canadian? (Past returns are NOT used: spec section 4.)

Scoring rules (each line 0, 1 or 2 points), fixed before scoring
----------------------------------------------------------------
A. Shariah quality (40%)  - judgments recorded in etf_facts.csv with sources
   A1 Shariah board: named independent board for the fund = 2; certifier or
      adviser only = 1; none = 0
   A2 External Shariah audit: separate auditor or published audit certificate
      = 2; same firm as the board / adviser review = 1; none = 0
   A3 Screen strictness: AAOIFI-level 30% debt limit (or asset-based sukuk) = 2;
      33% / 33.33% limits or an in-house policy = 1; no screen = 0
      (gold: structure passes AAOIFI Standard 57 but no certificate = 1)
   A4 Purification: published figure = 2 (no income to purify also = 2);
      process stated but no figure found = 1; nothing = 0
B. Investment quality (40%)
   B1 MER: <= 0.45% = 2; <= 0.60% = 1; above = 0
   B2 Liquidity, spread used in step 5: <= 0.05% = 2; <= 0.15% = 1; above = 0
   B3 Diversification: >= 200 holdings AND top-10 <= 45% = 2; one of the two
      = 1; neither = 0. Not scored for gold (a single asset by design).
   B4 Survival: AUM >= US$100M AND >= 3 years of history = 2; one of the two
      = 1; neither = 0
   (Tracking difference: not scored. No index data for most funds yet.)
C. Fit for a Canadian (20%)
   C1 All-in yearly cost, standard FX case (step 5): <= 0.60% = 2;
      <= 1.00% = 1; above = 0
   C2 Listing: CAD = 2; USD (buyable at Canadian brokers) = 1
Each block = points / maximum points of the lines that apply. Total score =
40% A + 40% B + 20% C, on 0-100. Winner per bucket = highest total; a tie is
broken by the lower all-in cost.

Buckets
-------
MAIN: step 3 buckets + the concentration rule written in the spec before any
data: "top-10 weight > 50% -> G4" (equity funds only; not gold, not sukuk).
It could only be applied now that step 1 has the holdings data.
ALTERNATIVE (robustness): step 3 buckets without the concentration rule.

Version 2 - input corrections only (no rule changed)
---------------------------------------------------
etf_facts.csv corrected on 2026-12-11 from newer sources: AMGR, AMEM, AMEI
purification line 0 -> 1 (Amana publishes annual purification factors for its
funds; none yet for the new ETFs); MNZL top-10 weight 40.1% -> 43.2% and 486
holdings. Version 1's output is kept as *_v1.

How to run:  python3 04_quality_scorecard.py
Output: printed tables and 04_quality_scorecard_results.xlsx
"""

import numpy as np
import pandas as pd

WEIGHTS = {"A": 0.40, "B": 0.40, "C": 0.20}
NOT_EQUITY = {"SPSK", "GLDM", "IAU", "SGOL"}
GOLD = {"GLDM", "IAU", "SGOL"}


def pts_mer(m):
    return 2 if m <= 0.45 else 1 if m <= 0.60 else 0


def pts_spread(s):
    return 2 if s <= 0.05 else 1 if s <= 0.15 else 0


def pts_diversification(t, holdings, top10):
    if t in GOLD:
        return np.nan
    return int(holdings >= 200) + int(top10 <= 45)


def pts_survival(aum, years):
    return int(aum >= 100) + int(years >= 3)


def pts_all_in(c):
    return 2 if c <= 0.60 else 1 if c <= 1.00 else 0


def block(values):
    v = [x for x in values if not pd.isna(x)]
    return 100 * sum(v) / (2 * len(v))


def main():
    facts = pd.read_csv("etf_facts.csv").set_index("ticker")
    b2 = pd.read_excel("02_risk_profile_and_buckets_results.xlsx",
                       sheet_name="6_bucket_assignment").set_index("ticker")
    c3 = pd.read_excel("03_all_in_canadian_cost_results.xlsx",
                       sheet_name="1_all_in_cost").set_index("ticker")

    rows = []
    for t in facts.index:
        f = facts.loc[t]
        years = b2.loc[t, "history_years"]
        A = [f["ssb_score"], f["audit_score"], f["screen_score"], f["purification_disclosure_score"]]
        B = [pts_mer(f["mer_pct"]), pts_spread(c3.loc[t, "spread_used_%"]),
             pts_diversification(t, f["holdings"], f["top10_pct"]),
             pts_survival(f["aum_usd_m"], years)]
        C = [pts_all_in(c3.loc[t, "ALL_IN_standard_%"]),
             2 if f["listing_currency"] == "CAD" else 1]
        a, b, c = block(A), block(B), block(C)
        total = WEIGHTS["A"] * a + WEIGHTS["B"] * b + WEIGHTS["C"] * c

        step3 = b2.loc[t, "bucket_by_rule"]
        main_bucket = step3
        if t not in NOT_EQUITY and f["top10_pct"] > 50 and not step3.startswith("G4"):
            main_bucket = "G4 Aggressive (concentration rule)"

        rows.append({
            "ticker": t,
            "bucket_MAIN": main_bucket,
            "bucket_ALT (no concentration rule)": step3,
            "A1_board": A[0], "A2_audit": A[1], "A3_screen": A[2], "A4_purification": A[3],
            "B1_MER": B[0], "B2_liquidity": B[1], "B3_diversification": B[2], "B4_survival": B[3],
            "C1_all_in_cost": C[0], "C2_listing": C[1],
            "A_shariah_%": round(a, 1), "B_investment_%": round(b, 1), "C_canada_%": round(c, 1),
            "TOTAL": round(total, 1),
            "all_in_cost_%": c3.loc[t, "ALL_IN_standard_%"],
            "top10_%": f["top10_pct"],
            "history_years": years,
        })
    df = pd.DataFrame(rows)

    # Amendment C (v3, 13 Dec. 2026, after the external review): Shariah governance gate.
    # A fund with neither a Shariah board nor a Shariah audit (A1 = 0 and A2 = 0) cannot
    # outscore any supervised fund: its total is capped one point below the lowest supervised total.
    # The uncapped total is kept for comparing gated funds with each other.
    gated = (df["A1_board"] == 0) & (df["A2_audit"] == 0)
    cap = df.loc[~gated, "TOTAL"].min() - 1
    df["TOTAL_uncapped"] = df["TOTAL"]
    df.loc[gated, "TOTAL"] = df.loc[gated, "TOTAL"].clip(upper=cap)
    df["shariah_gate"] = np.where(gated, "screened, not certified (score capped)", "supervised")

    def winners(col):
        g = df.assign(group=df[col].str[:2])
        g = g.sort_values(["group", "TOTAL", "TOTAL_uncapped", "all_in_cost_%"], ascending=[True, False, False, True])
        g["rank_in_bucket"] = g.groupby("group").cumcount() + 1
        return g

    main_rank = winners("bucket_MAIN")
    alt_rank = winners("bucket_ALT (no concentration rule)")

    pd.set_option("display.width", 260)
    pd.set_option("display.max_columns", 40)
    score_cols = ["ticker", "A1_board", "A2_audit", "A3_screen", "A4_purification",
                  "B1_MER", "B2_liquidity", "B3_diversification", "B4_survival",
                  "C1_all_in_cost", "C2_listing", "A_shariah_%", "B_investment_%",
                  "C_canada_%", "TOTAL", "TOTAL_uncapped", "shariah_gate"]
    print("\n=== 1. Scorecard (points 0-2 per line; blocks and TOTAL on 0-100) ===")
    print(df.sort_values("TOTAL", ascending=False)[score_cols].to_string(index=False))

    rank_cols = ["group", "rank_in_bucket", "ticker", "TOTAL", "A_shariah_%",
                 "B_investment_%", "C_canada_%", "all_in_cost_%", "top10_%", "history_years"]
    print("\n=== 2. Ranking inside each bucket - MAIN (spec rules incl. concentration rule) ===")
    print(main_rank[rank_cols].to_string(index=False))
    print("\n=== 3. Ranking inside each bucket - ALTERNATIVE (without concentration rule) ===")
    print(alt_rank[rank_cols].to_string(index=False))

    best = pd.DataFrame({
        "MAIN_winner": main_rank[main_rank["rank_in_bucket"] == 1].set_index("group")["ticker"],
        "ALT_winner": alt_rank[alt_rank["rank_in_bucket"] == 1].set_index("group")["ticker"],
    })
    print("\n=== 4. Best fund per goal ===")
    print(best.to_string())

    with pd.ExcelWriter("04_quality_scorecard_results.xlsx") as xl:
        df.to_excel(xl, sheet_name="1_scorecard", index=False)
        main_rank.to_excel(xl, sheet_name="2_ranking_MAIN", index=False)
        alt_rank.to_excel(xl, sheet_name="3_ranking_ALT", index=False)
        best.to_excel(xl, sheet_name="4_best_per_goal")
    print("\nSaved: 04_quality_scorecard_results.xlsx")


if __name__ == "__main__":
    main()
