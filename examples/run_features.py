"""Run synthetic panel and feature engineering."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd

from synthetic_panel import generate_panel
from panel_quality import build


def main():
    out = ROOT / "results" / "synthetic_demo"
    out.mkdir(parents=True, exist_ok=True)

    panel = generate_panel()

    path = out / "synthetic_panel.csv"

    panel.to_csv(path, index=False)

    print("===== SYNTHETIC PANEL =====")
    print("Shape:", panel.shape)
    print("Symbols:", panel.symbol.nunique())
    print("Trading days:", panel.trade_date.nunique())

    build(path, out)

    features = pd.read_csv(
        out / "panel_features.csv"
    )

    print("\n===== FEATURE SUMMARY =====")
    print("Shape:", features.shape)
    print("Core ready:", features.core_ready.sum())

    print(
        "Core readiness:",
        f"{features.core_ready.mean():.2%}"
    )

    print("\nSYNTHETIC FEATURE PIPELINE PASS")
    print("Output:", out)


if __name__ == "__main__":
    main()
