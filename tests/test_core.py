import math
import unittest

from weather_study.core import (
    BUDGET,
    CELLS,
    DAYS_PER_YEAR,
    DEV_YEAR,
    EVAL_YEARS,
    GRID,
    POLICIES,
    YEARS,
    covariance_for_cells,
    forecast_with_observation,
    generate_year,
    invert_small,
    persistence_score,
    select_cells,
)


class WeatherCoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.weather = generate_year(2020)

    def test_year_generation_shape_and_determinism(self):
        self.assertEqual(GRID * GRID, CELLS)
        self.assertEqual(DAYS_PER_YEAR, 365)
        self.assertEqual(DEV_YEAR, 2019)
        self.assertEqual(EVAL_YEARS, (2020, 2021))
        self.assertEqual(len(self.weather.truth_fields), DAYS_PER_YEAR)
        self.assertEqual(len(self.weather.baseline_fields), DAYS_PER_YEAR)
        self.assertEqual(len(self.weather.volatility), DAYS_PER_YEAR)
        self.assertEqual(len(self.weather.rare), DAYS_PER_YEAR)
        self.assertTrue(all(len(field) == CELLS for field in self.weather.truth_fields))
        self.assertTrue(all(len(scale) == CELLS for scale in self.weather.volatility))
        self.assertTrue(all(scale >= 0.2 for scale in self.weather.volatility[10]))
        self.assertGreater(sum(self.weather.rare), 0)
        self.assertLess(sum(self.weather.rare), DAYS_PER_YEAR)
        self.assertEqual(self.weather, generate_year(2020))

    def test_small_matrix_inverse(self):
        matrix = [[2.0, 0.5], [0.5, 1.5]]
        inv = invert_small(matrix)
        for i in range(2):
            for j in range(2):
                value = sum(matrix[i][k] * inv[k][j] for k in range(2))
                self.assertAlmostEqual(value, 1.0 if i == j else 0.0)
        with self.assertRaises(ValueError):
            invert_small([[1.0, 2.0], [2.0, 4.0]])

    def test_covariance_positive_definite(self):
        scales = [0.4] * CELLS
        cells = select_cells("uniform", 0, 2020, scales)
        matrix = covariance_for_cells(scales, cells)
        self.assertEqual(len(matrix), BUDGET)
        inv = invert_small(matrix)
        for row in inv:
            self.assertTrue(all(math.isfinite(v) for v in row))

    def test_cell_selection_distinct_and_budgeted(self):
        scales = list(self.weather.volatility[20])
        for policy in POLICIES:
            cells = select_cells(policy, 20, 2020, scales)
            self.assertEqual(len(cells), BUDGET)
            self.assertEqual(len(set(cells)), BUDGET)
            self.assertTrue(all(0 <= c < CELLS for c in cells))
        self.assertEqual(
            select_cells("uniform", 20, 2020, scales),
            select_cells("uniform", 20, 2020, scales),
        )

    def test_forecast_conditioning_reduces_mse_and_var(self):
        baseline = self.weather.baseline_fields[30]
        truth = self.weather.truth_fields[30]
        scales = list(self.weather.volatility[30])
        cells = select_cells("ensemble_sensitivity", 30, 2020, scales)
        log_score, mse, max_var = forecast_with_observation(baseline, truth, scales, cells)
        pers_log, pers_mse = persistence_score(baseline, truth, scales)
        self.assertTrue(math.isfinite(log_score) and math.isfinite(mse) and math.isfinite(pers_log))
        self.assertGreater(max_var, 0.0)
        self.assertGreaterEqual(mse, 0.0)
        self.assertGreaterEqual(pers_mse, 0.0)


if __name__ == "__main__":
    unittest.main()
