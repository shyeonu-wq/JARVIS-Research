"""Synthetic tests for technical features and panel quality."""

import sys
import unittest
import tempfile
import contextlib
import io
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from panel_quality import build, fred

TECH = [
    "ret1",
    "vol20",
    "close_vs_ma5",
    "close_vs_ma20",
    "close_vs_ma60",
    "rsi14",
    "macd_rel",
    "signal_rel",
]


def synthetic_panel():
    dates = pd.bdate_range(
        "2024-01-02", periods=90
    )

    rows = []

    for s in range(1, 6):
        for i, day in enumerate(dates):
            price = 100 + s * 10 + i

            row = {
                "symbol": f"{s:06d}",
                "trade_date": day,
                "open": price,
                "high": price + 1,
                "low": price - 1,
                "close": price,
                "volume": 1000,
                "fin_period": "202309",
                "fin_receipt": "SYNTHETIC",
                "fin_filed_on": "20231114",
                "fin_debt_to_equity_pct": 50.0,
                "fin_operating_margin_ytd_pct": 10.0,
                "fin_basic_eps": 100.0,
                "fin_annual_roe_pct": 8.0,
            }

            row.update({k: 1.0 for k in fred})
            rows.append(row)

    return pd.DataFrame(rows)


def run_build(frame):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "input.csv"
        output = root / "output"

        frame.to_csv(source, index=False)

        with contextlib.redirect_stdout(io.StringIO()):
            build(source, output)

        return pd.read_csv(
            output / "panel_features.csv",
            dtype={"symbol": str},
            parse_dates=["trade_date"],
        )


class TestTechnicalFeatures(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.panel = synthetic_panel()
        cls.result = run_build(cls.panel)

        cls.stock = cls.result.loc[
            cls.result.symbol == "000001"
        ].reset_index(drop=True)

    def test_daily_return(self):
        expected = 111 / 110 - 1

        self.assertAlmostEqual(
            self.stock.loc[1, "ret1"], expected
        )

    def test_moving_average_ratios(self):
        for k in (5, 20, 60):
            with self.subTest(window=k):
                expected = (
                    self.stock.close.iloc[k - 1]
                    / self.stock.close.iloc[:k].mean()
                    - 1
                )

                self.assertAlmostEqual(
                    self.stock.loc[
                        k - 1, f"close_vs_ma{k}"
                    ],
                    expected,
                )

    def test_volatility(self):
        prices = self.stock.close.iloc[:21].to_numpy()
        returns = prices[1:] / prices[:-1] - 1

        self.assertAlmostEqual(
            self.stock.loc[20, "vol20"],
            np.std(returns, ddof=1),
        )

    def test_rsi_rising_prices(self):
        self.assertAlmostEqual(
            self.stock.loc[14, "rsi14"], 100
        )

    def test_macd_normalization(self):
        prices = self.stock.close.to_numpy()

        def ema(values, span):
            alpha = 2 / (span + 1)
            result = [values[0]]

            for value in values[1:]:
                result.append(
                    alpha * value
                    + (1 - alpha) * result[-1]
                )

            return np.array(result)

        expected = (
            ema(prices, 12) - ema(prices, 26)
        ) / prices

        self.assertAlmostEqual(
            self.stock.loc[25, "macd_rel"],
            expected[25],
        )

    def test_indicator_warmup(self):
        for column, first in [
            ("ret1", 1),
            ("vol20", 20),
            ("rsi14", 14),
            ("macd_rel", 25),
            ("signal_rel", 33),
            ("close_vs_ma60", 59),
        ]:
            with self.subTest(column=column):
                self.assertTrue(
                    self.stock[column].iloc[:first]
                    .isna().all()
                )

                self.assertTrue(
                    pd.notna(
                        self.stock.loc[first, column]
                    )
                )

    def test_core_readiness(self):
        self.assertFalse(
            bool(self.stock.loc[58, "core_ready"])
        )

        self.assertTrue(
            bool(self.stock.loc[59, "core_ready"])
        )

    def test_future_price_invariance(self):
        changed = self.panel.copy()
        cutoff = self.stock.trade_date.iloc[70]

        mask = changed.trade_date >= cutoff

        columns = ["open", "high", "low", "close"]

        changed[columns] = changed[columns].astype(float)
        changed.loc[mask, columns] *= 1.10

        result = run_build(changed)

        before = self.result.loc[
            self.result.trade_date < cutoff, TECH
        ].reset_index(drop=True)

        after = result.loc[
            result.trade_date < cutoff, TECH
        ].reset_index(drop=True)

        pd.testing.assert_frame_equal(
            before, after
        )

    def test_symbol_isolation(self):
        changed = self.panel.copy()

        mask = changed.symbol == "000002"
        columns = ["open", "high", "low", "close"]

        changed.loc[mask, columns] *= 2

        result = run_build(changed)

        original = self.result.loc[
            self.result.symbol == "000001", TECH
        ].reset_index(drop=True)

        other = result.loc[
            result.symbol == "000001", TECH
        ].reset_index(drop=True)

        pd.testing.assert_frame_equal(
            original, other
        )

    def test_trading_halt_resets_features(self):
        changed = self.panel.copy()

        halt_day = self.stock.trade_date.iloc[65]

        mask = (
            (changed.symbol == "000001")
            & (changed.trade_date == halt_day)
        )

        changed.loc[mask, "volume"] = 0

        result = run_build(changed)

        stock = result.loc[
            result.symbol == "000001"
        ].reset_index(drop=True)

        self.assertFalse(
            bool(stock.loc[65, "active"])
        )

        self.assertTrue(
            bool(stock.loc[66, "resume"])
        )

        self.assertTrue(
            stock.loc[65:66, TECH].isna().all().all()
        )

        self.assertFalse(
            bool(stock.loc[66, "core_ready"])
        )


class TestPanelValidation(unittest.TestCase):

    def test_duplicate_observation_rejected(self):
        panel = synthetic_panel()

        invalid = pd.concat(
            [panel, panel.iloc[[0]]],
            ignore_index=True,
        )

        with self.assertRaises(AssertionError):
            run_build(invalid)

    def test_same_day_filing_rejected(self):
        panel = synthetic_panel()

        panel.loc[0, "fin_filed_on"] = (
            panel.loc[0, "trade_date"]
            .strftime("%Y%m%d")
        )

        with self.assertRaises(AssertionError):
            run_build(panel)

    def test_future_filing_rejected(self):
        panel = synthetic_panel()
        panel.loc[0, "fin_filed_on"] = "20250101"

        with self.assertRaises(AssertionError):
            run_build(panel)

    def test_invalid_ohlc_rejected(self):
        panel = synthetic_panel()
        panel.loc[0, "high"] = 1

        with self.assertRaises(AssertionError):
            run_build(panel)

    def test_inconsistent_macro_rejected(self):
        panel = synthetic_panel()
        panel.loc[0, "DGS2"] = 99

        with self.assertRaises(AssertionError):
            run_build(panel)


if __name__ == "__main__":
    unittest.main()
