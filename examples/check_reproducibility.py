"""Verify byte-level reproducibility in the same environment."""

import hashlib
import subprocess
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "synthetic_demo"

FILES = [
    "synthetic_panel.csv",
    "panel_features.csv",
    "validation_predictions.csv",
    "test_predictions.csv",
    "model_metrics.csv",
    "backtest_metrics.csv",
    "equity_curves.csv",
    "risk_metrics.csv",
    "price_review.csv",
    "quality_by_year.csv",
]


def snapshot():
    return {
        name: hashlib.sha256(
            (OUT / name).read_bytes()
        ).hexdigest()
        for name in FILES
    }


def run_pipeline():
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(ROOT / "examples" / "run_pipeline.py")
        ],
        cwd=ROOT,
        check=True
    )


def main():
    print("===== BASELINE RUN =====", flush=True)

    run_pipeline()
    baseline = snapshot()

    for attempt in range(1, 4):
        print(
            f"\n===== REPEAT {attempt}/3 =====",
            flush=True
        )

        run_pipeline()
        current = snapshot()

        for name in FILES:
            same = baseline[name] == current[name]

            print(
                name,
                "PASS" if same else "FAIL"
            )

        if baseline != current:
            raise RuntimeError(
                f"Reproducibility mismatch: run {attempt}"
            )

    print("\nFiles checked:", len(FILES))
    print("Repeated runs: 3")
    print("Hash comparisons:", len(FILES) * 3)

    print("\nFULL PIPELINE REPRODUCIBILITY PASS")


if __name__ == "__main__":
    main()
