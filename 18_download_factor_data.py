"""
Step 18 - Download the Fama-French factor data for the factor study (Part III).

Downloads from Kenneth French's data library (Dartmouth), daily, in percent:
  - US 5 factors (Mkt-RF, SMB, HML, RMW, CMA, RF) + US momentum (Mom)
  - Developed-markets 5 factors + developed momentum (WML)
Saves:
  data/factors/us_ff5_mom_daily.csv
  data/factors/developed_ff5_mom_daily.csv
  data/factors/18_download_check.txt

Run from the Halal-ETF-Study folder:  python3 18_download_factor_data.py
"""

import io
import os
import urllib.request
import zipfile

import pandas as pd

BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = {
    "us_ff5": "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",
    "us_mom": "F-F_Momentum_Factor_daily_CSV.zip",
    "dev_ff5": "Developed_5_Factors_Daily_CSV.zip",
    "dev_mom": "Developed_Mom_Factor_Daily_CSV.zip",
}
OUT = os.path.join("data", "factors")


def download(name):
    req = urllib.request.Request(BASE + name, headers={"User-Agent": "Mozilla/5.0 (research download)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        inner = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        return z.read(inner).decode("latin-1")


def parse(text):
    """Keep the first table: a header line starting with ',' then rows dated YYYYMMDD."""
    lines = text.splitlines()
    head = next(i for i, l in enumerate(lines) if l.strip().startswith(","))
    cols = [c.strip() for c in lines[head].split(",")[1:]]
    rows = []
    for l in lines[head + 1:]:
        parts = [p.strip() for p in l.split(",")]
        if len(parts) < 2 or not (parts[0].isdigit() and len(parts[0]) == 8):
            if rows:
                break          # end of the daily table
            continue
        rows.append([parts[0]] + [float(p) for p in parts[1:len(cols) + 1]])
    df = pd.DataFrame(rows, columns=["date"] + cols)
    df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")
    return df.set_index("date")


def main():
    os.makedirs(OUT, exist_ok=True)
    tables, report = {}, []
    for key, name in FILES.items():
        try:
            tables[key] = parse(download(name))
            t = tables[key]
            report.append(f"{key:8s} OK   {name}  {len(t)} days  {t.index[0].date()} to {t.index[-1].date()}  columns {list(t.columns)}")
        except Exception as e:                     # one failure does not stop the others
            report.append(f"{key:8s} FAIL {name}  {e}")
    for region, ff5, mom in [("us", "us_ff5", "us_mom"), ("developed", "dev_ff5", "dev_mom")]:
        if ff5 in tables and mom in tables:
            m = tables[mom].copy()
            m.columns = ["MOM"]                   # 'Mom' (US) or 'WML' (developed)
            df = tables[ff5].join(m, how="inner")
            df.to_csv(os.path.join(OUT, f"{region}_ff5_mom_daily.csv"))
            report.append(f"saved {region}_ff5_mom_daily.csv  {len(df)} days, last {df.index[-1].date()}")
    with open(os.path.join(OUT, "18_download_check.txt"), "w") as f:
        f.write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
