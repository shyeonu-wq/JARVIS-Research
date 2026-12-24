"""Tests for model training and evaluation."""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from research_dataset import FEATURES

from research_models import (
    fit_models,
    predict_models,
    evaluate_predictions,
)


class TestResearchModels(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(42)

        d = pd.DataFrame(
            rng.normal(size=(240, len(FEATURES))),
            columns=FEATURES
        )

        d["symbol"] = "SYN01"
        d["trade_date"] = pd.bdate_range(
            "2020-01-01", periods=len(d)
        )

        d["entry_date"] = (
            d.trade_date + pd.offsets.BDay(1)
        )

        d["exit_date"] = (
            d.trade_date + pd.offsets.BDay(5)
        )

        d["target"] = (
            d[FEATURES[0]] > 0
        ).astype(int)

        d["forward_return"] = np.where(
            d.target == 1, 0.01, -0.01
        )

        cls.train = d.iloc[:155].copy()
        cls.test = d.iloc[160:].copy()

        cls.models, cls.prevalence = fit_models(
            cls.train
        )

        cls.pred = predict_models(
            cls.models,
            cls.prevalence,
            cls.test
        )

    def test_prediction_count(self):
        self.assertEqual(
            len(self.pred), len(self.test)
        )

    def test_probability_range(self):
        p = self.pred[[
            "always", "prevalence",
            "logit", "rf", "xgb", "avg"
        ]].to_numpy()

        self.assertTrue(np.isfinite(p).all())
        self.assertTrue(
            ((p >= 0) & (p <= 1)).all()
        )

    def test_always_up_baseline(self):
        self.assertTrue(
            self.pred.always.eq(1.0).all()
        )

    def test_training_prevalence(self):
        self.assertTrue(
            self.pred.prevalence.eq(
                self.train.target.mean()
            ).all()
        )

    def test_ensemble_mean(self):
        np.testing.assert_allclose(
            self.pred.avg,
            self.pred[[
                "logit", "rf", "xgb"
            ]].mean(axis=1)
        )

    def test_baseline_accuracy(self):
        metrics = evaluate_predictions(
            self.pred, "test"
        ).set_index("model")

        self.assertAlmostEqual(
            metrics.loc["always", "accuracy"],
            self.test.target.mean()
        )

    def test_constant_baseline_auc(self):
        metrics = evaluate_predictions(
            self.pred, "test"
        ).set_index("model")

        self.assertAlmostEqual(
            metrics.loc["always", "roc_auc"],
            0.5
        )

    def test_brier_score(self):
        metrics = evaluate_predictions(
            self.pred, "test"
        ).set_index("model")

        expected = (
            (self.pred.xgb - self.pred.target) ** 2
        ).mean()

        self.assertAlmostEqual(
            metrics.loc["xgb", "brier"],
            expected
        )

    def test_prediction_independent_of_labels(self):
        changed = self.test.copy()
        changed["target"] = 1 - changed["target"]

        other = predict_models(
            self.models,
            self.prevalence,
            changed
        )

        cols = ["logit", "rf", "xgb", "avg"]

        pd.testing.assert_frame_equal(
            self.pred[cols],
            other[cols]
        )


if __name__ == "__main__":
    unittest.main()
