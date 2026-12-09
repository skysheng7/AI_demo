"""Summarise daily sea surface temperature into yearly means."""

import pandas as pd

REQUIRED_COLUMNS = ["YEAR", "SURF_TEMP_C", "TEMP_FLAG"]


def annual_mean_temperature(daily, min_days=250):
    """Average daily sea surface temperatures into one value per year.

    Only good readings are used: a reading is dropped if the temperature is
    missing or not a number (for example ``"18U"``), or if its quality flag
    ``TEMP_FLAG`` is anything other than missing or 0 ("good data").
    Years with fewer than `min_days` good readings are dropped, because a
    mean from a few days (say, only summer days) would be biased.

    Parameters
    ----------
    daily : pandas.DataFrame
        Daily readings, with columns ``YEAR``, ``SURF_TEMP_C`` and ``TEMP_FLAG``.
    min_days : int, default 250
        The fewest good readings a year needs to be kept.

    Returns
    -------
    pandas.DataFrame
        One row per kept year, sorted by year, with columns ``year`` (int),
        ``mean_temp_c`` (float) and ``n_days`` (int).

    Raises
    ------
    ValueError
        If a required column is missing, or `min_days` is less than 1.

    Examples
    --------
    >>> daily = pd.DataFrame({"YEAR": [2000, 2000], "SURF_TEMP_C": [12.0, 14.0],
    ...                       "TEMP_FLAG": [None, 0]})
    >>> annual_mean_temperature(daily, min_days=2)
       year  mean_temp_c  n_days
    0  2000         13.0       2
    """
    missing = [col for col in REQUIRED_COLUMNS if col not in daily.columns]
    if missing:
        raise ValueError(f"The temperature data is missing columns: {missing}")
    if min_days < 1:
        raise ValueError("min_days must be at least 1.")

    temps = pd.to_numeric(daily["SURF_TEMP_C"], errors="coerce")
    flag_ok = daily["TEMP_FLAG"].isna() | (daily["TEMP_FLAG"] == 0)
    good = pd.DataFrame({"year": daily["YEAR"], "temp": temps})[
        temps.notna() & flag_ok & daily["YEAR"].notna()
    ]

    yearly = (
        good.groupby("year")
        .agg(mean_temp_c=("temp", "mean"), n_days=("temp", "size"))
        .reset_index()
    )
    yearly = yearly[yearly["n_days"] >= min_days].reset_index(drop=True)
    return yearly.astype({"year": int, "mean_temp_c": float, "n_days": int})
