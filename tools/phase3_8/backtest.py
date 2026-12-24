"""Backtest interface using the shared simulation engine."""

from tools.phase3_9.risk import (
    CAP,
    MODELS,
    simulate as simulate_engine,
)


def simulate(data, m, bp):
    summary, curve = simulate_engine(data, m, bp)

    return summary, [row[:6] for row in curve]
