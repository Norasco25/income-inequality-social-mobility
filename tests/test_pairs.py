"""Tests for pseudo-panel pairing and design-matrix construction.

Run from the repository root:  python -m unittest discover tests
"""
import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis import build_pairs, design  # noqa: E402


def _panel():
    rows = []
    for year, income in [(2015, 10.0), (2019, 10.2), (2023, 10.4)]:
        rows.append({
            "state": "CA", "state_name": "California", "sex": 1,
            "sex_label": "male", "cohort_start": 1970,
            "cohort_label": "1970-74", "year": year,
            "n_unweighted": 1000, "fully_observed_cohort": True,
            "mean_log_income": income, "ba_plus_share": 0.4,
            "mean_age": year - 1972,
        })
    # Edge cohort: excluded from the primary sample.
    rows.append({**rows[0], "cohort_start": 1955, "cohort_label": "1955-59",
                 "fully_observed_cohort": False})
    rows.append({**rows[1], "cohort_start": 1955, "cohort_label": "1955-59",
                 "fully_observed_cohort": False})
    # Tiny cell: dropped by the minimum-cell-size rule.
    rows.append({**rows[0], "cohort_start": 1980, "cohort_label": "1980-84",
                 "n_unweighted": 10})
    rows.append({**rows[1], "cohort_start": 1980, "cohort_label": "1980-84",
                 "n_unweighted": 10})
    return pd.DataFrame(rows)


class TestBuildPairs(unittest.TestCase):
    def test_matches_cohort_across_both_pairs(self):
        pairs = build_pairs(_panel())
        self.assertEqual(list(pairs["pair"]), ["2015-2019", "2019-2023"])
        self.assertEqual(list(pairs["mean_log_income_lag"]), [10.0, 10.2])
        self.assertEqual(list(pairs["mean_log_income_now"]), [10.2, 10.4])

    def test_edge_cohorts_and_tiny_cells_excluded(self):
        pairs = build_pairs(_panel())
        self.assertEqual(set(pairs["cohort_start"]), {1970})

    def test_edge_cohorts_included_when_requested(self):
        pairs = build_pairs(_panel(), fully_observed_only=False)
        self.assertIn(1955, set(pairs["cohort_start"]))


class TestDesign(unittest.TestCase):
    def test_preferred_specification_columns(self):
        pairs = build_pairs(_panel())
        pairs = pd.concat([pairs, pairs.assign(
            state="TX", sex_label="female")], ignore_index=True)
        X, names = design(pairs, female_fe=True, state_fe=True)
        self.assertEqual(names, ["intercept", "beta_lag_log_income",
                                 "pair_2019_2023", "female_fe", "state_fe_TX"])
        self.assertEqual(X.shape, (4, 5))
        # Reference state (CA) rows have a zero state dummy.
        self.assertEqual(list(X[:2, -1]), [0.0, 0.0])


if __name__ == "__main__":
    unittest.main()
