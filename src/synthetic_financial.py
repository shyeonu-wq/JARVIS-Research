"""Synthetic quarterly financial statements."""

import numpy as np
import pandas as pd

from decimal import Decimal
from financial_v2 import pct


def generate_financial(symbols, dates, seed=43):
    rng = np.random.default_rng(seed)

    dates = pd.DatetimeIndex(dates)

    periods = pd.date_range(
        start=pd.Timestamp(
            year=dates.min().year - 1,
            month=1,
            day=1
        ),
        end=dates.max(),
        freq="QE"
    )

    rows = []

    for j, symbol in enumerate(symbols):
        base_assets = 1_000_000_000 * (j + 1)

        for i, period in enumerate(periods):
            assets = int(
                base_assets
                * (1.015 ** i)
                * rng.uniform(0.95, 1.05)
            )

            liabilities = int(
                assets * rng.uniform(0.25, 0.60)
            )

            equity = assets - liabilities

            revenue = int(
                assets * rng.uniform(0.12, 0.25)
            )

            operating_profit = int(
                revenue * rng.uniform(-0.03, 0.18)
            )

            net_profit = int(
                operating_profit * 0.75
            )

            filed_on = period + pd.Timedelta(
                days=int(rng.integers(30, 61))
            )

            rows.append({
                "symbol": symbol,
                "period": period.strftime("%Y%m"),
                "receipt": f"{symbol}-{i:04d}",
                "filed_on": filed_on.strftime("%Y%m%d"),
                "prior_receipt": "",
                "assets": assets,
                "liabilities": liabilities,
                "equity": equity,
                "revenue": revenue,
                "operating_profit": operating_profit,
                "net_profit": net_profit,
                "debt_to_equity_pct": float(
                    pct(
                        Decimal(liabilities),
                        Decimal(equity)
                    )
                ),
                "operating_margin_pct": float(
                    pct(
                        Decimal(operating_profit),
                        Decimal(revenue)
                    )
                ),
            })

    result = pd.DataFrame(rows)

    result = result.sort_values(
        ["symbol", "period"]
    ).reset_index(drop=True)

    year = result["period"].str[:4]

    groups = result.groupby(
        [result["symbol"], year]
    )

    result["revenue_ytd"] = (
        groups["revenue"].cumsum()
    )

    result["operating_profit_ytd"] = (
        groups["operating_profit"].cumsum()
    )

    result["operating_margin_ytd_pct"] = [
        float(pct(Decimal(int(profit)),
                  Decimal(int(revenue))))
        for profit, revenue in zip(
            result["operating_profit_ytd"],
            result["revenue_ytd"]
        )
    ]

    return result
