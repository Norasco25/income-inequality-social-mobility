"""Sanity tests for the core estimators in src/.

Run from the repository root:  python -m unittest discover tests
"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis import ols, pearson_with_ci, spearman  # noqa: E402
from build_pseudo_panel import weighted_gini, weighted_quantile  # noqa: E402


class TestWeightedGini(unittest.TestCase):
    def test_equal_incomes_have_zero_gini(self):
        self.assertAlmostEqual(
            weighted_gini(np.array([10.0, 10.0, 10.0]), np.ones(3)), 0.0
        )

    def test_two_person_known_value(self):
        # Incomes 1 and 99 with equal weights: Gini = 0.49 exactly.
        self.assertAlmostEqual(
            weighted_gini(np.array([1.0, 99.0]), np.ones(2)), 0.49, places=6
        )

    def test_order_does_not_matter(self):
        x = np.array([5.0, 1.0, 20.0, 8.0])
        w = np.array([2.0, 1.0, 1.0, 3.0])
        perm = np.array([2, 0, 3, 1])
        self.assertAlmostEqual(weighted_gini(x, w), weighted_gini(x[perm], w[perm]))


class TestWeightedQuantile(unittest.TestCase):
    def test_median_of_three(self):
        self.assertAlmostEqual(
            weighted_quantile(np.array([10.0, 20.0, 30.0]), np.ones(3), 0.5), 20.0
        )


class TestOls(unittest.TestCase):
    def test_recovers_exact_line(self):
        x = np.arange(10, dtype=float)
        y = 2.0 + 3.0 * x
        design = np.column_stack([np.ones_like(x), x])
        table = ols(y, design, ["const", "x"])
        estimates = dict(zip(table["term"], table["estimate"]))
        self.assertAlmostEqual(float(estimates["const"]), 2.0, places=6)
        self.assertAlmostEqual(float(estimates["x"]), 3.0, places=6)
        self.assertAlmostEqual(float(table["r_squared"].iloc[0]), 1.0, places=6)


class TestCorrelations(unittest.TestCase):
    def test_spearman_perfectly_monotone(self):
        self.assertAlmostEqual(
            spearman(np.array([1.0, 2.0, 3.0]), np.array([2.0, 4.0, 9.0])), 1.0
        )

    def test_spearman_reversed(self):
        self.assertAlmostEqual(
            spearman(np.array([1.0, 2.0, 3.0]), np.array([9.0, 4.0, 2.0])), -1.0
        )

    def test_pearson_ci_brackets_r(self):
        out = pearson_with_ci(
            np.array([1.0, 2.0, 3.0, 4.0, 5.0]),
            np.array([1.1, 1.9, 3.2, 3.8, 5.1]),
        )
        self.assertEqual(out["n"], 5)
        self.assertLessEqual(out["ci95_low"], out["r"])
        self.assertLessEqual(out["r"], out["ci95_high"])


if __name__ == "__main__":
    unittest.main()
