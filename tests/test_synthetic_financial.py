"""Financial statement and YTD regression tests."""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from synthetic_financial import generate_financial
from synthetic_panel import generate_panel


class TestSyntheticFinancial(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dates = pd.bdate_range(
            "2020-01-01", periods=1000
        )

        cls.symbols = [
            f"SYN{i:02d}" for i in range(1, 6)
        ]

        cls.fin = generate_financial(
            cls.symbols, cls.dates, seed=43
        )

        cls.panel = generate_panel()

    def test_balance_sheet_identity(self):
        self.assertTrue(
            (
                self.fin.assets
                == self.fin.liabilities + self.fin.equity
            ).all()
        )

    def test_positive_revenue(self):
        self.assertTrue(
            (self.fin.revenue > 0).all()
        )

    def test_quarterly_margin(self):
        expected = (
            100 * self.fin.operating_profit
            / self.fin.revenue
        )

        np.testing.assert_allclose(
            self.fin.operating_margin_pct,
            expected,
            rtol=0,
            atol=0.000051
        )

    def test_ytd_revenue(self):
        for _, group in self.fin.groupby([
            self.fin.symbol,
            self.fin.period.str[:4]
        ]):
            np.testing.assert_array_equal(
                group.revenue_ytd,
                group.revenue.cumsum()
            )

    def test_ytd_operating_profit(self):
        for _, group in self.fin.groupby([
            self.fin.symbol,
            self.fin.period.str[:4]
        ]):
            np.testing.assert_array_equal(
                group.operating_profit_ytd,
                group.operating_profit.cumsum()
            )

    def test_ytd_margin(self):
        expected = (
            100 * self.fin.operating_profit_ytd
            / self.fin.revenue_ytd
        )

        np.testing.assert_allclose(
            self.fin.operating_margin_ytd_pct,
            expected,
            rtol=0,
            atol=0.000051
        )

    def test_year_reset(self):
        q1 = self.fin.loc[
            self.fin.period.str.endswith("03")
        ]

        self.assertTrue(
            (q1.revenue == q1.revenue_ytd).all()
        )

        self.assertTrue(
            (
                q1.operating_profit
                == q1.operating_profit_ytd
            ).all()
        )

        np.testing.assert_array_equal(
            q1.operating_margin_pct,
            q1.operating_margin_ytd_pct
        )

    def test_midyear_start_has_full_history(self):
        dates = pd.bdate_range(
            "2022-08-01", periods=100
        )

        fin = generate_financial(["A"], dates)

        self.assertEqual(
            fin.period.min(), "202103"
        )

    def test_panel_ytd_mapping(self):
        lookup = self.fin.set_index(
            ["symbol", "receipt"]
        )["operating_margin_ytd_pct"]

        selected = self.panel.loc[
            self.panel.fin_receipt.notna()
            & self.panel.fin_receipt.ne("")
        ]

        self.assertFalse(selected.empty)

        expected = [
            lookup.loc[(row.symbol, row.fin_receipt)]
            for row in selected.itertuples()
        ]

        np.testing.assert_array_equal(
            selected.fin_operating_margin_ytd_pct,
            expected
        )

    def test_filing_time(self):
        filed = pd.to_datetime(
            self.panel.fin_filed_on,
            format="%Y%m%d"
        )

        self.assertTrue(
            (
                filed.isna()
                | (filed < self.panel.trade_date)
            ).all()
        )


if __name__ == "__main__":
    unittest.main()
