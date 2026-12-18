"""Figures for Part III (original research) of the report, from scripts 10-13 results."""
import os, sys
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iir_style as ST
BLUE, GREY, GOLD, GREEN = ST.NAVY, ST.REF, ST.AMBER, ST.TEAL
x = lambda f, s: pd.read_excel(os.path.join(S, f), sheet_name=s)

# fig3: technology and financials weight
sec = pd.read_csv(os.path.join(S, "data", "sector_weights.csv")).pivot(index="ticker", columns="sector", values="weight") * 100
order = sec["technology"].sort_values().index
fig, ax = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True)
cols = [GREY if t in ("SPY", "ACWI") else BLUE for t in order]
ax[0].barh(order, sec.loc[order, "technology"], color=cols); ax[0].set_title("Technology, % of fund")
ax[1].barh(order, sec.loc[order, "financial_services"], color=cols); ax[1].set_title("Financial services, % of fund")
for a in ax:
    a.grid(axis="x", color=ST.GRID); a.set_axisbelow(True)
for i, t in enumerate(order):
    ax[0].text(sec.loc[t, "technology"] + 1, i, f"{sec.loc[t,'technology']:.0f}", va="center", fontsize=8)
    ax[1].text(sec.loc[t, "financial_services"] + 0.3, i, f"{sec.loc[t,'financial_services']:.1f}", va="center", fontsize=8)
fig.text(0.01, 0.01, "Grey bars: conventional markets (SPY, ACWI), not halal. Yahoo Finance sector classes, 12 Dec. 2026.", fontsize=8, color=ST.MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig("fig3_sectors.png", dpi=220); plt.close(fig)

# fig4: overlap heatmap
ov = x("12_holdings_deep_dive_results.xlsx", "B_overlap"); ov = ov.set_index(ov.columns[0])
fl = ["SPUS", "HLAL", "MNZL", "SPTE", "AMGR", "AMEI", "SPWO", "UMMA", "AMEM", "SPRE"]
m = ov.loc[fl, fl].values.astype(float); np.fill_diagonal(m, np.nan)
fig, ax = plt.subplots(figsize=(7.2, 6))
im = ax.imshow(m, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("iir", ["#FFFFFF", ST.SKY, ST.NAVY]), vmin=0, vmax=90)
ax.set_xticks(range(len(fl)), fl, rotation=45); ax.set_yticks(range(len(fl)), fl)
for i in range(len(fl)):
    for j in range(len(fl)):
        if i != j:
            ax.text(j, i, f"{m[i,j]:.0f}", ha="center", va="center", fontsize=8, color="white" if m[i, j] > 45 else "black")
for s in ax.spines.values(): s.set_visible(False)
cb = fig.colorbar(im, ax=ax, shrink=0.75); cb.set_label("% of portfolio held in common")
fig.tight_layout(); fig.savefig("fig4_overlap.png", dpi=220); plt.close(fig)

# fig5: concentration over time
ct = x("12_holdings_deep_dive_results.xlsx", "F_concentration_over_time"); ct["date"] = pd.to_datetime(ct["date"])
fig, ax = plt.subplots(figsize=(8.5, 3.8))
for f, c, ls in [("SPUS", BLUE, "-"), ("HLAL", GOLD, "-"), ("SPRE", ST.SKY, "-"), ("UMMA", GREEN, "-"), ("SPSK", ST.PLUM, "-")]:
    d = ct[ct.fund == f]
    ax.plot(d["date"], d["top10_%"], color=c, ls=ls, lw=2, label=f)
    nudge = {"HLAL": 1.6, "SPUS": -1.6}.get(f, 0)   # the two end values are within a point: keep labels apart
    ax.text(d["date"].iloc[-1] + pd.Timedelta(days=25), d["top10_%"].iloc[-1] + nudge, f, color=c, fontsize=8, va="center")
ax.set_ylabel("Ten largest holdings, % of fund"); ax.grid(axis="y", color=ST.GRID)
fig.tight_layout(); fig.savefig("fig5_concentration.png", dpi=220); plt.close(fig)

# fig6: 20-year hidden cost
c = x("11_halal_vs_conventional_results_v2.xlsx", "E_cost_20y").set_index("fund").sort_values("hidden_cost_$")
fig, ax = plt.subplots(figsize=(8.5, 4.4))
ax.barh(c.index, c["hidden_cost_$"], color=BLUE, label="TFSA, standard account")
ax.barh(c.index, c["hidden_cost_$"] - c["saved_by_RRSP_gambit_$"], color=GOLD, label="RRSP with Norbert's gambit")
for i, t in enumerate(c.index):
    ax.text(c.loc[t, "hidden_cost_$"] + 60, i, f"${c.loc[t,'hidden_cost_$']:,.0f}", va="center", fontsize=8)
ax.set_xlabel("Cost beyond the MER on $10,000 after 20 years (7% a year before costs)"); ax.legend(frameon=False, loc="lower right")
ax.grid(axis="x", color="#ddd"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("fig6_hidden_cost.png", dpi=220); plt.close(fig)

# fig7: rolling correlation with SPUS
rc = x("11_halal_vs_conventional_results_v2.xlsx", "D_rolling_corr"); rc["date"] = pd.to_datetime(rc["date"])
fig, ax = plt.subplots(figsize=(8.5, 3.4))
ax.plot(rc["date"], rc["GLDM_vs_SPUS"], color=GOLD, lw=2, label="Gold (GLDM)")
ax.plot(rc["date"], rc["SPSK_vs_SPUS"], color=BLUE, lw=2, label="Sukuk (SPSK)")
ax.axhline(0, color="#999", lw=0.8)
ax.set_ylabel("52-week correlation with SPUS"); ax.legend(frameon=False); ax.grid(axis="y", color=ST.GRID)
fig.tight_layout(); fig.savefig("fig7_rolling_corr.png", dpi=220); plt.close(fig)
print("figures done")
