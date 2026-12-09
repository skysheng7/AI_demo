"""Join the population growth rates with earlier temperatures."""

REQUIRED_GROWTH = ["year", "growth_rate"]
REQUIRED_TEMPERATURE = ["year", "mean_temp_c"]


def add_lagged_temperature(growth, temperature, lag=1):
    """Add the temperature from `lag` years earlier to each growth rate.

    The spring census in year t measures how the population changed since
    the spring of year t-1, so the temperature of the year before the census
    (lag 1) is the one the otters lived through. Years without a temperature
    for their lagged year are dropped.

    Parameters
    ----------
    growth : pandas.DataFrame
        Must have columns ``year`` and ``growth_rate``.
    temperature : pandas.DataFrame
        Must have columns ``year`` and ``mean_temp_c``.
    lag : int, default 1
        How many years before the census year to take the temperature from.
        0 uses the same year.

    Returns
    -------
    pandas.DataFrame
        The rows of `growth` that have a lagged temperature, with two new
        columns: ``temperature_year`` and ``temperature_c``.

    Raises
    ------
    ValueError
        If a required column is missing, or `lag` is negative.

    Examples
    --------
    >>> import pandas as pd
    >>> growth = pd.DataFrame({"year": [2001], "growth_rate": [0.1]})
    >>> temps = pd.DataFrame({"year": [2000], "mean_temp_c": [13.0]})
    >>> add_lagged_temperature(growth, temps)
       year  growth_rate  temperature_year  temperature_c
    0  2001          0.1              2000           13.0
    """
    for name, data, required in [("growth", growth, REQUIRED_GROWTH),
                                 ("temperature", temperature, REQUIRED_TEMPERATURE)]:
        missing = [col for col in required if col not in data.columns]
        if missing:
            raise ValueError(f"The {name} data is missing columns: {missing}")
    if lag < 0:
        raise ValueError("lag must be 0 or more.")

    result = growth.copy()
    result["temperature_year"] = result["year"] - lag
    temps = temperature[REQUIRED_TEMPERATURE].rename(
        columns={"year": "temperature_year", "mean_temp_c": "temperature_c"}
    )
    return result.merge(temps, on="temperature_year", how="inner").reset_index(drop=True)
