"""Run synthetic portfolio simulations."""

import sys
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd

from backtest_input import prepare_backtest, MODELS
from tools.phase3_9 import risk


COSTS = [0, 10, 30, 50]


def main():
    out = ROOT / "results" / "synthetic_demo"

    panel = pd.read_csv(
        out / "panel_features.csv"
    )

    predictions = pd.read_csv(
        out / "test_predictions.csv"
    )

    data = prepare_backtest(panel, predictions)

    dates, symbols, signals, prices = data

    print("===== BACKTEST INPUT =====")
    print("Trading days:", len(dates))
    print("Symbols:", len(symbols))
    print("Signals:", sum(map(len, signals.values())))
    print("Initial capital:", risk.CAP)

    summaries = []
    curves = []
    risk_rows = []

    for bp in COSTS:
        for model in MODELS:
            summary, curve = risk.simulate(
                data, model, bp
            )

            summaries.append(summary)
            curves.extend(curve)

            path = [
                (row[3], row[6])
                for row in curve
            ]

            metrics, pair = risk.stats(path)

            if not math.isclose(
                summary[5], metrics[4],
                rel_tol=1e-9,
                abs_tol=1e-10
            ):
                raise ValueError("MDD inconsistency")

            if curve[-1][5] != 0:
                raise ValueError("Unclosed positions")

            risk_rows.append(
                [model, bp] + metrics
            )

    summary_df = pd.DataFrame(
        summaries,
        columns=[
            "model", "cost_bp", "trades",
            "final_nav", "net_return",
            "max_drawdown", "total_cost"
        ]
    )

    curve_df = pd.DataFrame(
        curves,
        columns=[
            "model", "cost_bp", "trade_date",
            "nav", "drawdown", "positions",
            "stock_value"
        ]
    )

    risk_df = pd.DataFrame(
        risk_rows,
        columns=[
            "model", "cost_bp", "mean_exposure",
            "net_return", "annual_volatility",
            "sharpe", "max_drawdown",
            "stress_return"
        ]
    )

    summary_df.to_csv(
        out / "backtest_metrics.csv", index=False
    )

    curve_df.to_csv(
        out / "equity_curves.csv", index=False
    )

    risk_df.to_csv(
        out / "risk_metrics.csv", index=False
    )

    print("\n===== NET RETURN BY COST =====")

    print(
        summary_df.pivot(
            index="model",
            columns="cost_bp",
            values="net_return"
        ).to_string(
            float_format=lambda x: f"{x:.4%}"
        )
    )

    print("\n===== RISK METRICS: 30 BP =====")

    print(
        risk_df.loc[
            risk_df.cost_bp == 30
        ].to_string(
            index=False,
            float_format=lambda x: f"{x:.6f}"
        )
    )

    print("\n===== TRADES: 30 BP =====")

    print(
        summary_df.loc[
            summary_df.cost_bp == 30,
            ["model", "trades", "total_cost"]
        ].to_string(index=False)
    )

    print("\nSimulations:", len(summary_df))
    print("Equity curve rows:", len(curve_df))

    print("\nSYNTHETIC BACKTEST PIPELINE PASS")


if __name__ == "__main__":
    main()
