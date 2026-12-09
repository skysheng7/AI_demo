"""Tests for src/join_data.py."""

import pandas as pd
import pytest

from src.join_data import add_lagged_temperature

GROWTH = pd.DataFrame({"year": [2001, 2002, 2003], "growth_rate": [0.1, -0.05, 0.02]})
TEMPS = pd.DataFrame({"year": [2000, 2001, 2002, 2003],
                      "mean_temp_c": [12.0, 13.0, 14.0, 15.0]})


# Normal case 1: lag 1 takes the temperature of the year before
def test_lag_one_uses_previous_year():
    result = add_lagged_temperature(GROWTH, TEMPS, lag=1)
    assert result["year"].tolist() == [2001, 2002, 2003]
    assert result["temperature_year"].tolist() == [2000, 2001, 2002]
    assert result["temperature_c"].tolist() == [12.0, 13.0, 14.0]


# Normal case 2: lag 0 takes the temperature of the same year
def test_lag_zero_uses_same_year():
    result = add_lagged_temperature(GROWTH, TEMPS, lag=0)
    assert result["temperature_c"].tolist() == [13.0, 14.0, 15.0]


# Edge case: a year whose lagged temperature is missing is dropped
def test_missing_temperature_year_is_dropped():
    temps = TEMPS[TEMPS["year"] != 2001]
    result = add_lagged_temperature(GROWTH, temps, lag=1)
    assert result["year"].tolist() == [2001, 2003]


# Error case: a negative lag would look into the future
def test_negative_lag_raises():
    with pytest.raises(ValueError, match="lag"):
        add_lagged_temperature(GROWTH, TEMPS, lag=-1)


# Error case: a missing column is reported by name
def test_missing_column_raises():
    with pytest.raises(ValueError, match="mean_temp_c"):
        add_lagged_temperature(GROWTH, TEMPS.rename(columns={"mean_temp_c": "t"}))
