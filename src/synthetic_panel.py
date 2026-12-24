"""Build a point-in-time synthetic research panel."""

import pandas as pd
import numpy as np

from synthetic_market import generate_market
from synthetic_financial import generate_financial
from synthetic_macro import generate_macro

from financial_timing import align as align_financial
from fred_timing import align as align_macro


def generate_panel(n_days=1000, seed=42):
    market = generate_market(n_days, seed)

    symbols = sorted(market.symbol.unique())

    dates = pd.DatetimeIndex(
        sorted(market.trade_date.unique())
    )

    financial = generate_financial(
        symbols, dates, seed + 1
    )

    macro = generate_macro(
        dates, seed + 2
    )

    calendar = {
        s: dates.strftime("%Y%m%d").tolist()
        for s in symbols
    }

    mapping = pd.DataFrame(
        align_financial(
            calendar,
            financial.to_dict("records")
        )
    )

    ratios = financial[[
        "symbol",
        "receipt",
        "debt_to_equity_pct",
        "operating_margin_ytd_pct",
    ]]

    mapping = mapping.merge(
        ratios,
        on=["symbol", "receipt"],
        how="left",
        validate="many_to_one"
    )

    mapping = mapping.rename(columns={
        "period": "fin_period",
        "receipt": "fin_receipt",
        "filed_on": "fin_filed_on",
        "debt_to_equity_pct":
            "fin_debt_to_equity_pct",
        "operating_margin_ytd_pct":
            "fin_operating_margin_ytd_pct",
    })

    mapping["trade_date"] = pd.to_datetime(
        mapping["trade_date"],
        format="%Y%m%d"
    )

    # Optional indicators not generated in this demo.
    mapping["fin_basic_eps"] = np.nan
    mapping["fin_annual_roe_pct"] = np.nan

    panel = market.merge(
        mapping,
        on=["symbol", "trade_date"],
        how="left",
        validate="one_to_one"
    )

    for name, rows in macro.items():
        aligned, _ = align_macro(
            rows,
            [d.date() for d in dates]
        )

        daily = pd.DataFrame({
            "trade_date": [
                pd.Timestamp(r[0]) for r in aligned
            ],
            name: [
                float(r[5])
                if r[5] is not None
                else np.nan
                for r in aligned
            ],
        })

        panel = panel.merge(
            daily,
            on="trade_date",
            how="left",
            validate="many_to_one"
        )

    panel = panel.sort_values(
        ["symbol", "trade_date"]
    ).reset_index(drop=True)

    if len(panel) != len(market):
        raise ValueError("Unexpected panel size")

    if panel.duplicated(
        ["symbol", "trade_date"]
    ).any():
        raise ValueError("Duplicate observations")

    filed = pd.to_datetime(
        panel["fin_filed_on"],
        format="%Y%m%d",
        errors="raise"
    )

    if not (
        filed.isna()
        | (filed < panel["trade_date"])
    ).all():
        raise ValueError("Future filing detected")

    return panel
