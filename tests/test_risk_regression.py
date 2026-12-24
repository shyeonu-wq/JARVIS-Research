"""Regression tests for capital allocation and risk."""

import unittest
import math

from statistics import stdev

from tools.phase3_8 import backtest
from tools.phase3_9 import risk


class TestRiskRegression(unittest.TestCase):

    def test_initial_capital_drawdown(self):
        path = [
            (95000000, 0),
            (90000000, 0),
            (95000000, 0),
        ]

        metrics, pair = risk.stats(path)

        self.assertAlmostEqual(metrics[4], -0.10)
        self.assertAlmostEqual(metrics[5], -0.10)
        self.assertEqual(pair, (-1, 1))

    def test_first_day_return_in_volatility(self):
        path = [
            (95000000, 0),
            (90000000, 0),
            (95000000, 0),
        ]

        metrics, _ = risk.stats(path)

        expected = stdev([
            95 / 100 - 1,
            90 / 95 - 1,
            95 / 90 - 1,
        ]) * math.sqrt(252)

        self.assertAlmostEqual(metrics[2], expected)

    def test_single_day_path(self):
        metrics, _ = risk.stats([
            (95000000, 0)
        ])

        self.assertAlmostEqual(metrics[4], -0.05)

    def test_empty_path_rejected(self):
        with self.assertRaises(ValueError):
            risk.stats([])

    def test_invalid_nav_rejected(self):
        with self.assertRaises(ValueError):
            risk.stats([(0, 0)])

    def test_variable_universe_size(self):
        for n in (1, 3, 5, 10):
            symbols = [
                f"SYN{i}" for i in range(n)
            ]

            data = (
                ["2024-01-01"],
                symbols,
                {},
                {},
            )

            result, _ = backtest.simulate(
                data, "always", 30
            )

            self.assertAlmostEqual(
                result[3], backtest.CAP
            )

    def test_negative_cost_rejected(self):
        with self.assertRaises(ValueError):
            backtest.simulate(
                (["2024-01-01"], ["A"], {}, {}),
                "always",
                -10
            )


if __name__ == "__main__":
    unittest.main()
