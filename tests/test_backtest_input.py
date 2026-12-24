"""Tests for validated backtest inputs."""

import sys
import unittest
from pathlib import Path

import pandas as pd
import numpy as np

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from backtest_input import prepare_backtest


class TestBacktestInput(unittest.TestCase):

    def setUp(self):
        self.dates = pd.bdate_range(
            "2024-01-01", periods=10
        )

        self.panel = pd.DataFrame([
            {
                "symbol": symbol,
                "trade_date": day,
                "open": 10000,
                "close": 10100,
                "volume": 1000
            }
            for symbol in ["A", "B"]
            for day in self.dates
        ])

        self.pred = pd.DataFrame([{
            "symbol": "A",
            "trade_date": self.dates[0],
            "entry_date": self.dates[1],
            "exit_date": self.dates[5],
            "always": 1.0,
            "logit": 0.6,
            "rf": 0.7,
            "xgb": 0.8,
            "avg": 0.7
        }])

    def test_valid_input(self):
        dates, symbols, signals, prices = (
            prepare_backtest(self.panel, self.pred)
        )

        self.assertEqual(len(dates), 6)
        self.assertEqual(len(symbols), 2)
        self.assertEqual(len(prices), 12)
        self.assertIn(1, signals)

    def test_duplicate_prices(self):
        panel = pd.concat([
            self.panel, self.panel.iloc[:1]
        ])

        with self.assertRaises(ValueError):
            prepare_backtest(panel, self.pred)

    def test_duplicate_signals(self):
        pred = pd.concat([self.pred, self.pred])

        with self.assertRaises(ValueError):
            prepare_backtest(self.panel, pred)

    def test_invalid_probability(self):
        self.pred.loc[0, "xgb"] = 1.1

        with self.assertRaises(ValueError):
            prepare_backtest(self.panel, self.pred)

    def test_missing_probability(self):
        self.pred.loc[0, "rf"] = np.nan

        with self.assertRaises(ValueError):
            prepare_backtest(self.panel, self.pred)

    def test_same_day_entry(self):
        self.pred.loc[0, "entry_date"] = self.dates[0]

        with self.assertRaises(ValueError):
            prepare_backtest(self.panel, self.pred)

    def test_invalid_exit(self):
        self.pred.loc[0, "exit_date"] = self.dates[6]

        with self.assertRaises(ValueError):
            prepare_backtest(self.panel, self.pred)

    def test_missing_price(self):
        panel = self.panel.drop(index=1)

        with self.assertRaises(ValueError):
            prepare_backtest(panel, self.pred)

    def test_invalid_price(self):
        self.panel.loc[1, "open"] = 0

        with self.assertRaises(ValueError):
            prepare_backtest(self.panel, self.pred)

    def test_inactive_trading(self):
        self.panel.loc[1, "volume"] = 0

        with self.assertRaises(ValueError):
            prepare_backtest(self.panel, self.pred)

    def test_unknown_symbol(self):
        self.pred.loc[0, "symbol"] = "UNKNOWN"

        with self.assertRaises(ValueError):
            prepare_backtest(self.panel, self.pred)


if __name__ == "__main__":
    unittest.main()
