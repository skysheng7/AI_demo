"""Calculate the yearly growth rate of a population."""

import numpy as np

REQUIRED_COLUMNS = ["year", "population"]


def population_growth_rate(population):
    """Calculate the growth rate from each year to the next.

    The growth rate for year t is ``ln(N_t / N_{t-1})``, where N is the
    population. It is about the proportional change: 0.05 means about 5%
    growth, -0.05 about 5% decline. It is only calculated between
    consecutive years: if a year is missing (no census), the year after
    the gap is left out, because its change covers two years.

    Parameters
    ----------
    population : pandas.DataFrame
        Columns ``year`` (int) and ``population`` (positive numbers),
        one row per year.

    Returns
    -------
    pandas.DataFrame
        One row per year that follows a census year, with columns ``year``,
        ``population``, ``population_prev`` and ``growth_rate``.

    Raises
    ------
    ValueError
        If a required column is missing, a year appears twice, or a
        population is zero or negative (its logarithm is undefined).

    Examples
    --------
    >>> import pandas as pd
    >>> pop = pd.DataFrame({"year": [2000, 2001], "population": [100.0, 110.0]})
    >>> population_growth_rate(pop)["growth_rate"].round(4).tolist()
    [0.0953]
    """
    missing = [col for col in REQUIRED_COLUMNS if col not in population.columns]
    if missing:
        raise ValueError(f"The population data is missing columns: {missing}")
    if population["year"].duplicated().any():
        raise ValueError("Each year must appear only once.")
    if (population["population"] <= 0).any():
        raise ValueError("Populations must be greater than 0.")

    pop = population[REQUIRED_COLUMNS].sort_values("year").reset_index(drop=True)
    pop["population_prev"] = pop["population"].shift(1)
    consecutive = pop["year"].diff() == 1
    pop = pop[consecutive].reset_index(drop=True)
    pop["growth_rate"] = np.log(pop["population"] / pop["population_prev"])
    return pop
