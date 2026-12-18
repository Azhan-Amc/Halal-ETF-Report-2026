"""
06 - Figures for the working paper
==================================

Reads the results of steps 03 and 05 and draws:
  paper/fig1_goal_portfolios.png   growth of 1 CAD for the goal portfolios
  paper/fig2_all_in_cost.png       what a Canadian really pays per year, by piece

No new numbers are calculated here: the figures only draw saved results.

How to run:  python3 06_paper_figures.py
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

OUT = "paper"
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iir_style as S
MAGENTA, BLUE, AQUA, ORANGE, YELLOW = S.NAVY, S.TEAL, S.SKY, S.AMBER, S.PLUM
GRAY, INK, GRID = S.REF, S.INK, S.GRID

plt.rcParams.update({
    
})


def fig1():
    g = pd.read_excel("05_goal_portfolios_results.xlsx", sheet_name="2_growth_of_1_CAD", index_col=0)
    series = [
        ("100% SPUS (aggressive)", "AGGRESSIVE SPUS", MAGENTA, "-"),
        ("60 WSHR / 20 SPSK / 20 GLDM", "BALANCED 60 WSHR/20 SPSK/20 GLDM", BLUE, "-"),
        ("100% WSHR (core)", "CORE WSHR", AQUA, "-"),
        ("100% SPSK (preserve)", "PRESERVE-b SPSK", ORANGE, "-"),
        ("Cash at 0%", "PRESERVE-a cash 0%", YELLOW, "-"),
        ("60 ACWI / 40 BND (not halal, reference)", "REFERENCE 60 ACWI/40 BND (not halal)", GRAY, "--"),
    ]
    fig, ax = plt.subplots(figsize=(7.2, 3.9), dpi=200)
    ends = []
    for label, col, color, ls in series:
        s = g[col]
        ax.plot(s.index, s.values, color=color, lw=2, ls=ls, label=label)
        ends.append((s.iloc[-1], label, color))
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_ylabel("Value of 1 CAD invested (after ongoing costs)")
    ax.set_xlim(g.index[0], g.index[-1] + pd.Timedelta(days=70))
    # direct end labels, nudged apart so they never overlap
    ends.sort()
    placed = []
    for v, label, color in ends:
        y = v
        for p in placed:
            if abs(y - p) < 0.075:
                y = p + 0.075
        placed.append(y)
        ax.annotate(f"{v:.2f}", xy=(g.index[-1], v), xytext=(g.index[-1] + pd.Timedelta(days=12), y),
                    color=INK, fontsize=8, va="center",
                    arrowprops=dict(arrowstyle="-", color=color, lw=0.8, shrinkA=0, shrinkB=0))
    ax.legend(loc="upper left", frameon=False, fontsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_goal_portfolios.png"))
    plt.close(fig)


def fig2():
    c = pd.read_excel("03_all_in_canadian_cost_results.xlsx", sheet_name="1_all_in_cost")
    c["withholding"] = c["TFSA_US_withholding_%"] + c["fund_foreign_withholding_%"]
    c["other"] = c["purification_%"] + c["spread_cost_per_year_%"]
    c = c[~c["ticker"].isin(["IAU", "SGOL"])]          # same as GLDM but dearer
    c = c.set_index("ticker").sort_values("ALL_IN_standard_%", ascending=False)
    parts = [("MER", "MER_%", BLUE), ("Withholding tax (TFSA + inside fund)", "withholding", ORANGE),
             ("Currency conversion, 1.5% each way", "FX_standard_per_year_%", AQUA),
             ("Purification + bid-ask spread", "other", YELLOW)]
    fig, ax = plt.subplots(figsize=(7.2, 4.8), dpi=200)
    left = pd.Series(0.0, index=c.index)
    for label, col, color in parts:
        ax.barh(c.index, c[col], left=left, color=color, edgecolor="white", linewidth=2,
                height=0.62, label=label)
        left += c[col]
    for t, total in left.items():
        ax.text(total + 0.03, t, f"{total:.2f}%", va="center", fontsize=8, color=INK)
    ax.set_xlabel("Cost per year, % of the investment (TFSA, standard FX)")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlim(0, left.max() * 1.15)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, frameon=False, fontsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_all_in_cost.png"))
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig1()
    fig2()
    print("Saved: paper/fig1_goal_portfolios.png, paper/fig2_all_in_cost.png")
