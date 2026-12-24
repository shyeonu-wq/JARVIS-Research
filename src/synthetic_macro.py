"""Synthetic macroeconomic observation vintages."""

import numpy as np
import pandas as pd


SERIES = {
    "DCOILWTICO": (70.0, 1.5),
    "DEXKOUS": (1200.0, 5.0),
    "DFEDTARU": (2.0, 0.05),
    "DGS10": (3.0, 0.05),
    "DGS2": (2.5, 0.05),
    "NASDAQCOM": (10000.0, 80.0),
    "VIXCLS": (20.0, 0.8),
}


def generate_macro(dates, seed=44):
    rng = np.random.default_rng(seed)

    dates = pd.DatetimeIndex(dates)
    result = {}

    for name, (base, scale) in SERIES.items():
        rows = []
        value = base

        for day in dates:
            value = max(
                0.01,
                base
                + 0.95 * (value - base)
                + rng.normal(0, scale)
            )

            release = day + pd.Timedelta(days=1)
            revision = day + pd.Timedelta(days=7)

            first_end = revision - pd.Timedelta(days=1)

            revised = max(
                0.01,
                value + rng.normal(0, scale * 0.1)
            )

            rows.append((
                day.strftime("%Y-%m-%d"),
                release.strftime("%Y-%m-%d"),
                first_end.strftime("%Y-%m-%d"),
                f"{value:.6f}",
            ))

            rows.append((
                day.strftime("%Y-%m-%d"),
                revision.strftime("%Y-%m-%d"),
                "9999-12-31",
                f"{revised:.6f}",
            ))

        result[name] = rows

    return result
