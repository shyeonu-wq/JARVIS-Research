"""Chronological research dataset and forward labels."""

import pandas as pd
import numpy as np


CORE_FEATURES = [
    "ret1",
    "vol20",
    "close_vs_ma5",
    "close_vs_ma20",
    "close_vs_ma60",
    "rsi14",
    "macd_rel",
    "signal_rel",
    "fin_debt_to_equity_pct",
    "fin_operating_margin_ytd_pct",
]

MACRO_FEATURES = [
    "DEXKOUS",
    "DCOILWTICO",
    "NASDAQCOM",
    "VIXCLS",
]

FEATURES = CORE_FEATURES + MACRO_FEATURES


def build_dataset(panel):
    d = panel.copy()

    d["trade_date"] = pd.to_datetime(
        d["trade_date"]
    )

    d = d.sort_values(
        ["symbol", "trade_date"]
    ).reset_index(drop=True)

    if d.duplicated(
        ["symbol", "trade_date"]
    ).any():
        raise ValueError("Duplicate observations")

    if d.empty:
        raise ValueError("Empty research panel")

    if d[["symbol", "trade_date"]].isna().any().any():
        raise ValueError("Missing observation keys")

    calendar = pd.Index(
        d["trade_date"].unique()
    )

    for symbol, group in d.groupby("symbol"):
        if not pd.Index(
            group["trade_date"]
        ).equals(calendar.sort_values()):
            raise ValueError(
                f"Incomplete calendar: {symbol}"
            )

    prices = d[["open", "close"]].to_numpy(
        dtype=float
    )

    if not np.isfinite(prices).all():
        raise ValueError("Non-finite prices")

    if not (prices > 0).all():
        raise ValueError("Non-positive prices")

    g = d.groupby("symbol")

    d["entry_date"] = g["trade_date"].shift(-1)
    d["exit_date"] = g["trade_date"].shift(-5)

    d["entry_price"] = g["open"].shift(-1)
    d["exit_price"] = g["close"].shift(-5)

    d["forward_return"] = (
        d["exit_price"] / d["entry_price"] - 1
    )

    d = d.loc[
        d["core_ready"]
        & d["exit_date"].notna()
        & d["forward_return"].notna()
    ].copy()

    d = d.dropna(subset=FEATURES)

    if not np.isfinite(
        d[FEATURES + ["forward_return"]]
        .to_numpy(dtype=float)
    ).all():
        raise ValueError("Non-finite values")

    d["target"] = (
        d["forward_return"] > 0
    ).astype(int)

    if not (
        (d.trade_date < d.entry_date)
        & (d.entry_date < d.exit_date)
    ).all():
        raise ValueError("Invalid target timing")

    return d.reset_index(drop=True)


def chronological_split(dataset, calendar):
    dates = pd.DatetimeIndex(
        sorted(pd.unique(calendar))
    )

    n = len(dates)

    valid_start = dates[int(n * 0.6)]
    test_start = dates[int(n * 0.8)]

    train = dataset.loc[
        (dataset.trade_date < valid_start)
        & (dataset.exit_date < valid_start)
    ].copy()

    valid = dataset.loc[
        (dataset.trade_date >= valid_start)
        & (dataset.trade_date < test_start)
        & (dataset.exit_date < test_start)
    ].copy()

    test = dataset.loc[
        dataset.trade_date >= test_start
    ].copy()

    if any(x.empty for x in (train, valid, test)):
        raise ValueError("Empty split")

    if not train.exit_date.max() < valid.trade_date.min():
        raise ValueError("Train-validation overlap")

    if not valid.exit_date.max() < test.trade_date.min():
        raise ValueError("Validation-test overlap")

    return train, valid, test
