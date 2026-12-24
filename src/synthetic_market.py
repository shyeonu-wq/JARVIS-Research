"""Reproducible synthetic equity market generator.

All observations are artificial.
No external financial data or API is used.
"""

import numpy as np
import pandas as pd


def generate_market(n_days=1000, seed=42):
    if n_days < 100:
        raise ValueError("At least 100 days required")

    rng = np.random.default_rng(seed)

    dates = pd.bdate_range(
        start="2020-01-01",
        periods=n_days
    )

    symbols = [
        f"SYN{i:02d}" for i in range(1, 6)
    ]

    market = np.zeros(n_days)

    for i in range(1, n_days):
        market[i] = (
            0.15 * market[i - 1]
            + rng.normal(0.0002, 0.009)
        )

    rows = []

    for j, symbol in enumerate(symbols):
        previous_close = 20000 + j * 10000
        beta = 0.8 + j * 0.15

        for i, day in enumerate(dates):
            overnight = rng.normal(0, 0.003)

            intraday = (
                beta * market[i]
                + rng.normal(0, 0.008)
            )

            opening = previous_close * np.exp(
                overnight
            )

            closing = opening * np.exp(
                intraday
            )

            high = max(opening, closing) * (
                1 + abs(rng.normal(0, 0.004))
            )

            low = min(opening, closing) / (
                1 + abs(rng.normal(0, 0.004))
            )

            volume = int(
                rng.lognormal(12, 0.5)
            )

            rows.append({
                "symbol": symbol,
                "trade_date": day,
                "open": round(opening, 2),
                "high": round(high, 2),
                "low": round(low, 2),
                "close": round(closing, 2),
                "volume": volume,
            })

            previous_close = closing

    return (
        pd.DataFrame(rows)
        .sort_values(["symbol", "trade_date"])
        .reset_index(drop=True)
    )
