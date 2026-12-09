"""Tests for src/model.py."""

import numpy as np
import pandas as pd
import pytest

from src.model import fit_growth_model


# Normal case 1: points exactly on a line give back that line, with R² = 1
def test_recovers_exact_line():
    data = pd.DataFrame({"temperature_c": [12.0, 13.0, 14.0, 15.0]})
    data["growth_rate"] = 0.5 - 0.04 * data["temperature_c"]
    coefficients, fit = fit_growth_model(data)
    assert coefficients["term"].tolist() == ["Intercept", "temperature_c"]
    assert coefficients["estimate"].tolist() == pytest.approx([0.5, -0.04])
    assert fit["n"].tolist() == [4]
    assert fit["r_squared"].tolist() == pytest.approx([1.0])


# Normal case 2: noisy data; the confidence interval contains the estimate
def test_noisy_data_has_sensible_output():
    rng = np.random.default_rng(522)
    temps = rng.uniform(11, 15, size=40)
    data = pd.DataFrame({"temperature_c": temps,
                         "growth_rate": 0.3 - 0.02 * temps + rng.normal(0, 0.01, 40)})
    coefficients, fit = fit_growth_model(data)
    slope = coefficients.iloc[1]
    assert slope["ci_lower"] < slope["estimate"] < slope["ci_upper"]
    assert 0 <= slope["p_value"] <= 1
    assert 0 <= fit["r_squared"].iloc[0] <= 1


# Edge case: rows with missing values are left out, and 3 rows are enough
def test_drops_missing_rows_and_fits_three_points():
    data = pd.DataFrame({"temperature_c": [12.0, 13.0, np.nan, 14.0],
                         "growth_rate": [0.1, 0.0, 0.5, -0.1]})
    _, fit = fit_growth_model(data)
    assert fit["n"].tolist() == [3]


# Error case: fewer than 3 rows
def test_too_few_rows_raises():
    data = pd.DataFrame({"temperature_c": [12.0, 13.0], "growth_rate": [0.1, 0.0]})
    with pytest.raises(ValueError, match="At least 3"):
        fit_growth_model(data)


# Error case: a predictor that never changes can't explain anything
def test_constant_predictor_raises():
    data = pd.DataFrame({"temperature_c": [13.0, 13.0, 13.0],
                         "growth_rate": [0.1, 0.0, -0.1]})
    with pytest.raises(ValueError, match="same value"):
        fit_growth_model(data)
