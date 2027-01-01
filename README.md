# Income Inequality and Social Mobility in the United States

**How has income inequality changed, how persistent are cohort income
advantages, and how are both associated with education?**

This project links the two concepts the way the "Great Gatsby Curve"
literature does (Corak, 2013): higher-inequality societies tend to show
lower intergenerational mobility in that literature. Because no public dataset here links adult
children to their parents, mobility is studied with a **pseudo-panel**
(Deaton, 1985) built from repeated cross-sections of the American Community
Survey (ACS): 5-year birth cohorts are followed across survey waves and the
persistence of their mean incomes is estimated.

> ⚠️ **What β is — and is not.** β in this project is *cohort income
> persistence*: how much of a birth cohort's income advantage (relative to
> other cohorts of the same sex in the same state) is still there four years
> later, as the same cohort ages. It is **not** a parent–child
> intergenerational elasticity, and nothing here identifies a causal effect
> of inequality or education on mobility. The ACS does not link adult
> children to parents, so a true intergenerational estimate is not possible
> with these data. This limitation is discussed in full below and in the
> [policy brief](docs/policy_brief.md).

## Headline findings (actual estimates from the data in this repo)

**Inequality: up over the long run, roughly flat recently.**
- World Bank household-income Gini for the US rose from **38.3 in 1990** to
  **41.5 in 2015** and **41.9 in 2019**, dipped to 39.7 in 2021, and was
  **41.8 in both 2023 and 2024**. The dip coincides with pandemic-era
  transfers; this project does not estimate their effect. The top-10%
  income share rose from 27.7% (1990) to 31.0% (2019), 30.9% (2023), and
  30.7% (2024); the bottom-20% share was 5.6% in 1990, 5.0% in 2023, and
  5.1% in 2024.
- In the ACS microdata (personal income, age 25–64, 8 states), the unweighted mean of the eight
  state Ginis *edged down* from **0.497 in 2015 to 0.490 in 2023**; 7 of 8
  states fell (Colorado most, 0.478 → 0.464) and only Washington rose
  slightly (0.489 → 0.490). These are point estimates without
  replicate-weight standard errors, so small changes should not be
  over-interpreted. New York (0.512) and California (0.509) remained
  the most unequal in 2023; Colorado (0.464) the least. These levels are not
  comparable to the World Bank series — see "Income definitions" below.

**Persistence: substantial, and specification matters a lot.**
- Raw pooled β (cohort mean log income at *t* on *t−4*) = **0.880**
  (SE 0.025, n = 192 cohort pairs). But this mostly reflects persistent
  *level* gaps between groups — female cohort cells earn less than male
  cells in every wave, and high-income states stay high-income.
- Adding a female fixed effect: β = **0.668** (SE 0.036). Adding state fixed
  effects as well (the preferred within-state, within-sex estimate):
  β = **0.442** (SE 0.032). In other words, a cohort cell with a 0.10 higher mean log income than comparable cells
  is predicted to have about 0.044 higher mean log income four years
  later (roughly, a 10% advantage becomes about 4.4%).
- State βs (female FE included) range from **0.381 in Massachusetts** and
  0.386 in Colorado to **0.504 in Florida** and 0.486 in Texas
  (24 cohort pairs per state; 95% CIs are wide and overlap).
- In sex-specific models without state fixed effects, the point estimate
  was higher for female cohorts (β = 0.757, SE 0.066) than male cohorts
  (β = 0.628, SE 0.043); the difference itself was not formally tested.
- In pair-specific models with a female fixed effect (but no state fixed
  effects), β was 0.710 (SE 0.067) in 2019→2023 and 0.645 (SE 0.043) in
  2015→2019. The difference was not formally tested and is **not**
  evidence that intergenerational mobility changed over the pandemic period.

**Great-Gatsby-style relationship: inconclusive with 8 states.**
- Across the 8 states, the correlation between mean Gini (2015–2023) and β
  is **r = +0.14** (Spearman ρ = +0.55), with a 95% CI of **[−0.63, +0.77]**.
  The sign is in the Great Gatsby direction, but with n = 8 essentially
  nothing can be concluded. A more informative cross-state analysis would
  need many more states and, ideally, a true intergenerational mobility
  measure (see "Extensions").

**Education: strong cross-state association, no interaction effect.**
- The bachelor's-degree-or-higher share **among the analysis sample**
  (age 25–64 with PINCP > 0, not all adults) rose in every state; the
  unweighted 8-state mean went from 36.9% (2015) to 43.6% (2023).
  Averaged over the three waves, Massachusetts (48.9%) and Colorado
  (45.4%) had the highest shares in this sample; Florida (33.6%) and
  Texas (33.8%) had the lowest.
- Across states, a higher BA+ share is associated with *lower*
  persistence (**r = −0.86**, 95% CI [−0.97, −0.39], n = 8); its
  correlation with mean Gini was r = −0.30 (95% CI [−0.83, 0.51]). Florida and Texas combine the lowest BA+ shares with the
  highest βs; Massachusetts and Colorado combine the highest BA+ shares
  with the lowest βs.
