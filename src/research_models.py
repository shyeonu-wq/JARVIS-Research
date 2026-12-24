"""Fixed-parameter classification models."""

import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import (
    accuracy_score,
    roc_auc_score,
    brier_score_loss,
)
from xgboost import XGBClassifier

from research_dataset import FEATURES


def fit_models(train):
    models = {
        "logit": make_pipeline(
            StandardScaler(),
            LogisticRegression(
                alpha=1.0,
                max_iter=2000,
                random_state=42
            )
        ),
        "rf": RandomForestClassifier(
            n_estimators=200,
            max_depth=5,
            min_samples_leaf=40,
            max_features="sqrt",
            random_state=42,
            n_jobs=1
        ),
        "xgb": XGBClassifier(
            n_estimators=100,
            max_depth=3,
            learning_rate=0.04,
            min_child_weight=20,
            random_state=42,
            n_jobs=2,
            tree_method="hist"
        ),
    }

    X = train[FEATURES]
    y = train["target"]

    if y.nunique() != 2:
        raise ValueError("Both classes required")

    for model in models.values():
        model.fit(X, y)

    return models, float(y.mean())


def predict_models(models, prevalence, data):
    X = data[FEATURES]

    result = data[[
        "symbol",
        "trade_date",
        "entry_date",
        "exit_date",
        "target",
        "forward_return",
    ]].copy()

    result["always"] = 1.0
    result["prevalence"] = prevalence

    for name, model in models.items():
        result[name] = model.predict_proba(X)[:, 1]

    result["avg"] = result[
        ["logit", "rf", "xgb"]
    ].mean(axis=1)

    cols = [
        "always", "prevalence",
        "logit", "rf", "xgb", "avg"
    ]

    values = result[cols].to_numpy()

    if not np.isfinite(values).all():
        raise ValueError("Non-finite probabilities")

    if not ((values >= 0) & (values <= 1)).all():
        raise ValueError("Invalid probabilities")

    return result


def evaluate_predictions(predictions, split):
    y = predictions["target"]
    rows = []

    for name in [
        "always", "prevalence",
        "logit", "rf", "xgb", "avg"
    ]:
        p = predictions[name]

        rows.append({
            "split": split,
            "model": name,
            "observations": len(y),
            "accuracy": accuracy_score(
                y, p >= 0.5
            ),
            "roc_auc": (
                roc_auc_score(y, p)
                if y.nunique() == 2
                else np.nan
            ),
            "brier": brier_score_loss(y, p),
        })

    return pd.DataFrame(rows)
