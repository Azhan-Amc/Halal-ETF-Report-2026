"""
30 - Check that every number written in the report can be traced to a result file
==================================================================================

The numbers in the report are produced by steps 02-29, but they reach the page through text:
a typo, an outdated figure left in a paragraph, or a number rounded the wrong way would not
be caught by re-running the scripts. This step reads the finished report and looks for every
number in it inside the result files.

Reads:   the built report, halal_etf_report_v8.tex (or the copy inside
         paper/Halal_ETF_Report_v8_XeLaTeX_source.zip)
         the result files of steps 02-05, 11-13, 19-23 and 29, etf_facts.csv,
         tracking_difference_from_fact_sheets.csv, data/sector_weights.csv and the data release CSVs
         the hand-written report text (newest report_text_v* folder), to tell typed-in numbers apart
Rules fixed before running:
  number      any figure in the body text, tables and captions, with its decimals as printed
  skipped     years (1980-2035), dates, table/figure/section/page numbers, versions,
              identifiers (DOI, ORCID, SEC accession numbers, URLs) and layout settings
  found       a value in a result file that rounds to the printed number at the printed
              number of decimals, as is, x100 (share to percent) or x10,000 (basis points);
              signs are ignored, because the text often says "lower by 2.1" for -2.1;
              "418.6M" is looked for as 418.6 and as 418,600,000
  strong      found, and the printed number has at least 3 significant digits (e.g. 0.565, 14.71)
  weak        found, but the number is short (e.g. 0.5, 12): with thousands of values in the
              result files a short number can match one by chance, so it still needs a look
  typed in    the number is written by hand in the report text (for example the top-ten
              holdings and fund facts copied from issuer websites) and no 3-digit match was
              found: it can only be checked against the document it came from
  not found   written by the report builder, but no value in any result file rounds to it:
              usually a number the builder works out (a difference, a multiple, a total).
              Every one needs checking by hand.
  The academic references at the end (volumes, pages) are not checked.

Writes:  30_check_report_numbers_results.xlsx (summary, every number with its status and source)
         30_check_report_numbers_output.txt
How to run:  python3 30_check_report_numbers.py
"""
import glob
import math
import os
import re
import sys
import zipfile

import pandas as pd

REPORT_TEX = "halal_etf_report_v8.tex"
REPORT_ZIP = os.path.join("paper", "Halal_ETF_Report_v8_XeLaTeX_source.zip")

TEXT_FILES = ["fund_text.py", "due_diligence.py", "deck_text.py", "primer.tex", "results.tex", "appendix.tex",
              "preamble.tex"]
RESULT_FILES = [
    "02_risk_profile_and_buckets_results.xlsx",
    "03_all_in_canadian_cost_results.xlsx",
    "04_quality_scorecard_results.xlsx",
    "05_goal_portfolios_results.xlsx",
    "11_halal_vs_conventional_results_v2.xlsx",
    "12_holdings_deep_dive_results.xlsx",
    "13_rankings_results.xlsx",
    "19_currency_decomposition_results.xlsx",
    "20_shariah_compliance_in_filings_results.xlsx",
    "21_distribution_history_results.xlsx",
    "22_screen_turnover_after_falls_results.xlsx",
    "23_factor_attribution_results.xlsx",
    "29_sukuk_fund_holdings_check_results.xlsx",
    "etf_facts.csv",
    "tracking_difference_from_fact_sheets.csv",
    os.path.join("data", "sector_weights.csv"),
]
DATA_RELEASE_DIRS = ["data_release_2026-r1", "data_release"]

OUT_XLSX = "30_check_report_numbers_results.xlsx"
OUT_TXT = "30_check_report_numbers_output.txt"

SCALE = {"M": 1e6, "B": 1e9, "bn": 1e9}
NUMBER = re.compile(r"(?<![\w.])[-\u2212]?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?=(?:M|B|bn)?(?!\w))|(?<![\w.])[-\u2212]?\d+(?:\.\d+)?(?=(?:M|B|bn)?(?!\w))")
MONTHS = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)"
REF_WORDS = re.compile(r"(?:Table|Tables|Figure|Figures|Fig\.|Section|Sections|Appendix|Chapter|Part|page|pages|p\.|pp\.|step|steps|Step|Steps|"
                       r"Study|study|studies|Version|version|v|RQ|Finding|finding|item|items|No\.|Report|n\.)\s*~?$")


# ---------------------------------------------------------------- reading the report
def read_report():
    if os.path.exists(REPORT_TEX):
        return open(REPORT_TEX, encoding="utf-8").read(), REPORT_TEX
    if os.path.exists(REPORT_ZIP):
        with zipfile.ZipFile(REPORT_ZIP) as z:
            name = next(n for n in z.namelist() if n.endswith(REPORT_TEX))
            return z.read(name).decode("utf-8"), f"{REPORT_ZIP} -> {name}"
    sys.exit(f"Could not find {REPORT_TEX} or {REPORT_ZIP}. Run this from the study folder.")