- However, in the cohort-level regression the interaction between lagged
  income and the cohort's BA+ share is small and insignificant
  (0.058, SE 0.310): within states, more-educated cohorts did **not** show a
  statistically distinguishable difference in convergence in this model. The cross-state pattern may reflect everything
  else that differs between Massachusetts and Florida. No causal claim
  about education "causing" mobility is made.

![US Gini and top-10% share, World Bank](figures/fig1_us_gini_trend_world_bank.svg)

![State personal-income Gini, ACS](figures/fig2_state_gini_acs.svg)

![Cohort income persistence](figures/fig3_cohort_persistence.svg)

![Gini vs persistence across states](figures/fig4_gini_vs_persistence.svg)

## Data

| Source | What | Access |
|---|---|---|
| World Bank WDI API v2 | US Gini (`SI.POV.GINI`), top-10% share (`SI.DST.10TH.10`), bottom-20% share (`SI.DST.FRST.20`), 1990–2024 | Public API, retrieved 2026-12-22 |
| Census Bureau ACS 1-year PUMS | Person microdata for CA, CO, FL, IL, MA, NY, TX, WA in 2015, 2019, 2023 (`csv_p<state>.zip`) | Public download, retrieved 2026-12-22 |
| FRED `CPIAUCNS` (BLS CPI-U) | Deflator to constant 2023 dollars | Public download, retrieved 2026-12-22 |

Analysis sample: age 25–64 with personal income `PINCP > 0`, person weights
`PWGTP` throughout — **1,915,943 person records** across the 24 state-years
(see `data/sample_sizes.csv`). Raw PUMS files (~740 MB) are *not* committed;
`src/download_data.py` re-downloads them. The notebook runs from the small
processed CSVs in `data/` and needs no raw files. See
[`docs/data_dictionary.md`](docs/data_dictionary.md) for every column.

### Income definitions (read this before comparing numbers)

Inequality estimates are highly sensitive to definition, and this project
uses two different ones on purpose:

- **World Bank Gini** — the WDI household-income concept reported for the
  United States, all ages. Level ≈ 0.42 in recent years. The underlying
  source concept should be checked in WDI metadata before calling it
  disposable income.
- **ACS Gini here** — *individual* total personal income (`PINCP`, past 12
  months: earnings, self-employment, investment, retirement, Social
  Security, public assistance, …), **before tax**, no equivalence scale,
  only people aged 25–64 with positive income. Level ≈ 0.46–0.52.

Individual pre-tax income is mechanically more unequal than household
income (no pooling within households, no tax/transfer
redistribution, non-earners excluded). The two series answer different
questions — national trend vs. cross-state/cohort structure — and their
levels should not be compared directly. Within-series comparisons are
more meaningful, but survey design, top-coding, non-response, and source
changes can still affect trends and rankings.

## Method

1. **Pseudo-panel construction** (`src/build_pseudo_panel.py`). Birth cohort
   ≈ survey year − age, grouped into 5-year cohorts × sex × state. Cell
   statistics are PWGTP-weighted means of log income (2023 USD, via `ADJINC`
   and CPI-U), BA+ shares (SCHL ≥ 21), and cell sizes. Averaging over
   thousands of people per cell (median unweighted n = 4,347 among
   fully-observed cells) can reduce sampling noise in cell means relative
   to individual observations, although it does not remove it.
2. **Fully-observed cohorts only.** The primary sample uses cohorts
   1960–64 … 1985–89, which sit entirely inside the 25–64 age window in all
   three waves. Edge cohorts (1955–59 in 2023, 1990–94 in 2015) are
   truncated by the age window, so their cell means describe a selected
   slice; including them is reported as a sensitivity check
   (β = 0.677, compared with 0.668 in the same female-fixed-effect
   specification on the primary sample).
3. **Persistence regression** (`src/analysis.py`). OLS of cohort mean log
   income at *t* on *t−4* (2015→2019, 2019→2023; 192 cohort pairs), with
   pair fixed effects and, in preferred specifications, female and state
   fixed effects. Cohort cells are unweighted in the regression, so each
   state–sex–cohort cell counts equally despite different cell sizes.
   HC1 heteroskedasticity-robust standard errors and normal-approximation
   95% intervals are implemented in numpy (no statsmodels dependency);
   they do not incorporate ACS replicate-weight sampling error or
   dependence from the same cohort appearing in both period pairs. State βs, sex-specific βs, pair-specific βs,
   and an education-interaction model are all in
   `data/regression_results.csv`.
4. **Great-Gatsby scatter.** State mean Gini vs. state β with 95% CIs on β
   and a Fisher-z CI on the correlation — deliberately showing how little
   n = 8 can say.

## Limitations

