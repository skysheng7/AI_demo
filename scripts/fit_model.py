"""Fit the linear model of growth rate against temperature and save a table.

Usage:
    uv run python scripts/fit_model.py --input data/processed/analysis_data.csv \
        --table coefficients --output results/tables/model_coefficients.csv
    uv run python scripts/fit_model.py --input data/processed/analysis_data.csv \
        --table fit --output results/tables/model_fit.csv
"""

import os
import sys

import click
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.model import fit_growth_model  # noqa: E402


@click.command()
@click.option("--input", "input_path", required=True, type=click.Path(exists=True),
              help="The analysis data CSV.")
@click.option("--table", required=True, type=click.Choice(["coefficients", "fit"]),
              help="coefficients: estimates and confidence intervals; fit: n and R².")
@click.option("--output", required=True, type=click.Path(dir_okay=False),
              help="Where to save the table.")
def main(input_path, table, output):
    """Fit growth_rate ~ temperature_c and save one of its tables."""
    coefficients, fit = fit_growth_model(pd.read_csv(input_path))
    result = coefficients if table == "coefficients" else fit
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    result.to_csv(output, index=False)
    click.echo(f"Saved {output}")


if __name__ == "__main__":
    main()
