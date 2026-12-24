"""End-to-end synthetic research integration tests."""

import sys
import unittest
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from synthetic_panel import generate_panel
from panel_quality import build, fred
from research_dataset import (
    build_dataset,
    chronological_split,
)
from research_models import (
    fit_models,
    predict_models,
    evaluate_predictions,
)
from backtest_input import prepare_backtest
from tools.phase3_9 import risk


class TestIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.panel = generate_panel()

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            path = out / "panel.csv"

            cls.panel.to_csv(path, index=False)

            build(path, out)

            cls.features = pd.read_csv(
                out / "panel_features.csv"
            )

        cls.dataset = build_dataset(cls.features)

        cls.train, cls.valid, cls.test = (
            chronological_split(
                cls.dataset,
                cls.features.trade_date
            )
        )

        models, prevalence = fit_models(cls.train)

        cls.pred = predict_models(
            models, prevalence, cls.test
        )

        cls.data = prepare_backtest(
            cls.features, cls.pred
        )

    def test_panel_shape(self):
        self.assertEqual(len(self.panel), 5000)
        self.assertEqual(
            self.panel.symbol.nunique(), 5
        )

    def test_financial_point_in_time(self):
        filed = pd.to_datetime(
            self.panel.fin_filed_on,
            format="%Y%m%d"
        )

        self.assertTrue(
            (filed.isna()
             | (filed < self.panel.trade_date)).all()
        )

    def test_macro_consistency(self):
        counts = self.panel.groupby(
            "trade_date"
        )[fred].nunique(dropna=False)

        self.assertTrue(
            counts.eq(1).all().all()
        )

    def test_core_readiness(self):
        self.assertEqual(
            self.features.core_ready.sum(), 4705
        )

    def test_dataset_counts(self):
        self.assertEqual(len(self.train), 2680)
        self.assertEqual(len(self.valid), 975)
        self.assertEqual(len(self.test), 975)

    def test_temporal_separation(self):
        self.assertLess(
            self.train.exit_date.max(),
            self.valid.trade_date.min()
        )

        self.assertLess(
            self.valid.exit_date.max(),
            self.test.trade_date.min()
        )

    def test_model_metrics(self):
        metrics = evaluate_predictions(
            self.pred, "test"
        )

        self.assertEqual(len(metrics), 6)

        self.assertTrue(
            np.isfinite(
                metrics[
                    ["accuracy", "roc_auc", "brier"]
                ].to_numpy()
            ).all()
        )

    def test_backtest_dimensions(self):
        dates, symbols, signals, prices = self.data

        self.assertEqual(len(dates), 200)
        self.assertEqual(len(symbols), 5)
        self.assertEqual(len(prices), 1000)

        self.assertEqual(
            sum(map(len, signals.values())), 975
        )

    def test_all_strategies_close_positions(self):
        for model in [
            "always", "logit", "rf", "xgb", "avg"
        ]:
            for bp in [0, 10, 30, 50]:
                with self.subTest(model=model, bp=bp):
                    result, curve = risk.simulate(
                        self.data, model, bp
                    )

                    self.assertEqual(len(curve), 200)
                    self.assertEqual(curve[-1][5], 0)

                    self.assertTrue(
                        all(r[3] > 0 for r in curve)
                    )

                    self.assertAlmostEqual(
                        result[3], curve[-1][3]
                    )

    def test_risk_metric_consistency(self):
        result, curve = risk.simulate(
            self.data, "xgb", 30
        )

        metrics, _ = risk.stats([
            (r[3], r[6]) for r in curve
        ])

        self.assertAlmostEqual(
            result[4], metrics[1]
        )

        self.assertAlmostEqual(
            result[5], metrics[4]
        )

        self.assertTrue(0 <= metrics[0] <= 1)


if __name__ == "__main__":
    unittest.main()
