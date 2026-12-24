"""Unit tests for financial data processing."""

import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from financial_v2 import number, pct, extract


class TestNumberParsing(unittest.TestCase):

    def test_comma_separated_number(self):
        self.assertEqual(
            number("1,234,567"),
            Decimal("1234567")
        )

    def test_accounting_negative(self):
        self.assertEqual(
            number("(1,234)"),
            Decimal("-1234")
        )

    def test_whitespace(self):
        self.assertEqual(
            number(" 100 "),
            Decimal("100")
        )

    def test_invalid_values(self):
        for value in ["", "-", "N/A", None]:
            with self.subTest(value=value):
                self.assertIsNone(number(value))

    def test_nonfinite_values(self):
        for value in ["NaN", "Infinity", "-Infinity"]:
            with self.subTest(value=value):
                self.assertIsNone(number(value))


class TestFinancialRatios(unittest.TestCase):

    def test_debt_to_equity(self):
        self.assertEqual(
            pct(Decimal("200"), Decimal("400")),
            Decimal("50.0000")
        )

    def test_negative_operating_margin(self):
        self.assertEqual(
            pct(Decimal("-20"), Decimal("100")),
            Decimal("-20.0000")
        )

    def test_rounding(self):
        self.assertEqual(
            pct(Decimal("1"), Decimal("3")),
            Decimal("33.3333")
        )

    def test_invalid_denominator(self):
        for denominator in [
            Decimal("0"), Decimal("-1"), None
        ]:
            with self.subTest(denominator=denominator):
                self.assertIsNone(
                    pct(Decimal("100"), denominator)
                )

    def test_missing_numerator(self):
        self.assertIsNone(
            pct(None, Decimal("100"))
        )


def account(code, amount, section="BS", **extra):
    return {
        "sj_div": section,
        "account_id": code,
        "currency": "KRW",
        "thstrm_amount": str(amount),
        **extra,
    }


class TestFinancialExtraction(unittest.TestCase):

    def test_balanced_statement(self):
        rows = [
            account("ifrs-full_Assets", 1000),
            account("ifrs-full_Liabilities", 400),
            account("ifrs-full_Equity", 600),
        ]

        values, issues = extract(rows, "12")

        self.assertEqual(
            values["equity"], Decimal("600")
        )
        self.assertNotIn("balance_mismatch", issues)

    def test_balance_mismatch(self):
        rows = [
            account("ifrs-full_Assets", 1000),
            account("ifrs-full_Liabilities", 400),
            account("ifrs-full_Equity", 500),
        ]

        values, issues = extract(rows, "12")

        self.assertIsNone(values["equity"])
        self.assertIn("balance_mismatch", issues)

    def test_conflicting_account_values(self):
        rows = [
            account("ifrs-full_Assets", 1000),
            account("ifrs-full_Assets", 2000),
        ]

        values, issues = extract(rows, "12")

        self.assertIsNone(values["assets"])
        self.assertIn("assets_conflict", issues)

    def test_duplicate_identical_values(self):
        rows = [
            account("ifrs-full_Assets", 1000),
            account("ifrs-full_Assets", 1000),
        ]

        values, issues = extract(rows, "12")

        self.assertEqual(
            values["assets"], Decimal("1000")
        )
        self.assertNotIn("assets_conflict", issues)

    def test_non_krw_currency(self):
        rows = [
            account(
                "ifrs-full_Assets", 1000,
                currency="USD"
            ),
        ]

        values, issues = extract(rows, "12")

        self.assertIsNone(values["assets"])
        self.assertIn("assets_currency", issues)

    def test_interim_ytd_amount(self):
        rows = [
            account(
                "ifrs-full_Revenue", 100,
                section="IS",
                thstrm_add_amount="250"
            ),
        ]

        values, _ = extract(rows, "06")

        self.assertEqual(
            values["revenue"], Decimal("250")
        )

    def test_first_quarter_fallback(self):
        rows = [
            account(
                "ifrs-full_Revenue", 100,
                section="IS"
            ),
        ]

        values, _ = extract(rows, "03")

        self.assertEqual(
            values["revenue"], Decimal("100")
        )


if __name__ == "__main__":
    unittest.main()
