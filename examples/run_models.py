"""Run fixed-model synthetic classification experiments."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd

from research_dataset import (
    build_dataset,
    chronological_split,
    FEATURES,
)

from research_models import (
    fit_models,
    predict_models,
    evaluate_predictions,
)


def main():
    out = ROOT / "results" / "synthetic_demo"

    panel = pd.read_csv(
        out / "panel_features.csv"
    )

    dataset = build_dataset(panel)

    train, valid, test = chronological_split(
        dataset, panel.trade_date
    )

    print("===== MODEL TRAINING =====")
    print("Features:", len(FEATURES))
    print("Train rows:", len(train))

    models, prevalence = fit_models(train)

    print("Train prevalence:", prevalence)

    reports = []

    for name, data in [
        ("validation", valid),
        ("test", test)
    ]:
        predictions = predict_models(
            models, prevalence, data
        )

        metrics = evaluate_predictions(
            predictions, name
        )

        predictions.to_csv(
            out / f"{name}_predictions.csv",
            index=False
        )

        reports.append(metrics)

        print("\n=====", name.upper(), "=====")

        print(metrics.to_string(
            index=False,
            float_format=lambda x: f"{x:.6f}"
        ))

    pd.concat(
        reports, ignore_index=True
    ).to_csv(
        out / "model_metrics.csv",
        index=False
    )

    print("\nSYNTHETIC MODEL PIPELINE PASS")


if __name__ == "__main__":
    main()
