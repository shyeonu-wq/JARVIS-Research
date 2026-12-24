"""Tests for synthetic market generation."""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from synthetic_market import generate_market


class TestSyntheticMarket(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.data = generate_market()

    def test_expected_shape(self):
        self.assertEqual(len(self.data), 5000)
        self.assertEqual(
            self.data["symbol"].nunique(), 5
        )

    def test_unique_observations(self):
        self.assertFalse(
            self.data.duplicated(
                ["symbol", "trade_date"]
            ).any()
        )

    def test_reproducibility(self):
        pd.testing.assert_frame_equal(
            self.data,
            generate_market(seed=42)
        )

    def test_different_seed(self):
        self.assertFalse(
            self.data.equals(
                generate_market(seed=43)
            )
        )

    def test_valid_ohlc(self):
        d = self.data

        self.assertTrue(
            (d["low"] > 0).all()
        )

        self.assertTrue(
            (d["high"] >= d[
                ["open", "close"]
            ].max(axis=1)).all()
        )

        self.assertTrue(
            (d["low"] <= d[
                ["open", "close"]
            ].min(axis=1)).all()
        )

    def test_positive_volume(self):
        self.assertTrue(
            (self.data["volume"] > 0).all()
        )

    def test_complete_panel(self):
        counts = self.data.groupby(
            "trade_date"
        )["symbol"].nunique()

        self.assertTrue(counts.eq(5).all())

    def test_no_missing_values(self):
        self.assertFalse(
            self.data.isna().any().any()
        )

    def test_invalid_period(self):
        with self.assertRaises(ValueError):
            generate_market(n_days=10)


if __name__ == "__main__":
    unittest.main()