def clean_line(line):
    """Remove LaTeX that carries numbers which are not findings (layout, links, references)."""
    line = re.sub(r"(?<!\\)%.*$", "", line)                                   # comments
    line = line.replace("{,}", ",")                                              # 10{,}000 -> 10,000
    line = re.sub(r"\\(?:url|nolinkurl|href|label|ref|pageref|cite|citep|citet|eqref|includegraphics|input|"
                  r"hypersetup|definecolor|color|textcolor|setlength|addtolength|vspace|hspace|rule|"
                  r"fontsize|setstretch|linespread|newgeometry|resizebox|scalebox|multicolumn|multirow|"
                  r"cmidrule|cline|arraystretch|tabcolsep|raisebox|footnotemark|footnotetext)\*?"
                  r"(?:\[[^\]]*\])*(?:\{[^{}]*\})*", " ", line)
    line = re.sub(r"\\begin\{(?:tabular\*?|tabularx|longtable|minipage|figure|table|tcolorbox|adjustbox)\}"
                  r"(?:\[[^\]]*\])*(?:\{[^{}]*\})*", " ", line)                  # column specs, widths
    line = re.sub(r"\d*\.?\d+\s*(?:pt|in|cm|mm|em|ex|bp)\b", " ", line)        # lengths
    line = re.sub(r"\d*\.?\d+\\(?:textwidth|linewidth|columnwidth|hsize|baselineskip)", " ", line)
    line = re.sub(r"https?://\S+|doi:\S+|10\.\d{4,}/\S+|\b\d{10}-\d{2}-\d{6}\b|\b\d{4}-\d{4}-\d{4}-\d{4}\b", " ", line)
    line = re.sub(r"\b20\d\d-(?:r\d+|\d\d)(?:-\d\d)?\b", " ", line)             # 2026-r1, 2026-07, ISO dates
    line = re.sub(rf"\b\d{{1,2}}\s+{MONTHS}\b|\b{MONTHS}\.?\s+\d{{1,2}}\b", " ", line)  # 18 December, June 24
    line = re.sub(r"\b0?1?\d[–-]\d{1,2}\b(?=\s*(?:scripts|steps))", " ", line)   # "01-29 scripts"
    return line


def numbers_in_report(tex):
    start = tex.find(r"\begin{document}")
    end = tex.find(r"\paragraph{Academic references")
    lines = tex[start:end if end > 0 else len(tex)].split("\n")
    first_line = tex[:start].count("\n") + 1
    rows = []
    for i, raw in enumerate(lines):
        line = clean_line(raw)
        for m in NUMBER.finditer(line):
            text = m.group(0)
            value = float(text.replace(",", "").replace("\u2212", "-"))
            before = line[max(0, m.start() - 25):m.start()]
            after = line[m.end():m.end() + 3]
            decimals = len(text.split(".")[1]) if "." in text else 0
            if decimals == 0 and 1980 <= abs(value) <= 2035:
                continue                                    # a year
            if REF_WORDS.search(before.rstrip()) and decimals == 0:
                continue                                    # Table 18, Section 23, step 09 ...
            if decimals == 0 and abs(value) <= 10 and "%" not in after:
                continue                                    # small counts: too ambiguous to trace
            context = re.sub(r"\\[a-zA-Z]+\*?|[{}$&\\~]", " ", raw)
            context = re.sub(r"\s+", " ", context).strip()
            suffix = re.match(r"(bn|M|B)\b", line[m.end():m.end() + 2])
            scale = SCALE[suffix.group(1)] if suffix else 1
            rows.append({"line": first_line + i, "number": text, "value": value, "decimals": decimals, "scale": scale,
                         "context": context[:180]})
    return rows


# ---------------------------------------------------------------- reading the result files
def numbers_in_results():
    files = [f for f in RESULT_FILES if os.path.exists(f)]
    missing = [f for f in RESULT_FILES if not os.path.exists(f)]
    for d in DATA_RELEASE_DIRS:
        if os.path.isdir(d):
            files += sorted(glob.glob(os.path.join(d, "*.csv")))
            break
    values = []                                             # (abs value, where)
    for f in files:
        sheets = pd.read_excel(f, sheet_name=None, header=None) if f.endswith(".xlsx") \
            else {"csv": pd.read_csv(f, header=None, dtype=str, keep_default_na=False)}
        for sheet, df in sheets.items():
            for r in range(df.shape[0]):
                for c in range(df.shape[1]):
                    cell = df.iat[r, c]
                    where = f"{os.path.basename(f)} | {sheet} | row {r + 1}, col {c + 1}"
                    if isinstance(cell, (int, float)) and not isinstance(cell, bool):
                        if not (isinstance(cell, float) and math.isnan(cell)):
                            values.append((abs(float(cell)), where))
                    elif isinstance(cell, str):
                        for t in NUMBER.findall(cell):
                            values.append((abs(float(t.replace(",", "").replace("\u2212", "-"))), where))
    return values, files, missing


