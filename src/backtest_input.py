"""Validated adapter for synthetic backtest inputs."""

import numpy as np
import pandas as pd


MODELS = ["always", "logit", "rf", "xgb", "avg"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def prepare_backtest(panel, predictions):
    panel = panel.copy()
    pred = predictions.copy()

    require(not panel.empty, "Empty price panel")
    require(not pred.empty, "Empty predictions")

    panel["trade_date"] = pd.to_datetime(
        panel["trade_date"]
    )

    for col in ["trade_date", "entry_date", "exit_date"]:
        pred[col] = pd.to_datetime(pred[col])

    require(
        panel[["symbol", "trade_date"]].notna().all().all(),
        "Missing price keys"
    )

    require(
        pred[["symbol", "trade_date", "entry_date",
              "exit_date"]].notna().all().all(),
        "Missing signal keys"
    )

    require(
        not panel.duplicated(
            ["symbol", "trade_date"]
        ).any(),
        "Duplicate prices"
    )

    require(
        not pred.duplicated(
            ["symbol", "trade_date"]
        ).any(),
        "Duplicate signals"
    )

    probabilities = pred[MODELS].to_numpy(dtype=float)

    require(
        np.isfinite(probabilities).all(),
        "Non-finite probabilities"
    )

    require(
        ((probabilities >= 0)
         & (probabilities <= 1)).all(),
        "Invalid probability range"
    )

    require(
        pred["always"].eq(1.0).all(),
        "Invalid always-up baseline"
    )

    symbols = sorted(panel.symbol.unique())

    require(
        set(pred.symbol).issubset(symbols),
        "Unknown signal symbol"
    )

    calendar = sorted(panel.trade_date.unique())

    index = {
        pd.Timestamp(day): i
        for i, day in enumerate(calendar)
    }

    for row in pred.itertuples(index=False):
        require(
            all(day in index for day in [
                row.trade_date,
                row.entry_date,
                row.exit_date
            ]),
            "Unknown signal date"
        )

        require(
            index[row.entry_date]
            == index[row.trade_date] + 1,
            "Invalid entry timing"
        )

        require(
            index[row.exit_date]
            == index[row.entry_date] + 4,
            "Invalid holding period"
        )

    start = pred.trade_date.min()
    end = pred.exit_date.max()

    dates = [
        pd.Timestamp(day).strftime("%Y-%m-%d")
        for day in calendar
        if start <= day <= end
    ]

    selected = panel.loc[
        panel.trade_date.between(start, end)
    ].copy()

    require(
        len(selected) == len(dates) * len(symbols),
        "Incomplete price panel"
    )

    values = selected[
        ["open", "close", "volume"]
    ].to_numpy(dtype=float)

    require(
        np.isfinite(values).all(),
        "Non-finite market data"
    )

    require(
        (values > 0).all(),
        "Invalid price or inactive trading"
    )

    prices = {
        (
            row.trade_date.strftime("%Y-%m-%d"),
            row.symbol
        ): (
            float(row.open),
            float(row.close),
            float(row.volume)
        )
        for row in selected.itertuples(index=False)
    }

    date_index = {
        day: i for i, day in enumerate(dates)
    }

    signals = {}

    for row in pred.itertuples(index=False):
        entry = row.entry_date.strftime("%Y-%m-%d")
        i = date_index[entry]

        p = {
            name: float(getattr(row, name))
            for name in MODELS
        }

        signals.setdefault(i, []).append(
            (row.symbol, p)
        )

    return dates, symbols, signals, prices
