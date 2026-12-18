"""
07 - One chart per fund for the fund profile pages of the report
=================================================================

For every fund, from its first trading day to 2026-12-10, in CAD:
  top panel     growth of 1 CAD: the fund vs a reference market (NOT halal,
                measuring stick only): SPY for US funds, ACWI for world /
                international / REIT / gold funds, BND for the sukuk fund
  bottom panel  the fund's drawdown (fall from its previous peak)

When the reference started later than the fund (IAU vs ACWI), the chart starts\non the first day both have prices. Same price data and CAD conversion as step 02 (bad print removed with the same
rule). Nothing is ranked here.

How to run:  python3 07_fund_profile_charts.py
Output: paper/profiles/<TICKER>.png
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

END_DATE = "2026-12-10"
OUT = os.path.join("paper", "profiles")
FX = "CAD=X"
CAD_LISTED = {"WSHR"}
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iir_style as S
BLUE, GRAY, INK, GRID, RED_FILL = S.NAVY, S.REF, S.INK, S.GRID, S.LOSS

REFERENCE = {
    "SPUS": "SPY", "HLAL": "SPY", "MNZL": "SPY", "AMGR": "SPY", "AMEI": "SPY",
    "WSHR": "ACWI", "SPWO": "ACWI", "UMMA": "ACWI", "SPTE": "ACWI", "AMEM": "ACWI",
    "SPRE": "ACWI", "GLDM": "ACWI", "IAU": "ACWI", "SGOL": "ACWI",
    "SPSK": "BND",
}

plt.rcParams.update({
    "font.size": 8,
})


def remove_bad_prints(px):
    """Same rule as step 02: a > 20% one-day move undone next day (to within 5%)."""
    px = px.copy()
    clean = px.dropna()
    r = clean.pct_change()
    for i in range(1, len(clean) - 1):
        a, b = r.iloc[i], r.iloc[i + 1]
        if abs(a) > 0.20 and abs((1 + a) * (1 + b) - 1) < 0.05:
            px.loc[clean.index[i]] = np.nan
    return px


def main():
    os.makedirs(OUT, exist_ok=True)
    tr = pd.read_csv("data/prices_total_return.csv", index_col=0, parse_dates=True).loc[:END_DATE]
    fx = tr[FX].ffill()

    def cad(t):
        px = remove_bad_prints(tr[t]).dropna()
        return px if t in CAD_LISTED else px * fx.reindex(px.index).ffill()

    for t, ref in REFERENCE.items():
        f = cad(t)
        ref_px = cad(ref)
        start = max(f.index[0], ref_px.index[0])     # IAU (2005) starts before ACWI (2008)
        f = f.loc[start:]
        r = ref_px.reindex(f.index).ffill()
        g_f, g_r = f / f.iloc[0], r / r.iloc[0]
        dd = f / f.cummax() - 1

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.6, 3.3), dpi=200, sharex=True,
                                       gridspec_kw={"height_ratios": [2.2, 1]})
        ax1.plot(g_f.index, g_f.values, color=BLUE, lw=1.8, label=t)
        ax1.plot(g_r.index, g_r.values, color=GRAY, lw=1.4, ls="--", label=f"{ref} (not halal, reference)")
        ax1.grid(axis="y", color=GRID, lw=0.7)
        ax1.set_ylabel("Growth of 1 CAD")
        ax1.legend(loc="upper left", frameon=False, fontsize=7)
        close = abs(g_f.iloc[-1] - g_r.iloc[-1]) < 0.06 * (ax1.get_ylim()[1] - ax1.get_ylim()[0])
        fund_up = g_f.iloc[-1] >= g_r.iloc[-1]
        for s, color, up in ((g_f, INK, fund_up), (g_r, GRAY, not fund_up)):
            dy = (5 if up else -5) if close else 0          # keep the two end labels apart
            ax1.annotate(f"{s.iloc[-1]:.2f}", xy=(s.index[-1], s.iloc[-1]), xytext=(4, dy),
                         textcoords="offset points", fontsize=7, color=color, va="center")
        ax2.fill_between(dd.index, dd.values * 100, 0, color=RED_FILL, alpha=0.55, lw=0)
        ax2.plot(dd.index, dd.values * 100, color=RED_FILL, lw=0.8)
        ax2.grid(axis="y", color=GRID, lw=0.7)
        ax2.set_ylabel("Drawdown (%)")
        low = dd.idxmin()
        ax2.annotate(f"{dd.min() * 100:.1f}%", xy=(low, dd.min() * 100), xytext=(4, -2),
                     textcoords="offset points", fontsize=7, color=INK)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, f"{t}.png"))
        plt.close(fig)
        print(f"{t}: {f.index[0].date()} -> {f.index[-1].date()}, growth {g_f.iloc[-1]:.2f} vs {ref} {g_r.iloc[-1]:.2f}, worst fall {dd.min()*100:.1f}%")
    print(f"Saved: {OUT}/")


if __name__ == "__main__":
    main()