# ---------------------------------------------------------------- hand-written text
def typed_numbers():
    """Every number written by hand in the report text files, as printed (e.g. '17.13')."""
    folders = sorted(glob.glob("report_text_v*"), key=lambda d: int(re.sub(r"\D", "", d) or 0))
    folder = folders[-1] if folders else "."
    found, read = set(), []
    for name in TEXT_FILES:
        path = os.path.join(folder, name)
        if os.path.exists(path):
            read.append(path)
            text = open(path, encoding="utf-8").read().replace("{,}", ",")
            found.update(t.lstrip("-\u2212") for t in NUMBER.findall(text))
    return found, folder, read


# ---------------------------------------------------------------- matching
def significant_digits(text):
    digits = re.sub(r"[^0-9]", "", text).lstrip("0")
    return len(digits)


def find_source(row, values_sorted, keys):
    import bisect
    # "491M" may be stored as 491 (in millions) or as 491,000,000: try both
    for scale in sorted({1, row["scale"]}):
        target = abs(row["value"]) * scale
        half = (0.5 * 10 ** (-row["decimals"]) + 1e-9) * scale
        for factor, label in ((1, ""), (100, " (x100)"), (10000, " (x10,000)")):
            lo = bisect.bisect_left(keys, (target - half) / factor)
            hi = bisect.bisect_right(keys, (target + half) / factor)
            for k in range(lo, hi):
                v, where = values_sorted[k]
                if abs(v * factor - target) <= half:
                    return where + label
    return None


def main():
    tex, tex_source = read_report()
    report = numbers_in_report(tex)
    values, files, missing = numbers_in_results()
    typed, text_folder, text_read = typed_numbers()
    values_sorted = sorted(values)
    keys = [v for v, _ in values_sorted]

    for row in report:
        src = find_source(row, values_sorted, keys)
        row["source"] = src or ""
        strong = src is not None and significant_digits(row["number"]) >= 3
        if strong:
            row["status"] = "strong"
        elif row["number"].lstrip("-\u2212") in typed:
            row["status"] = "typed in"
            row["source"] = ""
        elif src is not None:
            row["status"] = "weak"
        else:
            row["status"] = "not found"

    df = pd.DataFrame(report, columns=["line", "number", "status", "source", "context", "value", "decimals", "scale"])
    STATUSES = ["strong", "weak", "typed in", "not found"]
    counts = df["status"].value_counts().reindex(STATUSES, fill_value=0)

    out = []
    out.append("30 - Check that every number written in the report can be traced to a result file")
    out.append("=" * 84)
    out.append(f"Report read:        {tex_source}")
    out.append(f"Result files read:  {len(files)}")
    for f in missing:
        out.append(f"  MISSING (not read): {f}")
    out.append(f"Report text read:   {text_folder} ({len(text_read)} files)")
    out.append(f"Values in results:  {len(values):,}")
    out.append(f"Numbers in report:  {len(df):,}")
    out.append("")
    out.append(f"  strong     {counts['strong']:5d}   found, 3+ significant digits")
    out.append(f"  weak       {counts['weak']:5d}   found, but short enough to match by chance")
    out.append(f"  typed in   {counts['typed in']:5d}   written by hand: check against the source document")
    out.append(f"  not found  {counts['not found']:5d}   written by the builder but not in any result file: check by hand")
    out.append("")
    out.append("Not found (line in the .tex file | number | text around it):")
    for _, r in df[df["status"] == "not found"].iterrows():
        out.append(f"  {r['line']:5d} | {r['number']:>10} | {r['context'][:110]}")
    out.append("")
    out.append("The typed-in numbers are listed in the results file (sheet 'typed in').")
    text = "\n".join(out)
    print(text)
    open(OUT_TXT, "w", encoding="utf-8").write(text + "\n")

    summary = pd.DataFrame({"status": counts.index, "numbers": counts.values})
    with pd.ExcelWriter(OUT_XLSX) as xw:
        summary.to_excel(xw, sheet_name="summary", index=False)
        drop = ["value", "decimals", "scale"]
        df[df["status"] == "not found"].drop(columns=drop).to_excel(xw, sheet_name="not found", index=False)
        df[df["status"] == "typed in"].drop(columns=drop).to_excel(xw, sheet_name="typed in", index=False)
        df.drop(columns=drop).to_excel(xw, sheet_name="every number", index=False)
    print(f"\nSaved {OUT_XLSX} and {OUT_TXT}")


if __name__ == "__main__":
    main()