- **Not intergenerational.** β measures the same cohort aging through the
  life-cycle earnings profile, not transmission from parents to children.
  Life-cycle dynamics (young cohorts' incomes rising, older cohorts'
  flattening) are part of what β captures.
- **No causal identification.** Inequality, education, and persistence are
  described and correlated; nothing here shows that changing one would
  change another.
- **Survey income under-captures the top.** ACS incomes are top-coded
  (state-specific thresholds) and high-income households respond at lower
  rates, so Ginis are biased down relative to tax-data estimates.
- **Composition changes.** Interstate migration, immigration, and mortality
  change who is in a state-cohort cell between waves; cells are not fixed
  groups of people. Educational upgrading within a cohort also shifts cell
  means.
- **Exclusions.** Zero/negative incomes (including self-employment losses)
  and ages outside 25–64 are excluded; results describe people aged 25–64
  with positive income, not the whole population.
- **Selected states.** These eight large states were chosen for size and
  regional/education contrast, not as a representative sample of the
  United States. Eight states cannot support a Great Gatsby curve, and
  state β CIs overlap substantially.
- **Inference.** Regression cells are unweighted; HC1 intervals do not
  account for ACS survey design/replicate weights, sampling error in cell
  means, or dependence across the two pairs for the same cohort.
- **Pandemic span.** The 2019→2023 pair spans COVID-19; ACS income refers
  to the past 12 months, so 2023 incomes mostly reflect 2022–23. The
  experimental ACS 2020/2021 releases were deliberately not used.

## Reproduce

```bash
pip install -r requirements.txt

# Option A: just re-run the analysis from the committed processed data
python src/analysis.py
python -m unittest discover tests
jupyter nbconvert --to notebook --execute \
    notebooks/01_inequality_mobility_analysis.ipynb --inplace

# Option B: rebuild everything from raw sources (~740 MB download)
python src/download_data.py        # World Bank + CPI + ACS PUMS zips
python src/build_pseudo_panel.py   # -> data/state_year_inequality.csv etc.
python src/analysis.py             # -> regressions + figures/*.svg
```

## Repository structure

```
├── README.md
├── requirements.txt
├── LICENSE                     MIT
├── data/                       processed CSVs (raw PUMS git-ignored)
│   ├── world_bank_us_inequality.csv
│   ├── state_year_inequality.csv
│   ├── cohort_panel.csv        pseudo-panel cells
│   ├── cohort_pairs.csv        matched t-4 -> t pairs (primary sample)
│   ├── state_persistence.csv   one beta per state
│   ├── regression_results.csv  every model, tidy
│   ├── sample_sizes.csv
│   ├── cpi_deflator.csv
│   └── headline_stats.json
├── src/
│   ├── download_data.py
│   ├── build_pseudo_panel.py
│   └── analysis.py
├── notebooks/
│   └── 01_inequality_mobility_analysis.ipynb   executed, with outputs
├── figures/                    SVG charts (render on GitHub)
├── tests/
│   └── test_core.py            sanity tests for the core estimators
└── docs/
    ├── policy_brief.md
    └── data_dictionary.md
```

## Tests

```bash
python -m unittest discover tests
```

Sanity tests for the weighted Gini and quantile, the OLS helper, and the
Pearson/Spearman correlation helpers, using cases with known answers,
plus tests that cohort pairing excludes edge cohorts and tiny cells and
that the preferred design matrix carries the right fixed effects. The
same suite runs in GitHub Actions (`.github/workflows/tests.yml`) on
every push and pull request.

## Extensions

- All 50 states (PUMS files are public for every state) for a broader
  cross-state analysis, ideally with commuting-zone mobility
  estimates from Chetty et al. (2014) as the mobility measure.
- Household income (ACS household file + tax/transfer modelling)
  to align the ACS Gini concept with the World Bank series.
- Longer horizon: ACS 2005–2023 gives 4–5 waves and lets persistence be
  traced over 16+ years instead of two 4-year steps.
- Replicate-weight standard errors for the Ginis (PUMS provides 80
  replicate weights) instead of treating cell means as exact.

## References

- Chetty, R., Hendren, N., Kline, P., & Saez, E. (2014). Where is the land
  of opportunity? The geography of intergenerational mobility in the United
  States. *Quarterly Journal of Economics*, 129(4), 1553–1623.
- Corak, M. (2013). Income inequality, equality of opportunity, and
  intergenerational mobility. *Journal of Economic Perspectives*, 27(3),
  79–102.
- Deaton, A. (1985). Panel data from time series of cross-sections.
  *Journal of Econometrics*, 30(1–2), 109–126.
- U.S. Census Bureau. American Community Survey 1-year PUMS, 2015/2019/2023.
- World Bank. World Development Indicators (API v2), retrieved 2026-12-22.

## Acknowledgment and data notes

This project was built with guidance from my two mentors; I am grateful for
their feedback on research design. The MIT license covers this repository's
code and documentation. Source data remain subject to the terms and
attribution requirements of the World Bank, U.S. Census Bureau, and FRED/BLS.
