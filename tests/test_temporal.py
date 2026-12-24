"""Temporal alignment tests using synthetic observations."""

import sys
import unittest
from copy import deepcopy
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from financial_timing import align as align_financial
from fred_timing import align as align_fred


def filing(receipt, period, filed_on, prior=""):
    return {
        "symbol": "000001",
        "period": period,
        "receipt": receipt,
        "filed_on": filed_on,
        "prior_receipt": prior,
    }


class TestFinancialTiming(unittest.TestCase):

    def setUp(self):
        self.days = {
            "000001": [
                "20240510",
                "20240513",
                "20240514",
                "20240515",
                "20240516",
            ]
        }

    def test_same_day_exclusion(self):
        rows = [
            filing("A", "202403", "20240513")
        ]

        result = align_financial(self.days, rows)

        self.assertEqual(
            [r["receipt"] for r in result],
            ["", "", "A", "A", "A"]
        )

    def test_correction_effective_next_day(self):
        rows = [
            filing("A", "202403", "20240510"),
            filing("B", "202403", "20240514"),
        ]

        result = align_financial(self.days, rows)

        self.assertEqual(
            [r["receipt"] for r in result],
            ["", "A", "A", "B", "B"]
        )

    def test_old_period_does_not_replace_latest(self):
        rows = [
            filing("A", "202403", "20240510"),
            filing("B", "202312", "20240514"),
        ]

        result = align_financial(self.days, rows)

        self.assertEqual(result[-1]["receipt"], "A")

    def test_future_filing_invariance(self):
        rows = [
            filing("A", "202403", "20240510")
        ]

        original = align_financial(
            self.days, deepcopy(rows)
        )

        rows.append(
            filing("B", "202403", "20240520")
        )

        changed = align_financial(
            self.days, deepcopy(rows)
        )

        self.assertEqual(original, changed)

    def test_duplicate_receipt_rejected(self):
        rows = [
            filing("A", "202403", "20240510"),
            filing("A", "202403", "20240513"),
        ]

        with self.assertRaises(ValueError):
            align_financial(self.days, rows)

    def test_future_prior_filing_rejected(self):
        rows = [
            filing("A", "202303", "20240520"),
            filing("B", "202403", "20240513", "A"),
        ]

        with self.assertRaises(ValueError):
            align_financial(self.days, rows)


class TestFredTiming(unittest.TestCase):

    def test_two_calendar_day_cutoff(self):
        rows = [
            ("2024-05-10", "2024-05-13",
             "9999-12-31", "4.25")
        ]

        days = [
            date(2024, 5, 14),
            date(2024, 5, 15),
        ]

        result, _ = align_fred(rows, days)

        self.assertIsNone(result[0][5])
        self.assertEqual(result[1][5], "4.25")

    def test_revision_not_used_early(self):
        rows = [
            ("2024-05-10", "2024-05-10",
             "2024-05-14", "4.25"),
            ("2024-05-10", "2024-05-15",
             "9999-12-31", "4.50"),
        ]

        days = [
            date(2024, 5, 16),
            date(2024, 5, 17),
        ]

        result, _ = align_fred(rows, days)

        self.assertEqual(result[0][5], "4.25")
        self.assertEqual(result[1][5], "4.50")

    def test_future_observation_invariance(self):
        rows = [
            ("2024-05-10", "2024-05-10",
             "9999-12-31", "4.25")
        ]

        days = [date(2024, 5, 15)]

        original, _ = align_fred(rows, days)

        rows.append(
            ("2024-05-20", "2024-05-20",
             "9999-12-31", "5.00")
        )

        changed, _ = align_fred(rows, days)

        self.assertEqual(original, changed)

    def test_missing_value_not_selected(self):
        rows = [
            ("2024-05-10", "2024-05-10",
             "9999-12-31", ".")
        ]

        result, _ = align_fred(
            rows, [date(2024, 5, 15)]
        )

        self.assertIsNone(result[0][5])

    def test_invalid_vintage_rejected(self):
        rows = [
            ("2024-05-10", "2024-05-15",
             "2024-05-12", "4.25")
        ]

        with self.assertRaises(ValueError):
            align_fred(rows, [date(2024, 5, 20)])

    def test_overlapping_vintage_rejected(self):
        rows = [
            ("2024-05-10", "2024-05-10",
             "2024-05-20", "4.25"),
            ("2024-05-10", "2024-05-15",
             "9999-12-31", "4.50"),
        ]

        with self.assertRaises(ValueError):
            align_fred(rows, [date(2024, 5, 25)])


if __name__ == "__main__":
    unittest.main()
