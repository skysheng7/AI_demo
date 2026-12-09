"""Tests for src/otter_population.py."""

import pandas as pd
import pytest

from src.otter_population import estimate_population


# Normal case 1: density times area, added up over the polygons of a year
def test_sums_density_times_area_within_a_year():
    census = pd.DataFrame({"Year": [1985.0, 1985.0, 1985.0],
                           "dens_sm": [2.0, 1.0, 0.5], "AREA": [10.0, 5.0, 4.0]})
    result = estimate_population(census)
    assert result["year"].tolist() == [1985]
    assert result["population"].tolist() == pytest.approx([27.0])


# Normal case 2: years are kept apart and sorted, and other columns are ignored
def test_separates_and_sorts_years():
    census = pd.DataFrame({"Year": [1990.0, 1985.0, 1990.0],
                           "dens_sm": [1.0, 3.0, 2.0], "AREA": [1.0, 2.0, 3.0],
                           "ZONE": ["n", "s", "n"]})
    result = estimate_population(census)
    assert result["year"].tolist() == [1985, 1990]
    assert result["population"].tolist() == pytest.approx([6.0, 7.0])
    assert list(result.columns) == ["year", "population"]


# Edge case: a year where every polygon has zero otters gives a population of 0
def test_year_with_no_otters_is_zero():
    census = pd.DataFrame({"Year": [2000.0, 2000.0],
                           "dens_sm": [0.0, 0.0], "AREA": [5.0, 7.0]})
    assert estimate_population(census)["population"].tolist() == [0.0]


# Error case: a missing column is reported by name
def test_missing_column_raises():
    census = pd.DataFrame({"Year": [1985.0], "dens_sm": [1.0]})
    with pytest.raises(ValueError, match="AREA"):
        estimate_population(census)


# Error case: negative densities are impossible
def test_negative_density_raises():
    census = pd.DataFrame({"Year": [1985.0], "dens_sm": [-1.0], "AREA": [1.0]})
    with pytest.raises(ValueError, match="negative"):
        estimate_population(census)
