"""Synthetic tests for backtesting and risk calculations."""

import sys
import math
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.phase3_8 import backtest
from tools.phase3_9 import risk


def synthetic_data(
    probability=0.8,
    entry=10000,
    exit_price=11000,
    signals_enabled=True,
):
    dates = [
        (date(2024, 1, 1) + timedelta(days=i)).isoformat()
        for i in range(6)
    ]

    symbols = ["A", "B", "C", "D", "E"]

    prices = {
        (day, symbol): (entry, entry, 1000)
        for day in dates
        for symbol in symbols
    }

    prices[dates[-1], "A"] = (
        entry, exit_price, 1000
    )

    signals = (
        {1: [("A", {"xgb": probability})]}
        if signals_enabled else {}
    )

    return dates, symbols, signals, prices


class TestBacktest(unittest.TestCase):

    def test_no_signals_preserve_capital(self):
        data = synthetic_data(signals_enabled=False)

        result, curve = backtest.simulate(
            data, "xgb", 30
        )

        self.assertEqual(result[2], 0)
        self.assertEqual(result[3], backtest.CAP)
        self.assertEqual(result[6], 0)
        self.assertTrue(
            all(r[3] == backtest.CAP for r in curve)
        )

    def test_probability_below_threshold(self):
        result, _ = backtest.simulate(
            synthetic_data(probability=0.499),
            "xgb", 0
        )

        self.assertEqual(result[2], 0)

    def test_probability_at_threshold(self):
        result, _ = backtest.simulate(
            synthetic_data(probability=0.5),
            "xgb", 0
        )

        self.assertEqual(result[2], 1)

    def test_always_up_ignores_probability(self):
        result, _ = backtest.simulate(
            synthetic_data(probability=0.1),
            "always", 0
        )

        self.assertEqual(result[2], 1)

    def test_profit_without_cost(self):
        result, _ = backtest.simulate(
            synthetic_data(), "xgb", 0
        )

        self.assertAlmostEqual(
            result[3], 100400000
        )
        self.assertAlmostEqual(result[4], 0.004)

    def test_transaction_cost_accounting(self):
        result, _ = backtest.simulate(
            synthetic_data(), "xgb", 30
        )

        fee = 0.0015
        qty = math.floor(
            4000000 / (10000 * (1 + fee))
        )

        expected_cost = qty * (10000 + 11000) * fee

        expected_nav = (
            backtest.CAP
            - qty * 10000 * (1 + fee)
            + qty * 11000 * (1 - fee)
        )

        self.assertAlmostEqual(
            result[6], expected_cost, places=6
        )

        self.assertAlmostEqual(
            result[3], expected_nav, places=6
        )

    def test_cost_reduces_return(self):
        data = synthetic_data()

        returns = [
            backtest.simulate(data, "xgb", bp)[0][4]
            for bp in (0, 10, 30, 50)
        ]

        self.assertTrue(
            all(a > b for a, b in
                zip(returns, returns[1:]))
        )

    def test_five_day_holding_period(self):
        _, curve = backtest.simulate(
            synthetic_data(), "xgb", 0
        )

        self.assertEqual(
            [r[5] for r in curve],
            [0, 1, 1, 1, 1, 0]
        )

    def test_loss_and_drawdown(self):
        result, _ = backtest.simulate(
            synthetic_data(exit_price=9000),
            "xgb", 0
        )

        self.assertAlmostEqual(result[4], -0.004)
        self.assertAlmostEqual(result[5], -0.004)

    def test_risk_simulator_consistency(self):
        data = synthetic_data()

        for bp in (0, 10, 30, 50):
            with self.subTest(bp=bp):
                a, curve_a = backtest.simulate(
                    data, "xgb", bp
                )

                b, curve_b = risk.simulate(
                    data, "xgb", bp
                )

                self.assertEqual(a, b)
                self.assertEqual(
                    curve_a,
                    [r[:6] for r in curve_b]
                )


class TestRisk(unittest.TestCase):

    def test_cash_only_blend(self):
        base = [
            (100000000, 50000000),
            (110000000, 60000000),
        ]

        result = risk.blend(base, 0)

        self.assertEqual(
            result,
            [(risk.CAP, 0), (risk.CAP, 0)]
        )

    def test_full_weight_blend(self):
        base = [
            (100000000, 50000000),
            (110000000, 60000000),
        ]

        self.assertEqual(risk.blend(base, 1), base)

    def test_exposure_matching(self):
        base = [
            (100000000, 50000000),
            (110000000, 60000000),
            (105000000, 40000000),
        ]

        target = 0.2
        weight, control = risk.match(base, target)

        self.assertTrue(0 <= weight <= 1)

        self.assertAlmostEqual(
            risk.exposure(control), target, places=9
        )

    def test_constant_nav_has_zero_risk(self):
        path = [(risk.CAP, 0)] * 5

        metrics, _ = risk.stats(path, None)

        self.assertEqual(metrics, [0] * 6)

    def test_drawdown_calculation(self):
        path = [
            (100000000, 0),
            (120000000, 0),
            (90000000, 0),
            (110000000, 0),
        ]

        metrics, pair = risk.stats(path, None)

        self.assertAlmostEqual(metrics[1], 0.1)
        self.assertAlmostEqual(metrics[4], -0.25)
        self.assertEqual(pair, (1, 2))


if __name__ == "__main__":
    unittest.main()
