"""Generate figures from synthetic research outputs."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results" / "synthetic_demo"
OUT = ROOT / "assets"

MODELS = ["always", "logit", "rf", "xgb", "avg"]

LABELS = {
    "always": "Always-up",
    "prevalence": "Prevalence",
    "logit": "Logistic",
    "rf": "Random Forest",
    "xgb": "XGBoost",
    "avg": "Ensemble",
}

COLORS = {
    "always": "#94A3B8",
    "prevalence": "#CBD5E1",
    "logit": "#64748B",
    "rf": "#2563EB",
    "xgb": "#0F766E",
    "avg": "#7C3AED",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#CBD5E1",
    "axes.labelcolor": "#334155",
    "xtick.color": "#475569",
    "ytick.color": "#475569",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "grid.color": "#E2E8F0",
    "grid.linewidth": 0.7,
    "legend.frameon": False,
})


def save(fig, filename, title, subtitle):
    fig.suptitle(
        title,
        x=0.08,
        y=0.97,
        ha="left",
        fontsize=18,
        fontweight="bold",
        color="#0F172A"
    )

    fig.text(
        0.08, 0.91, subtitle,
        fontsize=10,
        color="#64748B"
    )

    fig.text(
        0.08, 0.025,
        "JARVIS Research | Synthetic data only",
        fontsize=8,
        color="#64748B"
    )

    fig.tight_layout(
        rect=[0.04, 0.06, 0.98, 0.90]
    )

    fig.savefig(
        OUT / filename,
        dpi=220,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print(filename, "PASS")


def model_comparison(metrics):
    models = [
        "always", "prevalence",
        "logit", "rf", "xgb", "avg"
    ]

    fig, axes = plt.subplots(
        1, 3, figsize=(14, 5.6)
    )

    x = np.arange(len(models))

    for ax, key, title in zip(
        axes,
        ["accuracy", "roc_auc", "brier"],
        ["Accuracy", "ROC-AUC", "Brier Score (lower is better)"]
    ):
        for offset, split, color in [
            (-0.18, "validation", "#94A3B8"),
            (0.18, "test", "#2563EB")
        ]:
            values = (
                metrics.loc[metrics.split == split]
                .set_index("model")
                .loc[models, key]
            )

            ax.bar(
                x + offset,
                values,
                width=0.34,
                color=color,
                label=split.title()
            )

        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(
            [LABELS[m] for m in models],
            rotation=40,
            ha="right"
        )

        ax.set_ylim(0, 1)
        ax.grid(axis="y")
        ax.set_axisbelow(True)

        if key == "roc_auc":
            ax.axhline(
                0.5,
                color="#64748B",
                linestyle="--",
                linewidth=0.9
            )

    axes[0].legend(loc="upper right")

    save(
        fig,
        "model_comparison.png",
        "Predictive Model Evaluation",
        "Chronological validation and test splits"
    )


def cost_sensitivity(backtest):
    fig, ax = plt.subplots(figsize=(10, 5.8))

    for model in MODELS:
        d = backtest.loc[
            backtest.model == model
        ].sort_values("cost_bp")

        ax.plot(
            d.cost_bp,
            d.net_return * 100,
            marker="o",
            linewidth=2,
            color=COLORS[model],
            label=LABELS[model]
        )

    ax.axhline(
        0, color="#64748B",
        linestyle="--", linewidth=1
    )

    ax.set_xlabel("Round-trip transaction cost (bp)")
    ax.set_ylabel("Cumulative net return (%)")
    ax.set_xticks([0, 10, 30, 50])
    ax.grid()
    ax.legend(ncol=2)

    save(
        fig,
        "cost_sensitivity.png",
        "Transaction Cost Sensitivity",
        "Five strategies across four cost scenarios"
    )


def equity_curves(curves):
    fig, ax = plt.subplots(figsize=(11, 5.8))

    for model in MODELS:
        d = curves.loc[
            (curves.model == model)
            & (curves.cost_bp == 30)
        ].sort_values("trade_date")

        ax.plot(
            pd.to_datetime(d.trade_date),
            d.nav / 1_000_000,
            linewidth=1.7,
            color=COLORS[model],
            label=LABELS[model]
        )

    ax.axhline(
        100,
        color="#64748B",
        linestyle="--",
        linewidth=1
    )

    ax.set_ylabel("Portfolio value (million KRW)")
    ax.xaxis.set_major_formatter(
        mdates.DateFormatter("%Y-%m")
    )

    ax.grid()
    ax.legend(ncol=2)

    save(
        fig,
        "equity_curves.png",
        "Portfolio Equity Curves",
        "Initial capital: KRW 100 million | Cost: 30 bp"
    )


def risk_comparison(risk):
    d = (
        risk.loc[risk.cost_bp == 30]
        .set_index("model")
        .loc[MODELS]
    )

    fig, axes = plt.subplots(
        1, 3, figsize=(13, 5.6)
    )

    specs = [
        (
            -d.max_drawdown * 100,
            "Drawdown Magnitude (%)"
        ),
        (
            d.annual_volatility * 100,
            "Annualized Volatility (%)"
        ),
        (
            d.sharpe,
            "Sharpe Ratio"
        )
    ]

    for ax, (values, title) in zip(axes, specs):
        ax.bar(
            range(len(MODELS)),
            values,
            color=[COLORS[m] for m in MODELS]
        )

        ax.set_title(title)

        ax.set_xticks(range(len(MODELS)))
        ax.set_xticklabels(
            [LABELS[m] for m in MODELS],
            rotation=40,
            ha="right"
        )

        ax.axhline(
            0, color="#64748B", linewidth=0.8
        )

        ax.grid(axis="y")
        ax.set_axisbelow(True)

    save(
        fig,
        "risk_comparison.png",
        "Portfolio Risk Comparison",
        "Risk metrics under 30 bp transaction costs"
    )


def capital_exposure(risk):
    d = (
        risk.loc[risk.cost_bp == 30]
        .set_index("model")
        .loc[MODELS]
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))

    bars = ax.barh(
        [LABELS[m] for m in MODELS],
        d.mean_exposure * 100,
        color=[COLORS[m] for m in MODELS]
    )

    ax.bar_label(
        bars, fmt="%.2f%%", padding=5
    )

    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.set_xlabel("Mean invested capital (%)")
    ax.grid(axis="x")
    ax.set_axisbelow(True)

    save(
        fig,
        "capital_exposure.png",
        "Capital Exposure by Strategy",
        "Average stock value relative to NAV | Cost: 30 bp"
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    metrics = pd.read_csv(DATA / "model_metrics.csv")
    backtest = pd.read_csv(DATA / "backtest_metrics.csv")
    curves = pd.read_csv(DATA / "equity_curves.csv")
    risk = pd.read_csv(DATA / "risk_metrics.csv")

    model_comparison(metrics)
    cost_sensitivity(backtest)
    equity_curves(curves)
    risk_comparison(risk)
    capital_exposure(risk)

    print("\nALL RESULT FIGURES PASS")


if __name__ == "__main__":
    main()
