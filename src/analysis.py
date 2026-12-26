"""Persistence regressions, Great-Gatsby-style scatter, and figures.

Reads the processed CSVs in data/ (no raw PUMS needed) and writes:
  data/cohort_pairs.csv        cohort cells matched across period pairs
  data/state_persistence.csv   one persistence beta per state + mean Gini
  data/regression_results.csv  tidy table of every model estimated
  figures/*.svg                all charts (SVG so they render on GitHub)

Model
-----
For cohort c (5-year birth cohort x sex x state) observed in years
t-4 and t (2015->2019 and 2019->2023):

    mean log income(c, t) = a + beta * mean log income(c, t-4) + e

A beta close to 1 means differences in cohort mean log income are
largely retained as cohorts age; a beta close to 0 would mean those
differences are much smaller four years later.  This is *cohort income
persistence*, NOT a parent-child intergenerational elasticity: the ACS
does not link adult children to parents, and the same people age
through the life-cycle earnings profile between waves.  No causal
interpretation is claimed anywhere in this project.

OLS is implemented with numpy (HC1 heteroskedasticity-robust SEs) so
the project needs only pandas / numpy / matplotlib.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from download_data import DATA_DIR, REPO_ROOT  # noqa: E402

FIG_DIR = REPO_ROOT / "figures"
PAIRS = [(2015, 2019), (2019, 2023)]
MIN_CELL_N = 50  # drop tiny cohort cells (noisy cell means)


# ---------------------------------------------------------------- OLS
def ols(y: np.ndarray, X: np.ndarray, names: list[str]) -> pd.DataFrame:
    """OLS with HC1 robust standard errors. Returns a tidy coef table."""
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    n, k = X.shape
    if np.linalg.matrix_rank(X) < k:
        raise ValueError("design matrix is rank deficient")
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    resid = y - X @ beta
    meat = X.T @ ((resid ** 2)[:, None] * X)
    vcov = (n / (n - k)) * XtX_inv @ meat @ XtX_inv  # HC1
    se = np.sqrt(np.diag(vcov))
    ss_res, ss_tot = float(resid @ resid), float(((y - y.mean()) ** 2).sum())
    return pd.DataFrame({
        "term": names, "estimate": beta, "std_error_hc1": se,
        "t_stat": beta / se,
        "ci95_low": beta - 1.96 * se, "ci95_high": beta + 1.96 * se,
        "n_obs": n, "r_squared": 1 - ss_res / ss_tot,
    })


def pearson_with_ci(x: np.ndarray, y: np.ndarray) -> dict:
    """Pearson r with a Fisher-z 95% CI (honest about small n)."""
    r = float(np.corrcoef(x, y)[0, 1])
    n = len(x)
    z, se = math.atanh(r), 1 / math.sqrt(n - 3)
    return {"r": r, "n": n,
            "ci95_low": math.tanh(z - 1.96 * se),
            "ci95_high": math.tanh(z + 1.96 * se)}


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    rx = pd.Series(x).rank().to_numpy(float)
    ry = pd.Series(y).rank().to_numpy(float)
    return float(np.corrcoef(rx, ry)[0, 1])


# ------------------------------------------------------------ data prep
def build_pairs(panel: pd.DataFrame,
                fully_observed_only: bool = True) -> pd.DataFrame:
    """Match each cohort cell to itself in the next wave.

    Primary sample: fully-observed cohorts only (1960-64 .. 1985-89).
    Edge cohorts are truncated by the 25-64 age window in one wave
    (1955-59 in 2023, 1990-94 in 2015), which would confound
    persistence with changing cell composition.
    """
    panel = panel[panel["n_unweighted"] >= MIN_CELL_N]
    if fully_observed_only:
        panel = panel[panel["fully_observed_cohort"]]
    frames = []
    for y0, y1 in PAIRS:
        a = panel[panel["year"] == y0]
        b = panel[panel["year"] == y1]
        m = a.merge(b, on=["state", "state_name", "sex", "sex_label",
                           "cohort_start", "cohort_label"],
                    suffixes=("_lag", "_now"))
        m["pair"] = f"{y0}-{y1}"
        frames.append(m)
    pairs = pd.concat(frames, ignore_index=True)
    cols = ["state", "state_name", "sex", "sex_label", "cohort_start",
            "cohort_label", "pair", "year_lag", "year_now",
            "mean_log_income_lag", "mean_log_income_now",
            "ba_plus_share_lag", "ba_plus_share_now",
            "n_unweighted_lag", "n_unweighted_now",
            "mean_age_lag", "mean_age_now"]
    return pairs[cols].sort_values(["state", "sex", "cohort_start", "pair"])


def design(df: pd.DataFrame, extra: list[np.ndarray] | None = None,
           extra_names: list[str] | None = None, female_fe: bool = False,
           state_fe: bool = False):
    """Intercept + lagged log income (+ pair / female / state fixed effects).

    The raw pooled slope is inflated by persistent *level* gaps between
    groups (female cohort cells earn less than male cells in every wave;
    high-income states stay high-income).  The preferred pooled
    specification adds female and state fixed effects, so beta is
    estimated from cohort-to-cohort differences within sex and state
    rather than from those level gaps.  Sex- and pair-specific models use
    narrower fixed-effect sets, as named in the results table.
    """
    cols = [np.ones(len(df)), df["mean_log_income_lag"].to_numpy(float)]
    names = ["intercept", "beta_lag_log_income"]
    if df["pair"].nunique() > 1:
        cols.append((df["pair"] == "2019-2023").to_numpy(float))
        names.append("pair_2019_2023")
    if female_fe and df["sex_label"].nunique() > 1:
        cols.append((df["sex_label"] == "female").to_numpy(float))
        names.append("female_fe")
    if state_fe and df["state"].nunique() > 1:
        for st in sorted(df["state"].unique())[1:]:
            cols.append((df["state"] == st).to_numpy(float))
            names.append(f"state_fe_{st}")
    if extra:
        cols += extra
        names += extra_names or []
    return np.column_stack(cols), names


def run_models(pairs: pd.DataFrame, state_year: pd.DataFrame,
               pairs_all_cohorts: pd.DataFrame | None = None):
    results = []

    def add(model: str, table: pd.DataFrame):
        table = table.copy()
        table.insert(0, "model", model)
        results.append(table)

    # Pooled: raw (pair FE only), + female FE, and the preferred
    # + female and state FE specification; then by sex and by pair.
    X, names = design(pairs)
    add("pooled_raw", ols(pairs["mean_log_income_now"], X, names))
    X, names = design(pairs, female_fe=True)
    add("pooled_female_fe",
        ols(pairs["mean_log_income_now"], X, names))
    X, names = design(pairs, female_fe=True, state_fe=True)
    add("pooled_female_state_fe_preferred",
        ols(pairs["mean_log_income_now"], X, names))
    for sex in ["male", "female"]:
        d = pairs[pairs["sex_label"] == sex]
        X, names = design(d)
        add(f"pooled_{sex}", ols(d["mean_log_income_now"], X, names))
    for pair in ["2015-2019", "2019-2023"]:
        d = pairs[pairs["pair"] == pair]
        X, names = design(d, female_fe=True)
        add(f"pooled_pair_{pair}", ols(d["mean_log_income_now"], X, names))

    if pairs_all_cohorts is not None:
        X, names = design(pairs_all_cohorts, female_fe=True)
        add("sensitivity_incl_partial_edge_cohorts",
            ols(pairs_all_cohorts["mean_log_income_now"], X, names))

    # Education interaction: does a higher bachelor's+ share in the
    # cohort go with weaker persistence?  BA share is centred so
    # the main beta is persistence at the average BA share.
    ba_c = pairs["ba_plus_share_lag"].to_numpy(float)
    ba_c = ba_c - ba_c.mean()
    lag = pairs["mean_log_income_lag"].to_numpy(float)
    X, names = design(pairs, extra=[ba_c, lag * ba_c],
                      extra_names=["ba_share_lag_centered",
                                   "lag_x_ba_share_centered"],
                      female_fe=True, state_fe=True)
    add("pooled_education_interaction",
        ols(pairs["mean_log_income_now"], X, names))

    # One beta per state (for the Gini-vs-beta scatter)
    state_rows = []
    for state, d in pairs.groupby("state"):
        # Within-state beta: pair and female fixed effects included.
        X, names = design(d, female_fe=True)
        tab = ols(d["mean_log_income_now"], X, names)
        add(f"state_{state}", tab)
        brow = tab[tab["term"] == "beta_lag_log_income"].iloc[0]
        X_raw, names_raw = design(d)
        raw = ols(d["mean_log_income_now"], X_raw, names_raw)
        beta_raw = float(raw.loc[raw["term"] == "beta_lag_log_income",
                                 "estimate"].iloc[0])
        sy = state_year[state_year["state"] == state]
        state_rows.append({
            "state": state, "state_name": d["state_name"].iloc[0],
            "beta_persistence": brow["estimate"],
            "beta_persistence_raw_no_female_fe": beta_raw,
            "beta_std_error_hc1": brow["std_error_hc1"],
            "beta_ci95_low": brow["ci95_low"],
            "beta_ci95_high": brow["ci95_high"],
            "n_cohort_pairs": int(brow["n_obs"]),
            "mean_gini_2015_2023": sy["gini_personal_income"].mean(),
            "gini_2015": float(sy.loc[sy["year"] == 2015,
                                      "gini_personal_income"].iloc[0]),
            "gini_2023": float(sy.loc[sy["year"] == 2023,
                                      "gini_personal_income"].iloc[0]),
            "mean_ba_plus_share": sy["ba_plus_share"].mean(),
        })
    state_tab = pd.DataFrame(state_rows).sort_values("state")
    return pd.concat(results, ignore_index=True), state_tab


# --------------------------------------------------------------- figures
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 150})


def fig_world_bank(wb: pd.DataFrame) -> None:
    fig, ax1 = plt.subplots(figsize=(8, 4.2))
    ax1.plot(wb["year"], wb["gini_index"], marker="o", ms=3,
             color="#1f4e79", label="Gini index (left)")
    ax1.set_ylabel("Gini index (0-100)")
    ax1.set_xlabel("Year")
    ax2 = ax1.twinx()
    ax2.plot(wb["year"], wb["income_share_top10_pct"], marker="s", ms=3,
             color="#c0504d", label="Top-10% income share (right)")
    ax2.set_ylabel("Income share held by highest 10% (%)")
    ax2.spines["top"].set_visible(False)
    for yr in [2015, 2019, 2023]:
        ax1.axvline(yr, color="grey", lw=0.7, ls="--", alpha=0.6)
    ax1.set_title("US income inequality, World Bank WDI (household income)\n"
                  "dashed lines = ACS PUMS years used in this project")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_us_gini_trend_world_bank.svg")
    plt.close(fig)


def fig_state_gini(state_year: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for state, d in state_year.groupby("state"):
        ax.plot(d["year"], d["gini_personal_income"], marker="o",
                label=state)
    ax.set_xticks([2015, 2019, 2023])
    ax.set_ylabel("Gini, personal income, age 25-64, PINCP>0")
    ax.set_xlabel("ACS 1-year PUMS")
    ax.set_title("State personal-income Gini (ACS PUMS calculation)\n"
                 "individual pre-tax income - not comparable in level to Fig. 1")
    ax.legend(ncol=4, frameon=False, fontsize=9, loc="upper center",
              bbox_to_anchor=(0.5, -0.14))
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_state_gini_acs.svg")
    plt.close(fig)


def fig_persistence(pairs: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7, 5.2))
    for pair, d in pairs.groupby("pair"):
        ax.scatter(d["mean_log_income_lag"], d["mean_log_income_now"],
                   s=22, alpha=0.65, label=pair)
    lo = min(pairs["mean_log_income_lag"].min(),
             pairs["mean_log_income_now"].min()) - 0.1
    hi = max(pairs["mean_log_income_lag"].max(),
             pairs["mean_log_income_now"].max()) + 0.1
    ax.plot([lo, hi], [lo, hi], color="grey", lw=1, ls="--",
            label="45-degree line (equal log income)")
    x = pairs["mean_log_income_lag"].to_numpy(float)
    y = pairs["mean_log_income_now"].to_numpy(float)
    b, a = np.polyfit(x, y, 1)
    ax.plot([lo, hi], [a + b * lo, a + b * hi], color="#1f4e79", lw=1.6,
            label=f"pooled fit, no fixed effects (slope = {b:.3f})")
    ax.set_xlabel("Cohort mean log income at t-4 (2023 USD)")
    ax.set_ylabel("Cohort mean log income at t (2023 USD)")
    ax.set_title("Cohort income persistence (pseudo-panel)\n"
                 "each point = 5-yr birth cohort x sex x state cell")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_cohort_persistence.svg")
    plt.close(fig)


def fig_gatsby(state_tab: pd.DataFrame, corr: dict) -> None:
    fig, ax = plt.subplots(figsize=(7, 5.2))
    ax.errorbar(state_tab["mean_gini_2015_2023"],
                state_tab["beta_persistence"],
                yerr=1.96 * state_tab["beta_std_error_hc1"],
                fmt="o", ms=6, capsize=3, color="#1f4e79", ecolor="grey")
    for _, r in state_tab.iterrows():
        ax.annotate(r["state"], (r["mean_gini_2015_2023"],
                                 r["beta_persistence"]),
                    textcoords="offset points", xytext=(6, 5), fontsize=10)
    x = state_tab["mean_gini_2015_2023"].to_numpy(float)
    y = state_tab["beta_persistence"].to_numpy(float)
    b, a = np.polyfit(x, y, 1)
    xs = np.linspace(x.min() - 0.005, x.max() + 0.005, 10)
    ax.plot(xs, a + b * xs, color="#c0504d", lw=1.2, ls="--")
    ax.set_xlabel("Mean state Gini 2015-2023 (ACS personal income)")
    ax.set_ylabel("Cohort persistence beta (higher = more persistence)")
    ax.set_title("Great-Gatsby-style plot across 8 states\n"
                 f"Pearson r = {corr['r']:.2f} (n = {corr['n']}, "
                 f"95% CI {corr['ci95_low']:.2f} to {corr['ci95_high']:.2f}); "
                 "error bars = 95% CI for beta")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_gini_vs_persistence.svg")
    plt.close(fig)


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    wb = pd.read_csv(DATA_DIR / "world_bank_us_inequality.csv")
    state_year = pd.read_csv(DATA_DIR / "state_year_inequality.csv")
    panel = pd.read_csv(DATA_DIR / "cohort_panel.csv")

    pairs = build_pairs(panel)
    pairs.to_csv(DATA_DIR / "cohort_pairs.csv", index=False)
    pairs_all = build_pairs(panel, fully_observed_only=False)
    results, state_tab = run_models(pairs, state_year,
                                    pairs_all_cohorts=pairs_all)
    results.to_csv(DATA_DIR / "regression_results.csv", index=False)
    state_tab.to_csv(DATA_DIR / "state_persistence.csv", index=False)

    corr = pearson_with_ci(state_tab["mean_gini_2015_2023"].to_numpy(float),
                           state_tab["beta_persistence"].to_numpy(float))
    corr["spearman_rho"] = spearman(
        state_tab["mean_gini_2015_2023"].to_numpy(float),
        state_tab["beta_persistence"].to_numpy(float))
    # Education vs Gini / beta across states (descriptive, n=8)
    ba_gini = pearson_with_ci(
        state_tab["mean_ba_plus_share"].to_numpy(float),
        state_tab["mean_gini_2015_2023"].to_numpy(float))
    corr["ba_vs_gini_r"] = ba_gini["r"]
    corr["ba_vs_gini_ci95_low"] = ba_gini["ci95_low"]
    corr["ba_vs_gini_ci95_high"] = ba_gini["ci95_high"]
    ba_beta = pearson_with_ci(
        state_tab["mean_ba_plus_share"].to_numpy(float),
        state_tab["beta_persistence"].to_numpy(float))
    corr["ba_vs_beta_r"] = ba_beta["r"]
    corr["ba_vs_beta_ci95_low"] = ba_beta["ci95_low"]
    corr["ba_vs_beta_ci95_high"] = ba_beta["ci95_high"]
    (DATA_DIR / "headline_stats.json").write_text(
        json.dumps(corr, indent=2) + "\n", encoding="utf-8")

    fig_world_bank(wb)
    fig_state_gini(state_year)
    fig_persistence(pairs)
    fig_gatsby(state_tab, corr)

    pd.set_option("display.width", 120)
    print(f"cohort pairs: {len(pairs)} "
          f"({pairs.groupby('pair').size().to_dict()})")
    print("\nKey betas:")
    print(results[results["term"].isin(
        ["beta_lag_log_income", "lag_x_ba_share_centered",
         "ba_share_lag_centered"])][
        ["model", "term", "estimate", "std_error_hc1", "n_obs",
         "r_squared"]].to_string(index=False))
    print("\nState table:")
    print(state_tab.to_string(index=False))
    print("\nGini-beta correlation:", json.dumps(corr, indent=2))
    print(f"\nfigures written to {FIG_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
