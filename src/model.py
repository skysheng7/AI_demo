"""Fit a linear model of population growth against temperature."""

import pandas as pd
import statsmodels.api as sm


def fit_growth_model(data, response="growth_rate", predictor="temperature_c"):
    """Fit a simple linear regression of `response` on `predictor`.

    Parameters
    ----------
    data : pandas.DataFrame
        Must have the `response` and `predictor` columns. Rows with a missing
        value in either column are left out.
    response : str, default "growth_rate"
        The column to explain.
    predictor : str, default "temperature_c"
        The column used to explain it.

    Returns
    -------
    coefficients : pandas.DataFrame
        One row per term (``Intercept`` and the predictor), with columns
        ``term``, ``estimate``, ``std_error``, ``ci_lower``, ``ci_upper``
        (95% confidence interval) and ``p_value``.
    fit : pandas.DataFrame
        One row with ``n`` (the number of observations) and ``r_squared``.

    Raises
    ------
    ValueError
        If a column is missing, there are fewer than 3 complete rows
        (a line through 2 points always fits perfectly), or the predictor
        has the same value in every row.

    Examples
    --------
    >>> data = pd.DataFrame({"temperature_c": [12.0, 13.0, 14.0],
    ...                      "growth_rate": [0.1, 0.0, -0.1]})
    >>> coefficients, fit = fit_growth_model(data)
    >>> round(float(coefficients.loc[1, "estimate"]), 3)
    -0.1
    """
    missing = [col for col in [response, predictor] if col not in data.columns]
    if missing:
        raise ValueError(f"The data is missing columns: {missing}")
    complete = data[[response, predictor]].dropna()
    if len(complete) < 3:
        raise ValueError("At least 3 complete rows are needed to fit the model.")
    if complete[predictor].nunique() < 2:
        raise ValueError(f"{predictor} has the same value in every row.")

    X = sm.add_constant(complete[[predictor]].astype(float))
    model = sm.OLS(complete[response].astype(float), X).fit()
    ci = model.conf_int(alpha=0.05)

    coefficients = pd.DataFrame({
        "term": ["Intercept", predictor],
        "estimate": model.params.to_numpy(),
        "std_error": model.bse.to_numpy(),
        "ci_lower": ci[0].to_numpy(),
        "ci_upper": ci[1].to_numpy(),
        "p_value": model.pvalues.to_numpy(),
    })
    fit = pd.DataFrame({"n": [int(model.nobs)], "r_squared": [model.rsquared]})
    return coefficients, fit
