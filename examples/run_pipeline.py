"""Run the complete synthetic research pipeline."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STAGES = [
    "run_features.py",
    "run_models.py",
    "run_backtest.py",
]


def main():
    for stage in STAGES:
        print(f"\n===== RUNNING {stage} =====",
              flush=True)

        subprocess.run(
            [
                sys.executable,
                "-B",
                str(ROOT / "examples" / stage)
            ],
            cwd=ROOT,
            check=True
        )

    print("\nFULL RESEARCH PIPELINE PASS")


if __name__ == "__main__":
    main()
