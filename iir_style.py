"""One chart style for every figure in the report (fonts, colours, axes).
Source Sans 3 is the report's label font; the files are in ../fonts (SIL Open Font Licence)."""
import os
import matplotlib
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = next(p for p in (os.path.join(HERE, "fonts"), os.path.join(HERE, "..", "fonts")) if os.path.isdir(p))
for f in os.listdir(FONTS):
    if f.startswith("SourceSans3") and f.endswith(".otf"):
        font_manager.fontManager.addfont(os.path.join(FONTS, f))

# One meaning per colour, in the same order everywhere (checked for colour-blind separation)
NAVY, TEAL, AMBER, SKY, PLUM = "#1D4E89", "#13877D", "#C9772E", "#6E95D0", "#9A4F7F"
REF = "#8A96A3"      # benchmarks and non-halal references: always grey, always dashed
INK, MUTED, GRID = "#1F2328", "#5B6670", "#E9EEF2"
SERIES = [NAVY, TEAL, AMBER, SKY, PLUM]
LOSS = "#C96A5B"     # drawdown fill

matplotlib.rcParams.update({
    "font.family": "Source Sans 3", "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "semibold",
    "axes.labelsize": 9, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "axes.edgecolor": "#C5CDD5", "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "grid.color": GRID, "grid.linewidth": 0.6, "legend.frameon": False, "legend.fontsize": 8.5,
    "lines.linewidth": 1.6, "axes.prop_cycle": matplotlib.cycler(color=SERIES),
    "savefig.dpi": 220, "savefig.bbox": "tight", "figure.dpi": 110, "text.color": INK,
})
