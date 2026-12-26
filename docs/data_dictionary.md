# Data dictionary

All processed files are in `data/`. Raw ACS PUMS zips live in `data/raw/`
(git-ignored, re-downloadable via `src/download_data.py`). Retrieval date
for every external source: **2026-12-22**.

## `world_bank_us_inequality.csv`
World Bank WDI API v2, United States, 1990–2024.
- `year`
- `gini_index` — `SI.POV.GINI`, 0–100 scale, WDI household-income concept; check WDI metadata for the underlying source definition
- `income_share_top10_pct` — `SI.DST.10TH.10` (%)
- `income_share_bottom20_pct` — `SI.DST.FRST.20` (%)
- `gini_0_1` — `gini_index / 100`
- `source`

## `cpi_deflator.csv`
FRED `CPIAUCNS` (BLS CPI-U, monthly, NSA), annual averages.
- `year`, `cpi_u_annual_avg`, `deflator_to_2023_usd` (multiply nominal
  income in `year` by this to get 2023 USD), `source`

## `state_year_inequality.csv`
One row per state × year (8 × 3 = 24), from ACS 1-year PUMS person files.
Sample: age 25–64, `PINCP > 0`, weights `PWGTP`. Incomes in constant
2023 USD (`PINCP × ADJINC/1e6 × CPI deflator`).
- `state`, `state_name`, `year`
- `n_unweighted`, `weighted_population`
- `gini_personal_income` — weighted Gini of personal income (0–1)
- `mean_income_2023usd`, `median_income_2023usd`,
  `p10_income_2023usd`, `p90_income_2023usd`, `p90_p10_ratio`
- `mean_log_income` — weighted mean of log income
- `ba_plus_share` — weighted share with `SCHL >= 21` (bachelor's or higher)

## `cohort_panel.csv`
Pseudo-panel cells: state × year × sex × 5-year birth cohort
(cohort ≈ year − `AGEP`). Same sample and weights as above.
- `state`, `state_name`, `year`, `sex` (ACS coding 1 = male, 2 = female),
  `sex_label`, `cohort_start`, `cohort_label`
- `n_unweighted`, `weighted_population`
- `mean_log_income`, `mean_income_2023usd`, `ba_plus_share`, `mean_age`
- `fully_observed_cohort` — True for cohorts 1960–64 … 1985–89, which lie
  entirely inside the 25–64 window in 2015, 2019, and 2023. Edge cohorts
  are truncated by the age window in one wave and are excluded from the
  primary regressions.

## `cohort_pairs.csv`
Primary regression sample: fully-observed cohort cells matched across
2015→2019 and 2019→2023 (192 rows). Columns are the `cohort_panel`
variables suffixed `_lag` (t−4) and `_now` (t), plus `pair`.

## `state_persistence.csv`
One row per state.
- `beta_persistence` — cohort persistence β from the within-state regression
  with pair + female fixed effects, with `beta_std_error_hc1`,
  `beta_ci95_low/high`, `n_cohort_pairs` (= 24)
- `beta_persistence_raw_no_female_fe` — same regression without the female
  fixed effect, shown to illustrate how level gaps inflate β
- `mean_gini_2015_2023`, `gini_2015`, `gini_2023`, `mean_ba_plus_share`

## `regression_results.csv`
Tidy coefficients for every model estimated in `src/analysis.py`
(model names state their fixed effects; `pooled_female_state_fe_preferred`
is the preferred pooled specification):
`model`, `term`, `estimate`, `std_error_hc1`, `t_stat`, `ci95_low`,
`ci95_high`, `n_obs`, `r_squared`. The persistence coefficient is the row
with `term == "beta_lag_log_income"`.

## `sample_sizes.csv`
Per state-year: `person_records_in_file` (rows in the raw PUMS person
file) and `analysis_sample_n` (after the age/income filter).

## `headline_stats.json`
Cross-state correlations (n = 8): Gini vs. β (Pearson `r` with Fisher-z
95% CI, Spearman `spearman_rho`), BA+ share vs. Gini (`ba_vs_gini_r`
with `ba_vs_gini_ci95_low/high`), BA+ share vs. β (`ba_vs_beta_r` with
`ba_vs_beta_ci95_low/high`).

## `download_metadata.json`
States, years, indicator codes, URL pattern, and retrieval date used by
`src/download_data.py`.
