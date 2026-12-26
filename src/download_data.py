"""Download the raw public data used by this project.

Sources
-------
1. World Bank World Development Indicators (API v2), United States:
   - SI.POV.GINI     Gini index (0-100)
   - SI.DST.10TH.10  Income share held by highest 10% (%)
   - SI.DST.FRST.20  Income share held by lowest 20% (%)
2. FRED series CPIAUCNS (CPI-U, all items, monthly, not seasonally
   adjusted), used only to express ACS incomes in constant 2023 dollars.
3. U.S. Census Bureau, American Community Survey (ACS) 1-year Public Use
   Microdata Sample (PUMS), person files, for 8 states x 3 years.
   URL pattern (verified 2026-12-22):
   https://www2.census.gov/programs-surveys/acs/data/pums/<year>/1-Year/csv_p<state>.zip

Raw PUMS zips are written to data/raw/ and are NOT committed to git
(see .gitignore).  The small processed CSVs in data/ are what the
notebook reads.

Usage:
    python src/download_data.py              # everything
    python src/download_data.py --skip-pums  # World Bank + CPI only
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"

# 8 states chosen for size, regional spread, and contrasting labour
# markets / education levels.  Lower-case USPS codes are used in the
# Census file names.
STATES = ["ca", "co", "fl", "il", "ma", "ny", "tx", "wa"]
STATE_NAMES = {
    "ca": "California", "co": "Colorado", "fl": "Florida",
    "il": "Illinois", "ma": "Massachusetts", "ny": "New York",
    "tx": "Texas", "wa": "Washington",
}
YEARS = [2015, 2019, 2023]

WB_INDICATORS = {
    "SI.POV.GINI": "gini_index",
    "SI.DST.10TH.10": "income_share_top10_pct",
    "SI.DST.FRST.20": "income_share_bottom20_pct",
}

PUMS_URL = ("https://www2.census.gov/programs-surveys/acs/data/pums/"
            "{year}/1-Year/csv_p{state}.zip")
RETRIEVAL_DATE = None  # set to the actual run date in main()


def retrieval_date() -> str:
    return RETRIEVAL_DATE or date.today().isoformat()


def download_world_bank() -> pd.DataFrame:
    """Fetch the three World Bank series for the USA, 1990-2024."""
    frames = []
    for code, col in WB_INDICATORS.items():
        url = (f"https://api.worldbank.org/v2/country/USA/indicator/{code}"
               f"?format=json&per_page=200&date=1990:2024")
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
        payload = resp.json()
        rows = payload[1] or []
        s = pd.Series(
            {int(r["date"]): r["value"] for r in rows if r["value"] is not None},
            name=col,
        )
        frames.append(s)
        print(f"World Bank {code}: {s.notna().sum()} obs, "
              f"{s.index.min()}-{s.index.max()}")
    df = pd.concat(frames, axis=1).sort_index()
    df.index.name = "year"
    df = df.reset_index()
    df["gini_0_1"] = df["gini_index"] / 100.0
    df["source"] = "World Bank WDI API v2 (retrieved " + retrieval_date() + ")"
    out = DATA_DIR / "world_bank_us_inequality.csv"
    df.to_csv(out, index=False)
    print(f"wrote {out} ({len(df)} rows)")
    return df


def download_cpi() -> pd.DataFrame:
    """Annual-average CPI-U from FRED; deflator to 2023 dollars."""
    url = ("https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS"
           "&cosd=2014-01-01&coed=2024-12-31")
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    monthly = pd.read_csv(io.StringIO(resp.text), parse_dates=["observation_date"])
    monthly["year"] = monthly["observation_date"].dt.year
    annual = (monthly.groupby("year")["CPIAUCNS"].mean()
              .rename("cpi_u_annual_avg").reset_index())
    base = float(annual.loc[annual["year"] == 2023, "cpi_u_annual_avg"].iloc[0])
    annual["deflator_to_2023_usd"] = base / annual["cpi_u_annual_avg"]
    annual["source"] = ("FRED CPIAUCNS (BLS CPI-U), annual average of monthly "
                        "values, retrieved " + retrieval_date() + ")")
    out = DATA_DIR / "cpi_deflator.csv"
    annual.to_csv(out, index=False)
    print(f"wrote {out}")
    print(annual[annual["year"].isin(YEARS)].to_string(index=False))
    return annual


def download_pums() -> None:
    """Download ACS 1-year PUMS person zips (skips files already present)."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        for state in STATES:
            dest = RAW_DIR / f"csv_p{state}_{year}.zip"
            if dest.exists() and dest.stat().st_size > 100_000:
                print(f"skip (exists) {dest.name}")
                continue
            url = PUMS_URL.format(year=year, state=state)
            print(f"downloading {url}")
            with requests.get(url, stream=True, timeout=300) as resp:
                resp.raise_for_status()
                tmp = dest.with_suffix(".zip.part")
                with open(tmp, "wb") as fh:
                    for chunk in resp.iter_content(chunk_size=1 << 20):
                        fh.write(chunk)
            tmp.rename(dest)
            print(f"  -> {dest.name} ({dest.stat().st_size/1e6:.1f} MB)")
            time.sleep(1)  # be polite to the Census server


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skip-pums", action="store_true",
                    help="only download World Bank + CPI series")
    args = ap.parse_args()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    download_world_bank()
    download_cpi()
    if not args.skip_pums:
        download_pums()
    meta = {
        "retrieval_date": retrieval_date(),
        "states": STATES, "years": YEARS,
        "world_bank_indicators": WB_INDICATORS,
        "pums_url_pattern": PUMS_URL,
    }
    (DATA_DIR / "download_metadata.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
