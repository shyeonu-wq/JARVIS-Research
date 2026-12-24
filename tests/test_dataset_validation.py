"""Input validation tests for research datasets."""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from research_dataset import build_dataset, FEATURES


class TestDatasetValidation(unittest.TestCase):

    def setUp(self):
        dates = pd.bdate_range(
            "2024-01-01", periods=100
        )

        self.panel = pd.DataFrame([
            {
                "symbol": symbol,
                "trade_date": day,
                "open": 100.0,
                "close": 101.0,
                "core_ready": True,
                **{f: 1.0 for f in FEATURES}
            }
            for symbol in ["A", "B"]
            for day in dates
        ])

    def test_incomplete_calendar_rejected(self):
        panel = self.panel.drop(index=10)

        with self.assertRaises(ValueError):
            build_dataset(panel)

    def test_zero_price_rejected(self):
        self.panel.loc[10, "open"] = 0

        with self.assertRaises(ValueError):
            build_dataset(self.panel)

    def test_negative_price_rejected(self):
        self.panel.loc[10, "close"] = -1

        with self.assertRaises(ValueError):
            build_dataset(self.panel)

    def test_nonfinite_price_rejected(self):
        self.panel.loc[10, "close"] = np.inf

        with self.assertRaises(ValueError):
            build_dataset(self.panel)


if __name__ == "__main__":
    unittest.main()
