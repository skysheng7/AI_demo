"""Tests for src/temperature.py."""

import numpy as np
import pandas as pd
import pytest

from src.temperature import annual_mean_temperature


# Normal case 1: the mean of each year's good readings
def test_mean_per_year():
    daily = pd.DataFrame({"YEAR": [2000, 2000, 2001, 2001],
                          "SURF_TEMP_C": [12.0, 14.0, 10.0, 11.0],
                          "TEMP_FLAG": [np.nan, 0, np.nan, np.nan]})
    result = annual_mean_temperature(daily, min_days=2)
    assert result["year"].tolist() == [2000, 2001]
    assert result["mean_temp_c"].tolist() == pytest.approx([13.0, 10.5])
    assert result["n_days"].tolist() == [2, 2]


# Normal case 2: flagged readings and text like "18U" are left out
def test_drops_flagged_and_non_numeric_readings():
    daily = pd.DataFrame({"YEAR": [2000, 2000, 2000, 2000],
                          "SURF_TEMP_C": ["12.0", "14.0", "30.0", "18U"],
                          "TEMP_FLAG": [np.nan, np.nan, 3, np.nan]})
    result = annual_mean_temperature(daily, min_days=1)
    assert result["mean_temp_c"].tolist() == pytest.approx([13.0])
    assert result["n_days"].tolist() == [2]


# Edge case: a year with too few good readings is dropped
def test_year_with_too_few_days_is_dropped():
    daily = pd.DataFrame({"YEAR": [2000, 2000, 2001],
                          "SURF_TEMP_C": [12.0, 13.0, 20.0],
                          "TEMP_FLAG": [np.nan, np.nan, np.nan]})
    result = annual_mean_temperature(daily, min_days=2)
    assert result["year"].tolist() == [2000]


# Error case: min_days must be at least 1
def test_min_days_below_one_raises():
    daily = pd.DataFrame({"YEAR": [2000], "SURF_TEMP_C": [12.0], "TEMP_FLAG": [np.nan]})
    with pytest.raises(ValueError, match="min_days"):
        annual_mean_temperature(daily, min_days=0)


# Error case: a missing column is reported by name
def test_missing_column_raises():
    daily = pd.DataFrame({"YEAR": [2000], "SURF_TEMP_C": [12.0]})
    with pytest.raises(ValueError, match="TEMP_FLAG"):
        annual_mean_temperature(daily)
