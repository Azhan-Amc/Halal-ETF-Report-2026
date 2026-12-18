"""Figure 2 (v5): yearly cost per fund, with purification shown apart from fees, tax and friction. Same half-up rounding as the tables."""
import sys, os
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
S = sys.argv[1]
c = pd.read_excel(os.path.join(S, "03_all_in_canadian_cost_results.xlsx"), sheet_name="1_all_in_cost").set_index("ticker")
from decimal import Decimal, ROUND_HALF_UP
hu = lambda x: float(Decimal(repr(float(x))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
c["wh"] = c["TFSA_US_withholding_%"] + c["fund_foreign_withholding_%"]
c = c.sort_values("ALL_IN_standard_%", ascending=False)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iir_style as ST
parts = [("MER_%", "MER", ST.NAVY), ("wh", "Withholding tax (TFSA + inside fund)", ST.AMBER),
         ("FX_standard_per_year_%", "Currency conversion, 1.5% each way", ST.TEAL), ("spread_cost_per_year_%", "Bid-ask spread", ST.REF),
         ("purification_%", "Shariah purification", ST.PLUM)]
fig, ax = plt.subplots(figsize=(9, 6.4))
left = pd.Series(0.0, index=c.index)
for col, lab, colr in parts:
    ax.barh(c.index, c[col], left=left, color=colr, label=lab, height=0.62, edgecolor="white", linewidth=0.6)
    left += c[col]
for i, t in enumerate(c.index):
    ax.text(c.loc[t, "ALL_IN_standard_%"] + 0.03, i, f"{hu(c.loc[t, 'ALL_IN_standard_%']):.2f}%", va="center", fontsize=9)
ax.set_xlabel("Cost per year, % of the investment (TFSA, standard account)")
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=8.5)
ax.set_xlim(0, 2.6)
ax.grid(axis="x", color=ST.GRID); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("fig2_all_in_cost.png", dpi=220)
print("fig2 done")
