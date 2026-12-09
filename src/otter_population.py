"""Estimate the yearly sea otter population from the USGS census."""

import pandas as pd

REQUIRED_COLUMNS = ["Year", "dens_sm", "AREA"]


def estimate_population(census):
    """Estimate the number of sea otters counted in each census year.

    The USGS census divides the California coast into habitat polygons.
    For each polygon and year it gives a smoothed density of otters per
    square kilometre (``dens_sm``) and the polygon's area in square
    kilometres (``AREA``). Density times area gives the otters in a polygon,
    and the sum over all polygons gives the total for the year.

    Parameters
    ----------
    census : pandas.DataFrame
        The census table, with columns ``Year``, ``dens_sm`` and ``AREA``.

    Returns
    -------
    pandas.DataFrame
        One row per year, sorted by year, with columns ``year`` (int)
        and ``population`` (float).

    Raises
    ------
    ValueError
        If a required column is missing, or a density or area is negative.

    Examples
    --------
    >>> census = pd.DataFrame({"Year": [1985.0, 1985.0],
    ...                        "dens_sm": [2.0, 1.0], "AREA": [10.0, 5.0]})
    >>> estimate_population(census)
       year  population
    0  1985        25.0
    """
    missing = [col for col in REQUIRED_COLUMNS if col not in census.columns]
    if missing:
        raise ValueError(f"The census is missing columns: {missing}")
    if (census["dens_sm"] < 0).any() or (census["AREA"] < 0).any():
        raise ValueError("Densities and areas must not be negative.")

    otters = pd.DataFrame({
        "year": census["Year"].astype(int),
        "population": (census["dens_sm"] * census["AREA"]).astype(float),
    })
    return (
        otters.groupby("year", as_index=False)["population"].sum()
        .sort_values("year")
        .reset_index(drop=True)
    )
