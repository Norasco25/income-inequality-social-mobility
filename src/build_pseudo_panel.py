"""Build the pseudo-panel and state-year inequality tables from ACS PUMS.

Input : data/raw/csv_p<state>_<year>.zip  (see src/download_data.py)
        data/cpi_deflator.csv
Output: data/state_year_inequality.csv
        data/cohort_panel.csv
        data/sample_sizes.csv

Sample definition (applied identically in every state-year)
-----------------------------------------------------------
- ACS 1-year PUMS person records, age 25-64, personal income PINCP > 0.
- PINCP is total personal income in the past 12 months (wages, self-
  employment, interest/dividends, retirement, Social Security, public
  assistance, etc.), *before* taxes and transfers are only partly
  captured.  It is an individual, not household, concept: no equivalence
  scale is applied.  This is NOT the same income definition as the
  World Bank household disposable-income Gini, and the two levels are
  not directly comparable (see README, "Income definitions").
- Incomes are multiplied by ADJINC/1,000,000 (the Census adjustment to
  survey-year dollars; variable absent in some older files, then 1.0)
  and by the CPI-U deflator to constant 2023 dollars.  A uniform
  within-year rescaling does not change a Gini or a log-income slope;
  it only makes levels comparable across years.
- All statistics use the person weight PWGTP.

Pseudo-panel cohorts
--------------------
Birth cohort is approximated as survey year minus age (AGEP), grouped
into 5-year cohorts, crossed with sex and state.  Cell means of log
income are the pseudo-panel observations.  Following the same cohort
as it ages measures *cohort income persistence*, not parent-child
intergenerational elasticity (the ACS does not link adult children to
their parents).  See README for the full discussion.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from download_data import DATA_DIR, RAW_DIR, STATES, STATE_NAMES, YEARS  # noqa: E402

WANTED = ["AGEP", "SEX", "SCHL", "PINCP", "PWGTP", "ADJINC"]


def weighted_gini(x: np.ndarray, w: np.ndarray) -> float:
    """Weighted Gini coefficient for strictly positive x."""
    order = np.argsort(x)
    x, w = x[order], w[order]
    cum_w = np.cumsum(w)
    total_w, total_wx = cum_w[-1], np.sum(w * x)
    # G = sum_i w_i x_i (2*C_i - w_i) / (W * sum w x) - 1, C_i = cum. weight
    return float(np.sum(w * x * (2 * cum_w - w)) / (total_w * total_wx) - 1.0)


def weighted_quantile(x: np.ndarray, w: np.ndarray, q: float) -> float:
    order = np.argsort(x)
    x, w = x[order], w[order]
    cum = np.cumsum(w) - 0.5 * w
    cum /= np.sum(w)
    return float(np.interp(q, cum, x))


def load_state_year(state: str, year: int, deflator: float) -> pd.DataFrame:
    """Read one PUMS zip, keep needed columns, apply the sample filter."""
    zpath = RAW_DIR / f"csv_p{state}_{year}.zip"
    if not zpath.exists():
        raise FileNotFoundError(
            f"{zpath} missing - run: python src/download_data.py")
    with zipfile.ZipFile(zpath) as zf:
        csv_names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if len(csv_names) != 1:
            raise ValueError(f"{zpath}: expected 1 CSV, found {csv_names}")
        with zf.open(csv_names[0]) as fh:
            header = pd.read_csv(fh, nrows=0).columns.tolist()
        usecols = [c for c in WANTED if c in header]
        with zf.open(csv_names[0]) as fh:
            df = pd.read_csv(fh, usecols=usecols)
    n_raw = len(df)
    df = df[(df["AGEP"].between(25, 64)) & (df["PINCP"] > 0)].copy()
    adj = df["ADJINC"] / 1_000_000.0 if "ADJINC" in df else 1.0
    df["income_2023usd"] = df["PINCP"] * adj * deflator
    df["log_income"] = np.log(df["income_2023usd"])
    df["ba_plus"] = (df["SCHL"] >= 21).astype(float)  # SCHL 21 = bachelor's
    df["state"] = state.upper()
    df["state_name"] = STATE_NAMES[state]
    df["year"] = year
    df["birth_year_approx"] = year - df["AGEP"]
    df["cohort_start"] = (df["birth_year_approx"] // 5) * 5
    df.attrs["n_raw"] = n_raw
    return df


def state_year_row(df: pd.DataFrame) -> dict:
    x = df["income_2023usd"].to_numpy(float)
    w = df["PWGTP"].to_numpy(float)
    p10 = weighted_quantile(x, w, 0.10)
    p90 = weighted_quantile(x, w, 0.90)
    return {
        "state": df["state"].iloc[0],
        "state_name": df["state_name"].iloc[0],
        "year": int(df["year"].iloc[0]),
        "n_unweighted": len(df),
        "weighted_population": float(w.sum()),
        "gini_personal_income": weighted_gini(x, w),
        "mean_income_2023usd": float(np.average(x, weights=w)),
        "median_income_2023usd": weighted_quantile(x, w, 0.50),
        "p10_income_2023usd": p10,
        "p90_income_2023usd": p90,
        "p90_p10_ratio": p90 / p10,
        "mean_log_income": float(np.average(df["log_income"], weights=w)),
        "ba_plus_share": float(np.average(df["ba_plus"], weights=w)),
    }


def cohort_rows(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["state", "state_name", "year", "SEX", "cohort_start"])
    out = g.apply(
        lambda d: pd.Series({
            "n_unweighted": len(d),
            "weighted_population": d["PWGTP"].sum(),
            "mean_log_income": np.average(d["log_income"], weights=d["PWGTP"]),
            "mean_income_2023usd": np.average(
                d["income_2023usd"], weights=d["PWGTP"]),
            "ba_plus_share": np.average(d["ba_plus"], weights=d["PWGTP"]),
            "mean_age": np.average(d["AGEP"], weights=d["PWGTP"]),
        })).reset_index()
    out = out.rename(columns={"SEX": "sex"})  # ACS: 1 = male, 2 = female
    out["sex_label"] = out["sex"].map({1: "male", 2: "female"})
    out["cohort_label"] = (out["cohort_start"].astype(str) + "-"
                           + (out["cohort_start"] + 4).astype(str))
    # A cohort is "fully observed" if every birth year in it is inside
    # the 25-64 age window in all three survey years (1960-64 .. 1985-89).
    # Edge cohorts (1955-59, 1990-94) are only partially inside the
    # window in 2023 / 2015 respectively, so their cell means describe a
    # selected slice of the cohort; the primary analysis excludes them.
    out["fully_observed_cohort"] = out["cohort_start"].between(1960, 1985)
    return out


def main() -> int:
    cpi = pd.read_csv(DATA_DIR / "cpi_deflator.csv").set_index("year")
    state_rows, cohort_frames, sample_rows = [], [], []
    for year in YEARS:
        deflator = float(cpi.loc[year, "deflator_to_2023_usd"])
        for state in STATES:
            df = load_state_year(state, year, deflator)
            state_rows.append(state_year_row(df))
            cohort_frames.append(cohort_rows(df))
            sample_rows.append({
                "state": state.upper(), "year": year,
                "person_records_in_file": df.attrs["n_raw"],
                "analysis_sample_n": len(df),
            })
            print(f"{state.upper()} {year}: raw={df.attrs['n_raw']:,} "
                  f"analysis n={len(df):,} "
                  f"gini={state_rows[-1]['gini_personal_income']:.3f}")
    sy = pd.DataFrame(state_rows).sort_values(["state", "year"])
    sy.to_csv(DATA_DIR / "state_year_inequality.csv", index=False)
    panel = (pd.concat(cohort_frames, ignore_index=True)
             .sort_values(["state", "sex", "cohort_start", "year"]))
    panel.to_csv(DATA_DIR / "cohort_panel.csv", index=False)
    pd.DataFrame(sample_rows).to_csv(DATA_DIR / "sample_sizes.csv", index=False)
    print(f"\nwrote state_year_inequality.csv ({len(sy)} rows), "
          f"cohort_panel.csv ({len(panel)} rows), sample_sizes.csv")
    print(f"total analysis-sample person records: "
          f"{sum(r['analysis_sample_n'] for r in sample_rows):,}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
