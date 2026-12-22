# Policy Brief: Inequality and Income Persistence in the United States

*What eight states' cohort data (2015–2023) can — and cannot — tell
inequality governance*

**December 2026 · Companion to the analysis in this repository**

---

## Executive summary

US income inequality is much higher than in 1990 but has not risen much
since the mid-2010s. In eight large states, cohort income advantages are
moderately persistent: about 44% of a birth cohort's income advantage over
comparable cohorts remains four years later. States with more
college-educated workforces show markedly lower persistence, but the data
here cannot show that education *causes* mobility, and with only eight
states they cannot confirm or refute a "Great Gatsby" relationship between
inequality and mobility. The policy implication is therefore about
measurement and targeting as much as about instruments: govern with
definition-consistent indicators, and treat education expansion as a
promising correlate that still needs causal evidence before it is sold as a
mobility policy.

## The facts

**1. Inequality rose over the long run, then flattened.** The World Bank
household-income Gini for the United States increased from 38.3 in 1990 to
41.9 in 2019. It fell during the pandemic transfer period (39.7 in 2021) and
returned to 41.8 in 2023–2024. The top 10% now receive about 31% of income
(27.7% in 1990); the bottom 20% receive about 5% (5.6% in 1990). Any
governance framework should therefore distinguish the *level* problem
(inequality is high by historical standards) from the *trend* problem
(it is not currently accelerating on this measure).

**2. State personal-income inequality edged down after 2015.** Using ACS
microdata for California, Colorado, Florida, Illinois, Massachusetts, New
York, Texas, and Washington (personal income, ages 25–64), the average state
Gini fell from 0.497 in 2015 to 0.490 in 2023. Colorado and Illinois saw the
largest declines; Washington was the only increase, and it was tiny.
New York and California remain clear outliers at the top (≈0.51). Because
this is individual pre-tax income, levels exceed the World Bank household
series; the *changes* and *rankings* are the informative part.

**3. Cohort advantages persist, but far from completely.** Following
5-year birth cohorts (by sex and state) across 2015→2019 and 2019→2023, the
preferred persistence coefficient is β = 0.44 (SE 0.03): a cohort earning
10% more than comparable cohorts is expected to earn about 4.4% more four
years later. Raw estimates near 0.88 are misleading — they mostly restate
that women earn less than men and rich states stay rich. Governance
dashboards that quote a single persistence number without stating what
level gaps have been removed will systematically overstate immobility.

**4. Persistence differs by sex and by state.** Female cohorts show higher
persistence (β = 0.76) than male cohorts (β = 0.63), consistent with
flatter life-cycle earnings growth and more interrupted careers — a reminder
that "mobility" statistics average over very different labour-market
experiences. Across states, β ranges from about 0.38 (Massachusetts,
Colorado) to about 0.50 (Florida, Texas), though confidence intervals
overlap and rankings should not be over-interpreted.

**5. Education is the strongest correlate in the data — with a caveat.**
The bachelor's-degree share rose everywhere (8-state average 36.9% → 43.6%,
2015–2023). States with higher degree shares have substantially lower
persistence (correlation −0.86 across the eight states). Yet within states,
more-educated cohorts do not converge measurably faster than less-educated
ones (interaction estimate 0.06, SE 0.31). The cross-state pattern may
reflect industrial structure, migration of graduates, or institutions that
travel with education rather than education itself.

**6. The Great Gatsby question remains open at state level.** The
correlation between state inequality and state persistence is +0.14 with a
95% confidence interval from −0.63 to +0.77. Eight states simply cannot
answer whether more unequal states are less mobile. Claims in either
direction based on samples this small should be treated as advocacy, not
evidence.

## What this means for inequality governance

- **Fix the dashboard before fixing the policy.** Report at least two
  inequality concepts side by side — household disposable income (for
  welfare and redistribution questions) and individual market/personal
  income (for labour-market questions) — and never splice them into one
  trend. Much public confusion in this area is definitional, not factual.
- **Do not declare victory or crisis from the post-2015 flattening.** A flat
  Gini at a high level, with the bottom quintile's share still falling
  (5.3% in 2015 to 5.0% in 2023 on the World Bank series), is stabilisation,
  not convergence.
- **Invest in measurement that can actually answer the mobility question.**
  Repeated cross-sections cannot link children to parents. Administrative
  earnings records (as in Chetty and co-authors' work) or longitudinal
  surveys with parent identifiers are the binding constraint on US mobility
  policy evaluation — not another cross-sectional Gini.
- **Treat education expansion as a hypothesis with strong correlational
  support, not a proven mobility lever.** The state pattern justifies
  prioritising rigorous evaluation (lotteries, admissions cutoffs, place-
  based college-access experiments) and tracking cohort outcomes in
  high- vs. low-education states, rather than assuming degree growth alone
  will compress persistence.
- **Watch the gender dimension explicitly.** Higher female cohort
  persistence suggests that policies affecting career interruption, part-time
  penalties, and care provision may matter for mobility statistics that are
  usually reported gender-blind.
- **Target states, not just the nation.** The 0.05 Gini gap between Colorado
  and New York, and the persistence gap between Massachusetts and Florida,
  are large relative to national year-to-year movements. State labour-market
  institutions, housing costs (which select who can live where), and
  education systems are plausible channels — and are testable with all-50-
  state data.

## Caveats

β here is cohort income persistence as cohorts age, **not**
intergenerational mobility between parents and children; the two concepts
are related but distinct, and this brief does not equate them. Survey
incomes are top-coded and under-represent very high earners, so inequality
is understated relative to tax data. Only earners aged 25–64 in eight states
are covered; migration between states changes cohort composition. No causal
effect of inequality or education on mobility is identified. Full methods,
limitations, and replication code are in the repository README and notebook.

## Sources

World Bank World Development Indicators (retrieved 2026-12-22); U.S. Census
Bureau ACS 1-year PUMS 2015, 2019, 2023 (CA, CO, FL, IL, MA, NY, TX, WA);
FRED CPI-U. Framework: Corak (2013) on the Great Gatsby Curve; Deaton
(1985) on pseudo-panels; Chetty et al. (2014) on US intergenerational
mobility geography.
