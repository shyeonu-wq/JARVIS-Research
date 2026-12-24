"""Tests for forward labels and temporal splitting."""

import sys
import unittest
from pathlib import Path

import pandas as pd
import numpy as np

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from research_dataset import (
    FEATURES,
    build_dataset,
    chronological_split,
)


class TestResearchDataset(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        dates = pd.bdate_range(
            "2020-01-01", periods=100
        )

        cls.panel = pd.DataFrame({
            "symbol": "SYN01",
            "trade_date": dates,
            "open": np.arange(100, 200),
            "close": np.arange(101, 201),
            "core_ready": True,
        })

        for feature in FEATURES:
            cls.panel[feature] = 1.0

        cls.dataset = build_dataset(cls.panel)

    def test_forward_return(self):
        first = self.dataset.iloc[0]

        self.assertAlmostEqual(
            first.forward_return,
            106 / 101 - 1
        )

    def test_entry_timing(self):
        self.assertEqual(
            self.dataset.iloc[0].entry_date,
            self.panel.iloc[1].trade_date
        )

    def test_exit_timing(self):
        self.assertEqual(
            self.dataset.iloc[0].exit_date,
            self.panel.iloc[5].trade_date
        )

    def test_unresolved_labels_excluded(self):
        self.assertEqual(len(self.dataset), 95)

    def test_target_direction(self):
        self.assertTrue(
            self.dataset.target.eq(1).all()
        )

    def test_split_boundaries(self):
        train, valid, test = chronological_split(
            self.dataset,
            self.panel.trade_date
        )

        self.assertEqual(len(train), 55)
        self.assertEqual(len(valid), 15)
        self.assertEqual(len(test), 15)

        self.assertLess(
            train.exit_date.max(),
            valid.trade_date.min()
        )

        self.assertLess(
            valid.exit_date.max(),
            test.trade_date.min()
        )

    def test_no_target_in_features(self):
        forbidden = {
            "target",
            "forward_return",
            "entry_price",
            "exit_price",
            "entry_date",
            "exit_date",
        }

        self.assertFalse(
            forbidden.intersection(FEATURES)
        )

    def test_future_price_invariance(self):
        changed = self.panel.copy()

        changed.loc[80:, "close"] *= 2

        other = build_dataset(changed)

        pd.testing.assert_frame_equal(
            self.dataset.iloc[:75],
            other.iloc[:75]
        )


if __name__ == "__main__":
    unittest.main()
