"""Tests for src/growth.py."""

import numpy as np
import pandas as pd
import pytest

from src.growth import population_growth_rate


# Normal case 1: the log ratio of each year to the year before
def test_growth_rate_between_consecutive_years():
    pop = pd.DataFrame({"year": [2000, 2001, 2002], "population": [100.0, 110.0, 99.0]})
    result = population_growth_rate(pop)
    assert result["year"].tolist() == [2001, 2002]
    assert result["population_prev"].tolist() == [100.0, 110.0]
    assert result["growth_rate"].tolist() == pytest.approx([np.log(1.1), np.log(0.9)])


# Normal case 2: unsorted years are sorted first; no change gives a rate of 0
def test_unsorted_years_and_zero_growth():
    pop = pd.DataFrame({"year": [2001, 2000], "population": [50.0, 50.0]})
    result = population_growth_rate(pop)
    assert result["year"].tolist() == [2001]
    assert result["growth_rate"].tolist() == pytest.approx([0.0])


# Edge case: the year after a missing census year is left out
def test_year_after_gap_is_left_out():
    pop = pd.DataFrame({"year": [2009, 2010, 2012, 2013],
                        "population": [100.0, 105.0, 120.0, 126.0]})
    result = population_growth_rate(pop)
    assert result["year"].tolist() == [2010, 2013]


# Error case: a population of 0 has no logarithm
def test_zero_population_raises():
    pop = pd.DataFrame({"year": [2000, 2001], "population": [0.0, 10.0]})
    with pytest.raises(ValueError, match="greater than 0"):
        population_growth_rate(pop)


# Error case: the same year twice
def test_duplicate_year_raises():
    pop = pd.DataFrame({"year": [2000, 2000], "population": [10.0, 12.0]})
    with pytest.raises(ValueError, match="only once"):
        population_growth_rate(pop)
