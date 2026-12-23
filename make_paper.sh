#!/usr/bin/env bash
# Rebuilds the paper (PDF) and the data release from the result files in this folder.
# Run the numbered study scripts first if you want fresh results (see README).
# Needs Python 3 with requirements.txt and a TeX installation with XeLaTeX and latexmk
# (MacTeX or TeX Live). The fonts are bundled in fonts/, so nothing else needs installing.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

STUDY="$(cd "$(dirname "$0")" && pwd)"
BUILD="$STUDY/build"
cd "$STUDY"

python3 06_paper_figures.py              # figure 1 -> paper/
python3 07_fund_profile_charts.py        # one chart per fund -> paper/profiles/
python3 28_build_data_release.py "$STUDY"   # CSV, Excel workbook, dictionary, checksums -> data_release/

rm -rf "$BUILD"; mkdir -p "$BUILD"
cp report_text_v8_2/*.tex report_text_v8_2/*.py "$BUILD/"
cp 27_build_full_report_v8.py "$BUILD/"
cp -r fonts "$BUILD/fonts"
cp paper/fig1_goal_portfolios.png "$BUILD/"
cp -r paper/profiles "$BUILD/profiles"

cd "$BUILD"
python3 "$STUDY/16_make_report_research_figures.py" "$STUDY"
python3 "$STUDY/26_make_cost_figure.py" "$STUDY"
python3 27_build_full_report_v8.py "$STUDY"
latexmk -xelatex -interaction=nonstopmode halal_etf_report_v8.tex > latex.log 2>&1 || {
    echo "LaTeX failed: see build/latex.log"; exit 1; }

cp halal_etf_report_v8.pdf "$STUDY/paper/halal_etf_report_v8_2_rebuilt.pdf"
echo "Done: paper/halal_etf_report_v8_2_rebuilt.pdf and data_release/"
